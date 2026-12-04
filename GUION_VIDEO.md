# Guion del video (máximo 5 minutos) – Reproductor de música

Graba la pantalla completa (Windows: Win+Alt+R con Xbox Game Bar, o OBS Studio). Ten abierto
VS Code con `reproductor.py` y una terminal en la carpeta del proyecto.

| Tiempo | Qué mostrar | Qué decir (sugerencia) |
|---|---|---|
| 0:00–0:20 | Portada del reporte o la ventana | «Soy Gilberto Juárez. Presento el reproductor de música de la Etapa 2 del Proyecto Integrador, hecho en Python con tkinter, pygame.mixer y os». |
| 0:20–0:50 | Terminal: `pip install -r requirements.txt` | «tkinter y os vienen con Python; pygame se instala con pip». |
| 0:50–1:30 | VS Code: bloque de importaciones y método `cargar_carpeta` | «filedialog abre el selector de carpeta; os.listdir obtiene los archivos y filtramos .mp3, .ogg y .wav». |
| 1:30–2:00 | `python reproductor.py` → **Abrir carpeta…** → elegir la carpeta | Señala la lista, el contador de canciones y el archivo omitido. |
| 2:00–2:40 | Reproducir, Pausa (el tiempo se congela), Reproducir (continúa) | «Reproducir continúa desde donde se pausó». |
| 2:40–3:20 | −10 s / +10 s, Siguiente, Anterior, clic en la barra de progreso | Muestra cómo cambian el título y los tiempos. |
| 3:20–3:45 | Mover el volumen | «El control va de 0 a 100 % y se envía a mixer.music.set_volume». |
| 3:45–4:10 | Detener (vuelve a 00:00) y dejar terminar una canción | «Al terminar, pasa sola a la siguiente». |
| 4:10–4:40 | VS Code: `_actualizar_reloj` y `posicion_actual` | «Cada 250 ms se actualiza el tiempo y se detecta el fin de la canción». |
| 4:40–5:00 | Repositorio en GitHub | «El código está en GitHub; la liga está en el reporte». |

Al terminar: súbelo a YouTube como **No listado** o **Privado** (compartiendo con tu docente), o a
OneDrive/Drive con permiso de lectura, y pega la liga en el reporte.
