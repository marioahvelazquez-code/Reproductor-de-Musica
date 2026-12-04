"""Genera pistas de audio ORIGINALES (sintetizadas) para probar el reproductor
sin depender de música con derechos de autor."""
import os, subprocess, sys, wave
import numpy as np

SR = 44100
NOTAS = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}

def freq(nota, octava):
    return NOTAS[nota] * 2 ** (octava - 4)

def tono(f, dur, vol=0.25, forma="seno"):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    if forma == "seno":
        s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    elif forma == "cuadrada":
        s = np.sign(np.sin(2 * np.pi * f * t)) * 0.5
    else:  # campana
        s = np.sin(2 * np.pi * f * t) * np.exp(-3 * t) + 0.4 * np.sin(2 * np.pi * 2.01 * f * t) * np.exp(-5 * t)
    env = np.minimum(1, np.minimum(t / 0.02, (dur - t) / 0.08).clip(0))
    return vol * s * env

def pista(progresion, melodia, bpm, compases, forma_mel, semilla):
    rng = np.random.default_rng(semilla)
    beat = 60 / bpm
    partes = []
    for c in range(compases):
        acorde = progresion[c % len(progresion)]
        base = sum(tono(freq(n, 3), 4 * beat, 0.10) for n in acorde)
        mel = np.concatenate([tono(freq(rng.choice(melodia), 5), beat / 2 if rng.random() < .5 else beat,
                                   0.18, forma_mel) for _ in range(12)])[: len(base)]
        mel = np.pad(mel, (0, len(base) - len(mel)))
        bombo = np.zeros_like(base)
        for b in range(4):
            i = int(b * beat * SR); k = tono(60, 0.15, 0.35)
            bombo[i:i + len(k)] += k[: len(bombo) - i]
        partes.append(base + mel + bombo)
    audio = np.concatenate(partes)
    fade = int(SR * 2); audio[-fade:] *= np.linspace(1, 0, fade)
    return np.int16(audio / np.abs(audio).max() * 0.8 * 32767)

PISTAS = [
    ("01 - Amanecer (demo)", "mp3", [["C", "E", "G"], ["A", "C", "E"], ["F", "A", "C"], ["G", "B", "D"]], list("CDEGA"), 96, 20, "campana"),
    ("02 - Ruta Nocturna (demo)", "mp3", [["A", "C", "E"], ["F", "A", "C"], ["C", "E", "G"], ["G", "B", "D"]], list("ACDEG"), 84, 22, "seno"),
    ("03 - Lluvia de Datos (demo)", "ogg", [["D", "F", "A"], ["A#", "D", "F"], ["F", "A", "C"], ["C", "E", "G"]], list("DFGAC"), 110, 26, "campana"),
    ("04 - Pulso Binario (demo)", "mp3", [["E", "G", "B"], ["C", "E", "G"], ["D", "F#", "A"], ["B", "D#", "F#"]], list("EGABD"), 124, 36, "cuadrada"),
    ("05 - Café y Código (demo)", "wav", [["F", "A", "C"], ["D", "F", "A"], ["A#", "D", "F"], ["C", "E", "G"]], list("FGACD"), 90, 15, "seno"),
    ("06 - Horizonte (demo)", "mp3", [["G", "B", "D"], ["E", "G", "B"], ["C", "E", "G"], ["D", "F#", "A"]], list("GABDE"), 100, 34, "campana"),
]

if __name__ == "__main__":
    destino = sys.argv[1]
    os.makedirs(destino, exist_ok=True)
    for i, (nombre, ext, prog, mel, bpm, comp, forma) in enumerate(PISTAS):
        datos = pista(prog, mel, bpm, comp, forma, i)
        tmp = os.path.join(destino, "_tmp.wav")
        with wave.open(tmp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(datos.tobytes())
        salida = os.path.join(destino, f"{nombre}.{ext}")
        if ext == "wav":
            os.replace(tmp, salida)
        else:
            codec = ["-c:a", "libmp3lame", "-b:a", "128k"] if ext == "mp3" else ["-c:a", "libvorbis", "-q:a", "4"]
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, *codec, salida], check=True)
            os.remove(tmp)
        print(f"{salida}  {len(datos) / SR:.1f} s")
