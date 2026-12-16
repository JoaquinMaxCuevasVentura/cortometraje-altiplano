#!/usr/bin/env python3
"""Monta el animatic de «Cuentan»: los cuadros de Blender, en el tiempo del libro técnico,
con las acciones del guion, los diálogos subtitulados y un sonido provisional sintetizado.

    python3 storyboard/montaje.py            (necesita numpy, Pillow y ffmpeg con libx264)
    python3 storyboard/montaje.py --solo-sonido
    python3 storyboard/montaje.py --cuadros 40,100.5,300     (cuadros sueltos, para revisar)
    python3 storyboard/montaje.py --3d       (versión 2: en color, con storyboard/tridimensional/render)

Lee storyboard/montaje.json (la hoja de montaje), libro/datos/storyboard.json (los datos de
cada toma) y los cuadros de storyboard/inicios y storyboard/animatic/cuadros. Escribe en
storyboard/animatic/ (fuera de git):

    cuentan_animatic_v1.mp4   1440 × 1080, 24 cuadros por segundo, H.264 y AAC
    cuentan_animatic_v1.srt   los diálogos y los rótulos de sonido, aparte
    sonido.wav                la mezcla provisional

Con --3d escribe cuentan_animatic_v2_3d.mp4 y .srt: los fondos son los cuadros en color de la
versión tridimensional (storyboard/tridimensional/), y los movimientos de cámara se hacen
recortando el cuadro fijo (acercamiento o paneo), no con un render por cuadro.

Lo que no es: no imita el pastel, los maniquíes no actúan (por eso el guion va en
pantalla) y las voces no están grabadas (van como subtítulos). El sonido es un esbozo
hecho con ruido filtrado y osciladores: viento, campanilla, golpes, cuernos, fuego,
azotes lejanos y respiraciones. Lo que no se sintetiza (el gallo, el perro, el llanto,
los gritos) va como rótulo entre corchetes.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import textwrap
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
SALIDA = AQUI / "animatic"
CUADROS = SALIDA / "cuadros"
TIPOS = RAIZ / "diseno" / "tipos"
SR = 48000
rng = np.random.default_rng(1920)

HOJA = json.loads((AQUI / "montaje.json").read_text(encoding="utf-8"))
FICHAS = {t["codigo"]: t for t in json.loads((RAIZ / "libro/datos/storyboard.json").read_text(encoding="utf-8"))}
FPS, W, H = HOJA["fps"], HOJA["ancho"], HOJA["alto"]
TOMAS = HOJA["tomas"]
INICIO = np.cumsum([0] + [t["duracion"] for t in TOMAS]).tolist()
TOTAL = INICIO[-1]

TRES_D = "--3d" in sys.argv
MODO = "RGB" if TRES_D else "L"
RENDER3D = AQUI / "tridimensional" / "render"
NOMBRE = "cuentan_animatic_v2_3d" if TRES_D else "cuentan_animatic_v1"
_ASP = AQUI / "aspecto" / "parametros.json"
ASPECTO = json.loads(_ASP.read_text(encoding="utf-8")) if _ASP.exists() else {}


def gris(v: int):
    return (v, v, v) if MODO == "RGB" else v


if TRES_D:
    _Dibujo = ImageDraw.Draw

    class _DibujoRGB:
        """En color, los grises enteros de letras y líneas pasan a (v, v, v)."""

        def __init__(self, im):
            self._d = _Dibujo(im)

        def __getattr__(self, nombre):
            f = getattr(self._d, nombre)

            def g(*a, **k):
                for clave in ("fill", "stroke_fill"):
                    if isinstance(k.get(clave), int):
                        k[clave] = (k[clave],) * 3
                return f(*a, **k)
            return g

    ImageDraw.Draw = _DibujoRGB


# ================================================================= sonido

def _filtro(x: np.ndarray, bajo: float | None = None, alto: float | None = None, orden: int = 2) -> np.ndarray:
    """Pasa-bajos (bajo) y pasa-altos (alto) en frecuencia, con caída tipo Butterworth."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.ones_like(f)
    if bajo:
        g /= np.sqrt(1 + (f / bajo) ** (2 * orden))
    if alto:
        g /= np.sqrt(1 + (alto / np.maximum(f, 1e-3)) ** (2 * orden))
    return np.fft.irfft(X * g, n)


