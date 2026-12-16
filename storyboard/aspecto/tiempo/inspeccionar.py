"""Hojas de control a partir de las copias decodificadas y los fotogramas de Blender."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import subprocess as sp

sys.path.insert(0,str(Path(__file__).resolve().parent))
from reloj import SALIDA, CORTE, OJO, N, FPS, BASE, INICIO
from cortar import FF, png


def cuadros(nombre,indices):
    condicion='+'.join(f'eq(n\\,{f-1})' for f in indices)
    flujo=sp.check_output([*FF,'-i',str(SALIDA/f'E02-{nombre}.mp4'),'-vf','select='+condicion,
        '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(flujo,np.uint8).reshape(len(indices),360,480,3)


def inspeccionar():
    fila=[1,247,409,588,631,649,757,799,828,829,OJO[0]-1,OJO[0],
          984,987,995,OJO[1],CORTE-1,CORTE,1417,N]
    for nombre in ('consulta','parpadeo'):
        sec=cuadros(nombre,fila)
        hoja=np.vstack([np.hstack(x) for x in np.split(sec,5)])
        Image.fromarray(hoja).resize((1280,1200),Image.Resampling.LANCZOS).save(
            SALIDA/f'{nombre}.jpg',quality=92)
    salto=[png(SALIDA/f'{n}.png') for n in ('Antes','Despues')]
    Image.fromarray(np.hstack(salto)).save(SALIDA/'Corte.png')
    for x in salto:
        print('Promedios RGB de control · suelo y pared',x[458:491,519:573].mean(),
              x[206:262,307:326].mean())

    def pcm(archivo,inicio):
        return sp.check_output([*FF,'-ss',str(inicio),'-i',str(archivo),'-t',str(N//FPS),
                                '-ac','2','-ar','48000','-f','s24le','-'])
    muestra=pcm(SALIDA/'Consulta.flac',0)
    assert len(muestra)==N*48000*6//FPS and muestra==pcm(BASE/'Cuentan.wav',INICIO)
    print('Muestras idénticas por canal',len(muestra)//6)


if __name__=='__main__':
    inspeccionar()
