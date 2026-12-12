#!/usr/bin/env python3
"""Arma el libro del proyecto «Cuentan»: textos, guion, storyboard, antología y dossier
-> un HTML con libro.css -> un PDF de 225 × 300 mm con Chromium.

Uso:  python3 libro/construir.py            (necesita pandoc, pdftotext y Chrome/Chromium)
Sale: libro/salida/cuentan_libro_del_proyecto.pdf, fuera de git (pesa más de 3 MB).

Todo se lee del repositorio: libro/textos/*.md, libro/datos/*.json, guion/guion.fountain,
storyboard/inicios/*.png, capturas/*.jpg|json y las fichas F, D, O y P. El libro no
agrega datos: si algo cambia, se cambia en su archivo y se vuelve a armar.

El índice necesita los números de página: se imprime una vez con marcas invisibles,
se buscan en el texto del PDF con pdftotext y se imprime de nuevo con los números.
"""

from __future__ import annotations

import html
import json
import math
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "herramientas"))
from lab import fichas, fountain, maqueta  # noqa: E402

LIBRO = RAIZ / "libro"
SALIDA = LIBRO / "salida"
IMG = SALIDA / "img"
PDF = SALIDA / "cuentan_libro_del_proyecto.pdf"
TEXTOS = LIBRO / "textos"
DATOS = LIBRO / "datos"
e = html.escape


# ---------------------------------------------------------------- imágenes

def _jpg(origen: Path, nombre: str, ancho: int, rotar: int = 0, caja=None, calidad: int = 84) -> str:
    destino = IMG / nombre
    if True:  # se rehace siempre: el recorte y el giro no van en el nombre
        im = Image.open(origen)
        im = im.convert("L") if im.mode in ("L", "LA", "I;16", "P") or nombre.startswith("E") else im.convert("RGB")
        if caja:
            im = im.crop(caja)
        if rotar:
            im = im.rotate(rotar, expand=True)
        if im.width > ancho:
            im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
        im.save(destino, "JPEG", quality=calidad, optimize=True, progressive=True)
    return f"img/{nombre}"


