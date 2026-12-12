"""Fountain (https://fountain.io) -> HTML -> PDF en la línea gráfica.

El guion va en Courier Prime, en la mitad derecha. En la mitad izquierda, a su
altura, van las notas [[…]] de cada bloque: fuentes, propuestas y dudas (estas,
en amarillo). Una nota sola en su bloque se pega al bloque anterior.

Cubre lo que usan la escaleta y el guion: portada, secciones (#), sinopsis (=),
encabezados de escena, acción, personaje, acotación, diálogo, transición,
centrado (> <), salto de página (===) y comentarios (/* */). No es un intérprete
completo: lo que no reconoce lo trata como acción.
"""

from __future__ import annotations

import html
import re
from datetime import date
from pathlib import Path

from . import maqueta, rutas

ESCENA = re.compile(r"^(?:INT\.?/EXT|INT/EXT|I/E|INT|EXT|EST)[. ]", re.I)
TRANSICION = re.compile(r"^[A-ZÁÉÍÓÚÑ ]+(?:TO|A):$")
NOTA = re.compile(r"\[\[(.*?)\]\]", re.S)
CLAVE = re.compile(r"^([A-Za-z][A-Za-z ]*):\s*(.*)$")
ETIQUETAS = [("Título", "title"), ("Crédito", "credit"), ("Autor", "author"), ("Origen", "source"),
             ("Fecha", "draft date"), ("Contacto", "contact")]
ROLES = ("Del autor", "Propuesta", "Duda")


def _es_personaje(linea: str) -> bool:
    if linea.startswith("@"):
        return True
    nombre = re.sub(r"\(.*?\)", "", linea).strip()
    return bool(re.search(r"[A-ZÁÉÍÓÚÑ]", nombre)) and nombre == nombre.upper() and not nombre.startswith("!")


def leer(texto: str) -> tuple[dict, list[dict]]:
    """Devuelve (portada, elementos). Cada elemento: tipo, texto, notas y, según el tipo,
    numero (escena), nivel (sección) o lineas (diálogo)."""
    texto = re.sub(r"/\*.*?\*/", "", texto.replace("\r\n", "\n"), flags=re.S)
    lineas = texto.split("\n")
    portada, i, clave = {}, 0, None
    if lineas and CLAVE.match(lineas[0]):
        while i < len(lineas) and lineas[i].strip():
            m = CLAVE.match(lineas[i])
            if m and not lineas[i][:1].isspace():
                clave = m.group(1).lower()
                portada[clave] = m.group(2).strip()
            elif clave:
                portada[clave] = (portada[clave] + "\n" + lineas[i].strip()).strip()
            i += 1

    elementos, escena = [], 0
    for bloque in re.split(r"\n[ \t]*\n", "\n".join(lineas[i:]).strip()):
        notas = [" ".join(n.split()) for n in NOTA.findall(bloque)]
        resto = [l.rstrip() for l in NOTA.sub("", bloque).split("\n") if l.strip()]
        if not resto:
            if elementos:
                elementos[-1]["notas"] += notas
            elif notas:
                elementos.append({"tipo": "accion", "texto": "", "notas": notas})
            continue
        primera = resto[0].strip()
        el: dict = {"notas": notas}
        if re.fullmatch(r"={3,}", primera):
            el |= {"tipo": "salto", "texto": ""}
        elif primera.startswith("#"):
            el |= {"tipo": "seccion", "nivel": len(primera) - len(primera.lstrip("#")), "texto": primera.lstrip("#").strip()}
        elif primera.startswith("="):
            el |= {"tipo": "sinopsis", "texto": " ".join(l.strip().lstrip("=").strip() for l in resto)}
        elif ESCENA.match(primera) or (primera.startswith(".") and not primera.startswith("..")):
            escena += 1
            forzado = re.search(r"\s*#([^#\s]+)#\s*$", primera)  # número de escena forzado: «#3A#»
            texto = primera[:forzado.start()] if forzado else primera
            el |= {"tipo": "escena", "numero": forzado.group(1) if forzado else escena, "texto": texto.lstrip(".").strip()}
            if len(resto) > 1:
                elementos.append(el)
                el = {"notas": [], "tipo": "accion", "texto": "\n".join(l.strip() for l in resto[1:])}
        elif primera.startswith(">") and primera.endswith("<"):
            el |= {"tipo": "centrado", "texto": primera[1:-1].strip()}
        elif primera.startswith(">") or TRANSICION.match(primera):
            el |= {"tipo": "transicion", "texto": primera.lstrip(">").strip()}
        elif len(resto) > 1 and _es_personaje(primera):
            dialogo = [("acotacion" if l.strip().startswith("(") else "dialogo", l.strip()) for l in resto[1:]]
            el |= {"tipo": "dialogo", "texto": primera.lstrip("@").strip(), "lineas": dialogo}
        else:
            el |= {"tipo": "accion", "texto": "\n".join(l.lstrip("!") if n == 0 else l for n, l in enumerate(resto))}
        elementos.append(el)
    return portada, elementos


