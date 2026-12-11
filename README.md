# programa_grabacion

Pequeño programa en Python para **grabar la pantalla con una sola tecla**. Se queda esperando en segundo plano y, cuando pulsas la tecla, empieza a grabar; vuelves a pulsarla y guarda el vídeo.

## Cómo funciona

| Tecla | Acción |
|-------|--------|
| **F9**  | Empezar / parar la grabación |
| **F10** | Salir del programa |

- Al empezar suena un pitido agudo y al parar uno grave, para saber el estado sin mirar la consola.
- Los vídeos se guardan en la carpeta `grabaciones/` en formato `.mp4`, con nombre `grabacion_AAAA-MM-DD_HH-MM-SS.mp4`.
- Graba a 30 FPS la pantalla principal. Si el PC va justo, el programa repite fotogramas para que el vídeo dure lo mismo que la grabación real.
- Las teclas funcionan aunque la ventana del programa no esté en primer plano.

## Instalación y uso

Requisitos: **Python 3.9+** (probado en Windows).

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
- `MONITOR`: `1` = pantalla principal, `2` = segunda pantalla, `0` = todas juntas.
- `CARPETA`: dónde se guardan los vídeos.

## Usos

- Grabar tutoriales o explicaciones paso a paso.
- Guardar partidas o momentos de juegos.
- Documentar prácticas, errores o fallos para enseñarlos después.
- Grabar videollamadas o presentaciones (avisando a los participantes).
- Crear demos rápidas de un programa o una web.

## Limitaciones

- No graba audio, solo imagen.
- El códec `mp4v` produce archivos algo grandes; se pueden comprimir después con cualquier editor o con ffmpeg.