def _ruido(n: int, bajo: float, color: float = 0.5) -> np.ndarray:
    """Ruido con pendiente 1/f^color y pasa-bajos; rms 1."""
    f = np.fft.rfftfreq(n, 1 / SR)
    espectro = (rng.standard_normal(len(f)) + 1j * rng.standard_normal(len(f))) / np.maximum(f, 15) ** color
    espectro /= np.sqrt(1 + (f / bajo) ** 4)
    x = np.fft.irfft(espectro, n)
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)


def _vaiven(n: int, paso: float = 0.25, minimo: float = 0.55) -> np.ndarray:
    """Una envolvente lenta y suave, para que el viento respire."""
    puntos = int(n / SR / paso) + 3
    v = np.convolve(rng.random(puntos), np.ones(5) / 5, mode="same")
    v = (v - v.min()) / (np.ptp(v) + 1e-9)
    return minimo + (1 - minimo) * np.interp(np.arange(n) / SR, np.arange(puntos) * paso, v)


def _sala(x: np.ndarray, rt60: float, mezcla: float) -> np.ndarray:
    """Reverberación: convolución con ruido que decae."""
    m = int(rt60 * SR)
    t = np.arange(m) / SR
    ir = _filtro(rng.standard_normal(m), bajo=3500) * np.exp(-6.9 * t / rt60)
    ir /= np.sqrt(np.sum(ir ** 2))
    n = len(x) + m
    mojado = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)
    seco = np.pad(x, (0, m))
    return (1 - mezcla) * seco + mezcla * mojado


def _env(n: int, ataque: float, caida: float) -> np.ndarray:
    t = np.arange(n) / SR
    return np.minimum(1, t / max(ataque, 1e-4)) * np.exp(-t / caida)


def campanilla(golpes: int = 5, lejos: bool = False) -> np.ndarray:
    """«dan dan dan dan dan»: una campanilla de mano, parciales inarmónicos que decaen."""
    paso, largo = 0.52, 2.2
    x = np.zeros(int((golpes * paso + largo) * SR))
    for k in range(golpes):
        f0 = 1320 * (1 + rng.normal(0, 0.004))
        n = int(largo * SR)
        t = np.arange(n) / SR
        golpe = sum(a * np.sin(2 * np.pi * f0 * r * t + rng.random() * 6) * np.exp(-t / d)
                    for r, a, d in ((1, 1, 0.9), (2.76, 0.55, 0.45), (5.4, 0.3, 0.22), (8.93, 0.15, 0.12)))
        golpe *= np.minimum(1, t / 0.002) * (0.85 + 0.3 * rng.random())
        i = int(k * paso * SR * (1 + rng.normal(0, 0.03)))
        x[i:i + n] += golpe
    x = _sala(x, 1.4 if not lejos else 2.6, 0.25 if not lejos else 0.6)
    if lejos:
        x = _filtro(x, bajo=2200) * 0.16
    return 0.16 * x


def golpe() -> np.ndarray:
    """Un golpe en la puerta de madera."""
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    x = _filtro(rng.standard_normal(n), bajo=900, alto=80) * np.exp(-t / 0.025) + 0.8 * np.sin(2 * np.pi * 105 * t) * np.exp(-t / 0.06)
    return 0.5 * _sala(x / np.abs(x).max(), 0.5, 0.2)


def portazo(lejos: bool = False) -> np.ndarray:
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 68 * t) * np.exp(-t / 0.14) + 0.6 * _filtro(rng.standard_normal(n), bajo=700) * np.exp(-t / 0.07)
    x /= np.abs(x).max()
    if lejos:
        return 0.12 * _filtro(_sala(x, 2.0, 0.55), bajo=900)
    return 0.4 * _sala(x, 0.8, 0.25)


