"""Rutas del repositorio. Todo se calcula desde la ubicación de este archivo."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

PROYECTO = "Cortometraje Altiplano"

FUENTES = RAIZ / "fuentes"
CACHE = FUENTES / "_cache"          # fuera de git: OCR, PDF, páginas completas
CAPTURAS = RAIZ / "capturas"
OPERACIONES = RAIZ / "operaciones"
PRUEBAS = RAIZ / "pruebas"
DECISIONES = RAIZ / "decisiones"
BITACORA = RAIZ / "bitacora"
SALIDAS = RAIZ / "salidas"
TEMPORAL = SALIDAS / "_tmp"         # fuera de git: HTML intermedio
DISENO = RAIZ / "diseno"
PLANTILLAS = DISENO / "plantillas"

# Prefijo de código -> (nombre del tipo, carpeta, cifras del número)
TIPOS = {
    "F": ("Fuente", FUENTES, 3),
    "C": ("Captura", CAPTURAS, 4),
    "O": ("Operación", OPERACIONES, 3),
    "P": ("Prueba", PRUEBAS, 3),
    "D": ("Decisión", DECISIONES, 3),
    "L": ("Lámina", SALIDAS, 3),
}

# Tipos que deben responder antes las tres preguntas del método.
CON_TRES_PREGUNTAS = {"prueba", "operacion", "operación", "lamina", "lámina", "herramienta"}


def cache_de(codigo: str) -> Path:
    destino = CACHE / codigo
    destino.mkdir(parents=True, exist_ok=True)
    return destino
