"""Conduce el reproductor real dentro de un escritorio virtual (Xvfb + Openbox)
y toma capturas de pantalla completas en cada paso."""
import os, subprocess, sys, time, json
sys.path.insert(0, os.path.abspath("."))
import tkinter as tk
import reproductor as rp

CARPETA = "/home/gilberto/Musica/Proyecto Integrador"
SALIDA = os.path.abspath("evidencias")
notas = {}

def captura(nombre, nota=""):
    raiz.update(); time.sleep(0.4); raiz.update()
    subprocess.run(["import", "-window", "root", f"{SALIDA}/{nombre}.png"], check=True)
    notas[nombre] = nota
    print("captura", nombre, "|", app.lbl_titulo.cget("text"), "|", app.lbl_actual.cget("text"),
          "/", app.lbl_total.cget("text"), "|", app.lbl_estado.cget("text"), flush=True)

def xdo(*args):
    subprocess.run(["xdotool", *args], check=True)

def esperar(seg):
    fin = time.time() + seg
    while time.time() < fin:
        raiz.update(); time.sleep(0.05)

PASOS = []
def paso(f): PASOS.append(f); return f

@paso
def p01(): captura("S01_inicio", "Ventana al iniciar")

@paso
def p02():
    # Clic real en «Abrir carpeta…»: abre tkinter.filedialog.askdirectory
    def en_dialogo():
        esperar(1.5)
        xdo("search", "--sync", "--name", "Selecciona la carpeta", "windowactivate", "--sync")
        captura("S02_filedialog", "Diálogo de selección de carpeta")
        # el texto de «Selección» ya viene seleccionado: al escribir se reemplaza
        xdo("type", "--delay", "25", CARPETA)
        esperar(0.5)
        captura("S03_filedialog_ruta", "Ruta escrita en el diálogo")
        xdo("key", "Return"); esperar(0.8)
        captura("S03b_filedialog_dentro", "Contenido de la carpeta en el diálogo")
        xdo("key", "alt+o")
    raiz.after(100, en_dialogo)
    app.abrir_carpeta()
    esperar(1)
    captura("S04_lista_cargada", "Lista cargada desde la carpeta")

@paso
def p03():
    app.lista.selection_clear(0, tk.END); app.lista.selection_set(3); app._al_seleccionar()
    captura("S05_seleccion", "Canción seleccionada antes de reproducir")
    app.lista.selection_clear(0, tk.END); app.lista.selection_set(0); app._al_seleccionar()
    app.reproducir(); esperar(7.2)
    captura("S06_reproduciendo", "Reproduciendo")

@paso
def p04():
    app.pausar(); esperar(3)
    captura("S07_pausa", "En pausa: el tiempo no avanza")
    app.reproducir(); esperar(4)
    captura("S08_reanudar", "Reanuda desde donde se pausó")

@paso
def p05():
    app.avanzar(); esperar(0.6)
    captura("S09_avanzar", "+10 s")
    app.retroceder(); esperar(0.6)
    captura("S10_retroceder", "-10 s")

@paso
def p06():
    app.siguiente(); esperar(2.2)
    captura("S11_siguiente", "Siguiente canción")
    app.anterior(); esperar(1.2)
    captura("S12_anterior", "Canción anterior")

@paso
def p07():
    app.var_volumen.set(35); app.cambiar_volumen(35); esperar(0.5)
    captura("S13_volumen", f"Volumen real del mezclador: {rp.mixer.music.get_volume():.2f}")

@paso
def p08():
    app.detener(); esperar(1)
    captura("S14_detener", "Detenido: regresa al inicio")

@paso
def p09():
    app._iniciar(0, 0); esperar(0.3); app._saltar_a(46); esperar(5.5)
    captura("S15_avance_automatico", "Al terminar pasa sola a la siguiente")

@paso
def p10():
    app.lista.selection_clear(0, tk.END); app.lista.selection_set(5)
    app.reproducir_seleccion(); esperar(0.5)
    app.var_progreso.set(60); app._saltar_a(60); esperar(1.2)
    captura("S16_barra_progreso", "Salto con la barra de progreso")

raiz = tk.Tk()
raiz.geometry("920x650+223+30")
app = rp.Reproductor(raiz)
esperar(1.5)
for f in PASOS:
    f()
json.dump(notas, open(f"{SALIDA}/notas_capturas.json", "w"), ensure_ascii=False, indent=1)
app.cerrar()
