"""Produce las guías secas. Nunca escribe una toma de actor."""
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

D = Path(__file__).resolve().parent
CACHE = D / '.trabajo'
VOCES = D / 'voces_provisionales'
PAUSAS = {
    'E06_yatiri_01': ['El jarisiri anda. El que duerme no sabe.'],
    'E02_curandero': ['Es el kirki.'],
    'V00_mujer_02': ['Era julio.', .46, 'Ya se sentía la boca de agosto.'],
    'E05_comunario': ['¿No será jarisiri?'],
    'E09_cura_confesion': ['Sí.', 1.21, 'Yo soy.'],
    'E02_mujer': ['¿Pasa una hora?', .68, 'No lo sé.'],
    'E13b_mujer': ['Cuentan.', 1.24, 'Pero no sé hasta qué punto es verdad.'],
    'E08_cura_suplica_aym': ['Ucat pirunjapjaquita.', .33, 'Ucam ast pasinshasipjaquima, wawanaca.'],
    'E09_cura_rota': ['Ah, mm.', 1.44, 'Ah, mm.'],
    'E06_yatiri_04': ['Es likí. Es grasa de gente.'],
    'V00_mujer_03': ['El lacani paji, el mes que tiene boca.'],
}


def modelo(nombre):
    from piper_tts import PiperVoice
    modelos = json.loads((D/'modelos.json').read_text(encoding='utf8'))
    for item in modelos[nombre]:
        p = CACHE / item['nombre']
        if not p.is_file():
            subprocess.run(['curl','-fLsS','--retry','2',item['url'],'-o',str(p)],check=True)
        if hashlib.sha256(p.read_bytes()).hexdigest() != item['sha256']:
            raise ValueError('Descarga incompleta o modelo modificado. Revisar '+str(p))
    return PiperVoice.load(CACHE/(nombre+'.onnx'))


def generar(voz, linea):
    from piper_tts import SynthesisConfig
    sr = voz.config.sample_rate
    ritmo = linea['ritmo']
    for _ in range(6):
        cfg = SynthesisConfig(speaker_id=linea.get('locutor',0),length_scale=ritmo,noise_scale=.48,noise_w_scale=.33)
        partes = []
        for parte in PAUSAS.get(linea['id'],[linea['texto']]):
            if isinstance(parte,str):
                for trozo in voz.synthesize(parte, syn_config=cfg):
                    x = trozo.audio_float_array
                    i = np.flatnonzero(abs(x)>.008)
                    if len(i):
                        partes.extend([x[max(0,i[0]-int(.04*sr)):i[-1]+int(.1*sr)],np.zeros(int(.11*sr))])
            else:
                partes.append(np.zeros(round(sr*parte)))
        y = np.concatenate(partes)
        if len(y)/sr <= linea['max_s']-.14:
            return y*.84, sr
        ritmo *= .93*(linea['max_s']-.14)/(len(y)/sr)
    raise ValueError(linea['id']+' demasiado larga')


def main():
    CACHE.mkdir(exist_ok=True)
    VOCES.mkdir(exist_ok=True)
    filas=json.loads((D/'voces_guion.json').read_text(encoding='utf8'))
    for nombre in sorted({v['modelo'] for v in filas if v['modelo']}):
        voz=None
        for fila in filas:
            if fila['modelo']!=nombre:
                continue
            p=VOCES/(fila['id']+'.wav')
            if p.exists():
                continue
            if voz is None:
                voz=modelo(nombre)
            y,sr=generar(voz,fila)
            sf.write(p,y,sr,subtype='PCM_24')
            print(p.stem,round(len(y)/sr,3),flush=True)


if __name__=='__main__':
    main()
