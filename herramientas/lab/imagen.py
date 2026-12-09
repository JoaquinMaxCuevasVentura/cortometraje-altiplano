"""Páginas y recortes. Cada captura guarda su imagen y una ficha lateral .json
con la procedencia completa: fuente, identificador, hoja, página, región, URL
que reproduce el recorte, para qué prueba se hizo, fecha y huella sha256.

El recorte nunca se retoca (ni contraste ni tono): es un documento.
"""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from . import VERSION, fichas, ia, iiif, local, red, rutas


def _version_repo() -> str:
    try:
        r = subprocess.run(["git", "-C", str(rutas.RAIZ), "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True)
        return r.stdout.strip() or "sin commit"
    except OSError:
        return "sin git"


def region_alrededor(caja, ancho_hoja, alto_hoja, margen=60, ancho_completo=False):
    x0, y0, x1, y1 = caja
    if ancho_completo:
        x0, x1 = 0, ancho_hoja
    x0, y0 = max(0, int(x0 - margen)), max(0, int(y0 - margen))
    x1, y1 = min(int(ancho_hoja), int(x1 + margen)), min(int(alto_hoja), int(y1 + margen))
    return [x0, y0, x1 - x0, y1 - y0]


def hoja_del_indice(codigo: str, n: int) -> dict:
    indice = rutas.cache_de(codigo) / "indice.jsonl"
    if indice.exists():
        with open(indice, encoding="utf-8") as f:
            for linea in f:
                h = json.loads(linea)
                if h["n"] == n:
                    return h
    return {}


def pagina(codigo: str, n: int, ancho: int | None = 1200) -> Path:
    """Imagen de una hoja completa en la caché (no entra en git)."""
    _, meta, _ = fichas.ficha_de_fuente(codigo)
    cache = rutas.cache_de(codigo)
    if meta.get("origen") == "ia":
        hojas = ia.lienzos(meta["identificador"], cache)
        destino = cache / "paginas" / f"n{n:04d}_w{ancho or 'max'}.jpg"
        return red.a_archivo(ia.url_imagen(hojas[n]["servicio"], "full", ancho), destino)
    if meta.get("origen") == "iiif":
        hojas = iiif.lienzos(meta["manifiesto"], cache)
        destino = cache / "paginas" / f"n{n:04d}_w{ancho or 'max'}.jpg"
        return red.a_archivo(iiif.url_imagen(hojas[n], "full", ancho), destino)
    png, _ = local.imagen_de_hoja(cache, n)
    return png


def capturar(codigo: str, n: int, region: list[int] | None, *, para: str, nota: str = "",
             dudas: list[str] | None = None, ancho: int | None = 1600, pagina_leida: str | None = None,
             unidad_indice: str = "px") -> Path:
    fichas.exigir_tres_preguntas(para)
    _, meta, _ = fichas.ficha_de_fuente(codigo)
    cache = rutas.cache_de(codigo)
    nuevo = fichas.siguiente_codigo("C")
    nombre = f"{nuevo}_{codigo}_h{n + 1:04d}"
    rutas.CAPTURAS.mkdir(exist_ok=True)
    destino = rutas.CAPTURAS / f"{nombre}.jpg"
    ficha = {
        "codigo": nuevo, "tipo": "captura", "fuente": codigo,
        "titulo_fuente": meta.get("titulo"), "para": para,
        "n": n, "hoja": n + 1,
        "pagina_impresa": pagina_leida,
        "pagina_estado": "leída en la imagen" if pagina_leida else "sin leer",
    }
    if meta.get("origen") == "ia":
        hojas = ia.lienzos(meta["identificador"], cache)
        lienzo = hojas[n]
        reg = "full" if region is None else ",".join(str(int(v)) for v in region)
        url = ia.url_imagen(lienzo["servicio"], reg, ancho)
        red.a_archivo(url, destino, forzar=True)
        automaticas, confianza = ia.paginas_impresas(meta["identificador"], cache)
        ficha.update({
            "identificador": meta["identificador"],
            "region": {"x": region[0], "y": region[1], "ancho": region[2], "alto": region[3],
                       "unidad": "px del lienzo IIIF", "lienzo": [lienzo["ancho"], lienzo["alto"]]} if region else "hoja completa",
            "url_recorte": url,
            "url_lector": ia.url_lector(meta["identificador"], n),
            "pagina_automatica": automaticas.get(n),
            "confianza_paginas_ia": confianza,
        })
    elif meta.get("origen") == "iiif":
        lienzo = iiif.lienzos(meta["manifiesto"], cache)[n]
        reg = "full" if region is None else ",".join(str(int(v)) for v in region)
        url = iiif.url_imagen(lienzo, reg, ancho)
        red.a_archivo(url, destino, forzar=True)
        ficha.update({
            "identificador": lienzo["lienzo"],
            "manifiesto": lienzo["manifiesto"],
            "parte": lienzo["parte"], "orden_en_parte": lienzo["orden_en_parte"],
            "region": {"x": region[0], "y": region[1], "ancho": region[2], "alto": region[3],
                       "unidad": "px del lienzo IIIF", "lienzo": [lienzo["ancho"], lienzo["alto"]]} if region else "hoja completa",
            "url_recorte": url,
            "url_lector": iiif.url_visor(lienzo),
        })
    else:
        imagen, escala = local.imagen_de_hoja(cache, n)
        with Image.open(imagen) as im:
            if region:
                x, y, w, h = (int(v * escala) for v in region) if unidad_indice == "pt" else region
                im = im.crop((x, y, x + w, y + h))
            if ancho and im.width > ancho:
                im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
            im.convert("RGB").save(destino, quality=90)
        ppp = round(escala * 72) if escala != 1.0 else None  # PDF dibujado con pdftoppm; None si son imágenes
        ficha.update({
            "origen": meta.get("origen"),
            "original": meta.get("original_sha256"),
            "url_fuente": meta.get("url"),
            "region": {"x": region[0], "y": region[1], "ancho": region[2], "alto": region[3],
                       "unidad": unidad_indice, "ppp_de_render": ppp} if region else "hoja completa",
            "ppp_de_render": ppp,
        })
    with Image.open(destino) as im:
        ficha["pixeles"] = list(im.size)
    ficha.update({
        "sha256": local.sha256(destino),
        "nota": nota,
        "dudas": dudas or [],
        "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "herramienta": f"lab {VERSION} (commit {_version_repo()})",
    })
    destino.with_suffix(".json").write_text(json.dumps(ficha, ensure_ascii=False, indent=1), encoding="utf-8")
    return destino
