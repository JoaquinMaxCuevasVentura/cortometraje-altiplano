"""IIIF genérico: cualquier repositorio que publique manifiestos IIIF (Presentation 2 o 3).

Lo pidió la pregunta de Churata (P-004): el Boletín Titikaka está en el IAI de Berlín,
que sirve IIIF 2 y OCR en ALTO, no en archive.org (D-005).

Qué hace:
  - lee un manifiesto o una colección de manifiestos (por ejemplo, los números de una revista)
    y la convierte en una sola serie de hojas, numeradas desde 1;
  - pide imágenes y recortes al servicio IIIF Image (2 o 3) del repositorio;
  - si el repositorio enlaza ALTO por lienzo, construye el índice de palabras con sus cajas,
    en el mismo formato que el de archive.org, para que ./lab buscar funcione igual.

Convención de numeración, la misma de todo el laboratorio:
  n      índice desde 0 en la serie completa
  hoja   posición en la serie, desde 1 (hoja = n + 1)
  página número impreso; se lee en la imagen
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from . import red


def _texto(valor) -> str:
    """Una etiqueta IIIF (cadena, lista o mapa de idiomas) como texto simple."""
    if valor is None:
        return ""
    if isinstance(valor, str):
        return valor
    if isinstance(valor, list):
        partes = [_texto(v) for v in valor]
        es = [_texto(v) for v in valor if isinstance(v, dict) and v.get("@language") in ("es", "none")]
        return (es or partes or [""])[0]
    if isinstance(valor, dict):
        if "@value" in valor:
            return str(valor["@value"])
        for idioma in ("es", "none", "en"):
            if idioma in valor:
                return _texto(valor[idioma])
        return _texto(next(iter(valor.values()), ""))
    return str(valor)


def _id(obj) -> str:
    return obj.get("id") or obj.get("@id") or ""


def _tipo(obj) -> str:
    return str(obj.get("type") or obj.get("@type") or "")


def manifiesto(url: str, cache: Path) -> dict:
    return red.json_en_cache(url, cache / "manifiesto.json")


def _hijos(man: dict) -> list[dict]:
    """Manifiestos hijos de una colección (v2: members o manifests; v3: items de tipo Manifest)."""
    if "Collection" not in _tipo(man):
        return []
    hijos = man.get("members") or man.get("manifests") or man.get("items") or []
    return [h for h in hijos if "Manifest" in _tipo(h)]


def _lienzos_de(man: dict) -> list[dict]:
    if man.get("sequences"):
        return man["sequences"][0].get("canvases", [])
    return [i for i in man.get("items", []) if "Canvas" in _tipo(i)]


def _servicio(lienzo: dict) -> tuple[str, int]:
    """URL base del servicio IIIF Image del lienzo y su versión (2 o 3)."""
    if lienzo.get("images"):  # Presentation 2
        servicio = lienzo["images"][0]["resource"].get("service", {})
        servicio = servicio[0] if isinstance(servicio, list) else servicio
    else:  # Presentation 3
        cuerpo = lienzo["items"][0]["items"][0]["body"]
        servicio = cuerpo.get("service", [{}])
        servicio = servicio[0] if isinstance(servicio, list) else servicio
    contexto = str(servicio.get("@context") or servicio.get("type") or "")
    version = 3 if ("image/3" in contexto or "ImageService3" in contexto) else 2
    return _id(servicio).rstrip("/"), version


def _enlaces(lienzo: dict) -> dict:
    """Enlaces útiles del lienzo: ALTO, texto plano y visor HTML."""
    salida = {}
    for r in (lienzo.get("rendering") or []) + (lienzo.get("seeAlso") or []):
        if not isinstance(r, dict):
            continue
        etiqueta, formato = _texto(r.get("label")).lower(), str(r.get("format", ""))
        if "alto" in etiqueta or "alto" in str(r.get("profile", "")).lower():
            salida["url_alto"] = _id(r)
        elif formato == "text/plain":
            salida["url_texto"] = _id(r)
        elif formato == "text/html":
            salida["url_visor"] = _id(r)
    return salida


def lienzos(url: str, cache: Path) -> list[dict]:
    """Un registro por lienzo, en orden, a lo largo de toda la colección."""
    destino = cache / "lienzos.json"
    if destino.exists():
        return json.loads(destino.read_text(encoding="utf-8"))
    raiz = manifiesto(url, cache)
    partes = _hijos(raiz)
    if partes:
        mans = [(_texto(p.get("label")), red.json_en_cache(_id(p), cache / "partes" / f"{i:03d}.json"))
                for i, p in enumerate(partes)]
    else:
        mans = [(_texto(raiz.get("label")), raiz)]
    salida, n = [], 0
    for parte, man in mans:
        for orden, lienzo in enumerate(_lienzos_de(man), 1):
            servicio, version = _servicio(lienzo)
            salida.append({
                "n": n, "hoja": n + 1, "archivo_hoja": f"{parte} · {orden}",
                "parte": parte, "orden_en_parte": orden, "manifiesto": _id(man),
                "lienzo": _id(lienzo), "etiqueta": _texto(lienzo.get("label")).strip(),
                "ancho": lienzo.get("width"), "alto": lienzo.get("height"),
                "servicio": servicio, "version_imagen": version, **_enlaces(lienzo),
            })
            n += 1
    destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
    return salida


def url_imagen(lienzo: dict, region: str = "full", ancho: int | None = None) -> str:
    if ancho:
        tam = f"{ancho},"
    else:
        tam = "max" if lienzo.get("version_imagen") == 3 else "full"
    return f"{lienzo['servicio']}/{region}/{tam}/0/default.jpg"


def url_visor(lienzo: dict) -> str:
    return lienzo.get("url_visor") or lienzo.get("manifiesto") or ""


def construir_indice(url: str, cache: Path, *, forzar: bool = False) -> Path:
    """indice.jsonl desde el ALTO de cada lienzo, en coordenadas del lienzo."""
    destino = cache / "indice.jsonl"
    if destino.exists() and not forzar:
        return destino
    hojas = lienzos(url, cache)
    con_alto = [h for h in hojas if h.get("url_alto")]
    if not con_alto:
        raise SystemExit("El repositorio no enlaza ALTO en sus lienzos: sin índice de texto. Se lee en la imagen.")
    escritas = 0
    with open(destino, "w", encoding="utf-8") as salida:
        for h in hojas:
            palabras = []
            if h.get("url_alto"):
                crudo = red.a_archivo(h["url_alto"], cache / "alto" / f"n{h['n']:04d}.xml")
                palabras = _palabras_alto(crudo, h["ancho"], h["alto"])
                escritas += 1
            registro = {k: h[k] for k in ("n", "hoja", "archivo_hoja", "ancho", "alto")}
            registro["palabras"] = palabras
            salida.write(json.dumps(registro, ensure_ascii=False) + "\n")
    (cache / "indice_info.json").write_text(json.dumps({
        "ocr": "ALTO por lienzo", "clase": "alto", "hojas_indexadas": escritas,
        "objetos_sin_lienzo": 0, "lienzos": len(hojas),
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    return destino


def _palabras_alto(ruta: Path, ancho: int, alto: int) -> list[list]:
    arbol = ET.parse(ruta)
    pagina = next((e for e in arbol.iter() if e.tag.endswith("Page")), None)
    ex = ey = 1.0
    if pagina is not None and pagina.get("WIDTH") and pagina.get("HEIGHT"):
        ex, ey = ancho / float(pagina.get("WIDTH")), alto / float(pagina.get("HEIGHT"))
    palabras = []
    for e in arbol.iter():
        if not e.tag.endswith("String"):
            continue
        texto = (e.get("CONTENT") or "").strip()
        if not texto:
            continue
        x, y = float(e.get("HPOS", 0)), float(e.get("VPOS", 0))
        w, h = float(e.get("WIDTH", 0)), float(e.get("HEIGHT", 0))
        palabras.append([texto, round(x * ex), round(y * ey), round((x + w) * ex), round((y + h) * ey)])
    return palabras


def ficha_desde_manifiesto(url: str, cache: Path) -> tuple[dict, list[str]]:
    raiz = manifiesto(url, cache)
    hojas = lienzos(url, cache)
    metadatos = {}
    for m in raiz.get("metadata", []):
        metadatos[_texto(m.get("label"))] = _texto(m.get("value"))
    derechos = raiz.get("rights") or raiz.get("license") or _texto(raiz.get("requiredStatement", {}).get("value")) \
        or _texto(raiz.get("attribution"))
    partes = sorted({h["parte"] for h in hojas}, key=lambda p: [h["parte"] for h in hojas].index(p))
    datos = {
        "titulo": _texto(raiz.get("label")).strip(),
        "manifiesto": url,
        "repositorio": re.sub(r"^https?://([^/]+)/.*$", r"\1", url),
        "partes": len(partes),
        "hojas_en_lector": len(hojas),
        "derechos_repositorio": derechos or "no declarados en el manifiesto",
        "con_alto": sum(1 for h in hojas if h.get("url_alto")),
    }
    for clave in ("Persistente URL", "Persistent Uniform Resource Locator", "Untertitel", "Sub title"):
        if clave in metadatos:
            datos["url_persistente" if "URL" in clave or "Locator" in clave else "subtitulo"] = metadatos[clave]
    dudas = []
    if not derechos:
        dudas.append("El manifiesto no declara derechos ni licencia: comprobarlos en el sitio del repositorio.")
    if len(partes) > 1:
        dudas.append(f"Colección de {len(partes)} manifiestos, numerados en una sola serie de hojas; "
                     "la parte y el orden dentro de ella quedan en cada lienzo.")
    if datos["con_alto"] < len(hojas):
        dudas.append(f"Solo {datos['con_alto']} de {len(hojas)} lienzos enlazan ALTO.")
    dudas.append("El OCR del repositorio sirve para encontrar, no para citar: todo se lee en la imagen.")
    return datos, dudas
