# programa_grabacion

Pequeño programa en Python para **grabar la pantalla y el audio interno del PC con una sola tecla**. Se queda esperando en segundo plano y, cuando pulsas la tecla, empieza a grabar; vuelves a pulsarla y guarda el vídeo.

## Cómo funciona

| Tecla | Acción |
|-------|--------|
| **F9**  | Empezar / parar la grabación |
| **F10** | Salir del programa |

- Al empezar suena un pitido agudo y al parar uno grave, para saber el estado sin mirar la consola.
- Los vídeos se guardan en la carpeta `grabaciones/` en formato `.mp4`, con nombre `grabacion_AAAA-MM-DD_HH-MM-SS.mp4`.
- Graba a 30 FPS la pantalla principal **y el audio interno** (todo lo que suena por los altavoces o cascos: juegos, vídeos, música, llamadas...). No graba el micrófono.
- Si en algún momento no suena nada, rellena con silencio para que el audio no se desincronice de la imagen.
- Al parar, une imagen y audio y comprime el vídeo en H.264 (se puede ver en cualquier reproductor, móvil o web). Tarda unos segundos según la duración.
- Graba a 30 FPS. Si el PC va justo, el programa repite fotogramas para que el vídeo dure lo mismo que la grabación real.
- Las teclas funcionan aunque la ventana del programa no esté en primer plano.

## Instalación y uso

Requisitos: **Windows 10/11** y **Python 3.9+**. No hace falta instalar ffmpeg aparte: se instala solo con las dependencias.

**Opción rápida (Windows):** doble clic en `iniciar.bat`. Instala las dependencias y arranca el programa.

**Opción manual:**

```bash
pip install -r requirements.txt
python grabador.py
```

## Configuración

Al principio de `grabador.py` puedes cambiar:

- `TECLA_GRABAR` / `TECLA_SALIR`: las teclas (por ejemplo `keyboard.Key.f8`).
- `FPS`: fotogramas por segundo.
- `GRABAR_AUDIO`: `True` / `False` para grabar o no el audio interno.
- `CALIDAD`: compresión del vídeo (18 = más calidad y más peso, 28 = menos).
- `MONITOR`: `1` = pantalla principal, `2` = segunda pantalla, `0` = todas juntas.
- `CARPETA`: dónde se guardan los vídeos.

## Usos

- Grabar tutoriales o explicaciones paso a paso.
- Guardar partidas o momentos de juegos.
- Documentar prácticas, errores o fallos para enseñarlos después.
- Grabar videollamadas o presentaciones (avisando a los participantes).
- Crear demos rápidas de un programa o una web.

## Limitaciones

- Solo graba el audio interno, no el micrófono.
- Solo funciona en Windows (la captura de audio usa WASAPI).
- Si el audio no se puede capturar, el programa avisa y sigue grabando solo la imagen.
