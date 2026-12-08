"""Búsqueda en el índice de una fuente, tolerante al OCR sucio.

plegar(): minúsculas, sin tildes, sin signos; ſ larga -> s. Con antiguo=True
además iguala grafías antiguas del castellano (v/u, j/i, y/i, ç/z/c, ss/s).
La misma operación se aplica a la consulta y al texto, así que no se pierde
nada: solo aumenta lo que se encuentra. Las coincidencias se leen siempre en
la imagen antes de citarlas.

difuso N: admite hasta N cambios de letra por palabra (Levenshtein).
parcial: la palabra buscada puede estar dentro de otra (caminant -> caminantes).
Las palabras partidas por el OCR («Apa chita») se prueban también unidas.
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

_SUSTITUCIONES = str.maketrans({"ſ": "s", "ﬁ": "fi", "ﬂ": "fl", "æ": "ae", "œ": "oe"})


def plegar(texto: str, antiguo: bool = False) -> str:
    texto = unicodedata.normalize("NFKD", texto.translate(_SUSTITUCIONES))
    texto = "".join(c for c in texto if not unicodedata.combining(c)).lower()
    texto = re.sub(r"[^0-9a-z]", "", texto)
    if antiguo:
        texto = texto.translate(str.maketrans("vjyz", "uiic")).replace("ss", "s")
    return texto


def distancia(a: str, b: str, tope: int) -> int:
    """Levenshtein acotada: devuelve tope + 1 si se pasa."""
    if abs(len(a) - len(b)) > tope:
        return tope + 1
    previa = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        actual = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            actual[j] = min(previa[j] + 1, actual[j - 1] + 1, previa[j - 1] + (ca != cb))
        if min(actual) > tope:
            return tope + 1
        previa = actual
    return previa[-1]


def distancia_dentro(q: str, t: str) -> int:
    """Menor distancia entre q y cualquier tramo de t (alineación semiglobal)."""
    previa = [0] * (len(t) + 1)
    for i, cq in enumerate(q, 1):
        actual = [i] + [0] * len(t)
        for j, ct in enumerate(t, 1):
            actual[j] = min(previa[j] + 1, actual[j - 1] + 1, previa[j - 1] + (cq != ct))
        previa = actual
    return min(previa)


def _encaja(q: str, t: str, difuso: int, parcial: bool) -> int:
    if not t:
        return difuso + 1
    if parcial:
        if len(t) < len(q) - difuso:
            return difuso + 1
        return distancia_dentro(q, t)
    return distancia(q, t, difuso)


def hojas(indice: Path):
    with open(indice, encoding="utf-8") as f:
        for linea in f:
            yield json.loads(linea)


def buscar(indice: Path, consulta: str, *, difuso: int = 0, parcial: bool = False,
           antiguo: bool = False, contexto: int = 10, unir: bool = True) -> list[dict]:
    terminos = [plegar(w, antiguo) for w in consulta.split()]
    terminos = [t for t in terminos if t]
    if not terminos:
        raise SystemExit("La consulta queda vacía después de plegarla.")
    hallazgos = []
    for hoja in hojas(indice):
        palabras = hoja["palabras"]
        plegadas = [(i, plegar(w[0], antiguo)) for i, w in enumerate(palabras)]
        plegadas = [(i, t) for i, t in plegadas if t]
        for k in range(len(plegadas)):
            pos, total, tramo = k, 0, []
            for q in terminos:
                if pos >= len(plegadas):
                    total = None
                    break
                opciones = [(_encaja(q, plegadas[pos][1], difuso, parcial), 1)]
                if unir and pos + 1 < len(plegadas):
                    opciones.append((_encaja(q, plegadas[pos][1] + plegadas[pos + 1][1], difuso, parcial), 2))
                d, paso = min(opciones)
                if d > difuso:
                    total = None
                    break
                total += d
                tramo.extend(plegadas[pos + x][0] for x in range(paso))
                pos += paso
            if total is None:
                continue
            ini, fin = tramo[0], tramo[-1]
            cajas = [palabras[i][1:5] for i in tramo]
            hallazgos.append({
                "tramo": [ini, fin],
                "n": hoja["n"], "hoja": hoja["hoja"],
                "distancia": total,
                "texto": " ".join(palabras[i][0] for i in tramo),
                "contexto": " ".join(w[0] for w in palabras[max(0, ini - contexto):fin + contexto + 1]),
                "caja": [min(c[0] for c in cajas), min(c[1] for c in cajas), max(c[2] for c in cajas), max(c[3] for c in cajas)],
                "ancho_hoja": hoja["ancho"], "alto_hoja": hoja["alto"],
            })
    # Una misma palabra puede encajar sola y unida a la vecina: si dos coincidencias
    # de la misma hoja comparten palabras, queda la de menor distancia y tramo más corto.
    # (Corregido después de P-000, donde una línea salía dos veces.)
    hallazgos.sort(key=lambda h: (h["n"], h["distancia"], h["tramo"][1] - h["tramo"][0]))
    unicos, tomados = [], {}
    for h in hallazgos:
        ocupados = tomados.setdefault(h["n"], [])
        if any(not (h["tramo"][1] < a or h["tramo"][0] > b) for a, b in ocupados):
            continue
        ocupados.append(tuple(h["tramo"]))
        unicos.append(h)
    return sorted(unicos, key=lambda h: (h["distancia"], h["n"]))
