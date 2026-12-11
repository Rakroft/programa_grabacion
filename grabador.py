"""
Programa de grabación de pantalla activado por tecla.

  F9  -> empezar / parar la grabación
  F10 -> salir del programa

Los vídeos se guardan en la carpeta "grabaciones" como .mp4 con la fecha y hora.
"""

import os
import sys
import time
import threading
from datetime import datetime

import cv2
import mss
import numpy as np
from pynput import keyboard

# ---------------- Configuración ----------------
TECLA_GRABAR = keyboard.Key.f9
TECLA_SALIR = keyboard.Key.f10
FPS = 30
MONITOR = 1  # 1 = pantalla principal, 0 = todas las pantallas juntas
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
        self.hilo = None
        self.bloqueo = threading.Lock()

    def alternar(self):
        with self.bloqueo:
            if self.grabando:
                self.parar()
            else:
                self.empezar()

    def empezar(self):
        self.grabando = True
        self.hilo = threading.Thread(target=self._grabar, daemon=True)
        self.hilo.start()
        pitido(880)

    def parar(self):
        self.grabando = False
        if self.hilo:
            self.hilo.join()
            self.hilo = None
        pitido(440)

    def _grabar(self):
        os.makedirs(CARPETA, exist_ok=True)
        nombre = datetime.now().strftime("grabacion_%Y-%m-%d_%H-%M-%S.mp4")
        ruta = os.path.join(CARPETA, nombre)

        with mss.mss() as sct:
            zona = sct.monitors[MONITOR]
            ancho, alto = zona["width"], zona["height"]
            video = cv2.VideoWriter(ruta, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (ancho, alto))

            print(f"[REC] Grabando... (pulsa F9 para parar)  ->  {ruta}")
            intervalo = 1.0 / FPS
            inicio = time.perf_counter()
            fotogramas = 0
            ultimo = None

            while self.grabando:
                captura = np.array(sct.grab(zona))
                ultimo = cv2.cvtColor(captura, cv2.COLOR_BGRA2BGR)

                # Escribe tantos fotogramas como tocan según el tiempo real,
                # así el vídeo dura lo mismo que la grabación aunque el PC vaya lento.
                esperados = int((time.perf_counter() - inicio) / intervalo) + 1
                while fotogramas < esperados:
                    video.write(ultimo)
                    fotogramas += 1

                siguiente = inicio + fotogramas * intervalo
                espera = siguiente - time.perf_counter()
                if espera > 0:
                    time.sleep(espera)

            video.release()
            duracion = fotogramas / FPS
            print(f"[OK]  Guardado ({duracion:.1f} s): {ruta}")


def main():
    grabador = Grabador()
    print("=== Programa de grabación de pantalla ===")
    print("  F9  -> empezar / parar grabación")
    print("  F10 -> salir")
    print("Esperando...")

    def al_pulsar(tecla):
        if tecla == TECLA_GRABAR:
            grabador.alternar()
        elif tecla == TECLA_SALIR:
            if grabador.grabando:
                grabador.parar()
            print("Saliendo.")
            return False  # detiene el listener

    with keyboard.Listener(on_press=al_pulsar) as escucha:
        escucha.join()


if __name__ == "__main__":
    main()
