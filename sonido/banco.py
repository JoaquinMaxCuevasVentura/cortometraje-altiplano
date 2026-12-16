"""Conforma las grabaciones de Freesound CC0 al reloj de la película."""
from pathlib import Path
import hashlib
import subprocess
import json

import numpy as np
import soundfile as sf

D=Path(__file__).resolve().parent
CACHE=D/'.trabajo'
BANCO=D/'foley_y_ambientes'
SR=48000


def preparar():
    CACHE.mkdir(exist_ok=True)
    BANCO.mkdir(exist_ok=True)
    for nombre,f in json.loads((D/'fuentes.json').read_text(encoding='utf8')).items():
        wav=BANCO/(nombre+'.wav')
        if wav.is_file():
            continue
        ruta=CACHE/(f['id']+'-hq.mp3')
        if not ruta.exists():
            subprocess.run(['curl','-fsSL','--retry','3',f['audio'],'-o',str(ruta)],check=True)
        if hashlib.sha256(ruta.read_bytes()).hexdigest()!=f['sha256']:
            raise ValueError(f"Revisar la copia de Freesound {f['id']}")
        subprocess.run(['ffmpeg','-v','error','-n','-i',str(ruta),'-ac','1','-ar',str(SR),
                        '-c:a','pcm_s16le',str(wav)],check=True)

    # Voces sin parlamento fuera del M&E. Los cortes y la separación son secos.
    voz=D/'voces_provisionales'/'E09_gritos.wav'
    voz.parent.mkdir(exist_ok=True)
    if not voz.exists():
        x=np.zeros(round(SR*4.4))
        for inicio,nombre in [(0,'grito'),(1.47,'clamor')]:
            y,_=sf.read(BANCO/(nombre+'.wav'))
            i=round(SR*inicio)
            x[i:i+len(y)]+=.45*y/np.max(abs(y))
        sf.write(voz,x,SR,subtype='PCM_24')


if __name__=='__main__':
    preparar()
