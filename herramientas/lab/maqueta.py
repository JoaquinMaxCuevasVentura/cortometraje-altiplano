"""Maqueta en la línea gráfica (diseno/LINEA_GRAFICA.md): Markdown o capturas
-> HTML -> PDF y PNG con Chrome sin interfaz. Las tipografías van en diseno/tipos.
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import fichas, rutas

CAMPOS_FICHA = [  # etiqueta, clave
    ("Código", "codigo"), ("Estado", "estado"), ("Fecha", "fecha"),
    ("Contraste", "contraste"), ("Para", "para"), ("Autor", "autor"),
]
PREGUNTAS = [("Dificultad", "dificultad"), ("Decisión", "decision"), ("Refutación", "refutacion")]


def chrome() -> str:
    for candidato in (os.environ.get("CHROME"), shutil.which("google-chrome"), shutil.which("chromium"),
                      shutil.which("chromium-browser"), *sorted(Path("/opt/pw-browsers").glob("chromium-*/chrome-linux*/chrome"))):
        if candidato and Path(candidato).exists():
            return str(candidato)
    raise SystemExit("No encuentro Chrome/Chromium. Define la variable CHROME con su ruta.")


def _entorno() -> Environment:
    return Environment(loader=FileSystemLoader(rutas.PLANTILLAS), autoescape=select_autoescape(["html"]))


def md_a_html(cuerpo: str) -> str:
    r = subprocess.run(["pandoc", "-f", "gfm+footnotes", "-t", "html5", "--wrap=none"],
                       input=cuerpo, capture_output=True, text=True, check=True)
    salida = r.stdout

    # «## A 1 · Título» -> código en la columna izquierda y título desde la mitad (ref. 2).
    def _titulo(m):
        nivel, attrs, interior = m.group(1), m.group(2), m.group(3)
        num = re.match(r"([A-Z](?: \d+)*)\s*[·.]\s*", interior)
        codigo, resto = (num.group(1), interior[num.end():]) if num else ("", interior)
        return f'<h{nivel}{attrs}><span class="num">{codigo}</span><span class="tit">{resto}</span></h{nivel}>'
    salida = re.sub(r"<h([23])([^>]*)>(.*?)</h\1>", _titulo, salida, flags=re.S)

    # Tablas de dos columnas = cifras clave: van en la mitad derecha (ref. 2).
    def _tabla(m):
        tabla = m.group(0)
        primera = re.search(r"<tr[^>]*>(.*?)</tr>", tabla, re.S)
        celdas = len(re.findall(r"<t[hd][ >]", primera.group(1))) if primera else 0
        return tabla.replace("<table>", '<table class="cifras">', 1) if celdas == 2 else tabla
    salida = re.sub(r"<table>.*?</table>", _tabla, salida, flags=re.S)

    # Las dudas van en amarillo: «> **Duda ...**».
    salida = re.sub(r"<blockquote>\s*<p><strong>(Duda[^<]*)</strong>",
                    r'<blockquote class="duda"><p><strong>\1</strong>', salida)
    return _en_columnas(salida)


def _en_columnas(fragmento: str) -> str:
    """Agrupa los tramos de texto en bloques de dos columnas. Títulos, tablas y notas
    quedan a todo el ancho entre bloques (Chrome no parte entre páginas un bloque
    de columnas que contenga elementos con column-span)."""
    from lxml import html as lh
    salida, tramo = [], []

    def vaciar():
        if tramo:
            salida.append('<div class="columnas">' + "".join(tramo) + "</div>")
            tramo.clear()

    for bloque in lh.fragments_fromstring(fragmento):
        if isinstance(bloque, str):
            if bloque.strip():
                tramo.append(f"<p>{bloque}</p>")
            continue
        texto = lh.tostring(bloque, encoding="unicode")
        if bloque.tag in ("h2", "h3", "table", "hr") or "footnotes" in (bloque.get("class") or ""):
            vaciar()
            salida.append(texto)
        else:
            tramo.append(texto)
    vaciar()
    return "\n".join(salida)


def imprimir(html_ruta: Path, pdf: Path | None = None, png: Path | None = None,
             ventana: tuple[int, int] = (1240, 1754)) -> None:
    base = [chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
            "--allow-file-access-from-files", "--run-all-compositor-stages-before-draw",
            "--virtual-time-budget=8000"]
    if pdf:
        subprocess.run(base + ["--no-pdf-header-footer", f"--print-to-pdf={pdf}", html_ruta.as_uri()],
                       check=True, capture_output=True)
    if png:
        subprocess.run(base + [f"--window-size={ventana[0]},{ventana[1]}", "--force-device-scale-factor=1",
                               f"--screenshot={png}", html_ruta.as_uri()], check=True, capture_output=True)


def vista_previa(pdf: Path, png: Path, dpi: int = 70, pagina: int = 1) -> Path:
    base = png.with_suffix("")
    subprocess.run(["pdftoppm", "-f", str(pagina), "-l", str(pagina), "-r", str(dpi), "-png", "-singlefile",
                    str(pdf), str(base)], check=True)
    return png


def _comun(meta: dict) -> dict:
    return {
        "css": (rutas.DISENO / "estilo.css").as_uri(),
        "cabecera": fichas.cabecera(meta).split(" · "),
        "proyecto": rutas.PROYECTO,
        "hoy": date.today().isoformat(),
    }


def documento(md: Path, salida: Path | None = None) -> Path:
    md = Path(md).resolve()
    meta, cuerpo = fichas.leer(md)
    meta.setdefault("tipo", "documento")
    meta.setdefault("codigo", md.stem.upper() if not fichas.PATRON_CODIGO.match(md.name) else md.name.split("_")[0])
    titulo = meta.get("titulo") or md.stem
    # El primer «# título» del cuerpo ya va en la ficha.
    cuerpo = re.sub(r"\A\s*`[^`\n]*`\s*\n", "", cuerpo)
    cuerpo = re.sub(r"\A\s*#\s+[^\n]+\n", "", cuerpo)
    ctx = _comun(meta) | {
        "titulo": titulo,
        "ficha": [(e, meta[k]) for e, k in CAMPOS_FICHA if meta.get(k)],
        "preguntas": [(e, meta[k]) for e, k in PREGUNTAS if meta.get(k)],
        "dudas": meta.get("dudas") or [],
        "cuerpo": md_a_html(cuerpo),
        "origen": str(md.relative_to(rutas.RAIZ)) if md.is_relative_to(rutas.RAIZ) else md.name,
    }
    rutas.TEMPORAL.mkdir(parents=True, exist_ok=True)
    html_ruta = rutas.TEMPORAL / f"{md.stem}.html"
    html_ruta.write_text(_entorno().get_template("documento.html").render(**ctx), encoding="utf-8")
    salida = Path(salida) if salida else rutas.SALIDAS / f"{md.stem}.pdf"
    salida.parent.mkdir(parents=True, exist_ok=True)
    imprimir(html_ruta, pdf=salida)
    return salida


def _captura(codigo: str) -> dict:
    lateral = next(rutas.CAPTURAS.glob(f"{codigo}_*.json"), None)
    if lateral is None:
        raise SystemExit(f"No encuentro la captura {codigo} en capturas/.")
    datos = json.loads(lateral.read_text(encoding="utf-8"))
    datos["imagen"] = lateral.with_suffix(".jpg").as_uri()
    return datos


def lamina(capturas: list[str], *, titulo: str, para: str, codigo: str | None = None,
           nota: str = "", columnas: int = 2, formato: str = "A3 landscape",
           items_extra: list[dict] | None = None, destacar: bool = False) -> tuple[Path, Path]:
    """Lámina comparativa o de evidencia. Devuelve (pdf, png)."""
    meta_para = fichas.exigir_tres_preguntas(para)
    codigo = codigo or fichas.siguiente_codigo("L")
    items = [_captura(c) for c in capturas] + (items_extra or [])
    meta = {"codigo": codigo, "tipo": "lámina", "fecha": date.today().isoformat(), "para": para}
    ctx = _comun(meta) | {
        "titulo": titulo, "codigo": codigo, "para": para, "nota": nota,
        "preguntas": [(e, meta_para.get(k)) for e, k in PREGUNTAS],
        "items": items, "columnas": columnas, "formato": formato, "destacar": destacar,
    }
    return _render("lamina.html", ctx, codigo, titulo, meta | {"capturas": capturas, "titulo": titulo})


def hoja_de_contactos(items: list[dict], *, titulo: str, para: str, codigo: str | None = None,
                      nota: str = "") -> tuple[Path, Path]:
    """items: dicts con imagen (URI), etiqueta, url y duda opcional."""
    meta_para = fichas.exigir_tres_preguntas(para)
    codigo = codigo or fichas.siguiente_codigo("L")
    meta = {"codigo": codigo, "tipo": "lámina", "fecha": date.today().isoformat(), "para": para}
    ctx = _comun(meta) | {
        "titulo": titulo, "codigo": codigo, "para": para, "nota": nota,
        "preguntas": [(e, meta_para.get(k)) for e, k in PREGUNTAS], "items": items,
    }
    return _render("hoja.html", ctx, codigo, titulo, meta | {"titulo": titulo,
                   "items": [{k: v for k, v in i.items() if k != "imagen"} for i in items]})


def _render(plantilla: str, ctx: dict, codigo: str, titulo: str, registro: dict) -> tuple[Path, Path]:
    nombre = f"{codigo}_{fichas.slug(titulo)}"
    rutas.TEMPORAL.mkdir(parents=True, exist_ok=True)
    html_ruta = rutas.TEMPORAL / f"{nombre}.html"
    html_ruta.write_text(_entorno().get_template(plantilla).render(**ctx), encoding="utf-8")
    pdf = rutas.SALIDAS / f"{nombre}.pdf"
    imprimir(html_ruta, pdf=pdf)
    png = vista_previa(pdf, rutas.SALIDAS / f"{nombre}.png", dpi=60)
    (rutas.SALIDAS / f"{nombre}.json").write_text(json.dumps(registro, ensure_ascii=False, indent=1), encoding="utf-8")
    return pdf, png


def escapar(texto: str) -> str:
    return html.escape(texto or "")