def rafaga() -> np.ndarray:
    n = int(3.2 * SR)
    t = np.arange(n) / SR
    return 0.09 * _ruido(n, 900) * np.sin(np.pi * t / t[-1]) ** 2


def tokoro(d: float) -> np.ndarray:
    """El tokoro frotado contra la piedra: sordo, largo, «como un vuelo lejano»."""
    n = int(d * SR)
    t = np.arange(n) / SR
    vaiven = (0.5 + 0.5 * np.sin(2 * np.pi * 1.4 * t)) ** 2
    x = _filtro(rng.standard_normal(n), bajo=650, alto=140, orden=3) * vaiven * np.sin(np.pi * t / t[-1]) ** 0.6
    return 0.11 * x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.5


def chisporroteo(d: float, densidad: float, nivel: float, llama: float = 0.0) -> np.ndarray:
    """Brasas o antorchas: chispas sueltas y, si hay llama, un rumor grave."""
    n = int(d * SR)
    x = np.zeros(n)
    for i in rng.integers(0, n, int(d * densidad)):
        m = int(SR * (0.002 + 0.01 * rng.random()))
        x[i:i + m] += rng.standard_normal(min(m, n - i)) * rng.random() ** 2
    x = _filtro(x, bajo=4000, alto=300)
    if llama:
        x += llama * _ruido(n, 280, 1.0) * 0.08
    return nivel * x / (np.abs(x).max() + 1e-9)


def cuerno(tono: float, lejos: bool = False) -> np.ndarray:
    """Un cuerno que llama desde un cerro: armónicos, vibrato, un glissando al entrar."""
    d = 3.2
    n = int(d * SR)
    t = np.arange(n) / SR
    f = tono * (0.93 + 0.07 * np.minimum(1, t / 0.35)) * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * t))
    fase = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * fase) / k ** 1.3 for k in range(1, 9))
    x *= np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.7)
    x = _filtro(x, bajo=1400) / np.abs(x).max()
    x = _sala(x, 3.2, 0.55 if not lejos else 0.75)
    return (0.11 if not lejos else 0.05) * x


def paso() -> np.ndarray:
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    return 0.1 * _filtro(rng.standard_normal(n), bajo=1600, alto=120) * np.exp(-t / 0.035)


def golpes_lejanos(d: float) -> np.ndarray:
    n = int(d * SR)
    x = np.zeros(n)
    t = 0.0
    while t < d - 0.5:
        i = int(t * SR)
        m = int(0.25 * SR)
        tt = np.arange(m) / SR
        x[i:i + m] += (0.4 + 0.6 * rng.random()) * np.sin(2 * np.pi * (70 + 30 * rng.random()) * tt) * np.exp(-tt / 0.07)
        t += 0.4 + 1.4 * rng.random()
    return 0.22 * _filtro(_sala(x, 2.4, 0.6), bajo=500)


def azotes(d: float) -> np.ndarray:
    """«Un ruido seco, repetido, como de cuero contra cuero», lejos."""
    n = int(d * SR)
    x = np.zeros(n)
    t = 0.3
    while t < d - 0.5:
        i = int(t * SR)
        m = int(0.03 * SR)
        x[i:i + m] += rng.standard_normal(m) * np.exp(-np.arange(m) / SR / 0.006)
        t += 1.3 + 0.5 * rng.random()
    return 0.3 * _filtro(_sala(x, 2.2, 0.6), bajo=1800, alto=250)


def respiracion(d: float, ciclo: float = 3.4, nivel: float = 0.035) -> np.ndarray:
    n = int(d * SR)
    t = np.arange(n) / SR
    fase = (t % ciclo) / ciclo
    env = np.where(fase < 0.4, np.sin(np.pi * fase / 0.4) * 0.7, np.where(fase < 0.9, np.sin(np.pi * (fase - 0.4) / 0.5), 0))
    x = _filtro(rng.standard_normal(n), bajo=1800, alto=350) * env ** 1.5
    return nivel * x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.6


