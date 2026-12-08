"""Fichas: documentos Markdown con propiedades YAML, y sus códigos.

Un código es un prefijo y un número: F-001 (fuente), C-0001 (captura),
O-001 (operación), P-001 (prueba), D-001 (decisión), L-001 (lámina).
El archivo o la carpeta de cada documento empieza por su código.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import date
from pathlib import Path

import yaml

from . import rutas

PATRON_CODIGO = re.compile(r"^([FCOPDL])-(\d{3,4})(?=_|\.|$)")


class FaltaPregunta(Exception):
    """El documento no respondió antes las tres preguntas del método."""


def leer(ruta: Path) -> tuple[dict, str]:
    texto = Path(ruta).read_text(encoding="utf-8")
    if texto.startswith("---\n"):
        fin = texto.find("\n---\n", 4)
        if fin != -1:
            meta = yaml.safe_load(texto[4:fin]) or {}
            return meta, texto[fin + 5:]
    return {}, texto


def escribir(ruta: Path, meta: dict, cuerpo: str) -> None:
    cabeza = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000).strip()
    Path(ruta).write_text(f"---\n{cabeza}\n---\n{cuerpo.lstrip()}", encoding="utf-8")


def slug(texto: str, largo: int = 40) -> str:
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c)).lower()
    texto = re.sub(r"[^a-z0-9]+", "_", texto).strip("_")
    return texto[:largo].rstrip("_") or "sin_titulo"


def _todos_los_codigos() -> dict[str, Path]:
    """Recorre las carpetas del laboratorio y devuelve código -> ruta."""
    hallados: dict[str, Path] = {}
    for _, carpeta, _ in rutas.TIPOS.values():
        if not carpeta.exists():
            continue
        for ruta in carpeta.iterdir():
            if ruta.name.startswith("_"):
                continue
            m = PATRON_CODIGO.match(ruta.name)
            if m:
                hallados.setdefault(f"{m.group(1)}-{m.group(2)}", ruta)
    return hallados


def siguiente_codigo(prefijo: str) -> str:
    cifras = rutas.TIPOS[prefijo][2]
    usados = [int(c.split("-")[1]) for c in _todos_los_codigos() if c.startswith(prefijo + "-")]
    return f"{prefijo}-{(max(usados) + 1 if usados else 1):0{cifras}d}"


def ruta_de(codigo: str) -> Path | None:
    """Ruta del documento principal de un código (la ficha .md)."""
    ruta = _todos_los_codigos().get(codigo)
    if ruta is None:
        return None
    if ruta.is_dir():
        for nombre in ("protocolo.md", "LEEME.md", "ficha.md"):
            if (ruta / nombre).exists():
                return ruta / nombre
        return None
    if ruta.suffix == ".json" or ruta.suffix == ".md":
        return ruta
    lateral = ruta.with_suffix(".json")
    return lateral if lateral.exists() else ruta


def ficha_de_fuente(codigo: str) -> tuple[Path, dict, str]:
    ruta = ruta_de(codigo)
    if ruta is None or not codigo.startswith("F-"):
        raise SystemExit(f"No encuentro la fuente {codigo} en fuentes/.")
    meta, cuerpo = leer(ruta)
    return ruta, meta, cuerpo


def exigir_tres_preguntas(codigo: str) -> dict:
    """Toda extracción visual, lámina o atlas cuelga de un documento que ya
    respondió qué dificultad resuelve, qué decisión permite y qué la refutaría."""
    ruta = ruta_de(codigo)
    if ruta is None or ruta.suffix != ".md":
        raise FaltaPregunta(
            f"No existe el documento {codigo}. Antes de extraer, escribe su protocolo "
            "con dificultad, decision y refutacion."
        )
    meta, _ = leer(ruta)
    faltan = [c for c in ("dificultad", "decision", "refutacion") if not str(meta.get(c) or "").strip()]
    if faltan:
        raise FaltaPregunta(f"{codigo} ({ruta.relative_to(rutas.RAIZ)}) no responde: {', '.join(faltan)}.")
    return meta


def cabecera(meta: dict) -> str:
    """La franja de cabecera: año · proyecto · tipo · código."""
    anio = str(meta.get("fecha", date.today().isoformat()))[:4]
    tipo = str(meta.get("tipo", "")).capitalize()
    return f"{anio} · {rutas.PROYECTO} · {tipo} · {meta.get('codigo', '')}"
