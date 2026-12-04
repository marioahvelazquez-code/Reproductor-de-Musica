"""Reproductor de música – Proyecto Integrador, Etapa 2.

Interfaz gráfica con tkinter, reproducción de audio con pygame.mixer y lectura
de la carpeta de canciones con os.

Funciones: reproducir, pausar, detener, canción anterior/siguiente,
retroceder/avanzar 10 segundos, control de volumen, barra de progreso con
tiempo transcurrido y duración total, y lista de reproducción cargada desde una
carpeta.

Requisitos:  pip install pygame        (tkinter y os vienen con Python)
Ejecución:   python reproductor.py [carpeta_opcional]
"""
# ---------------------------------------------------------------- b) Bibliotecas
import os                                  # listar y filtrar archivos de la carpeta
import sys                                 # leer la carpeta opcional de la línea de comandos
import time                                # reloj para medir el tiempo transcurrido
import tkinter as tk                       # ventana principal y widgets
from tkinter import filedialog             # cuadro de diálogo para elegir la carpeta
from tkinter import ttk, messagebox        # widgets con estilo y mensajes al usuario
import pygame                              # biblioteca externa: pip install pygame
from pygame import mixer                   # módulo de pygame para cargar y reproducir audio

EXTENSIONES = (".mp3", ".ogg", ".wav")     # formatos que pygame.mixer.music reproduce
SALTO_SEG = 10                             # segundos para avanzar / retroceder
VOLUMEN_INICIAL = 70                       # porcentaje

# Paleta de la interfaz
FONDO, PANEL, TEXTO, ACENTO, SUAVE = "#1b1f2a", "#252b3a", "#f2f4f8", "#1db954", "#9aa3b5"


def formato_tiempo(segundos):
    """Convierte segundos a mm:ss (p. ej. 83.4 -> '01:23')."""
    minutos, seg = divmod(int(max(0, segundos)), 60)
    return f"{minutos:02d}:{seg:02d}"