def ambiente(tipo: str, d: float, nivel: float = 1.0) -> np.ndarray:
    """El fondo de cada toma, en estéreo (dos ruidos independientes)."""
    n = int(d * SR)
    if tipo == "nada":
        return np.zeros((n, 2))
    corte, amp, dron = {"viento_ext": (1500, 0.05, 0), "viento_int": (420, 0.03, 0),
                        "noche_ext": (700, 0.026, 0.006), "noche_int": (300, 0.016, 0.003)}[tipo]
    canales = []
    for _ in range(2):
        x = _ruido(n, corte) * _vaiven(n) * amp * nivel
        if dron:
            t = np.arange(n) / SR
            x += dron * nivel * (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.4 * t + 1))
        canales.append(x)
    return np.stack(canales, axis=1)


def _pegar(pista: np.ndarray, x: np.ndarray, t: float):
    i = int(t * SR)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    m = min(len(x), len(pista) - i)
    if m > 0:
        pista[i:i + m] += x[:m]


def sonido() -> Path:
    pista = np.zeros((int(TOTAL * SR) + SR, 2))
    for toma, t0 in zip(TOMAS, INICIO):
        d = toma["duracion"]
        fondo = ambiente(toma.get("ambiente", "nada"), d, toma.get("nivel", 1.0))
        camas = np.zeros_like(fondo)
        sueltos = np.zeros((len(fondo) + 6 * SR, 2))
        for ev in toma.get("sonidos", []):
            tipo, t = ev["tipo"], ev["t"]
            if tipo == "silencio":
                continue
            if tipo in ("brasas", "antorchas", "viento_afuera"):
                x = {"brasas": lambda: chisporroteo(ev["d"], 5, 0.035),
                     "antorchas": lambda: chisporroteo(ev["d"], 14, 0.05, llama=1.0),
                     "viento_afuera": lambda: ambiente("viento_ext", ev["d"], 1.3)[:, 0]}[tipo]()
                _pegar(camas, x, t)
                continue
            x = {"campanilla": lambda: campanilla(ev.get("golpes", 5), ev.get("lejos", False)),
                 "golpe": golpe, "portazo": lambda: portazo(ev.get("lejos", False)), "rafaga": rafaga,
                 "tokoro": lambda: tokoro(ev["d"]), "cuerno": lambda: cuerno(ev["tono"], ev.get("lejos", False)),
                 "paso": paso, "golpes_lejanos": lambda: golpes_lejanos(ev["d"]), "azotes": lambda: azotes(ev["d"]),
                 "respiracion": lambda: respiracion(ev["d"]), "jadeo": lambda: respiracion(ev["d"], 1.15, 0.045)}[tipo]()
            _pegar(sueltos, x, t)
        # «Silencio»: el fondo y las camas bajan casi a nada; lo que suena después, suena.
        tt = np.arange(len(fondo)) / SR
        g = np.ones(len(fondo))
        for ev in toma.get("sonidos", []):
            if ev["tipo"] == "silencio":
                a, b = ev["t"], ev["t"] + ev["d"]
                rampa = np.clip(np.minimum((tt - a) / 0.4, (b - tt) / 0.6), 0, 1)
                g = np.minimum(g, 1 - 0.93 * rampa)
        mezcla = (fondo + camas) * g[:, None]
        borde = int(0.25 * SR)
        mezcla[:borde] *= np.linspace(0, 1, borde)[:, None]
        mezcla[-borde:] *= np.linspace(1, 0, borde)[:, None]
        _pegar(pista, mezcla, t0)
        _pegar(pista, sueltos, t0)
    pista = pista[:int(TOTAL * SR)]
    pista *= 0.89 / np.abs(pista).max()
    ruta = SALIDA / "sonido.wav"
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((pista * 32767).astype("<i2").tobytes())
    return ruta


# ================================================================= imagen

def fuente(archivo: str, tam: int, peso: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(TIPOS / archivo), tam)
    if peso is not None:
        try:
            f.set_variation_by_axes([peso])
        except Exception:
            pass
    return f


