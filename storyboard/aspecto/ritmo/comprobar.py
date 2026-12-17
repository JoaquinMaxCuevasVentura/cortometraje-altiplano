"""Control de copia. Pasar el MP4 anterior y el animado, en ese orden."""
from pathlib import Path
import argparse
import json
import subprocess as sp

import numpy as np
import soundfile as sf
from scipy.ndimage import convolve

D = Path(__file__).resolve().parent
SON = D.parents[2]/'sonido'
# Tiempo de cada muestra en segundos de montaje. Incluir detalles y sus regresos.
MUESTRAS = (45,100,120,127,148,170,180,210,226,240,250,260,300,303,318,
            347,350,416,445,460,478,492,520,568,609,618,644,680,690,720,747)


def audio(video):
    return sp.check_output(['ffmpeg','-v','error','-i',video,'-map','0:a','-c:a','copy',
                            '-f','hash','-hash','sha256','-'],text=True).strip()


def grano(video, t):
    datos = sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',video,
                             '-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
    rgb = np.frombuffer(datos,np.uint8).reshape(720,960,3)
    y = np.rint(rgb @ [.299,.587,.114])
    alta = abs(convolve(y,[[1,-2,1],[-2,4,-2],[1,-2,1]]))/6
    valores = []
    for piso in (8,44,80,116):
        campo = alta[(y>piso)&(y<piso+36)]
        valores.append(round(float(np.percentile(campo,80)),2) if campo.size>2000 else None)
    return valores


def control(antes,despues,master):
    a = audio(antes)
    assert a==audio(despues),'La banda AAC cambió'
    print('Audio idéntico',a,flush=True)
    with sf.SoundFile(master) as mezcla:
        assert mezcla.samplerate==48000 and mezcla.frames==882*48000
        for t,u in [(448,456),(484,498),(505,522.5),(523.34,532),(574,582),(591,592)]:
            mezcla.seek(round(t*48000))
            n = round((u-t)*48000)
            assert not mezcla.read(n).any(),t
            print('Silencio PCM',t,u,n,flush=True)
    tarjetas=json.loads((SON/'cartelas.json').read_text(encoding='utf8'))['cartelas']
    ids=[c['id'] for c in tarjetas]
    assert ids[:2]==['titulo','autor'] and ids.count('titulo')==1 and 'fin' not in ids
    for c in tarjetas:
        t=764+(c['in_s']+c['out_s'])/2
        def leer(p):
            x=sp.check_output(['ffmpeg','-v','error','-ss',str(t if p==despues else 0),
                               '-i',p,'-vf','scale=480:360','-frames:v','1',
                               '-pix_fmt','gray','-f','rawvideo','-'])
            return np.frombuffer(x,np.uint8)
        ref=despues.parent/'cartelas'/(c['id']+'.png')
        semejanza=float(np.corrcoef(leer(ref),leer(despues))[0,1])
        print('Cartela',c['id'],t,round(semejanza,4),flush=True)
        assert semejanza>.97
    datos={}
    for t in MUESTRAS:
        datos[t]=[grano(p,t) for p in (antes,despues)]
        print(t,*datos[t],flush=True)
    return datos


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('anterior',type=Path)
    ap.add_argument('nueva',type=Path)
    ap.add_argument('--master',type=Path,default=SON/'exportacion/MASTER_PROVISIONAL.wav')
    args=ap.parse_args()
    resultado=control(args.anterior,args.nueva,args.master)
    (args.nueva.parent/'grano.json').write_text(json.dumps(resultado,indent=2)+'\n')