class Reproductor:
    def __init__(self, raiz):
        mixer.init()                                   # inicia el sistema de audio
        self.raiz = raiz
        self.carpeta = ""
        self.canciones = []                            # nombres de archivo de la lista
        self.duraciones = {}                           # caché: índice -> segundos
        self.indice = None                             # canción cargada en el mezclador
        self.estado = "detenido"                       # reproduciendo | pausado | detenido
        self.inicio_pos = 0.0                          # segundo desde el que se reproduce
        self.inicio_reloj = 0.0                        # time.monotonic() al iniciar/reanudar
        self.pos_pausa = 0.0
        self.arrastrando = False                       # el usuario mueve la barra de progreso
        self._construir_interfaz()
        self.cambiar_volumen(VOLUMEN_INICIAL)
        self._actualizar_reloj()

    # =========================================================== f) Interfaz
    def _construir_interfaz(self):
        r = self.raiz
        r.title("Reproductor de música – Proyecto Integrador")
        r.geometry("920x650")
        r.minsize(700, 560)
        r.configure(bg=FONDO)

        estilo = ttk.Style(r)
        estilo.theme_use("clam")
        estilo.configure("TButton", font=("Arial", 11), padding=(10, 8), background=PANEL,
                         foreground=TEXTO, bordercolor=PANEL, focuscolor=PANEL)
        estilo.map("TButton", background=[("active", "#34405a"), ("disabled", "#20242f")],
                   foreground=[("disabled", "#5b6375")])
        estilo.configure("Primario.TButton", background=ACENTO, foreground="#0b0f14",
                         font=("Arial", 11, "bold"))
        estilo.map("Primario.TButton", background=[("active", "#25d366")])
        estilo.configure("Horizontal.TScale", background=FONDO, troughcolor=PANEL)

        # --- encabezado y selección de carpeta (inciso e)
        sup = tk.Frame(r, bg=FONDO); sup.pack(fill="x", padx=20, pady=(16, 8))
        tk.Label(sup, text="♫  Reproductor de música", font=("Arial", 18, "bold"),
                 bg=FONDO, fg=TEXTO).pack(side="left")
        ttk.Button(sup, text="Abrir carpeta…", command=self.abrir_carpeta).pack(side="right")
        self.lbl_carpeta = tk.Label(r, text="Ninguna carpeta seleccionada", anchor="w",
                                    font=("Arial", 10), bg=FONDO, fg=SUAVE)
        self.lbl_carpeta.pack(fill="x", padx=20)

        # --- lista de reproducción (inciso f)
        marco = tk.Frame(r, bg=PANEL); marco.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(marco, text="Lista de reproducción", font=("Arial", 11, "bold"), bg=PANEL,
                 fg=TEXTO, anchor="w").pack(fill="x", padx=12, pady=(10, 4))
        barra = tk.Scrollbar(marco); barra.pack(side="right", fill="y", pady=(0, 10))
        self.lista = tk.Listbox(marco, font=("Arial", 11), bg=PANEL, fg=TEXTO, bd=0,
                                highlightthickness=0, selectbackground=ACENTO,
                                selectforeground="#0b0f14", activestyle="none",
                                yscrollcommand=barra.set)
        self.lista.pack(fill="both", expand=True, padx=(12, 0), pady=(0, 10))
        barra.config(command=self.lista.yview)
        self.lista.bind("<<ListboxSelect>>", self._al_seleccionar)
        self.lista.bind("<Double-Button-1>", lambda e: self.reproducir_seleccion())

        # --- canción actual (inciso d)
        self.lbl_titulo = tk.Label(r, text="Selecciona una carpeta con música", font=("Arial", 15, "bold"),
                                   bg=FONDO, fg=TEXTO, anchor="w")
        self.lbl_titulo.pack(fill="x", padx=20, pady=(4, 0))
        self.lbl_estado = tk.Label(r, text="■ Detenido", font=("Arial", 10), bg=FONDO,
                                   fg=SUAVE, anchor="w")
        self.lbl_estado.pack(fill="x", padx=20)

        # --- progreso: tiempo transcurrido y duración total (inciso h)
        prog = tk.Frame(r, bg=FONDO); prog.pack(fill="x", padx=20, pady=(6, 0))
        self.lbl_actual = tk.Label(prog, text="00:00", width=6, font=("Arial", 10), bg=FONDO, fg=TEXTO)
        self.lbl_actual.pack(side="left")
        self.var_progreso = tk.DoubleVar(value=0)
        self.barra_progreso = ttk.Scale(prog, from_=0, to=1, variable=self.var_progreso)
        self.barra_progreso.pack(side="left", fill="x", expand=True, padx=6)
        self.barra_progreso.bind("<ButtonPress-1>", lambda e: setattr(self, "arrastrando", True))
        self.barra_progreso.bind("<ButtonRelease-1>", self._soltar_progreso)
        self.lbl_total = tk.Label(prog, text="00:00", width=6, font=("Arial", 10), bg=FONDO, fg=TEXTO)
        self.lbl_total.pack(side="left")

        # --- botones de control (incisos c y f)
        ctr = tk.Frame(r, bg=FONDO); ctr.pack(pady=12)
        botones = [("|◀  Anterior", self.anterior, "TButton"),
                   ("◀◀ −10 s", self.retroceder, "TButton"),
                   ("▶  Reproducir", self.reproducir, "Primario.TButton"),
                   ("❚❚  Pausa", self.pausar, "TButton"),
                   ("■  Detener", self.detener, "TButton"),
                   ("+10 s ▶▶", self.avanzar, "TButton"),
                   ("Siguiente  ▶|", self.siguiente, "TButton")]
        for texto, accion, est in botones:
            ttk.Button(ctr, text=texto, command=accion, style=est).pack(side="left", padx=3)

        # --- volumen (inciso g) y barra de estado
        inf = tk.Frame(r, bg=FONDO); inf.pack(fill="x", padx=20, pady=(0, 14))
        tk.Label(inf, text="Volumen", font=("Arial", 10), bg=FONDO, fg=TEXTO).pack(side="left")
        self.var_volumen = tk.IntVar(value=VOLUMEN_INICIAL)
        ttk.Scale(inf, from_=0, to=100, variable=self.var_volumen, length=180,
                  command=lambda v: self.cambiar_volumen(float(v))).pack(side="left", padx=8)
        self.lbl_volumen = tk.Label(inf, text="", width=5, font=("Arial", 10), bg=FONDO, fg=TEXTO)
        self.lbl_volumen.pack(side="left")
        self.lbl_info = tk.Label(inf, text="", font=("Arial", 10), bg=FONDO, fg=SUAVE)
        self.lbl_info.pack(side="right")

        # atajos de teclado
        r.bind("<space>", lambda e: self.pausar() if self.estado == "reproduciendo" else self.reproducir())
        r.bind("<Right>", lambda e: self.avanzar())
        r.bind("<Left>", lambda e: self.retroceder())
        r.protocol("WM_DELETE_WINDOW", self.cerrar)

    # ===================================================== e) Cargar carpeta
    def abrir_carpeta(self):
        ruta = filedialog.askdirectory(title="Selecciona la carpeta con tus canciones",
                                       initialdir=self.carpeta or os.path.expanduser("~"))
        if ruta:                                       # vacío si el usuario cancela
            self.cargar_carpeta(ruta)

    def cargar_carpeta(self, ruta):
        """Lee la carpeta con os y deja solo archivos de audio compatibles."""
        archivos = sorted(f for f in os.listdir(ruta)
                          if os.path.isfile(os.path.join(ruta, f))
                          and os.path.splitext(f)[1].lower() in EXTENSIONES)
        if not archivos:
            messagebox.showinfo("Sin canciones", "La carpeta no contiene archivos .mp3, .ogg ni .wav.")
            return
        self.detener()
        self.carpeta, self.canciones, self.duraciones = ruta, archivos, {}
        self.indice = None
        self.lista.delete(0, tk.END)
        for archivo in archivos:
            self.lista.insert(tk.END, f"  ♪  {os.path.splitext(archivo)[0]}")
        self.lista.selection_set(0)
        self._al_seleccionar()
        omitidos = len(os.listdir(ruta)) - len(archivos)
        nota = {0: "", 1: "  (1 archivo omitido)"}.get(omitidos, f"  ({omitidos} archivos omitidos)")
        self.lbl_carpeta.config(text=f"Carpeta: {ruta}   ·   {len(archivos)} canciones{nota}")

    # ===================================================== utilidades
    def _ruta(self, i):
        return os.path.join(self.carpeta, self.canciones[i])

    def _titulo(self, i):
        return os.path.splitext(self.canciones[i])[0]  # nombre del archivo sin extensión

    def _duracion(self, i):
        """Duración total en segundos (se calcula una vez y se guarda en caché)."""
        if i not in self.duraciones:
            try:
                self.duraciones[i] = mixer.Sound(self._ruta(i)).get_length()
            except pygame.error:
                self.duraciones[i] = 0.0
        return self.duraciones[i]

    def _seleccion(self):
        sel = self.lista.curselection()
        return sel[0] if sel else (self.indice if self.indice is not None else 0)

    def posicion_actual(self):
        if self.estado == "reproduciendo":
            return self.inicio_pos + (time.monotonic() - self.inicio_reloj)
        return self.pos_pausa if self.estado == "pausado" else 0.0

    # ===================================================== c) Controles
    def _iniciar(self, i, desde=0.0):
        """Carga la canción i y la reproduce desde el segundo indicado."""
        mixer.music.load(self._ruta(i))
        try:
            mixer.music.play(start=desde)
        except pygame.error:                           # formato sin búsqueda: inicia desde 0
            mixer.music.play(); desde = 0.0
        self.indice, self.estado = i, "reproduciendo"
        self.inicio_pos, self.inicio_reloj = desde, time.monotonic()
        self.lista.selection_clear(0, tk.END); self.lista.selection_set(i); self.lista.see(i)
        self._refrescar_textos()

    def reproducir(self):
        """Reproduce la canción seleccionada o continúa desde donde se pausó."""
        if not self.canciones:
            return self.abrir_carpeta()
        i = self._seleccion()
        if self.estado == "pausado" and i == self.indice:
            mixer.music.unpause()
            self.estado = "reproduciendo"
            self.inicio_pos, self.inicio_reloj = self.pos_pausa, time.monotonic()
            self._refrescar_textos()
        elif self.estado != "reproduciendo" or i != self.indice:
            self._iniciar(i)

    def reproducir_seleccion(self):
        if self.canciones:
            self._iniciar(self._seleccion())

    def pausar(self):
        if self.estado == "reproduciendo":
            self.pos_pausa = self.posicion_actual()
            mixer.music.pause()
            self.estado = "pausado"
            self._refrescar_textos()

    def detener(self):
        """Detiene la reproducción y regresa al inicio de la canción."""
        mixer.music.stop()
        self.estado, self.pos_pausa = "detenido", 0.0
        self.var_progreso.set(0)
        self._refrescar_textos()

    def siguiente(self):
        if self.canciones:
            base = self.indice if self.indice is not None else -1
            self._iniciar((base + 1) % len(self.canciones))

    def anterior(self):
        if self.canciones:
            # Como en los reproductores comerciales: si ya pasaron 3 s, reinicia la canción actual
            if self.indice is not None and self.posicion_actual() > 3:
                return self._iniciar(self.indice)
            base = self.indice if self.indice is not None else 0
            self._iniciar((base - 1) % len(self.canciones))

    def avanzar(self, segundos=SALTO_SEG):
        self._saltar_a(self.posicion_actual() + segundos)

    def retroceder(self, segundos=SALTO_SEG):
        self._saltar_a(self.posicion_actual() - segundos)

    def _saltar_a(self, segundo):
        if self.indice is None or self.estado == "detenido":
            return
        dur = self._duracion(self.indice)
        segundo = min(max(0.0, segundo), max(0.0, dur - 0.5))
        pausado = self.estado == "pausado"
        self._iniciar(self.indice, segundo)
        if pausado:                                    # conserva la pausa en la nueva posición
            self.pausar()

    def _soltar_progreso(self, _evento):
        self.arrastrando = False
        self._saltar_a(self.var_progreso.get())

    # ===================================================== g) Volumen
    def cambiar_volumen(self, valor):
        mixer.music.set_volume(float(valor) / 100)    # pygame usa una escala de 0.0 a 1.0
        self.lbl_volumen.config(text=f"{int(float(valor))} %")

    # ===================================================== d) y h) Textos y reloj
    def _al_seleccionar(self, _evento=None):
        if self.estado == "detenido" and self.canciones:
            i = self._seleccion()
            self.lbl_titulo.config(text=f"Seleccionada: {self._titulo(i)}")
            self.lbl_total.config(text=formato_tiempo(self._duracion(i)))
            self.lbl_info.config(text=self._info(i))

    def _info(self, i):
        ext = os.path.splitext(self.canciones[i])[1][1:].upper()
        mb = os.path.getsize(self._ruta(i)) / 1_048_576
        return f"Pista {i + 1} de {len(self.canciones)}  ·  {ext}  ·  {mb:.1f} MB"

    def _refrescar_textos(self):
        iconos = {"reproduciendo": "▶ Reproduciendo", "pausado": "❚❚ En pausa", "detenido": "■ Detenido"}
        self.lbl_estado.config(text=iconos[self.estado],
                               fg=ACENTO if self.estado == "reproduciendo" else SUAVE)
        if self.indice is not None:
            dur = self._duracion(self.indice)
            self.lbl_titulo.config(text=self._titulo(self.indice))
            self.lbl_total.config(text=formato_tiempo(dur))
            self.barra_progreso.config(to=max(dur, 1))
            self.lbl_info.config(text=self._info(self.indice))
        elif self.canciones:
            self._al_seleccionar()

    def _actualizar_reloj(self):
        """Se ejecuta cada 250 ms: actualiza tiempos y detecta el fin de la canción."""
        if self.estado == "reproduciendo" and not mixer.music.get_busy():
            self.siguiente() if self.indice < len(self.canciones) - 1 else self.detener()
        pos = self.posicion_actual()
        if self.indice is not None:
            pos = min(pos, self._duracion(self.indice))
        self.lbl_actual.config(text=formato_tiempo(pos))
        if not self.arrastrando:
            self.var_progreso.set(pos)
        self.raiz.after(250, self._actualizar_reloj)

    def cerrar(self):
        mixer.music.stop(); mixer.quit()
        self.raiz.destroy()


if __name__ == "__main__":
    raiz = tk.Tk()
    app = Reproductor(raiz)
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        app.cargar_carpeta(sys.argv[1])               # carpeta opcional desde la terminal
    raiz.mainloop()