MONO = fuente("CourierPrime-Regular.ttf", 21)
MONO_ACC = fuente("CourierPrime-Regular.ttf", 25)
SUB = fuente("InterTight-Variable.ttf", 42, 500)
QUIEN = fuente("InterTight-Variable.ttf", 21, 600)
ORIG = fuente("EBGaramond-Italic-Variable.ttf", 33, 450)
SDH = fuente("InterTight-Italic-Variable.ttf", 31, 400)


def _cubrir(im: Image.Image) -> Image.Image:
    """Ajusta a 1440 × 1080 (los cuadros ya son 4:3)."""
    return im.convert(MODO).resize((W, H), Image.LANCZOS) if im.size != (W, H) else im.convert(MODO)


@lru_cache(maxsize=24)
def cargar(ruta: str) -> Image.Image:
    return _cubrir(Image.open(ruta))


def cartel(tipo: str) -> Image.Image:
    im = Image.new(MODO, (W, H), gris(18))
    d = ImageDraw.Draw(im)
    chica = fuente("InterTight-Variable.ttf", 19, 600)
    texto = fuente("InterTight-Variable.ttf", 25, 400)
    if tipo == "titulo":
        d.text((110, 90), "LIBRO DEL PROYECTO · CORTOMETRAJE ALTIPLANO", font=chica, fill=200)
        d.text((W - 110, 90), "2026", font=chica, fill=200, anchor="ra")
        d.text((100, 380), "Cuentan", font=fuente("InterTight-Variable.ttf", 190, 700), fill=242)
        d.text((112, 615), ("Animatic, versión 2: en tres dimensiones. No es el corto: es su esqueleto." if TRES_D
                            else "Animatic, versión 1. No es el corto: es su esqueleto."), font=texto, fill=230)
        d.line((110, 860, W - 110, 860), fill=200, width=1)
        cols = [("DURACIÓN", f"{int(TOTAL - INICIO[1] - TOMAS[-1]['duracion']) // 60} min {int(TOTAL - INICIO[1] - TOMAS[-1]['duracion']) % 60} s"),
                ("IMAGEN", "Blender: Codex y Claude" if TRES_D else "Blender, sin pastel"), ("VOCES", "Por grabar; subtituladas"), ("SONIDO", "Provisional, sintetizado")]
        dato = fuente("InterTight-Variable.ttf", 22, 400)
        for k, (a, b) in enumerate(cols):
            x = 110 + k * (W - 220) // 4
            d.text((x, 878), a, font=chica, fill=200)
            d.text((x, 908), b, font=dato, fill=230)
    else:
        d.text((W // 2, 430), "FIN", font=fuente("InterTight-Variable.ttf", 72, 700), fill=235, anchor="mm")
        lineas = ["Cuentan · animatic, versión 2, tridimensional · guion de trabajo 1 · storyboard 2" if TRES_D else
                  "Cuentan · animatic, versión 1 · guion de trabajo 1 · storyboard 2",
                  "Tiempos, lentes y movimientos: libro/datos/storyboard.json · montaje: storyboard/montaje.json",
                  ("Modelos: Codex (P-006 y la versión A de aspecto) y storyboard/tridimensional; movimientos: recortes del cuadro"
                   if TRES_D else "Modelos y cámaras: storyboard/escenas.py y storyboard/animatic.py"),
                  "Las voces se graban después. El sonido es un esbozo. El pastel es del autor."]
        for k, l in enumerate(lineas):
            d.text((W // 2, 760 + k * 40), l, font=fuente("InterTight-Variable.ttf", 22, 400), fill=190, anchor="mm")
    return im


class Movimiento:
    """Los cuadros de una toma que se mueve, renderizados a pocos fps y fundidos a 24."""

    def __init__(self, codigo: str, fps: int, desde: float, hasta: float, reserva: str):
        self.dir = CUADROS / codigo
        self.fps, self.desde, self.hasta = fps, desde, hasta
        self.n = int(round((hasta - desde) * fps)) + 1
        self.reserva = reserva
        hechos = [int(p.stem) for p in self.dir.glob("[0-9][0-9][0-9][0-9].png") if p.stat().st_size > 0]
        self.ultimo = max(hechos) if hechos else 0
        if self.ultimo < self.n:
            print(f"  aviso: {codigo} tiene {self.ultimo} de {self.n} cuadros; el resto queda quieto")

    def cuadro(self, i: int) -> Image.Image:
        i = max(1, min(i, self.ultimo))
        return cargar(str(self.dir / f"{i:04d}.png")) if self.ultimo else cargar(self.reserva)

    def en(self, t: float) -> tuple:
        pos = min(max(t - self.desde, 0), self.hasta - self.desde) * self.fps
        a = int(math.floor(pos))
        return (a + 1, a + 2, round(pos - a, 2))

    def imagen(self, clave: tuple) -> Image.Image:
        i, j, alfa = clave
        if alfa <= 0.001 or j > self.ultimo:
            return self.cuadro(i)
        return Image.blend(self.cuadro(i), self.cuadro(j), alfa)


MOVS: dict[str, Movimiento] = {}


def base(toma: dict, t: float) -> tuple[tuple, Image.Image | None]:
    """La imagen de fondo en el segundo t de la toma: (clave para la caché, imagen)."""
    tr = toma.get("transicion")
    if tr and t >= toma["duracion"] - tr["dur"]:
        return (tr["tipo"],), None
    seg = [s for s in toma["imagen"] if s["t"] <= t][-1]
    f = seg["fuente"]
    if f in ("negro", "titulo", "fin"):
        return (f,), None
    tipo, cod = f.split(":")
    if tipo == "inicios":
        return (f,), None
    if tipo == "cuadro":
        return (f,), None
    if TRES_D:
        p = min(max((t - seg["desde"]) / (seg["hasta"] - seg["desde"]), 0), 1)
        return ("kb", cod, round(p, 3)), None
    if cod not in MOVS:
        MOVS[cod] = Movimiento(cod, seg["fps"], seg["desde"], seg["hasta"], str(RAIZ / f"storyboard/inicios/{cod}_valores.png"))
    m = MOVS[cod]
    clave = m.en(t)
    return ("mov", cod) + clave, None


@lru_cache(maxsize=4)
def fondo(clave: tuple) -> Image.Image:
    if clave[0] == "negro":
        return Image.new(MODO, (W, H), gris(0))
    if clave[0] == "blanco":
        return Image.new(MODO, (W, H), gris(240))
    if clave[0] == "kb":
        return recorrer(clave[1], clave[2])
    if clave[0] in ("titulo", "fin"):
        return cartel(clave[0])
    if clave[0] == "mov":
        return MOVS[clave[1]].imagen(clave[2:])
    tipo, cod = clave[0].split(":")
    if TRES_D and (RENDER3D / f"{cod}.png").exists():
        return cargar(str(RENDER3D / f"{cod}.png"))
    if TRES_D:
        print(f"  aviso: falta el cuadro tridimensional {cod}; uso el gris")
    if tipo == "inicios":
        return cargar(str(RAIZ / f"storyboard/inicios/{cod}_valores.png"))
    ruta = CUADROS / cod / "0001.png"
    if not ruta.exists():
        print(f"  aviso: falta el cuadro {cod}; uso el de su escena")
        return cargar(str(RAIZ / f"storyboard/inicios/{cod[:3]}_valores.png"))
    return cargar(str(ruta))


# Centros del recorte en la versión tridimensional: la cámara A de E01 y E08 encuadra más
# cerrado que el libro técnico, así que el punto al que se acerca cambia de lugar en el cuadro.
CENTROS_3D = {"E01": (.62, .5), "E08": (.5, .5)}


def recorrer(cod: str, p: float) -> Image.Image:
    """El movimiento de cámara de la versión tridimensional: un recorte que se acerca (empuje) o
    se desliza (paneo) sobre el cuadro fijo, con entrada y salida suaves."""
    im = cargar(str(RENDER3D / f"{cod}.png")) if (RENDER3D / f"{cod}.png").exists() else \
        cargar(str(RAIZ / f"storyboard/inicios/{cod}_valores.png"))
    marca = FICHAS.get(cod, {}).get("marca", {})
    u = p * p * (3 - 2 * p)
    if marca.get("tipo") == "paneo":
        z, cx, cy = 1 / .82, .41 + .18 * u, .5
    else:
        cx1, cy1 = CENTROS_3D.get(cod, marca.get("centro", (.5, .5)))
        z = 1 + (1 / marca.get("escala", .75) - 1) * u
        cx, cy = .5 + (cx1 - .5) * u, .5 + (cy1 - .5) * u
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2, 0), W - w)
    y0 = min(max(cy * H - h / 2, 0), H - h)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))


