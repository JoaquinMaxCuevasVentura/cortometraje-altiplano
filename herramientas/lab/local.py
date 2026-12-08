"""Modo local: un PDF descargado (Monoskop, archivo abierto) o una carpeta de
capturas propias (por ejemplo, fotos de un libro en préstamo, dentro de sus
condiciones). Los originales viven en fuentes/_cache/<código>/, fuera de git.

Mismas convenciones que en Internet Archive: n desde 0, hoja = n + 1.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image

EXT_IMAGEN = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for trozo in iter(lambda: f.read(1 << 20), b""):
            h.update(trozo)
    return h.hexdigest()


def copiar_original(origen: Path, cache: Path) -> Path:
    origen = Path(origen).expanduser().resolve()
    if origen.is_dir():
        destino = cache / "imagenes"
        if not destino.exists():
            shutil.copytree(origen, destino)
        return destino
    destino = cache / ("original" + origen.suffix.lower())
    if not destino.exists():
        shutil.copy2(origen, destino)
    return destino


def original(cache: Path) -> Path:
    for candidato in sorted(cache.glob("original.*")):
        return candidato
    if (cache / "imagenes").is_dir():
        return cache / "imagenes"
    raise SystemExit(f"No hay original en {cache}. Registra la fuente con local: o url:.")


def imagenes(carpeta: Path) -> list[Path]:
    return sorted(p for p in carpeta.iterdir() if p.suffix.lower() in EXT_IMAGEN)


def construir_indice(cache: Path, *, forzar: bool = False) -> Path:
    destino = cache / "indice.jsonl"
    if destino.exists() and not forzar:
        return destino
    fuente = original(cache)
    with open(destino, "w", encoding="utf-8") as salida:
        if fuente.is_dir():
            for n, img in enumerate(imagenes(fuente)):
                with Image.open(img) as im:
                    ancho, alto = im.size
                salida.write(json.dumps({"n": n, "hoja": n + 1, "archivo_hoja": img.name,
                                         "ancho": ancho, "alto": alto, "palabras": []}, ensure_ascii=False) + "\n")
        else:
            import pdfplumber
            with pdfplumber.open(fuente) as pdf:
                for n, pagina in enumerate(pdf.pages):
                    palabras = [[w["text"], round(w["x0"], 1), round(w["top"], 1), round(w["x1"], 1), round(w["bottom"], 1)]
                                for w in pagina.extract_words(keep_blank_chars=False, use_text_flow=True)]
                    salida.write(json.dumps({"n": n, "hoja": n + 1, "archivo_hoja": None,
                                             "ancho": float(pagina.width), "alto": float(pagina.height),
                                             "unidad": "pt", "palabras": palabras}, ensure_ascii=False) + "\n")
    return destino


def imagen_de_hoja(cache: Path, n: int, dpi: int = 150) -> tuple[Path, float]:
    """Devuelve la imagen de la hoja y la escala de coordenadas del índice a píxeles."""
    fuente = original(cache)
    if fuente.is_dir():
        return imagenes(fuente)[n], 1.0
    paginas = cache / "paginas"
    paginas.mkdir(exist_ok=True)
    base = paginas / f"n{n:04d}_{dpi}dpi"
    png = base.with_suffix(".png")
    if not png.exists():
        subprocess.run(["pdftoppm", "-f", str(n + 1), "-l", str(n + 1), "-r", str(dpi), "-png", "-singlefile",
                        str(fuente), str(base)], check=True)
    return png, dpi / 72.0