def _en_linea(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)
    t = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"<u>\1</u>", t)
    return t.replace("\n", "<br>")


def _nota(n: str) -> str:
    for rol in ROLES:
        if n.startswith(rol + ":"):
            clase = "duda" if rol == "Duda" else ""
            return f'<p class="{clase}"><span class="rol">{rol}</span> {_en_linea(n[len(rol) + 1:].strip())}</p>'
    return f"<p>{_en_linea(n)}</p>"


def _pieza(el: dict) -> str:
    tipo = el["tipo"]
    if tipo == "escena":
        texto = _en_linea(el["texto"].upper())
    elif tipo == "dialogo":
        texto = f'<div class="personaje">{_en_linea(el["texto"].upper())}</div>' + "".join(
            f'<div class="{clase}">{_en_linea(linea)}</div>' for clase, linea in el["lineas"])
    else:
        texto = _en_linea(el["texto"])
    return f'<div class="{tipo}">{texto}</div>'


def _numero(n) -> str:
    if isinstance(n, int):
        return f"{n:02d}"
    m = re.match(r"(\d+)(.*)", str(n))
    return f"{int(m.group(1)):02d}{m.group(2)}" if m else html.escape(str(n))


def a_html(elementos: list[dict]) -> str:
    """Una fila por escena: a la izquierda, su número y todas sus notas; a la derecha,
    el encabezado, la sinopsis y lo que sigue hasta la escena o sección siguiente."""
    filas, grupo = [], None

    def cerrar():
        if grupo:
            margen = grupo["num"] + "".join(_nota(n) for n in grupo["notas"])
            filas.append(f'<div class="fila {grupo["tipo"]}"><div class="margen">{margen}</div>'
                         f'<div class="texto">{"".join(grupo["piezas"])}</div></div>')

    for el in elementos:
        tipo = el["tipo"]
        if tipo in ("salto", "seccion", "escena"):
            cerrar()
            grupo = None
        if tipo == "salto":
            filas.append('<div class="salto"></div>')
            continue
        if tipo == "seccion":
            num = re.match(r"(\S+)\s*·\s*", el["texto"])
            grupo = {"tipo": "seccion", "num": f'<p class="num">{html.escape(num.group(1))}</p>' if num else "",
                     "notas": list(el["notas"]), "piezas": [_en_linea(el["texto"][num.end():] if num else el["texto"])]}
            cerrar()
            grupo = None
            continue
        if grupo is None:
            grupo = {"tipo": "escena" if tipo == "escena" else "bloque",
                     "num": f'<p class="num">{_numero(el["numero"])}</p>' if tipo == "escena" else "",
                     "notas": [], "piezas": []}
        grupo["notas"] += el["notas"]
        grupo["piezas"].append(_pieza(el))
    cerrar()
    return "\n".join(filas)


def documento(ruta: Path, salida: Path | None = None) -> Path:
    ruta = Path(ruta).resolve()
    portada, elementos = leer(ruta.read_text(encoding="utf-8"))
    meta = {"tipo": "guion", "codigo": ruta.stem, "fecha": portada.get("draft date") or date.today().isoformat()}
    ctx = maqueta._comun(meta) | {
        "titulo": portada.get("credit") or portada.get("title") or ruta.stem,
        "ficha": [(e, portada[k]) for e, k in ETIQUETAS if portada.get(k)],
        "notas": _en_linea(portada.get("notes", "")),
        "cuerpo": a_html(elementos),
        "origen": str(ruta.relative_to(rutas.RAIZ)) if ruta.is_relative_to(rutas.RAIZ) else ruta.name,
    }
    rutas.TEMPORAL.mkdir(parents=True, exist_ok=True)
    html_ruta = rutas.TEMPORAL / f"{ruta.stem}.html"
    html_ruta.write_text(maqueta._entorno().get_template("guion.html").render(**ctx), encoding="utf-8")
    salida = Path(salida) if salida else rutas.SALIDAS / f"{ruta.stem}.pdf"
    salida.parent.mkdir(parents=True, exist_ok=True)
    maqueta.imprimir(html_ruta, pdf=salida)
    return salida
