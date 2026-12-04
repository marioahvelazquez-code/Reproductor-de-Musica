"""Capturas de código + salida real (incisos a, b, c, e, h)."""
import os, sys, inspect, textwrap
sys.path.insert(0, os.path.abspath(".")); sys.path.insert(0, os.path.abspath("herramientas"))
from captura import ejecutar, render, render_terminal

pip = open("/tmp/pip_out.txt").read()
render_terminal("a) Instalación de pygame (tkinter y os vienen con Python)",
                "$ python -m pip install pygame\n" + pip +
                "\n$ python -c \"import tkinter, os, pygame; print('tkinter', tkinter.TkVersion, '| pygame', pygame.version.ver)\"\n"
                + os.popen("/tmp/venvdemo/bin/python -c \"import tkinter, os, pygame; print('tkinter', tkinter.TkVersion, '| pygame', pygame.version.ver)\" 2>&1").read(),
                "evidencias/C01_instalacion.png", comando="terminal")

ns = {}
cod_b = '''
# b) Importación de todas las bibliotecas que usa reproductor.py
import os                                  # listar y filtrar archivos de la carpeta
import sys                                 # carpeta opcional desde la línea de comandos
import time                                # reloj del tiempo transcurrido
import tkinter as tk                       # ventana y widgets
from tkinter import filedialog             # diálogo para elegir la carpeta
from tkinter import ttk, messagebox        # widgets con estilo y mensajes
import pygame                              # pip install pygame
from pygame import mixer                   # carga y reproducción de audio

mixer.init()
print("tkinter          :", tk.TkVersion, "| filedialog.askdirectory:", callable(filedialog.askdirectory))
print("pygame           :", pygame.version.ver, "| SDL", ".".join(map(str, pygame.get_sdl_version())))
print("pygame.mixer     : frecuencia, formato, canales =", mixer.get_init())
print("os               :", os.name, "| carpeta actual:", os.path.basename(os.getcwd()))
'''
render("b) Importación y verificación de bibliotecas", cod_b, ejecutar(cod_b, ns), "evidencias/C02_importaciones.png", "reproductor.py")

import reproductor as rp
fuente = "".join(inspect.getsource(getattr(rp.Reproductor, m)) for m in ("cargar_carpeta",))
cod_e = textwrap.dedent(fuente) + '''
# --- prueba: qué archivos encuentra os en la carpeta de demostración
carpeta = "musica_demo"
for f in sorted(os.listdir(carpeta)):
    ext = os.path.splitext(f)[1].lower()
    print(f"{'✔ se agrega ' if ext in rp.EXTENSIONES else '✘ se omite  '} {f}")
'''
ns["rp"] = rp
render("e) Carga de la carpeta con os y filtrado por extensión",
       cod_e, ejecutar(cod_e.split("# --- prueba")[1].join(["", ""]) if False else
                       "import os\n" + cod_e.split("# --- prueba: qué archivos encuentra os en la carpeta de demostración")[1], ns),
       "evidencias/C04_cargar_carpeta.png", "reproductor.py")

# c) Funciones de control ejercitadas sobre la ventana real (bajo Xvfb)
import tkinter as tk, time
raiz = tk.Tk(); app = rp.Reproductor(raiz); app.cargar_carpeta("musica_demo")
def esperar(s):
    fin = time.time() + s
    while time.time() < fin: raiz.update(); time.sleep(0.05)
def estado(acc):
    print(f"{acc:<22}→ {app.estado:<13} canción: {app._titulo(app.indice) if app.indice is not None else '—':<26}"
          f" tiempo: {rp.formato_tiempo(app.posicion_actual())} / {rp.formato_tiempo(app._duracion(app.indice or 0))}")
cod_c = '''
app.reproducir();  esperar(3);  estado("reproducir()")
app.pausar();      esperar(2);  estado("pausar()  [+2 s]")
app.reproducir();  esperar(1);  estado("reproducir() reanuda")
app.avanzar();                  estado("avanzar()  +10 s")
app.retroceder();               estado("retroceder() −10 s")
app.siguiente();   esperar(1);  estado("siguiente()")
app.anterior();                 estado("anterior()")
app.detener();                  estado("detener()")
app.cambiar_volumen(40); print("cambiar_volumen(40)    → mixer.music.get_volume() =", round(rp.mixer.music.get_volume(), 2))
'''
ns2 = {"app": app, "esperar": esperar, "estado": estado, "rp": rp}
render("c) Prueba de las funciones de control sobre la aplicación real", cod_c, ejecutar(cod_c, ns2),
       "evidencias/C03_funciones_control.png", "prueba_controles.py")

cod_h = inspect.getsource(rp.formato_tiempo) + "\n" + textwrap.dedent(inspect.getsource(rp.Reproductor._actualizar_reloj)) + '''
for s in [0, 7.4, 59.9, 83.4, 600]:
    print(f"formato_tiempo({s}) = {formato_tiempo(s)}")
'''
render("h) Tiempo de reproducción y duración total", cod_h,
       ejecutar(inspect.getsource(rp.formato_tiempo) + cod_h.split("    self.raiz.after(250, self._actualizar_reloj)")[1], {}),
       "evidencias/C05_tiempo.png", "reproductor.py")
app.cerrar()
