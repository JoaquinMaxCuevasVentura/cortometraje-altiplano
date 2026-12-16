"""El reloj común es el índice de muestra, independiente del reloj de imagen."""
import json
import hashlib
from pathlib import Path
import subprocess

import numpy as np
import soundfile as sf
from scipy import signal

D=Path(__file__).resolve().parent
SR=48000
HOJA=json.loads((D.parent/'storyboard/montaje.json').read_text(encoding='utf8'))
T={t['codigo']:t for t in HOJA['tomas']}
INICIO={}
TOTAL=0
for codigo,toma in T.items():
    INICIO[codigo]=TOTAL
    TOTAL+=toma['duracion']


def leer_json(nombre):
    return json.loads((D/nombre).read_text(encoding='utf8'))


CARTELAS=leer_json('cartelas.json')
DURACION=TOTAL+CARTELAS['duracion_s']


def guardar(p,datos):
    p.write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def huella(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def n(seg):
    return round(seg*SR)


def db(valor):
    return 10**(valor/20)


def posicion(escena,t):
    if not 0<=t<=T[escena]['duracion']:
        raise ValueError((escena,t))
    return INICIO[escena]+t


def fundir(x,entrada=.005,salida=.016):
    for z,t in [(x,entrada),(x[::-1],salida)]:
        k=min(len(z),n(t))
        if k:
            curva=np.sin(np.linspace(0,np.pi/2,k))**2
            z[:k]*=curva if z.ndim==1 else curva[:,None]
    return x


def eq(x,hp,lp):
    return signal.sosfilt(signal.butter(2,[hp,lp],btype='bandpass',fs=SR,output='sos'),
                          x,axis=0).astype('f')


def estereo(x,pan):
    return x[:,None]*np.sqrt(np.array([1-pan,1+pan],dtype='f'))


def medir(ruta):
    """EBU R128 y pico verdadero de un archivo reabierto."""
    import re
    p=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i',str(ruta),
        '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True)
    txt=p.stderr.decode().split('Summary:')[-1]
    return {k:float(re.search(k+r':\s*([-\d.]+)',txt)[1]) for k in ('I','LRA','Peak')}


def limitar(x,techo):
    """Solo redondea las crestas que pasan de la rodilla."""
    a=db(techo)
    m=np.abs(x)>.72*a
    z=x[m]
    x[m]=np.sign(z)*a*(.72+.28*np.tanh((np.abs(z)/a-.72)/.28))
    return x
