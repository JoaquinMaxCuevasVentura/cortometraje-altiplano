"""Inspección de todos los píxeles de las dos reservas del MP4 decodificado."""
import hashlib
import json
from pathlib import Path
from subprocess import check_output
import sys

import numpy as np

from base import CARTELAS, D, DURACION, TOTAL, INICIO, HOJA

def verificar(p):
    info=json.loads(check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))
    v,a=info['streams']
    assert v['nb_frames']==str(DURACION*HOJA['fps']) and v['avg_frame_rate']=='24/1'
    assert float(v['duration'])==float(a['duration'])==DURACION
    assert a['sample_rate']=='48000'
    assert (v['width'],v['height'])==(960,720)
    for inicio,duracion in [(0,INICIO['E01']),(INICIO['FIN'],TOTAL-INICIO['FIN'])]:
        # En YUV 4:2:0 de rango limitado, negro neutro significa Y=16, Cb=Cr=128.
        cmd=['ffmpeg','-v','error','-ss',str(inicio),'-i',str(p),'-t',str(duracion),
             '-an','-pix_fmt','yuv420p','-f','framemd5','-']
        lineas=check_output(cmd,text=True).splitlines()
        huellas=[r.split(',')[-1].strip() for r in lineas if not r.startswith('#')]
        pixeles=v['width']*v['height']
        negro=hashlib.md5(bytes([16])*pixeles+bytes([128])*(pixeles//2)).hexdigest()
        print(inicio,len(huellas),len(set(huellas)),huellas.count(negro),'negros exactos')
        assert len(huellas)==duracion*24 and set(huellas)=={negro}


    # Medir también en el fichero de créditos. Negro entre tarjetas, texto sostenido y
    # transiciones a la entrada y a la salida de cada una.
    corto=p.with_name('Creditos.mp4')
    info=json.loads(check_output(['ffprobe','-v','error','-show_streams','-of','json',corto]))
    v,a=info['streams']
    dur=CARTELAS['duracion_s']
    assert float(v['duration'])==float(a['duration'])==dur
    assert int(v['nb_frames'])==dur*HOJA['fps']
    muestras=check_output(['ffmpeg','-v','error','-i',corto,'-vf','fps=4,scale=240:180',
                           '-pix_fmt','gray','-f','rawvideo','-'])
    brillo=np.frombuffer(muestras,dtype='uint8').reshape(-1,180,240).max(axis=(1,2))
    assert len(brillo)==4*dur
    medio=np.zeros(len(brillo),bool)
    r=round(4*CARTELAS['fundido_s'])
    for c in CARTELAS['cartelas']:
        i,j=round(c['in_s']*4),round(c['out_s']*4)
        medio[i:j]=True
        assert brillo[i+r:j-r].min()>122,c['id']
        if r:
            assert brillo[i]<brillo[i+r] and brillo[j-1]<brillo[j-1-r]
        print(c['id'],i/4,j/4,'s')
    assert (brillo[~medio]<6).all()


if __name__=='__main__':
    verificar(Path(sys.argv[1]) if len(sys.argv)>1 else D/'exportacion/Lakani-phaxi.mp4')
