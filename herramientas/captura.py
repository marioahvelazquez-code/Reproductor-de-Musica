"""Utilidad para generar las impresiones de pantalla de evidencia.

Cada paso ejecuta código Python real, captura la salida de consola y genera una
imagen PNG con el código (resaltado de sintaxis) y su resultado.
"""
import io
import contextlib
import textwrap
from PIL import Image, ImageDraw, ImageFont
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import ImageFormatter

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def ejecutar(codigo, ns):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(codigo, ns)
    return buf.getvalue()


def _panel_codigo(codigo):
    fmt = ImageFormatter(font_name="DejaVu Sans Mono", font_size=15, line_numbers=True,
                         style="friendly", line_number_bg="#eeeeee", line_pad=3,
                         image_pad=12)
    png = highlight(codigo, PythonLexer(), fmt)
    return Image.open(io.BytesIO(png)).convert("RGB")


def _panel_texto(texto, ancho_min, fondo="#1e1e1e", color="#e6e6e6", tam=14):
    f = ImageFont.truetype(FONT, tam)
    lineas = texto.rstrip("\n").split("\n") if texto.strip() else ["(sin salida)"]
    asc, desc = f.getmetrics()
    alto_l = asc + desc + 3
    ancho = max([int(f.getlength(l)) for l in lineas] + [ancho_min - 24]) + 24
    img = Image.new("RGB", (ancho, alto_l * len(lineas) + 24), fondo)
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lineas):
        d.text((12, 12 + i * alto_l), l, font=f, fill=color)
    return img


def render(titulo, codigo, salida, ruta, archivo="script.py"):
    codigo = textwrap.dedent(codigo).strip("\n")
    pc = _panel_codigo(codigo)
    po = _panel_texto(salida, pc.width)
    ancho = max(pc.width, po.width)
    fb = ImageFont.truetype(FONT_B, 15)
    fr = ImageFont.truetype(FONT, 13)
    barra = 34
    etiqueta = 26
    alto = barra + pc.height + etiqueta + po.height
    img = Image.new("RGB", (ancho, alto), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, ancho, barra], fill="#2d2d30")
    for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        d.ellipse([12 + i * 20, 11, 24 + i * 20, 23], fill=c)
    d.text((80, 8), f"{archivo}  —  {titulo}", font=fb, fill="#ffffff")
    img.paste(pc, (0, barra))
    y = barra + pc.height
    d.rectangle([0, y, ancho, y + etiqueta], fill="#007acc")
    d.text((12, y + 5), "TERMINAL  >  python " + archivo, font=fr, fill="white")
    img.paste(po, (0, y + etiqueta))
    d.rectangle([0, 0, ancho - 1, alto - 1], outline="#888888")
    img.save(ruta)
    return ruta


def sesion_interactiva(funcion, entradas):
    """Ejecuta `funcion` simulando lo que el usuario teclea; el eco de cada
    respuesta se imprime tal como se vería en la terminal."""
    import builtins
    pendientes = list(entradas)
    original = builtins.input

    def falso_input(prompt=""):
        r = pendientes.pop(0)
        print(f"{prompt}{r}")
        return r
    buf = io.StringIO()
    builtins.input = falso_input
    try:
        with contextlib.redirect_stdout(buf):
            funcion()
    finally:
        builtins.input = original
    assert not pendientes, f"Entradas sin usar: {pendientes}"
    return buf.getvalue()


def render_terminal(titulo, texto, ruta, comando="python app.py"):
    """Captura de una sesión de terminal (sin panel de código)."""
    fb = ImageFont.truetype(FONT_B, 15)
    encabezado = f"Terminal  —  {comando}  —  {titulo}"
    po = _panel_texto(texto.lstrip("\n"), max(900, int(fb.getlength(encabezado)) + 110))
    barra = 34
    img = Image.new("RGB", (po.width, barra + po.height), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, po.width, barra], fill="#2d2d30")
    for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        d.ellipse([12 + i * 20, 11, 24 + i * 20, 23], fill=c)
    d.text((80, 8), encabezado, font=fb, fill="#ffffff")
    img.paste(po, (0, barra))
    d.rectangle([0, 0, po.width - 1, img.height - 1], outline="#888888")
    img.save(ruta)
    return ruta
