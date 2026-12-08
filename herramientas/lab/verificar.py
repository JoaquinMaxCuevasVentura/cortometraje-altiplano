"""Comprueba la integridad del laboratorio antes de cada commit.

- Cada documento tiene propiedades: codigo, tipo, titulo, fecha y estado.
- Pruebas, operaciones, láminas y herramientas responden antes las tres preguntas.
- Los códigos no se repiten y el nombre del archivo empieza por su código.
- Cada captura tiene su ficha lateral con fuente, hoja, URL o huella, y «para».
- Ningún archivo versionable supera el tope de tamaño; la caché no entra en git.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from . import fichas, rutas

TOPE_MB = 3.0
CARPETAS_MD = [rutas.FUENTES, rutas.OPERACIONES, rutas.PRUEBAS, rutas.DECISIONES, rutas.BITACORA]
OBLIGATORIAS = ("codigo", "tipo", "titulo", "fecha", "estado")


def _md_de(carpeta: Path):
    for md in sorted(carpeta.rglob("*.md")):
        if "_cache" in md.parts or md.name.startswith("_") or md.name in ("LEEME.md", "indice.md", "candidatas.md"):
            continue
        yield md


def verificar() -> tuple[list[str], list[str], dict]:
    errores, avisos = [], []
    vistos: dict[str, Path] = {}
    cifras = {"documentos": 0, "fuentes": 0, "capturas": 0, "pruebas": 0, "laminas": 0, "dudas abiertas": 0}

    for carpeta in CARPETAS_MD:
        for md in _md_de(carpeta):
            rel = md.relative_to(rutas.RAIZ)
            meta, _ = fichas.leer(md)
            if not meta:
                errores.append(f"{rel}: sin propiedades YAML al inicio.")
                continue
            cifras["documentos"] += 1
            faltan = [c for c in OBLIGATORIAS if not meta.get(c)]
            if faltan:
                errores.append(f"{rel}: faltan {', '.join(faltan)}.")
            tipo = str(meta.get("tipo", "")).lower()
            if tipo in rutas.CON_TRES_PREGUNTAS:
                sin = [c for c in ("dificultad", "decision", "refutacion") if not str(meta.get(c) or "").strip()]
                if sin:
                    errores.append(f"{rel}: es {tipo} y no responde {', '.join(sin)}.")
            codigo = meta.get("codigo")
            if codigo and tipo != "bitácora" and tipo != "bitacora":
                nombre = md.parent.name if md.name == "protocolo.md" else md.name
                if not nombre.startswith(f"{codigo}_") and md.name not in ("resultado.md",):
                    errores.append(f"{rel}: el nombre no empieza por su código {codigo}.")
                if md.name != "resultado.md":
                    if codigo in vistos and vistos[codigo] != md:
                        errores.append(f"{rel}: código {codigo} repetido (también en {vistos[codigo].relative_to(rutas.RAIZ)}).")
                    vistos[codigo] = md
            cifras["fuentes"] += tipo == "fuente"
            cifras["pruebas"] += tipo == "prueba" and md.name == "protocolo.md"
            cifras["dudas abiertas"] += len(meta.get("dudas") or [])

    for lateral in sorted(rutas.CAPTURAS.glob("C-*.json")):
        rel = lateral.relative_to(rutas.RAIZ)
        cifras["capturas"] += 1
        datos = json.loads(lateral.read_text(encoding="utf-8"))
        for campo in ("codigo", "fuente", "hoja", "para", "sha256"):
            if datos.get(campo) in (None, ""):
                errores.append(f"{rel}: falta {campo}.")
        if not (datos.get("url_recorte") or datos.get("original") or datos.get("url_fuente")):
            errores.append(f"{rel}: sin URL ni huella del original: no se puede reproducir.")
        if not lateral.with_suffix(".jpg").exists():
            errores.append(f"{rel}: falta la imagen {lateral.with_suffix('.jpg').name}.")
        if datos.get("para") and fichas.ruta_de(datos["para"]) is None:
            errores.append(f"{rel}: «para» apunta a {datos['para']}, que no existe.")
        if datos.get("pagina_estado") == "sin leer":
            avisos.append(f"{rel}: página impresa sin leer en la imagen; no citar hasta leerla.")
    for imagen in sorted(rutas.CAPTURAS.glob("C-*.jpg")):
        if not imagen.with_suffix(".json").exists():
            errores.append(f"{imagen.relative_to(rutas.RAIZ)}: imagen sin ficha lateral.")

    for registro in sorted(rutas.SALIDAS.glob("L-*.json")):
        cifras["laminas"] += 1
        datos = json.loads(registro.read_text(encoding="utf-8"))
        if not datos.get("para"):
            errores.append(f"{registro.relative_to(rutas.RAIZ)}: lámina sin «para».")

    r = subprocess.run(["git", "-C", str(rutas.RAIZ), "ls-files", "--cached", "--others", "--exclude-standard"],
                       capture_output=True, text=True)
    for nombre in r.stdout.split():
        ruta = rutas.RAIZ / nombre
        if "_cache/" in nombre or "__pycache__" in nombre or nombre.startswith("salidas/_tmp/"):
            errores.append(f"{nombre}: archivo de paso que no debe versionarse.")
        elif ruta.exists() and ruta.stat().st_size > TOPE_MB * 2**20 and not nombre.startswith("diseno/tipos/"):
            errores.append(f"{nombre}: pesa {ruta.stat().st_size / 2**20:.1f} MB (tope {TOPE_MB} MB).")
    return errores, avisos, cifras
