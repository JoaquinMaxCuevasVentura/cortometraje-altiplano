"""Acceso a la red con reintentos y caché. Sin red, todo sale de la caché.

Para trabajar sin red: LAB_SIN_RED=1 ./lab ...
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests

from . import VERSION

AGENTE = f"laboratorio-cortometraje/{VERSION} (investigacion; python-requests)"
SIN_RED = os.environ.get("LAB_SIN_RED") == "1"

_sesion = requests.Session()
_sesion.headers["User-Agent"] = AGENTE


class SinRed(Exception):
    pass


def pedir(url: str, *, stream: bool = False, intentos: int = 4, timeout: int = 90) -> requests.Response:
    if SIN_RED:
        raise SinRed(f"Modo sin red y no hay copia en caché de {url}")
    error = None
    for i in range(intentos):
        try:
            r = _sesion.get(url, stream=stream, timeout=timeout)
        except requests.RequestException as e:
            error = e
            time.sleep(2 ** i)
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            error = f"HTTP {r.status_code}"
            time.sleep(2 ** (i + 1))
            continue
        if r.status_code == 403:
            raise PermissionError(
                f"Acceso denegado (403) a {url}. Si es un libro en préstamo, no se descarga: "
                "consúltalo en el lector de archive.org y trabaja en modo local con tus notas o capturas."
            )
        r.raise_for_status()
        return r
    raise SinRed(f"No pude obtener {url}: {error}")


def a_archivo(url: str, destino: Path, *, forzar: bool = False) -> Path:
    destino = Path(destino)
    if destino.exists() and destino.stat().st_size > 0 and not forzar:
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(destino.name + ".parcial")
    with pedir(url, stream=True) as r, open(parcial, "wb") as f:
        for trozo in r.iter_content(1 << 16):
            f.write(trozo)
    parcial.replace(destino)
    return destino


def json_en_cache(url: str, destino: Path, *, forzar: bool = False):
    return json.loads(a_archivo(url, destino, forzar=forzar).read_text(encoding="utf-8"))


def hay_red(url: str = "https://archive.org", timeout: int = 15) -> str:
    if SIN_RED:
        return "desactivada (LAB_SIN_RED=1)"
    try:
        r = _sesion.head(url, timeout=timeout, allow_redirects=True)
        return f"HTTP {r.status_code}"
    except requests.RequestException as e:
        return f"sin acceso ({type(e).__name__})"