def _caja_de_lamina(ruta: Path) -> tuple[int, int, int, int]:
    """La caja de la fotografía dentro de la página escaneada: filas y columnas con
    más de un cuarto de píxeles oscuros. La lámina es lo único oscuro de la hoja."""
    im = Image.open(ruta).convert("L")
    chica = im.resize((im.width // 8, im.height // 8))
    w, h = chica.size
    px = chica.load()
    filas = [y for y in range(h) if sum(px[x, y] < 150 for x in range(w)) > w * .25]
    cols = [x for x in range(w) if sum(px[x, y] < 150 for y in range(h)) > h * .25]
    x0, x1, y0, y1 = cols[0] * 8, (cols[-1] + 1) * 8, filas[0] * 8, (filas[-1] + 1) * 8
    m = 10  # un poco hacia adentro, para no llevar el borde de la página
    return x0 + m, y0 + m, x1 - m, y1 - m


def _caja_de_tinta(ruta: Path) -> tuple[int, int, int, int] | None:
    """Solo para mostrar: la franja de columnas con más tinta, sin el margen blanco ni el lomo.
    La captura del repositorio no cambia. Devuelve None si no hay nada que recortar."""
    im = Image.open(ruta).convert("L")
    k = 4
    chica = im.resize((im.width // k, im.height // k))
    w, h = chica.size
    px = chica.load()
    tinta = [sum(px[x, y] < 110 for y in range(h)) for x in range(w)]
    tramos, inicio, ultimo = [], None, None
    for x, t in enumerate(tinta):
        if t > h * .004:
            if inicio is None:
                inicio = x
            elif x - ultimo > w * .06:
                tramos.append((inicio, ultimo))
                inicio = x
            ultimo = x
    if inicio is not None:
        tramos.append((inicio, ultimo))
    if not tramos:
        return None
    a, b = max(tramos, key=lambda r: sum(tinta[r[0]:r[1] + 1]))
    margen = int(w * .03)
    a, b = max(0, a - margen), min(w - 1, b + margen)
    if (b - a) > w * .85:
        return None
    return a * k, 0, (b + 1) * k, im.height


def captura(codigo: str) -> tuple[Path, dict]:
    jpg = next((RAIZ / "capturas").glob(f"{codigo}_*.jpg"))
    return jpg, json.loads(jpg.with_suffix(".json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- piezas comunes

def md(texto: str) -> str:
    r = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none"],
                       input=texto, capture_output=True, text=True, check=True)
    return r.stdout


def entrada_y_resto(texto: str) -> tuple[str, str]:
    """El primer párrafo, si va antes del primer título, es la bajada del ensayo."""
    texto = texto.strip()
    if texto.startswith("#"):
        return "", texto
    primero, _, resto = texto.partition("\n\n")
    return primero, resto


def marca(clave: str) -> str:
    return f'<span class="marca-pagina">§§{clave}§§</span>' if MARCAS else ""


def cabeza(rotulo: str, titulo: str, bajada: str = "", clave: str = "") -> str:
    b = f'<div class="bajada">{md(bajada)[3:-5] if bajada else ""}</div>' if bajada else ""
    return (f'<header class="cabeza" style="position:relative">{marca(clave) if clave else ""}'
            f'<div class="rotulo">{rotulo}</div><h1>{titulo}</h1>{b}</header>')


def apertura(num: str, titulo: str, que: str, lista: list[tuple[str, str]], clave: str) -> str:
    items = "".join(f"<div><b>{a}</b><br>{b}</div>" for a, b in lista)
    return (f'<section class="desnuda salto"><div class="apertura">{marca(clave)}'
            f'<div class="num">{num}</div><div class="tit">{titulo}</div>'
            f'<div class="que">{que}</div><div class="lista">{items}</div></div></section>')


# ---------------------------------------------------------------- cubierta, portadilla, índice

def cubierta() -> str:
    puerta = _jpg(RAIZ / "storyboard/inicios/E12_valores.png", "E12_cubierta.jpg", 1800, calidad=88)
    return f'''<section class="desnuda"><div class="cubierta">
<img class="puerta" src="{puerta}" alt="">
<div class="esquina" style="left:15mm">Libro del proyecto</div>
<div class="esquina" style="right:15mm">2026</div>
<h1 class="titulo">Cuentan</h1>
<div class="sub">Un cortometraje de terror en el altiplano, julio de 1920. Guion, storyboard técnico, ensayos, antología y dossier.</div>
<div class="rejilla">
<div><b>Lugar</b>Un pueblo aymara del altiplano, en la sequía</div>
<div><b>Formato</b>1.33:1, en blanco y negro, pastel al óleo</div>
<div><b>Pilares</b>Botelho, Churata, Eggers, Lynch</div>
<div><b>Autor</b>Joaquin Max Cuevas Ventura</div>
</div></div></section>'''


def portadilla() -> str:
    return '''<section class="inicio"><div class="portadilla">
<h1>Cuentan</h1>
<div class="sub">Libro del proyecto. Lo que hay, hasta hoy, de un cortometraje que todavía no existe.</div>
<div class="ficha">
<div class="rotulo">Autor</div><div>Joaquin Max Cuevas Ventura: el camino, las decisiones y, después, los pasteles</div>
<div class="rotulo">Laboratorio</div><div>Cortometraje Altiplano. Cada fuente, decisión y prueba de este libro tiene su ficha en el repositorio</div>
<div class="rotulo">Versión</div><div>Guion de trabajo 1, escaleta 2, storyboard 2. ''' + date.today().strftime("%d.%m.%Y") + '''</div>
<div class="rotulo">Estado</div><div>Documento de trabajo. «Por cotejar» marca lo que todavía no se leyó en su original</div>
</div></div></section>'''


INDICE = [
    ("presentacion", "", "Presentación", "Qué es este libro, sus cuatro pilares y una regla"),
    ("guion", "I", "Guion", "«Cuentan», guion de trabajo, versión 1. Trece escenas y una voz, con la fuente de cada frase al margen"),
    ("storyboard", "II", "Storyboard técnico", "Catorce tomas: lente, altura, ángulo, movimiento, luz, sonido, técnica de pastel y duración"),
    ("ensayos", "III", "Ensayos", "Seis lecturas del corto: genealogía, historia, teología, sociología, estética y filosofía"),
    ("ensayo-01", "", "Cuatro siglos de una creencia", ""),
    ("ensayo-02", "", "Un pueblo hecho de varios", ""),
    ("ensayo-03", "", "Los objetos del sacramento", ""),
    ("ensayo-04", "", "La comunidad que sufre y acusa", ""),
    ("ensayo-05", "", "Exacto, y sin explicar", ""),
    ("ensayo-06", "", "Cuentan", ""),
    ("fondo", "IV", "Fondo y forma", "De dónde sale cada escenario y cada objeto; las láminas de Bandelier; la luz y el sonido"),
    ("antologia", "V", "Antología", "Los pasajes de las fuentes, de 1575 a 2026, con su página y sus facsímiles"),
    ("dossier", "VI", "Dossier", "La constelación de fuentes y escenas; las decisiones, operaciones y pruebas; las fuentes y las capturas"),
    ("biblio", "", "Bibliografía", "Agrupada según cómo se leyó cada obra"),
    ("colofon", "", "Colofón", ""),
]


def indice(paginas: dict[str, int]) -> str:
    filas = []
    for clave, num, titulo, desc in INDICE:
        p = f"{paginas[clave]:02d}" if clave in paginas else "—"
        sub = clave.startswith("ensayo-")
        n = clave.split("-")[1] if sub else num
        filas.append(f'<li class="{"sub" if sub else ""}"><span class="n">{n}</span><span class="t">{titulo}</span>'
                     f'<span class="d">{desc}</span><span class="p">{p}</span></li>')
    return f'<section class="inicio salto"><div class="indice"><h2>Índice</h2><ol>{"".join(filas)}</ol></div></section>'


def presentacion() -> str:
    texto = (TEXTOS / "00_presentacion.md").read_text(encoding="utf-8")
    return (f'<section class="inicio salto">{cabeza("Presentación", "Cuentan", clave="presentacion")}'
            f'<div class="prosa">{md(texto)}</div></section>')


# ---------------------------------------------------------------- I · guion

def guion() -> str:
    portada, elementos = fountain.leer((RAIZ / "guion/guion.fountain").read_text(encoding="utf-8"))
    notas = "".join(f"<p>{e(n.strip())}</p>" for n in portada.get("notes", "").split("\n") if n.strip())
    escenas = sum(1 for el in elementos if el["tipo"] == "escena")
    ap = apertura("I", "Guion", "«Cuentan», guion de trabajo. A la derecha, lo que se ve y se oye, en Courier, como en un guion de rodaje. "
                  "A la izquierda, a la altura de cada bloque, la fuente de cada frase dicha y de cada gesto documentado.",
                  [("Versión", "Guion de trabajo 1, sobre la escaleta 2"), ("Escenas", f"{escenas}, con los insertos 3A, 3B y 13A"),
                   ("Duración", "Unos doce minutos"), ("Notas", "Del autor, Propuesta, Duda (en amarillo)")], "guion")
    port = (f'<section class="guion salto"><div class="portada-guion"><div class="t">{e(portada.get("title", ""))}</div>'
            f'<div class="c">{e(portada.get("credit", ""))}<br>{e(portada.get("author", ""))}<br>{e(portada.get("draft date", ""))}</div>'
            f'<div class="notas"><div class="rotulo">Notas</div>{notas}</div></div></section>')
    cuerpo = f'<section class="guion salto"><div class="guion-cuerpo">{fountain.a_html(elementos)}</div></section>'
    return ap + port + cuerpo


# ---------------------------------------------------------------- II · storyboard

def _segundos(t: str) -> int:
    return int(t.split()[0])


def _coma(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def _geometria(t: dict) -> dict:
    f = float(t["lente"].split()[0])
    c, m = t["camara"], t["mira"]
    dist = math.hypot(m[0] - c[0], m[1] - c[1])
    return {"f": f, "hfov": 2 * math.degrees(math.atan(18 / f)), "vfov": 2 * math.degrees(math.atan(13.5 / f)),
            "dist": dist, "incl": math.degrees(math.atan2(m[2] - c[2], dist)), "alto": c[2]}


def _planta(g: dict) -> str:
    """Vista desde arriba: la cámara abajo, el campo horizontal hacia arriba."""
    a = math.radians(g["hfov"] / 2)
    L = 30
    x1, y1 = 30 - L * math.sin(a), 38 - L * math.cos(a)
    x2, y2 = 30 + L * math.sin(a), 38 - L * math.cos(a)
    return (f'<svg viewBox="0 0 60 50" xmlns="http://www.w3.org/2000/svg" font-family="Inter Tight">'
            f'<path d="M30 38 L{x1:.2f} {y1:.2f} A{L} {L} 0 0 1 {x2:.2f} {y2:.2f} Z" fill="#14141414" stroke="#141414" stroke-width=".3"/>'
            f'<line x1="30" y1="38" x2="30" y2="10" stroke="#141414" stroke-width=".25" stroke-dasharray="1 1"/>'
            f'<rect x="27.6" y="37" width="4.8" height="3.4" fill="#141414"/>'
            f'<text x="0" y="46" font-size="3.1" fill="#141414" font-weight="600">Planta · {g["hfov"]:.0f}°</text>'
            f'<text x="0" y="49.6" font-size="2.8" fill="#8C8A84">sujeto a {_coma(g["dist"])} m</text></svg>')


def _alzado(g: dict) -> str:
    """De costado: altura de la cámara, inclinación y campo vertical; una figura de 1,6 m como escala."""
    esc = 12  # unidades por metro
    suelo = 38
    cy = suelo - g["alto"] * esc
    a, v = math.radians(g["incl"]), math.radians(g["vfov"] / 2)
    L = 44
    p1 = (6 + L * math.cos(a + v), cy - L * math.sin(a + v))
    p2 = (6 + L * math.cos(a - v), cy - L * math.sin(a - v))
    eje = (6 + L * math.cos(a), cy - L * math.sin(a))
    return (f'<svg viewBox="0 0 60 50" xmlns="http://www.w3.org/2000/svg" font-family="Inter Tight">'
            f'<defs><clipPath id="c"><rect x="0" y="0" width="60" height="{suelo}"/></clipPath></defs>'
            f'<g clip-path="url(#c)"><path d="M6 {cy:.2f} L{p1[0]:.2f} {p1[1]:.2f} L{p2[0]:.2f} {p2[1]:.2f} Z" fill="#14141414" stroke="#141414" stroke-width=".3"/>'
            f'<line x1="6" y1="{cy:.2f}" x2="{eje[0]:.2f}" y2="{eje[1]:.2f}" stroke="#141414" stroke-width=".25" stroke-dasharray="1 1"/></g>'
            f'<line x1="0" y1="{suelo}" x2="60" y2="{suelo}" stroke="#141414" stroke-width=".35"/>'
            f'<line x1="56" y1="{suelo}" x2="56" y2="{suelo - 1.6 * esc}" stroke="#8C8A84" stroke-width=".6"/>'
            f'<circle cx="56" cy="{suelo - 1.6 * esc - 1.2:.2f}" r="1.2" fill="#8C8A84"/>'
            f'<rect x="3.6" y="{cy - 1.7:.2f}" width="4.8" height="3.4" fill="#141414"/>'
            f'<text x="0" y="46" font-size="3.1" fill="#141414" font-weight="600">Alzado · {_coma(g["alto"], 2)} m</text>'
            f'<text x="0" y="49.6" font-size="2.8" fill="#8C8A84">inclinación {g["incl"]:+.0f}°</text></svg>').replace("+-", "−")


def _movimiento(t: dict) -> str:
    m = t.get("marca")
    if not m:
        return ""
    doble = lambda forma: forma.replace("ESTILO", 'stroke="#141414" stroke-width="3.2" fill="none"') + \
        forma.replace("ESTILO", 'stroke="#F2F1EC" stroke-width="1.3" fill="none"')
    if m["tipo"] == "empuje":
        s, (cx, cy) = m["escala"], m["centro"]
        w, h = 400 * s, 300 * s
        x0, y0 = 400 * cx - w / 2, 300 * cy - h / 2
        trazos = doble(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" stroke-dasharray="6 4" ESTILO/>')
        for (ax, ay), (bx, by) in [((8, 8), (x0, y0)), ((392, 8), (x0 + w, y0)), ((8, 292), (x0, y0 + h)), ((392, 292), (x0 + w, y0 + h))]:
            trazos += doble(f'<line x1="{ax}" y1="{ay}" x2="{bx:.1f}" y2="{by:.1f}" ESTILO/>')
        texto, tx, ty = "ACERCAMIENTO: CUADRO FINAL", x0 + 4, y0 - 5
    else:
        a, b = 400 * m["desde"], 400 * m["hasta"]
        trazos = doble(f'<line x1="{a:.1f}" y1="282" x2="{b:.1f}" y2="282" ESTILO/>')
        trazos += doble(f'<path d="M{b - 10:.1f} 275 L{b:.1f} 282 L{b - 10:.1f} 289" ESTILO/>')
        texto, tx, ty = "PANEO", a, 272
    return (f'<svg viewBox="0 0 400 300" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">{trazos}'
            f'<text x="{tx:.1f}" y="{ty:.1f}" font-family="Inter Tight" font-size="8.5" font-weight="600" letter-spacing=".5" '
            f'fill="#F2F1EC" stroke="#141414" stroke-width="2.4" paint-order="stroke">{texto}</text></svg>')


def storyboard() -> str:
    tomas = json.loads((DATOS / "storyboard.json").read_text(encoding="utf-8"))
    voz = 30
    total = voz + sum(_segundos(t["duracion"]) for t in tomas)
    ap = apertura("II", "Storyboard técnico",
                  "El inicio de cada toma, modelado en Blender para que el autor lo redibuje con sus pasteles. "
                  "Cada lámina trae el cuadro en valores, las líneas para calcar y los datos de rodaje.",
                  [("Tomas", f"{len(tomas)}, una por escena y un inserto"), ("Duración", f"{total // 60} min {total % 60} s, propuesta"),
                   ("Formato", "1.33:1, blanco y negro"), ("Lentes", "Equivalentes a un sensor de 36 mm")], "storyboard")

    barras = [f'<div class="voz" style="flex:{voz}">Voz<span>{voz} s</span></div>']
    barras += [f'<div style="flex:{_segundos(t["duracion"])}">{t["escena"]}<span>{_segundos(t["duracion"])} s</span></div>' for t in tomas]
    regla = "".join(f'<span style="left:{m * 60 / total * 100:.2f}%">{m}:00</span>' for m in range(0, total // 60 + 1, 2))
    contactos = "".join(
        f'<figure><img src="{_jpg(RAIZ / f"storyboard/inicios/{t["codigo"]}_valores.png", t["codigo"] + "_v.jpg", 1600)}">'
        f'<figcaption>{t["codigo"]} · {t["duracion"]}<span>{e(t["titulo"].split(" - ")[0].title())}</span></figcaption></figure>'
        for t in tomas)
    leyenda = '''<div class="leyenda"><div class="rotulo">Cómo leer las láminas</div><div>
<p><b>Lente.</b> En milímetros, para un sensor de 36 mm de ancho, como la cámara de Blender. Al lado, el campo horizontal que cubre en el formato 1.33:1.</p>
<p><b>Altura e inclinación.</b> Las da el modelo: la altura de la cámara sobre el suelo y el ángulo hacia el punto que mira. Negativo es picado; positivo, contrapicado.</p>
<p><b>Esquemas.</b> La planta muestra el campo horizontal y la distancia al sujeto. El alzado muestra la altura, la inclinación y el campo vertical; la marca gris es una persona de 1,6 m.</p>
<p><b>Movimiento.</b> El rectángulo de trazos es el cuadro final de un acercamiento; la flecha, la dirección de un paneo. Sin marca, la cámara está fija.</p>
<p><b>Duración.</b> Es una propuesta para medir el ritmo: se ajusta con el animatic.</p>
<p><b>Lo que no es.</b> El render no imita el pastel ni dice cómo era 1920: dice dónde está cada cosa y de dónde viene la luz (storyboard/LEEME.md).</p>
</div></div>'''
    resumen = (f'<section class="storyboard salto">{cabeza("Storyboard técnico", "La película en una línea", clave="")}'
               f'<div class="rotulo gris">Duración por toma, en segundos · total {total // 60} min {total % 60} s</div>'
               f'<div class="linea-tiempo">{"".join(barras)}</div><div class="regla">{regla}</div>'
               f'<div class="contactos">{contactos}</div>{leyenda}</section>')

    laminas = []
    for t in tomas:
        g = _geometria(t)
        valores = _jpg(RAIZ / f"storyboard/inicios/{t['codigo']}_valores.png", t["codigo"] + "_v.jpg", 1600)
        lineas = _jpg(RAIZ / f"storyboard/inicios/{t['codigo']}_lineas.png", t["codigo"] + "_l.jpg", 900)
        filas = [("Plano", t["plano"]), ("Lente", f'{t["lente"]} · campo horizontal {g["hfov"]:.0f}°'),
                 ("Altura", f'{t["altura"]} · inclinación {g["incl"]:+.0f}°'.replace("+-", "−").replace("-", "−")),
                 ("Ángulo", t["angulo"]), ("Movimiento", t["movimiento"]), ("Luz", t["luz"]), ("Sonido", t["sonido"]),
                 ("Pastel", t["pastel"]), ("Transición", t["transicion"]), ("Fuentes", t["fuentes"])]
        datos = "".join(f'<dt>{a}</dt><dd>{e(b)}</dd>' for a, b in filas)
        laminas.append(f'''<section class="storyboard"><div class="lamina">
<div class="arriba"><div class="cod">{t["codigo"]}</div><div class="enc">{t["escena"]} · {e(t["titulo"])}</div><div class="dur">{t["duracion"]}</div></div>
<div class="cuadro"><img src="{valores}" alt="">{_movimiento(t)}</div>
<div class="bajo"><div class="lineas"><img src="{lineas}" alt=""><p>Líneas para calcar · 1600 × 1200 px en storyboard/inicios</p>
<div class="esquemas">{_planta(g)}{_alzado(g)}</div></div>
<dl class="datos">{datos}</dl></div></div></section>''')
    return ap + resumen + "".join(laminas)


# ---------------------------------------------------------------- III · ensayos

ENSAYOS = [
    ("01_genealogia.md", "Genealogía", "Cuatro siglos de una creencia"),
    ("02_historia.md", "Historia", "Un pueblo hecho de varios"),
    ("03_teologia.md", "Teología", "Los objetos del sacramento"),
    ("04_sociologia.md", "Sociología", "La comunidad que sufre y acusa"),
    ("05_estetica.md", "Estética", "Exacto, y sin explicar"),
    ("06_filosofia.md", "Filosofía", "Cuentan"),
]


def ensayos() -> str:
    ap = apertura("III", "Ensayos", "Seis lecturas del corto desde seis disciplinas. Cada afirmación lleva su fuente y su página; "
                  "lo que viene de los cuadernos de lectura y no se leyó en su original va marcado «por cotejar».",
                  [(f"{i + 1:02d} · {r}", t) for i, (_, r, t) in enumerate(ENSAYOS)], "ensayos")
    partes = [ap]
    for i, (archivo, rama, titulo) in enumerate(ENSAYOS, 1):
        bajada, resto = entrada_y_resto((TEXTOS / archivo).read_text(encoding="utf-8"))
        partes.append(f'<section class="ensayos salto">{cabeza(f"Ensayo {i:02d} · {rama}", titulo, bajada, f"ensayo-{i:02d}")}'
                      f'<div class="prosa">{md(resto)}</div></section>')
    return "".join(partes)


# ---------------------------------------------------------------- IV · fondo y forma

PLACAS = [  # captura, rotación, título, comentario
    ("C-0045", 0, "Las autoridades de Challa", "Dos autoridades con su vara, ante un muro de barro con techo de paja. Para la casa, la ropa y las varas de la escena 6."),
    ("C-0046", 0, "Manuel Mamani, curandero", "Bandelier lo llama uno de los principales curanderos (lay'ka) de la isla. Para el curandero de la escena 2: muro, sombrero, chaleco y ojotas."),
    ("C-0047", -90, "El pueblo de Copacabana", "Techos bajos al pie del cerro; la iglesia, el único volumen alto. Para la relación entre el pueblo, su iglesia y el cerro."),
    ("C-0048", -90, "La iglesia y el santuario de Copacabana", "Muros blancos con almenas, torre y capillas en el atrio. Es un santuario: más grande que la iglesia de un pueblo. Sirve para los materiales, no para las medidas."),
]


def fondo() -> str:
    ap = apertura("IV", "Fondo y forma", "Los cuatro lugares del corto y los objetos que la cámara mira: de dónde sale cada forma, "
                  "y qué no tiene fuente todavía. Con cuatro láminas de Bandelier, fotografiadas hacia 1895.",
                  [("Lugares", "Chujlla, casa del curandero, pueblo, camino"), ("Láminas", "Bandelier, 1910: X, XII, LXXXII, LXXXIV"),
                   ("Luz", "Solo la que tiene causa en el cuadro"), ("Advertencia", "La arqueología es la rama más débil")], "fondo")
    bajada, resto = entrada_y_resto((TEXTOS / "07_fondo_y_forma.md").read_text(encoding="utf-8"))
    texto = f'<section class="fondo salto">{cabeza("Fondo y forma", "Los lugares y los objetos", bajada)}<div class="prosa">{md(resto)}</div></section>'
    placas = []
    for cod, rot, tit, com in PLACAS:
        jpg, meta = captura(cod)
        src = _jpg(jpg, f"{cod}_placa.jpg", 1500, rotar=rot, caja=_caja_de_lamina(jpg))
        leyenda = e(meta["nota"]).split("«")[1].split("»")[0] if "«" in meta["nota"] else ""
        placas.append(f'<div class="placa"><div class="pie"><span class="rotulo">{cod} · Bandelier, 1910</span><b>{tit}</b>'
                      f'<i>«{leyenda}»</i><p>{e(com)}</p><p class="gris">Internet Archive, {e(meta["identificador"])}, hoja {meta["hoja"]}. '
                      f'Dominio público. Leyenda leída en la hoja de papel de seda que antecede a la lámina.{" Impresa de costado; aquí, girada." if rot else ""}</p></div>'
                      f'<div><img src="{src}" alt=""></div></div>')
    return ap + texto + f'<section class="fondo placas">{"".join(placas[:2])}</section><section class="fondo placas">{"".join(placas[2:])}</section>'


# ---------------------------------------------------------------- V · antología

def _anio(a: str) -> int:
    m = re.search(r"\d{4}", a)
    return int(m.group(0)) if m else 9999


def antologia() -> str:
    entradas = json.loads((DATOS / "antologia.json").read_text(encoding="utf-8"))
    ramas: dict[str, list] = {}
    for en in sorted(entradas, key=lambda x: _anio(x["anio"])):
        ramas.setdefault(en["rama"], []).append(en)
    anios = [_anio(x["anio"]) for x in entradas]
    ap = apertura("V", "Antología", f"{len(entradas)} pasajes de las fuentes del corto, de {min(anios)} a {max(anios)}, ordenados por rama y por fecha. "
                  "Cada uno dice cómo se leyó. Los facsímiles son de obras de dominio público; los textos con derechos se citan sin imagen.",
                  [(r, f"{len(v)} {'pasaje' if len(v) == 1 else 'pasajes'}") for r, v in list(ramas.items())[:8]], "antologia")
    partes = [f'<section class="antologia salto">{cabeza("Antología", "Lo que dicen las fuentes", "Las citas van tal como están en su página, con su ortografía. Al lado, para qué sirven al corto.")}']
    for rama, lista in ramas.items():
        partes.append(f'<div class="rama"><div class="rotulo">{len(lista)} · {"pasaje" if len(lista) == 1 else "pasajes"}</div><h2>{e(rama)}</h2></div>')
        for en in lista:
            fig = ""
            if en.get("captura"):
                jpg, meta = captura(en["captura"])
                src = _jpg(jpg, f'{en["captura"]}.jpg', 1400, caja=_caja_de_tinta(jpg), calidad=82)
                fig = (f'<figure><img src="{src}" alt=""><figcaption>{en["captura"]} · {e(meta["titulo_fuente"])}, '
                       f'p. {e(str(meta.get("pagina_impresa") or "s. n."))} · facsímil de dominio público</figcaption></figure>')
            partes.append(f'''<div class="entrada"><div class="quien"><b>{e(en["autor"])}</b><i>{e(en["obra"])}</i>
<span class="ref">{e(en["anio"])}{" · " + e(en["ref"]) if en["ref"] else ""}</span><div class="rotulo gris estado">{e(en["estado"])}</div></div>
<div><blockquote>«{e(en["cita"])}»</blockquote><div class="nota">{e(en["nota"])}</div>{fig}</div></div>''')
    partes.append("</section>")
    return ap + "".join(partes)


# ---------------------------------------------------------------- VI · dossier

FUENTES_MAPA = [  # año, etiqueta, cómo se leyó, claves que la nombran en el guion y el storyboard
    (1575, "Molina", "imagen", ["Molina"]), (1612, "Bertonio", "imagen", ["Bertonio"]),
    (1621, "Arriaga", "imagen", ["Arriaga"]), (1870, "Forbes", "otros", ["Forbes"]),
    (1903, "Saavedra", "imagen", ["Saavedra"]), (1910, "Bandelier", "imagen", ["Bandelier"]),
    (1919, "Arguedas", "cuadernos", ["Arguedas"]), (1920, "Paredes", "imagen", ["Paredes"]),
    (1928, "Churata", "imagen", ["Churata"]), (1945, "Botelho", "texto", ["Botelho"]),
    (1951, "Tschopik", "otros", ["Tschopik"]), (1984, "Rivera C.", "cuadernos", ["Rivera"]),
    (1991, "Rivière", "texto", ["Rivière"]), (1996, "Choque y Ticona", "cuadernos", ["Choque"]),
    (1997, "Lynch", "cine", ["Lynch"]), (2000, "Canessa", "cuadernos", ["Canessa"]),
    (2006, "Fernández J.", "texto", ["Fernández Juárez"]), (2018, "Branca", "texto", ["Branca"]),
    (2026, "Eggers", "cine", ["Eggers"]),
]


def _citas_por_escena() -> dict[str, str]:
    """Texto donde buscar las fuentes de cada escena: las notas del guion y la fila del storyboard."""
    _, elementos = fountain.leer((RAIZ / "guion/guion.fountain").read_text(encoding="utf-8"))
    por, actual = {"Voz": ""}, "Voz"
    for el in elementos:
        if el["tipo"] == "escena":
            n = str(el["numero"])
            actual = "13A" if n == "13A" else re.match(r"\d+", n).group(0)
            por.setdefault(actual, "")
        por[actual] = por.get(actual, "") + " " + " ".join(el["notas"])
    for t in json.loads((DATOS / "storyboard.json").read_text(encoding="utf-8")):
        por[t["escena"]] = por.get(t["escena"], "") + " " + t["fuentes"]
    return por


def constelacion() -> str:
    por = _citas_por_escena()
    escenas = ["Voz"] + [str(i) for i in range(1, 14)] + ["13A"]
    W, top, base = 189.0, 50.0, 150.0
    xs = lambda n, i: 6 + i * (W - 12) / (n - 1)
    enlaces = []
    for i, (anio, nombre, modo, claves) in enumerate(FUENTES_MAPA):
        for j, esc in enumerate(escenas):
            if any(c in por.get(esc, "") for c in claves):
                enlaces.append((i, j))
    curvas, puntos, etiquetas = [], [], []
    for i, j in enlaces:
        x0, x1 = xs(len(FUENTES_MAPA), i), xs(len(escenas), j)
        curvas.append(f'<path d="M{x0:.2f} {top:.2f} C{x0:.2f} {top + 50:.2f} {x1:.2f} {base - 50:.2f} {x1:.2f} {base:.2f}" '
                      f'fill="none" stroke="#141414" stroke-width=".22" stroke-opacity=".55"/>')
    estilos = {"imagen": 'fill="#141414"', "texto": 'fill="#8C8A84"', "cuadernos": 'fill="#F2F1EC" stroke="#141414" stroke-width=".35"',
               "otros": 'fill="#F2F1EC" stroke="#8C8A84" stroke-width=".35" stroke-dasharray=".6 .5"', "cine": 'fill="#F2E36B" stroke="#141414" stroke-width=".35"'}
    for i, (anio, nombre, modo, _) in enumerate(FUENTES_MAPA):
        x = xs(len(FUENTES_MAPA), i)
        n = sum(1 for a, _ in enlaces if a == i)
        r = 1.1 + .32 * n
        puntos.append(f'<circle cx="{x:.2f}" cy="{top}" r="{r:.2f}" {estilos[modo]}/>')
        etiquetas.append(f'<text transform="translate({x + 1:.2f} {top - 5}) rotate(-90)" font-size="3.2" font-weight="600">{e(nombre)}</text>'
                         f'<text transform="translate({x + 1:.2f} {top - 5 - len(nombre) * 1.75 - 2:.2f}) rotate(-90)" font-size="2.7" fill="#8C8A84">{"c. " if anio == 1575 else ""}{anio}</text>')
    for j, esc in enumerate(escenas):
        x = xs(len(escenas), j)
        n = sum(1 for _, b in enlaces if b == j)
        puntos.append(f'<rect x="{x - 1.6:.2f}" y="{base - 1.6:.2f}" width="3.2" height="3.2" fill="#141414"/>')
        etiquetas.append(f'<text x="{x:.2f}" y="{base + 7:.2f}" font-size="3.4" font-weight="600" text-anchor="middle">{esc}</text>'
                         f'<text x="{x:.2f}" y="{base + 11:.2f}" font-size="2.6" fill="#8C8A84" text-anchor="middle">{n}</text>')
    i1920 = next(i for i, f in enumerate(FUENTES_MAPA) if f[0] == 1920)
    x20 = xs(len(FUENTES_MAPA), i1920)
    ley = [("imagen", "Leída en la imagen de la página"), ("texto", "Leída en el texto"), ("cuadernos", "Según los cuadernos; por cotejar"),
           ("otros", "Citada por otro autor"), ("cine", "Cine")]
    leyenda, x = [], 1.6
    for m, t in ley:
        leyenda.append(f'<circle cx="{x:.1f}" cy="176" r="1.6" {estilos[m]}/><text x="{x + 3:.1f}" y="177.1" font-size="2.9">{t}</text>')
        x += 3 + len(t) * 1.22 + 5
    leyenda = "".join(leyenda)
    svg = (f'<svg viewBox="0 0 {W} 181" xmlns="http://www.w3.org/2000/svg" font-family="Inter Tight" fill="#141414">'
           f'<line x1="0" y1="{top}" x2="{W}" y2="{top}" stroke="#141414" stroke-width=".35"/>'
           f'<line x1="0" y1="{base}" x2="{W}" y2="{base}" stroke="#141414" stroke-width=".35"/>'
           f'<line x1="{x20:.2f}" y1="{top + 4}" x2="{x20:.2f}" y2="{top + 16}" stroke="#141414" stroke-width=".35"/>'
           f'<text x="{x20 + 1.5:.2f}" y="{top + 15:.2f}" font-size="2.8">1920, el año de la película</text>'
           f'{"".join(curvas)}{"".join(puntos)}{"".join(etiquetas)}'
           f'<text x="0" y="{top + 5}" font-size="2.7" fill="#8C8A84">FUENTES, POR FECHA</text>'
           f'<text x="0" y="{base - 3}" font-size="2.7" fill="#8C8A84">ESCENAS DEL GUION · DEBAJO, CUÁNTAS FUENTES LAS SOSTIENEN</text>'
           f'<line x1="0" y1="169" x2="{W}" y2="169" stroke="#C9C7C0" stroke-width=".3"/>{leyenda}</svg>')
    return (f'<section class="dossier salto">{cabeza("Dossier · Constelación", "De dónde sale cada escena", "Arriba, las fuentes por fecha; abajo, las escenas. Cada línea une una fuente con una escena que la cita en una nota del guion o en su lámina del storyboard. El tamaño de cada punto dice cuántas escenas sostiene.")}'
            f'<div class="constelacion">{svg}</div></section>')


def _txt(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, list):
        return " ".join(str(x) for x in v)
    return str(v)


def dossier() -> str:
    cods = fichas._todos_los_codigos()
    ap = apertura("VI", "Dossier", "El registro del laboratorio: cada decisión, operación y prueba con las tres preguntas del método "
                  "(dificultad, decisión, refutación), cada fuente con sus datos y cada captura con su página.",
                  [("Decisiones", str(sum(c.startswith("D-") for c in cods))), ("Operaciones", str(sum(c.startswith("O-") for c in cods))),
                   ("Pruebas", str(sum(c.startswith("P-") for c in cods))), ("Capturas", str(len(list((RAIZ / "capturas").glob("C-*.json")))))], "dossier")
    fichas_html = []
    grupos = [("D", "Decisiones", "Lo que se decidió, por qué y qué la haría caer."), ("O", "Operaciones", "Lo que se tomó de otros: de Eggers, de Lynch, de las fuentes y de los cuadernos."),
              ("P", "Pruebas", "Preguntas cerradas, preregistradas antes de mirar la fuente.")]
    for pref, nombre, bajada in grupos:
        bloque = [f'<section class="dossier salto">{cabeza("Dossier", nombre, bajada)}']
        for c in sorted(k for k in cods if k.startswith(pref + "-")):
            m, cuerpo = fichas.leer(fichas.ruta_de(c))
            preg = "".join(f'<div><span class="rotulo">{r}</span>{e(_txt(m.get(k)))}</div>'
                           for r, k in (("Dificultad", "dificultad"), ("Decisión", "decision"), ("Refutación", "refutacion")) if m.get(k))
            if not preg:
                apartados = [re.sub(r"[`*]", "", t) for t in re.findall(r"^## (.+)$", cuerpo, re.M)]
                preg = (f'<div><span class="rotulo">Contraste</span>{e(_txt(m.get("contraste")))}</div>'
                        f'<div class="dos"><span class="rotulo">Apartados</span>{"<br>".join(e(a) for a in apartados)}</div>')
            bloque.append(f'<div class="ficha-doc"><div><div class="cod">{c}</div><div class="meta">{e(_txt(m.get("fecha")))}<br>{e(_txt(m.get("estado")))}</div></div>'
                          f'<div><h3>{e(_txt(m.get("titulo")))}</h3><div class="preguntas">{preg}</div></div></div>')
        bloque.append("</section>")
        fichas_html.append("".join(bloque))

    filas = []
    for c in sorted(k for k in cods if k.startswith("F-")):
        m, _ = fichas.leer(fichas.ruta_de(c))
        ident = m.get("identificador") or m.get("url_persistente") or m.get("url") or ""
        filas.append(f'<tr><td class="cod">{c}</td><td><b>{e(_txt(m.get("titulo")))}</b><br>{e(_txt(m.get("autor")))}</td>'
                     f'<td class="mono">{e(_txt(ident))}</td><td>{e(_txt(m.get("derechos")))}</td></tr>')
    fuentes = (f'<section class="dossier salto">{cabeza("Dossier", "Fuentes", "Las nueve fuentes registradas, con su identificador y lo que se sabe de sus derechos.")}'
               f'<table class="tabla-chica"><thead><tr><th>Código</th><th>Obra</th><th>Identificador</th><th>Derechos</th></tr></thead><tbody>{"".join(filas)}</tbody></table></section>')

    filas = []
    for js in sorted((RAIZ / "capturas").glob("C-*.json")):
        m = json.loads(js.read_text(encoding="utf-8"))
        filas.append(f'<tr><td class="cod">{m["codigo"]}</td><td>{m["fuente"]}</td><td>{e(str(m.get("pagina_impresa") or "s. n."))}</td>'
                     f'<td>{e(_txt(m.get("para")))}</td><td>{e(m.get("nota", ""))}</td></tr>')
    capturas = (f'<section class="dossier salto">{cabeza("Dossier", "Capturas", "Cada recorte de página que sostiene una cita, con la página impresa leída en la imagen. La imagen y su suma de verificación están en capturas/.")}'
                f'<table class="tabla-chica"><thead><tr><th>Código</th><th>Fuente</th><th>Página</th><th>Para</th><th>Qué dice</th></tr></thead><tbody>{"".join(filas)}</tbody></table></section>')
    return ap + constelacion() + "".join(fichas_html) + fuentes + capturas


# ---------------------------------------------------------------- bibliografía, colofón, contracubierta

def bibliografia() -> str:
    bajada, resto = entrada_y_resto((TEXTOS / "08_bibliografia.md").read_text(encoding="utf-8"))
    return (f'<section class="biblio salto">{cabeza("Bibliografía", "Obras citadas", bajada, "biblio")}'
            f'<div class="prosa biblio-cuerpo">{md(resto)}</div></section>')


def colofon() -> str:
    try:
        version = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        version = ""
    return f'''<section class="biblio"><div class="colofon">{marca("colofon")}<h2>Colofón</h2>
<div class="bloque">
<div class="rotulo">Tipografías</div><div>EB Garamond (Georg Duffner y Octavio Pardo) para el texto; Inter Tight (Rasmus Andersson) para los títulos y rótulos; Courier Prime (Alan Dague-Greene) para el guion y los datos. Las tres son de Google Fonts, con licencia SIL Open Font License 1.1, y están en diseno/tipos con su licencia.</div>
<div class="rotulo">Formato</div><div>225 × 300 mm: el 1.33:1 del corto, de pie. Retícula de doce columnas: cuatro para rótulos y notas, ocho para el texto.</div>
<div class="rotulo">Imágenes</div><div>Los cuadros del storyboard son renders del laboratorio en Blender 4.5, esqueletos para los pasteles del autor. Los facsímiles y las láminas son de obras de dominio público, en Internet Archive y Memoria Chilena; cada uno tiene su captura en el repositorio. Los textos con derechos se citan sin imagen.</div>
<div class="rotulo">Cómo se hizo</div><div>libro/construir.py arma el libro desde los archivos del repositorio, con pandoc y Chromium. Ningún dato está escrito solo aquí. Versión del repositorio: {e(version)}. Armado el {date.today().strftime("%d.%m.%Y")}.</div>
<div class="rotulo">Uso de IA</div><div>El guion de trabajo, los ensayos, las fichas y la maqueta los redactó Claude (Anthropic) con el autor, a partir de sus decisiones y de las fuentes del laboratorio. Las citas se copiaron de la imagen de su página o del texto de su fuente, nunca de memoria. El autor revisa y decide; las interpretaciones son suyas. Ninguna imagen del libro se hizo con un generador de imágenes.</div>
<div class="rotulo">Estado</div><div>Documento de trabajo, no publicado. Lo marcado «por cotejar» espera su lectura en un ejemplar.</div>
</div></div></section>'''


def contracubierta() -> str:
    src = _jpg(RAIZ / "storyboard/inicios/E13b_valores.png", "E13b_contra.jpg", 1800, calidad=88)
    return f'''<section class="desnuda salto"><div class="contra"><img src="{src}" alt="">
<div class="texto">«Cuentan. Pero no sé hasta qué punto es verdad...»<br><span class="rotulo gris">Branca, 2018: 289 · el narrador de Ácora</span></div>
<div class="pie"><span>Cuentan</span><span>Libro del proyecto</span><span>Cortometraje Altiplano · 2026</span></div></div></section>'''


# ---------------------------------------------------------------- armado

MARCAS = True


def armar(paginas: dict[str, int]) -> Path:
    cuerpo = "".join([cubierta(), portadilla(), indice(paginas), presentacion(), guion(), storyboard(), ensayos(),
                      fondo(), antologia(), dossier(), bibliografia(), colofon(), contracubierta()])
    doc = (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Cuentan · Libro del proyecto</title>'
           f'<link rel="stylesheet" href="../libro.css"></head><body>{cuerpo}</body></html>')
    ruta = SALIDA / "libro.html"
    ruta.write_text(doc, encoding="utf-8")
    return ruta


def imprimir(html_ruta: Path, pdf: Path) -> None:
    subprocess.run([maqueta.chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--allow-file-access-from-files", "--run-all-compositor-stages-before-draw",
                    "--virtual-time-budget=30000", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", html_ruta.as_uri()],
                   check=True, capture_output=True)


def paginas_de(pdf: Path) -> dict[str, int]:
    texto = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    halladas = {}
    for n, pagina in enumerate(texto.split("\f"), 1):
        for clave in re.findall(r"§§([\w-]+)§§", pagina):
            halladas.setdefault(clave, n)
    return halladas


def main() -> None:
    global MARCAS
    IMG.mkdir(parents=True, exist_ok=True)
    MARCAS = True
    imprimir(armar({}), PDF)
    paginas = paginas_de(PDF)
    faltan = [c for c, *_ in INDICE if c not in paginas]
    if faltan:
        print("Sin página en el índice:", ", ".join(faltan))
    MARCAS = False
    imprimir(armar(paginas), PDF)
    total = subprocess.run(["pdfinfo", str(PDF)], capture_output=True, text=True).stdout
    n = re.search(r"Pages:\s+(\d+)", total)
    print(f"{PDF.relative_to(RAIZ)} · {n.group(1) if n else '?'} páginas · {PDF.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
