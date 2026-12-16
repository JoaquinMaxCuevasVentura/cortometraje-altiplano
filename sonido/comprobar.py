"""Compara la entrega en enteros, incluida la prueba de sustitución por ID."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf

from base import D, DURACION, SR, T, INICIO, TOTAL, guardar, leer_json, medir, n, huella
from mezcla import CANALES, GUIA, VOZ, FINAL, cargar, montar_voces


def sustitucion():
    linea=next(v for v in GUIA if v['id']=='E02_curandero')
    with TemporaryDirectory(dir=D) as tmp:
        carpeta=Path(tmp)
        f=carpeta/(linea['id']+'.wav')
        src=VOZ/f.name
        seco=huella(src)
        toma,sr=sf.read(src)
        sf.write(f,np.column_stack((toma,toma)),sr)
        pistas=[None,None]+[np.zeros((n(TOTAL),2),'f') for _ in range(2)]
        registro,env=montar_voces(pistas,carpeta)
        assert sum(r['origen']==carpeta.name for r in registro)==1
        a,b=n(linea['in_s']),n(linea['out_s'])
        assert not pistas[2][a:b].any() and pistas[3][a:b].any()
        assert not pistas[3][:a].any() and not pistas[3][b:].any()
        assert env[round(linea['in_s']*100):round(linea['out_s']*100)].max()>.9
        assert not env[100:300].any()
        sf.write(f,np.zeros(n(linea['max_s'])+1),SR)
        try:
            cargar(linea,carpeta)
        except ValueError as exc:
            assert 'supera' in str(exc)
        else:
            raise AssertionError('No se rechazó una toma demasiado larga')
        assert huella(src)==seco
    return 'Una definitiva estéreo a 22,05 kHz reemplaza solo E02_curandero. Se rechaza un exceso de una muestra.'


def comprobar(out):
    proyecto=leer_json(out/'sesion.json')
    assert set(proyecto['cues'])=={'1','2','3','4','5A','5B','6','71','72'}
    usados={m[2] for m in proyecto['efectos']}
    banco=leer_json('fuentes.json')
    assert usados|{'grito','clamor'}<=set(banco)
    for nombre,v in banco.items():
        assert v['licencia']=='https://creativecommons.org/publicdomain/zero/1.0/'
        assert v['ficha'].endswith('/'+v['id']+'/') and v['autor'] and len(v['sha256'])==64
        info=sf.info(D/'foley_y_ambientes'/(nombre+'.wav'))
        assert (info.samplerate,info.channels)==(SR,1) and info.frames
    assert len(GUIA)==len({v['id'] for v in GUIA})==24
    originales=[(e,s) for e,t in T.items() for s in t.get('subs',[])]
    for (e,s),v in zip(originales,[v for v in GUIA if not v.get('sin_palabras')],strict=True):
        assert (v['escena'],v['entrada_local_s'],v['max_s'],v['texto'])==(e,s['t'],s['d'],s.get('original',s['texto']))
    archivos=[out/('STEM_'+k+'.wav') for k in CANALES+['M_AND_E']]+[out/'MASTER_PROVISIONAL.wav']
    for f in archivos:
        info=sf.info(f)
        assert (info.frames,info.samplerate,info.channels,info.subtype)==(n(DURACION),SR,2,'PCM_16')
    def tramo(i,a,b):
        return sf.read(archivos[i],start=n(a),stop=n(b),dtype='int16')[0].astype('i')
    err_me=err_m=0
    for a in range(0,DURACION,10):
        m,f,p,v,me,x=[tramo(i,a,min(a+10,DURACION)) for i in range(6)]
        err_me=max(err_me,int(abs(me-m-f).max()))
        err_m=max(err_m,int(abs(x-me-p-v).max()))
        assert not (p*v).any()
    assert err_me<=1 and err_m<=4,(err_me,err_m)
    assert tramo(0,TOTAL,DURACION).any()
    for i in (1,2,3):
        assert not tramo(i,TOTAL,DURACION).any()
    for e in ('E04','E05','E10','E13','E13b','FIN'):
        a=INICIO[e]
        assert not tramo(0,a,a+T[e]['duracion']).any()
        assert tramo(1,a,a+T[e]['duracion']).any()
    assert not tramo(0,190,205).any()
    assert not tramo(0,484,532).any()
    assert not tramo(0,574,592).any()
    for a,b in [(448,456),(484,498),(505,522.5),(523.34,532),(574,582),(591,592)]:
        for i in range(6):
            assert not tramo(i,a,b).any(),(i,a,b)
    assert not tramo(1,484,522.5).any()
    for a,b in [(191,191.6),(191.7,192.3),(498,505),(522.5,523.34),(568,573),(582,591)]:
        assert tramo(-1,a,b).any(),(a,b)
    for r in proyecto['voces']:
        i=3 if r['origen']==FINAL.name else 2
        assert tramo(i,r['in_s'],r['out_s']).any()
        assert not tramo(5-i,r['in_s'],r['out_s']).any()
    lu=medir(archivos[-1])
    assert abs(lu['I']+23)<=.25 and lu['Peak']<=-1.5,lu
    resp=dict(lufs=lu,cuadros_audio=n(DURACION),error_maximo_unidades_pcm=[err_me,err_m],
              reemplazo=sustitucion(),sha256={p.name:huella(p) for p in archivos})
    guardar(out/'control.json',resp)
    print(resp)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--salida',type=Path,default=D/'exportacion')
    comprobar(ap.parse_args().salida.resolve())
