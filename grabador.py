"""
Programa de grabación de pantalla (imagen + audio interno) activado por tecla.

  F9  -> empezar / parar la grabación
  F10 -> salir del programa

Los vídeos se guardan en la carpeta "grabaciones" como .mp4 con la fecha y hora.
"""

import os
import queue
import subprocess
import sys
import tempfile
import threading
import time
import wave
from datetime import datetime

import cv2
import imageio_ffmpeg
import mss
import numpy as np
from pynput import keyboard

# ---------------- Configuración ----------------
TECLA_GRABAR = keyboard.Key.f9
TECLA_SALIR = keyboard.Key.f10
FPS = 30
MONITOR = 1            # 1 = pantalla principal, 0 = todas las pantallas juntas
GRABAR_AUDIO = True    # audio interno del PC (lo que suena por los altavoces/cascos)
CALIDAD = 23           # 18 = mejor calidad / más peso, 28 = menos calidad / menos peso
CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grabaciones")
# -----------------------------------------------


def pitido(frecuencia):
    """Aviso sonoro (solo en Windows)."""
    if sys.platform == "win32":
        import winsound
        threading.Thread(target=winsound.Beep, args=(frecuencia, 150), daemon=True).start()


class Grabador:
    def __init__(self):
        self.grabando = False
        self.hilos = []
        self.bloqueo = threading.Lock()
        self.inicio = 0.0
        self.duracion = 0.0

    def alternar(self):
        with self.bloqueo:
            if self.grabando:
                self.parar()
            else:
                self.empezar()

    def empezar(self):
        self.tmp = tempfile.mkdtemp(prefix="grabacion_")
        self.ruta_video = os.path.join(self.tmp, "video.mp4")
        self.ruta_audio = os.path.join(self.tmp, "audio.wav")
        self.audio_ok = False
        self.grabando = True
        self.listo = threading.Barrier(2 if GRABAR_AUDIO else 1, action=self._arrancar)
        self.hilos = [threading.Thread(target=self._grabar_video, daemon=True)]
        if GRABAR_AUDIO:
            self.hilos.append(threading.Thread(target=self._grabar_audio, daemon=True))
        for h in self.hilos:
            h.start()

    def parar(self):
        self.grabando = False
        for h in self.hilos:
            h.join()
        self.hilos = []
        pitido(440)
        self._unir()

    # ---------- Imagen ----------
    def _grabar_video(self):
        with mss.mss() as sct:
            zona = sct.monitors[MONITOR]
            ancho, alto = zona["width"], zona["height"]
            video = cv2.VideoWriter(self.ruta_video, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (ancho, alto))
            self._esperar_inicio()

            intervalo = 1.0 / FPS
            fotogramas = 0
            while self.grabando:
                captura = np.array(sct.grab(zona))
                imagen = cv2.cvtColor(captura, cv2.COLOR_BGRA2BGR)

                # Escribe tantos fotogramas como tocan según el tiempo real,
                # así el vídeo dura lo mismo que la grabación aunque el PC vaya lento.
                esperados = int((time.perf_counter() - self.inicio) / intervalo) + 1
                while fotogramas < esperados:
                    video.write(imagen)
                    fotogramas += 1

                espera = self.inicio + fotogramas * intervalo - time.perf_counter()
                if espera > 0:
                    time.sleep(espera)

            video.release()
            self.duracion = fotogramas / FPS

    # ---------- Audio interno ----------
    def _grabar_audio(self):
        arrancado = False
        pa = flujo = None
        try:
            import pyaudiowpatch as pyaudio
            pa = pyaudio.PyAudio()
            dispositivo = pa.get_default_wasapi_loopback()  # lo que suena por los altavoces
            canales = dispositivo["maxInputChannels"]
            muestreo = int(dispositivo["defaultSampleRate"])
            cola = queue.Queue()

            def al_recibir(datos, n, info, estado):
                cola.put(datos)
                return (None, pyaudio.paContinue)

            flujo = pa.open(format=pyaudio.paInt16, channels=canales, rate=muestreo, input=True,
                            input_device_index=dispositivo["index"], frames_per_buffer=1024,
                            stream_callback=al_recibir)
            with wave.open(self.ruta_audio, "wb") as wav:
                wav.setnchannels(canales)
                wav.setsampwidth(2)
                wav.setframerate(muestreo)
                self.audio_ok = True
                self._esperar_inicio()
                arrancado = True
                while not cola.empty():  # descarta lo capturado antes de empezar
                    cola.get_nowait()

                escritas = 0
                tam_muestra = 2 * canales

                def rellenar(hasta):
                    # Si no suena nada, Windows no entrega audio: se rellena con silencio
                    # para que el sonido no se desincronice de la imagen.
                    nonlocal escritas
                    if hasta - escritas > muestreo // 5:
                        wav.writeframes(b"\x00" * ((hasta - escritas) * tam_muestra))
                        escritas = hasta

                while self.grabando:
                    try:
                        datos = cola.get(timeout=0.1)
                    except queue.Empty:
                        continue
                    n = len(datos) // tam_muestra
                    rellenar(int((time.perf_counter() - self.inicio) * muestreo) - n)
                    wav.writeframes(datos)
                    escritas += n
                rellenar(int((time.perf_counter() - self.inicio) * muestreo))
        except Exception as e:  # sin audio, la imagen se sigue grabando
            print(f"[AVISO] No se pudo grabar el audio: {e}")
            self.audio_ok = False
            if not arrancado:
                self._esperar_inicio()
        finally:
            if flujo:
                flujo.stop_stream()
                flujo.close()
            if pa:
                pa.terminate()

    def _esperar_inicio(self):
        """Espera a que imagen y audio estén listos para que arranquen a la vez."""
        try:
            self.listo.wait(timeout=10)
        except threading.BrokenBarrierError:
            pass

    def _arrancar(self):
        self.inicio = time.perf_counter()
        print("[REC] Grabando... (pulsa F9 para parar)")
        pitido(880)

    # ---------- Unir imagen + audio ----------
    def _unir(self):
        os.makedirs(CARPETA, exist_ok=True)
        nombre = datetime.now().strftime("grabacion_%Y-%m-%d_%H-%M-%S.mp4")
        salida = os.path.join(CARPETA, nombre)
        print("[...] Guardando el vídeo, espera un momento...")

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        orden = [ffmpeg, "-y", "-loglevel", "error", "-i", self.ruta_video]
        if self.audio_ok and os.path.getsize(self.ruta_audio) > 44:
            orden += ["-i", self.ruta_audio, "-c:a", "aac", "-b:a", "192k"]
        orden += ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(CALIDAD),
                  "-pix_fmt", "yuv420p", "-shortest", salida]
        resultado = subprocess.run(orden, capture_output=True, text=True)

        if resultado.returncode == 0:
            print(f"[OK]  Guardado ({self.duracion:.1f} s): {salida}")
            for f in (self.ruta_video, self.ruta_audio):
                if os.path.exists(f):
                    os.remove(f)
            os.rmdir(self.tmp)
        else:
            print(f"[ERROR] No se pudo unir el vídeo: {resultado.stderr.strip()}")
            print(f"        Los archivos sin unir están en: {self.tmp}")


def main():
    grabador = Grabador()
    print("=== Programa de grabación de pantalla ===")
    print("  F9  -> empezar / parar grabación")
    print("  F10 -> salir")
    print(f"  Audio interno: {'SÍ' if GRABAR_AUDIO else 'NO'}")
    print("Esperando...")

    def al_pulsar(tecla):
        if tecla == TECLA_GRABAR:
            threading.Thread(target=grabador.alternar, daemon=True).start()
        elif tecla == TECLA_SALIR:
            with grabador.bloqueo:
                if grabador.grabando:
                    grabador.parar()
            print("Saliendo.")
            return False  # detiene el listener

    with keyboard.Listener(on_press=al_pulsar) as escucha:
        escucha.join()


if __name__ == "__main__":
    main()
