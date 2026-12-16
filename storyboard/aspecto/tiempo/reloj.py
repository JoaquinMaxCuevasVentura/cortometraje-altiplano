"""Tiempos de E02. Base local desde 1, salidas exclusivas."""
import json
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
GESTO = AQUI.parent/'gesto'
PRIVADO = AQUI.parent/'privado'
BASE = PRIVADO/'continuidad'/'revision'
SALIDA = PRIVADO/'tiempo'
sys.path.insert(0,str(GESTO))
from tiempos import ENTRA, SALE, cadencia

hoja=json.loads((AQUI.parents[1]/'montaje.json').read_text())
FPS=hoja['fps']
indice=next(i for i,t in enumerate(hoja['tomas']) if t['codigo']=='E02')
toma=hoja['tomas'][indice]
INICIO=sum(t['duracion'] for t in hoja['tomas'][:indice])
N=toma['duracion']*FPS
CORTE=toma['imagen'][1]['t']*FPS+1
EFECTO=next(e for e in toma['sonidos'] if e['tipo']=='tokoro')
DESFASE=EFECTO['t']*FPS
CESE=DESFASE+EFECTO['d']*FPS+1
FIN_GESTO=DESFASE+408
MANO=(DESFASE+ENTRA,DESFASE+SALE)
OJO=(949,997)
assert (INICIO,FPS,N,CORTE,CESE,MANO)==(87,24,1680,1249,961,(757,829))
CENTRO=[DESFASE+f for f in cadencia()]

# Se sostienen las poses en la escucha. Al extender el brazo se vuelve a treses.
ANTES=sorted(set(range(1,577,12)) | set(range(235,259,3)) | {262,265,268,411,414,417,420,423}
              | set(range(568,649,3)))
DESPUES=sorted(set(range(FIN_GESTO+1,CORTE,12)) | set(range(CORTE,N+1,12))
               | set(range(1285,1321,3)) | set(range(1369,1417,3)) | {1333,1336,1339,1342})
POSES=ANTES+CENTRO+DESPUES


def intervalo(frames,limites):
    return [f for f in frames if limites[0]<=f<limites[1]]