def ficha_de(cod: str) -> dict | None:
    """La ficha del libro técnico; en la versión tridimensional, con la cámara A que eligió el
    autor para E01, E02 y E08 (y la de E01 en E11, que rima con ella)."""
    f = FICHAS.get(cod)
    if not f or not TRES_D:
        return f
    a = ASPECTO.get("E01" if cod == "E11" else cod)
    if not a:
        return f
    f = dict(f)
    f["lente"] = f'{a["mm"]} mm'
    f["camara"], f["mira"] = a["camara"], a["mira"]
    f["altura"] = f'{a["camara"][2]:.2f} m'.replace(".", ",")
    return f


def _oscurecer(im: Image.Image, caja: tuple, factor: float = 0.35):
    region = im.crop(caja).point(lambda v: int(v * factor))
    im.paste(region, caja[:2])


def _incl(ficha: dict) -> str:
    c, m = ficha["camara"], ficha["mira"]
    g = math.degrees(math.atan2(m[2] - c[2], math.hypot(m[0] - c[0], m[1] - c[1])))
    return f"{g:+.0f}°".replace("-", "−")


def _movimiento(ficha: dict) -> str:
    mv = ficha["movimiento"].lower()
    return "paneo" if "paneo" in mv else "acercamiento" if "acercamiento" in mv else "fijo"


