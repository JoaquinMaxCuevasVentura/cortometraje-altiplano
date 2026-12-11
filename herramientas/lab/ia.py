"""Internet Archive: metadatos, manifiesto IIIF, OCR con coordenadas y recortes.

Puntos de acceso usados (todos públicos y documentados):
  https://archive.org/metadata/{id}                      metadatos y lista de archivos
  https://iiif.archive.org/iiif/3/{id}/manifest.json     lienzos IIIF (uno por hoja visible)
  https://archive.org/download/{id}/{id}_djvu.xml        OCR con coordenadas por palabra
  https://archive.org/download/{id}/{id}_page_numbers.json  páginas impresas detectadas
  {servicio IIIF}/{región}/{tamaño}/0/default.jpg        imagen o recorte hecho en el servidor

Convención de numeración (la misma del informe 32 del repositorio Altiplano):
  n      índice del lienzo en archive.org, desde 0 (aparece en la URL /page/n{n})
  hoja   posición en el lector, desde 1 (hoja = n + 1)
  página número impreso visible en la hoja; se lee en la imagen, no se supone
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from . import red, rutas

BASE = "https://archive.org"


def metadatos(identificador: str, cache: Path, *, forzar: bool = False) -> dict:
    return red.json_en_cache(f"{BASE}/metadata/{identificador}", cache / "metadatos.json", forzar=forzar)


def restringido(meta: dict) -> bool:
    m = meta.get("metadata", {})
    colecciones = m.get("collection") or []
    if isinstance(colecciones, str):
        colecciones = [colecciones]
    return str(m.get("access-restricted-item", "")).lower() == "true" or bool(
        {"inlibrary", "printdisabled", "lendinglibrary"} & set(colecciones)
    )


def lienzos(identificador: str, cache: Path) -> list[dict]:
    """Un registro por hoja visible en el lector, en orden."""
    destino = cache / "lienzos.json"
    if destino.exists():
        return json.loads(destino.read_text(encoding="utf-8"))
    man = red.json_en_cache(f"https://iiif.archive.org/iiif/3/{identificador}/manifest.json", cache / "manifiesto.json")
    salida = []
    for n, lienzo in enumerate(man.get("items", [])):
        cuerpo = lienzo["items"][0]["items"][0]["body"]
        servicio = cuerpo["service"][0]["id"]
        m = re.search(r"_(\d{4,})\.(?:jp2|tif|tiff|jpg)$", unquote(servicio))  # los escaneos de Google traen TIFF
        etiqueta = lienzo.get("label", {})
        salida.append({
            "n": n,
            "hoja": n + 1,
            "archivo_hoja": m.group(1) if m else None,
            "ancho": lienzo.get("width"),
            "alto": lienzo.get("height"),
            "etiqueta": (etiqueta.get("none") or [""])[0] if isinstance(etiqueta, dict) else str(etiqueta),
            "servicio": servicio,
        })
    destino.write_text(json.dumps(salida, ensure_ascii=False), encoding="utf-8")
    return salida


def paginas_impresas(identificador: str, cache: Path) -> tuple[dict[int, str], int | None]:
    """Devuelve {n: página impresa} y la confianza global que declara archive.org.
    Si la confianza es baja, estas páginas no se usan para citar."""
    meta = metadatos(identificador, cache)
    nombres = {f["name"] for f in meta.get("files", [])}
    nombre = f"{identificador}_page_numbers.json"
    if nombre not in nombres:
        return {}, None
    datos = red.json_en_cache(f"{BASE}/download/{identificador}/{nombre}", cache / "page_numbers.json")
    por_archivo = {l["archivo_hoja"]: l["n"] for l in lienzos(identificador, cache) if l["archivo_hoja"]}
    salida = {}
    for p in datos.get("pages", []):
        if p.get("pageNumber"):
            n = por_archivo.get(f"{int(p['leafNum']):04d}")
            if n is not None:
                salida[n] = str(p["pageNumber"])
    return salida, datos.get("confidence")


def _archivo_ocr(meta: dict, identificador: str) -> tuple[str, str] | None:
    nombres = [f["name"] for f in meta.get("files", [])]
    for sufijo, clase in (("_djvu.xml", "djvu"), ("_hocr.html", "hocr")):
        candidatos = [n for n in nombres if n.endswith(sufijo)]
        if candidatos:
            preferido = f"{identificador}{sufijo}"
            return (preferido if preferido in candidatos else candidatos[0]), clase
    return None


def construir_indice(identificador: str, cache: Path, *, forzar: bool = False) -> Path:
    """Descarga el OCR con coordenadas y escribe indice.jsonl: una línea por hoja,
    con sus palabras en coordenadas del lienzo IIIF."""
    destino = cache / "indice.jsonl"
    if destino.exists() and not forzar:
        return destino
    meta = metadatos(identificador, cache)
    if restringido(meta):
        raise PermissionError("Ítem de préstamo restringido: no se descarga su texto. Usa el modo local.")
    archivo = _archivo_ocr(meta, identificador)
    if archivo is None:
        raise SystemExit("El ítem no tiene OCR con coordenadas (djvu.xml ni hocr.html).")
    nombre, clase = archivo
    crudo = red.a_archivo(f"{BASE}/download/{identificador}/{nombre}", cache / nombre)
    hojas = lienzos(identificador, cache)
    por_archivo = {l["archivo_hoja"]: l for l in hojas if l["archivo_hoja"]}
    escritas = omitidas = 0
    with open(destino, "w", encoding="utf-8") as salida:
        if clase == "djvu":
            for evento, elem in ET.iterparse(crudo, events=("end",)):
                if elem.tag != "OBJECT":
                    continue
                m = re.search(r"_(\d{4,})\.djvu$", elem.get("usemap", ""))
                lienzo = por_archivo.get(m.group(1)) if m else None
                if lienzo is None:
                    omitidas += 1
                    elem.clear()
                    continue
                ancho_o, alto_o = int(elem.get("width", 0) or 0), int(elem.get("height", 0) or 0)
                ex = (lienzo["ancho"] / ancho_o) if ancho_o else 1.0
                ey = (lienzo["alto"] / alto_o) if alto_o else 1.0
                palabras = []
                for w in elem.iter("WORD"):
                    c = [int(float(v)) for v in (w.get("coords") or "0,0,0,0").split(",")[:4]]
                    izq, abajo, der, arriba = c
                    texto = (w.text or "").strip()
                    if texto:
                        palabras.append([texto, round(izq * ex), round(arriba * ey), round(der * ex), round(abajo * ey)])
                registro = {k: lienzo[k] for k in ("n", "hoja", "archivo_hoja", "ancho", "alto")}
                registro["palabras"] = palabras
                salida.write(json.dumps(registro, ensure_ascii=False) + "\n")
                escritas += 1
                elem.clear()
        else:
            escritas, omitidas = _indice_desde_hocr(crudo, hojas, salida)
    (cache / "indice_info.json").write_text(json.dumps({
        "ocr": nombre, "clase": clase, "hojas_indexadas": escritas,
        "objetos_sin_lienzo": omitidas, "lienzos": len(hojas),
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    return destino


def _indice_desde_hocr(crudo: Path, hojas: list[dict], salida) -> tuple[int, int]:
    """Plan B, solo si el número de páginas del hOCR coincide con el de lienzos."""
    from lxml import etree
    paginas = []
    for _, elem in etree.iterparse(str(crudo), events=("end",), html=True, tag="div"):
        if "ocr_page" in (elem.get("class") or ""):
            caja = re.search(r"bbox (\d+) (\d+) (\d+) (\d+)", elem.get("title", ""))
            palabras = []
            for sp in elem.iter("span"):
                if "ocrx_word" in (sp.get("class") or ""):
                    b = re.search(r"bbox (\d+) (\d+) (\d+) (\d+)", sp.get("title", ""))
                    t = "".join(sp.itertext()).strip()
                    if b and t:
                        palabras.append([t, *map(int, b.groups())])
            paginas.append((caja, palabras))
            elem.clear()
    if len(paginas) != len(hojas):
        raise SystemExit(
            f"El hOCR tiene {len(paginas)} páginas y el lector {len(hojas)} hojas: "
            "no se pueden alinear sin riesgo. Queda como duda; no se indexa."
        )
    for lienzo, (caja, palabras) in zip(hojas, paginas):
        registro = {k: lienzo[k] for k in ("n", "hoja", "archivo_hoja", "ancho", "alto")}
        registro["palabras"] = palabras
        salida.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return len(paginas), 0


def url_lector(identificador: str, n: int, consulta: str | None = None) -> str:
    url = f"{BASE}/details/{identificador}/page/n{n}/mode/1up"
    return url + (f"?q={consulta}" if consulta else "")


def url_imagen(servicio: str, region: str = "full", ancho: int | None = None) -> str:
    tam = f"{ancho}," if ancho else "max"
    return f"{servicio}/{region}/{tam}/0/default.jpg"


def ficha_desde_metadatos(identificador: str, cache: Path) -> tuple[dict, list[str]]:
    """Datos de la ficha y dudas detectadas sin interpretar nada."""
    meta = metadatos(identificador, cache)
    m = meta.get("metadata", {})
    archivos = [f["name"] for f in meta.get("files", [])]
    dudas = []

    def uno(v):
        return "; ".join(v) if isinstance(v, list) else (str(v) if v is not None else "")

    fecha, anio = uno(m.get("date")), uno(m.get("year"))
    if fecha and anio and fecha[:4] != anio[:4]:
        dudas.append(f"Los metadatos dan dos fechas: date = {fecha}, year = {anio}. Leer la portada antes de fecharla.")
    derechos = uno(m.get("possible-copyright-status")) or uno(m.get("rights")) or uno(m.get("licenseurl"))
    if not derechos:
        dudas.append("archive.org no declara su situación de derechos: comprobar el dominio público por la fecha y el autor.")
    acceso = "restringido (préstamo)" if restringido(meta) else "abierto"
    if acceso != "abierto":
        dudas.append("Préstamo restringido: no se descargan texto ni imágenes; se trabaja con notas o capturas propias.")
    hojas = []
    if acceso == "abierto":
        try:
            hojas = lienzos(identificador, cache)
        except Exception as e:  # el manifiesto puede faltar en ítems raros
            dudas.append(f"Sin manifiesto IIIF ({type(e).__name__}).")
    imagecount = m.get("imagecount")
    if hojas and imagecount and int(imagecount) != len(hojas):
        dudas.append(f"El escaneo tiene {imagecount} imágenes y el lector muestra {len(hojas)} hojas: "
                     "algunas (cartas de color, guardas) quedan fuera de la numeración por hoja.")
    confianza = None
    if acceso == "abierto" and any(a.endswith("_page_numbers.json") for a in archivos):
        _, confianza = paginas_impresas(identificador, cache)
    if confianza is None or (isinstance(confianza, (int, float)) and confianza < 50):
        dudas.append("Páginas impresas no detectadas con fiabilidad (confianza "
                     f"{confianza if confianza is not None else 'no declarada'}): la página se lee en la imagen.")
    ocr = _archivo_ocr(meta, identificador)
    datos = {
        "titulo": uno(m.get("title")),
        "autor": uno(m.get("creator")),
        "fecha_impresa": fecha or anio,
        "editorial": uno(m.get("publisher")),
        "identificador": identificador,
        "url": f"{BASE}/details/{identificador}",
        "aporta": uno(m.get("contributor")),
        "coleccion": uno(m.get("collection")),
        "derechos_ia": derechos or "no declarados",
        "acceso": acceso,
        "hojas_en_lector": len(hojas) or None,
        "ocr": ocr[0] if ocr else "sin OCR con coordenadas",
        "confianza_paginas": confianza,
    }
    return datos, dudas


def ruta_cache(codigo: str) -> Path:
    return rutas.cache_de(codigo)
