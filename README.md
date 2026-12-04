# Reproductor de música en Python (tkinter + pygame.mixer + os)

Proyecto Integrador – Etapa 2 · Maestría en Ingeniería con orientación en Inteligencia Artificial, UVM.

Aplicación de escritorio que carga las canciones de una carpeta y las reproduce con una
interfaz gráfica.

![Reproductor en funcionamiento](evidencias/S13_volumen.png)

## Funciones

| Inciso | Función | Cómo se usa |
|---|---|---|
| c | Reproducir / continuar después de una pausa | Botón **▶ Reproducir**, doble clic en la lista o barra espaciadora |
| c | Pausar | Botón **❚❚ Pausa** o barra espaciadora |
| c | Detener y volver al inicio de la canción | Botón **■ Detener** |
| c | Canción anterior / siguiente | Botones **\|◀ Anterior** y **Siguiente ▶\|** |
| c | Retroceder / avanzar 10 segundos | Botones **◀◀ −10 s** y **+10 s ▶▶**, o flechas ← → |
| d | Título de la canción actual | Nombre del archivo sin extensión, sobre la barra de progreso |
| e | Cargar canciones desde una carpeta | **Abrir carpeta…** (`tkinter.filedialog`) y lectura con `os` |
| g | Volumen | Control deslizante de 0 a 100 % |
| h | Tiempo transcurrido y duración total | `mm:ss` a ambos lados de la barra; la barra también permite saltar |

Además pasa sola a la siguiente canción cuando termina la actual y omite los archivos que no
son de audio. Formatos: `.mp3`, `.ogg` y `.wav`.

## Requisitos e instalación

- Python 3.10 o superior (incluye `tkinter` y `os`; en Linux puede requerir `sudo apt install python3-tk`).
- `pygame`:

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
python reproductor.py                 # luego «Abrir carpeta…»
python reproductor.py musica_demo     # carga directamente la carpeta de prueba
```

## Estructura

```
reproductor.py            Aplicación (único archivo necesario)
musica_demo/              6 pistas ORIGINALES sintetizadas para pruebas (MP3, OGG, WAV) + un .txt que se omite
herramientas/
  generar_audio_demo.py   Genera las pistas de prueba (numpy + ffmpeg)
  capturar_gui.py/.sh     Toma las capturas del reporte en un escritorio virtual (Xvfb)
  capturas_codigo.py      Capturas de código y pruebas de las funciones
evidencias/               Capturas de pantalla usadas en el reporte
```

Las pistas de `musica_demo` se generaron por código para no distribuir música con derechos de autor.
Puedes usar cualquier carpeta con tu propia música.

## Autor

Gilberto Juárez Gómez