def _activos(lista, t):
    return [x for x in lista if x["t"] <= t < x["t"] + x["d"]]


def textos(toma: dict, t: float) -> tuple:
    return (tuple(id(x) for x in _activos(toma.get("acciones", []), t)),
            tuple(id(x) for x in _activos(toma.get("subs", []), t)),
            tuple(id(x) for x in _activos(toma.get("sdh", []), t)))


def componer(toma: dict, t: float, im: Image.Image) -> Image.Image:
    im = im.copy()
    d = ImageDraw.Draw(im)
    ficha = ficha_de(toma["codigo"])
    if ficha:
        _oscurecer(im, (0, 0, W, 46), 0.3)
        d.text((24, 12), f'{ficha["codigo"]} · {ficha["escena"]} · {ficha["titulo"]}', font=MONO, fill=215)
        datos = f'{ficha["lente"]} · {ficha["altura"]} · {_incl(ficha)} · {_movimiento(ficha)} · {ficha["duracion"]}'
        d.text((W - 150, 12), datos, font=MONO, fill=215, anchor="ra")
    elif toma["codigo"] == "VOZ":
        d.text((24, 12), "VOZ · NEGRO", font=MONO, fill=120)
    for acc in _activos(toma.get("acciones", []), t):
        lineas = textwrap.wrap(acc["texto"], 62)
        alto = 18 + 32 * len(lineas)
        _oscurecer(im, (24, 62, 24 + 940, 62 + alto), 0.3)
        for k, l in enumerate(lineas):
            d.text((40, 72 + 32 * k), l, font=MONO_ACC, fill=235)
    y = H - 70
    for s in reversed(_activos(toma.get("subs", []), t)):
        for l in reversed(textwrap.wrap(s["texto"], 46)):
            d.text((W // 2, y), l, font=SUB, fill=250, anchor="ms", stroke_width=3, stroke_fill=0)
            y -= 52
        if s.get("original"):
            d.text((W // 2, y), s["original"], font=ORIG, fill=228, anchor="ms", stroke_width=3, stroke_fill=0)
            y -= 44
        d.text((W // 2, y - 2), s["quien"].upper(), font=QUIEN, fill=205, anchor="ms", stroke_width=3, stroke_fill=0)
        y -= 44
    for s in _activos(toma.get("sdh", []), t):
        for l in reversed(textwrap.wrap(f'[{s["texto"]}]', 60)):
            d.text((W // 2, y), l, font=SDH, fill=215, anchor="ms", stroke_width=3, stroke_fill=0)
            y -= 42
    return im


def reloj(im: Image.Image, segundo: float, toma: dict) -> Image.Image:
    if toma["codigo"] in ("TITULO", "FIN"):
        return im
    im = im.copy()
    m, s = divmod(int(segundo), 60)
    ImageDraw.Draw(im).text((W - 24, 12), f"{m:02d}:{s:02d}", font=MONO, fill=215 if toma["codigo"] != "VOZ" else 120, anchor="ra")
    return im


def srt() -> Path:
    def tc(x):
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"
    filas = []
    for toma, t0 in zip(TOMAS, INICIO):
        for s in toma.get("subs", []):
            texto = (s["original"] + "\n" if s.get("original") else "") + s["texto"]
            filas.append((t0 + s["t"], t0 + s["t"] + s["d"], f'{s["quien"]}: {texto}'))
        for s in toma.get("sdh", []):
            filas.append((t0 + s["t"], t0 + s["t"] + s["d"], f'[{s["texto"]}]'))
    filas.sort()
    ruta = SALIDA / f"{NOMBRE}.srt"
    ruta.write_text("\n".join(f"{k}\n{tc(a)} --> {tc(b)}\n{x}\n" for k, (a, b, x) in enumerate(filas, 1)), encoding="utf-8")
    return ruta


def video(audio: Path) -> Path:
    destino = SALIDA / f"{NOMBRE}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24" if TRES_D else "gray", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(audio), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                           str(destino)], stdin=subprocess.PIPE)
    total = int(round(TOTAL * FPS))
    cache_clave, cache_im = None, None
    for k in range(total):
        seg = k / FPS
        i = max(j for j in range(len(TOMAS)) if INICIO[j] <= seg)
        toma, t = TOMAS[i], seg - INICIO[i]
        clave_fondo, _ = base(toma, t)
        clave = (i, clave_fondo, textos(toma, t))
        if clave != cache_clave:
            cache_clave, cache_im = clave, componer(toma, t, fondo(clave_fondo))
        ff.stdin.write(reloj(cache_im, seg - INICIO[1], toma).tobytes())
        if k % (FPS * 60) == 0:
            print(f"  {int(seg) // 60:02d}:{int(seg) % 60:02d} · {toma['codigo']}", flush=True)
    ff.stdin.close()
    ff.wait()
    return destino


def cuadro_en(seg: float) -> Image.Image:
    i = max(j for j in range(len(TOMAS)) if INICIO[j] <= seg)
    toma, t = TOMAS[i], seg - INICIO[i]
    clave_fondo, _ = base(toma, t)
    return reloj(componer(toma, t, fondo(clave_fondo)), seg - INICIO[1], toma)


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    if "--cuadros" in sys.argv:  # para revisar: --cuadros 40,100.5,300 (segundos del video)
        muestras = SALIDA / "muestras"
        muestras.mkdir(exist_ok=True)
        for x in sys.argv[sys.argv.index("--cuadros") + 1].split(","):
            cuadro_en(float(x)).save(muestras / f"{float(x):07.1f}.png")
        print(f"Cuadros en {muestras.relative_to(RAIZ)}")
        return
    print(f"Duración: {TOTAL // 60:.0f} min {TOTAL % 60:.0f} s")
    audio = sonido()
    print(f"Sonido: {audio.relative_to(RAIZ)}")
    print(f"Subtítulos: {srt().relative_to(RAIZ)}")
    if "--solo-sonido" in sys.argv:
        return
    destino = video(audio)
    print(f"Video: {destino.relative_to(RAIZ)} · {destino.stat().st_size / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
