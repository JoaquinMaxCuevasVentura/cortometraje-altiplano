"""Una propuesta por toma sin reemplazar A ni elegir definitivamente por el autor."""
import json
import shutil
from pathlib import Path

AQUI = Path(__file__).resolve().parent
D = AQUI.parent/'privado'/'werwulf'
SELECCION = json.loads((AQUI/'seleccion.json').read_text())
DESTINO = D/'Seleccion'


def original(c):
    return AQUI.parent/'continuidad'/'render'/(c+'_A_luz.png')


def preparar():
    carpeta = DESTINO/'render'
    carpeta.mkdir(exist_ok=True, parents=True)
    for c, variante in SELECCION.items():
        fuente = original(c) if variante=='A' else D/variante/'render'/(c+'.png')
        temporal = carpeta/(c+'.tmp')
        shutil.copy2(fuente, temporal)
        temporal.replace(carpeta/(c+'.png'))


if __name__ == '__main__':
    preparar()
