"""Lakani phaxi (La boca de agosto). Cuatro pistas, conmutable por archivo."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, gaussian_filter1d

from base import (CARTELAS, D, DURACION, SR, TOTAL, db, eq, estereo, fundir, guardar, huella,
                  leer_json, limitar, medir, n, posicion)
import foley

CANALES=['MUSICA','FOLEY','VOCES_PROVISIONALES','VOCES_FINALES']
GUIA=leer_json('voces_guion.json')
PASAJES=leer_json('../storyboard/aspecto/continuidad/musica.json')
VOZ=D/'voces_provisionales'
FINAL=D/'voces_finales'


def cargar(linea,final=FINAL,provi=VOZ):
    nombre=linea['id']+'.wav'
    es_final=(final/nombre).is_file()
    ruta=(final if es_final else provi)/nombre
    y,sr=sf.read(ruta,dtype='float32',always_2d=True)
    if len(y)>round(linea['max_s']*sr):
        raise ValueError(f"{nombre} supera {linea['max_s']} s. No se recortó la toma.")
    y=y.mean(axis=1)
    if not len(y) or not np.isfinite(y).all() or np.max(abs(y))<1e-6:
        raise ValueError(f'{ruta} vacía, muda o inválida')
    if sr!=SR:
        g=math.gcd(sr,SR)
        y=signal.resample_poly(y,SR//g,sr//g)
    return ruta,es_final,y


def dialogo(l,y):
    """Filtros comunes a las dos carpetas. El archivo seco queda intacto."""
    perfil=l['eq']
    y=eq(y,perfil['pasa_altos_hz'],perfil['pasa_bajos_hz'])
    y+=(db(perfil['presencia_2300_db'])-1)*eq(y,1380,3370)
    y=fundir(y,.004,.009)
    # Ventanas de 10 ms. Las pausas largas no cuentan como nivel de locución.
    rms=np.sqrt(np.mean(np.pad(y,(0,(-len(y))%480)).reshape(-1,480)**2,axis=1))
    voz=rms>rms.max()*.071
    y*=db(l['objetivo_dbfs'])/np.sqrt(np.mean(rms[voz]**2))
    y=limitar(y,-13)
    curva=gaussian_filter1d(maximum_filter1d(np.pad(voz.astype('f'),(50,110)),61,
                                             origin=11,mode='constant'),11)
    rt=l['reverb']['rt60_s']
    k=min(n(l['max_s']),len(y)+n(rt)-1)
    w=estereo(np.pad(y[:k],(0,max(0,k-len(y)))),l['pan'])
    # Difusión con cola exponencial y dos respuestas distintas. Solo la voz excita la sala.
    for c in range(2):
        rng=np.random.default_rng(181+c)
        h=rng.standard_normal(n(rt))*np.exp(-6.908*np.arange(n(rt))/n(rt))
        h[:n(.016+c*.004)]=0
        h=eq(h,190,3300)
        h/=np.linalg.norm(h)
        w[:,c]+=signal.oaconvolve(y,h)[:k]*l['reverb']['envio']
    return fundir(w,.002,.021),curva


def montar_voces(pistas,final=FINAL,provi=VOZ):
    registro=[]
    curva=np.zeros(TOTAL*100,dtype='f')
    esperados={v['id']+'.wav' for v in GUIA}
    extras={p.name for p in final.glob('*.wav')}-esperados
    if extras:
        raise ValueError('Revisar nombres de voces finales '+str(sorted(extras)))
    for l in GUIA:
        t=posicion(l['escena'],l['entrada_local_s'])
        if t!=l['in_s'] or abs(t+l['max_s']-l['out_s'])>1e-6:
            raise ValueError('Desfase con montaje.json '+l['id'])
        ruta,real,x=cargar(l,final,provi)
        y,env=dialogo(l,x)
        a=n(t)
        pistas[2+int(real)][a:a+len(y)]+=y
        j=round(t*100)-50
        parte=curva[j:j+len(env)]
        np.maximum(parte,env,out=parte)
        registro.append(dict(id=l['id'],origen=ruta.parent.name,sha256=huella(ruta),
                             duracion_s=round(len(x)/SR,4),in_s=t,out_s=l['out_s']))
    return registro,curva


def musica(pista,op):
    import re
    fuentes={}
    for p in (D/'cues').glob('*.wav'):
        m=re.match(r'cue\s*([1-7][AB]?)\b',p.stem,re.I)
        if not m:
            continue
        clave=m[1].upper()
        if clave=='7':
            opcion=re.search(r'opci.n\s*([12])',p.stem,re.I)
            if not opcion:
                raise ValueError('Falta OPCIÓN 1 u OPCIÓN 2 en '+p.name)
            clave+=opcion[1]
        if clave in fuentes:
            raise ValueError('Cue repetido '+clave)
        fuentes[clave]=p
    if set(fuentes)!=set('12346')|{'5A','5B','71','72'}:
        raise ValueError('Faltan cues en sonido/cues. Encontrados '+str(sorted(fuentes)))
    notas={}
    def fragmento(p,a,b):
        clave=p['cue']
        ruta=fuentes[clave]
        if clave not in notas:
            notas[clave]={'sha256':huella(ruta),'original':ruta.name,'tramos':[]}
        cmd=['ffmpeg','-v','error','-ss',str(p.get('origen',0)),'-i',str(ruta),
             '-t',str(b-a),'-ar',str(SR),'-ac','2','-f','f32le','-']
        x=np.frombuffer(subprocess.check_output(cmd),'<f4').reshape(-1,2)
        if abs(len(x)-n(b-a))>2:
            raise ValueError('Duración insuficiente '+ruta.name)
        if len(x)!=n(b-a):
            x=np.pad(x[:n(b-a)],((0,max(0,n(b-a)-len(x))),(0,0)))
        x=eq(x,32,17800)
        fundir(x,p['entrada'],p['salida'])
        # Medición sobre el fragmento ya editado, con las colas incluidas.
        r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-ar',str(SR),'-ac','2',
             '-f','f32le','-i','-','-af','ebur128=framelog=verbose','-f','null','-'],
             input=x.astype('<f4').tobytes(),capture_output=True,check=True)
        lu=float(re.search(r'I:\s*([-\d.]+) LUFS',r.stderr.decode().split('Summary:')[-1])[1])
        notas[clave]['tramos'].append([a,b,p.get('origen',0),lu])
        return limitar(x*db(p['lufs']-lu),-14)
    for p in PASAJES['pasajes']:
        a,b=posicion(*p['desde']),posicion(*p['hasta'])
        if p['cue']=='5A':
            b=posicion('E08',12)
        pista[n(a):n(b)]=fragmento(p,a,b)
    for i in ('1','2'):
        x=fragmento(dict(PASAJES['creditos'],cue='7'+i),TOTAL,DURACION)
        notas['7'+i]['alternativa']=i!=op
        if i==op:
            pista[n(TOTAL):]=x
    return notas


def automatizar(m,f,env):
    musical=np.zeros_like(env)
    for esc,t,d,valor in [('E02',17,4.5,4),('E02',27,13,6),('E03',52.5,6,5),
                         ('E07',35,5,6),('E07',47,5,6),('E07',56.5,5,6),
                         ('E08',1.2,6.8,5),('E09',10,24,5),('E12',10,5,6)]:
        i=round(posicion(esc,t)*100)
        musical[i:i+round(100*d)]=valor
    musical=gaussian_filter1d(musical,18)
    # Tres curvas continuas bajo la locución. La banda de presencia vuelve en las pausas.
    for t in range(0,TOTAL,8):
        u=min(TOTAL,t+8)
        ix=np.arange(n(u-t),dtype='f')/480
        a,b=100*t,100*u+1
        v=env[a:b]
        contorno=np.interp(ix,np.arange(len(v)),v).astype('f')[:,None]
        music=m[n(t):n(u)]
        fx=f[n(t):n(u)]
        banda=eq(music,1100,3850)
        music-=banda*(.32*contorno)
        niveles=np.maximum(8.5*v,musical[a:b])
        music*=db(-np.interp(ix,np.arange(len(v)),niveles).astype('f')[:,None])
        fx*=db(-3.4*contorno)
    limitar(f,-14)


def escribir(p,x):
    """PCM 16. Reservar huecos para silencios, también en la pista vacía de actores."""
    with sf.SoundFile(p,'w',samplerate=SR,channels=2,subtype='PCM_16') as w:
        for i in range(0,len(x),SR):
            y=x[i:i+SR]
            if np.max(abs(y))>=.99998:
                raise ValueError(f'Pico fuera de rango {p.name}, {i/SR} s')
            w.write(np.rint(y*32768).astype('<i2'))
            # Liberar los bloques vacíos según se escriben, incluida la pista de actores.
            if (i//SR%45==44 or i+SR>=len(x)) and Path('/usr/bin/fallocate').is_file():
                w.flush()
                subprocess.run(['/usr/bin/fallocate','--dig-holes',str(p)],check=False)


def normalizar(pistas,out):
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        antes=Path(tmp)/'premaster.flac'
        despues=out/'MASTER_PROVISIONAL.wav'
        x=sum(pistas)
        sf.write(antes,x,SR,subtype='PCM_16')
        cmd=['ffmpeg-normalize',str(antes),'-o',str(despues),'-f','-nt','ebu','-t','-23',
             '-tp','-1.5','-lrt','35','-ar',str(SR),'-c:a','pcm_s16le','-p']
        r=subprocess.run(cmd,check=True,stdout=subprocess.PIPE)
        stats=json.loads(r.stdout)
        segunda=stats[0]['ebu_pass2']
        if segunda['normalization_type']!='linear':
            raise ValueError('Se activó el limitador. Corregir las crestas antes de exportar.')
        y,sr=sf.read(despues,dtype='float32')
        assert y.shape==x.shape and sr==SR
        # Ganancia efectiva medida en los archivos, incluida la corrección de la segunda pasada.
        x,_=sf.read(antes,dtype='float32')
        gain=float(np.sum(x*y,dtype='d')/np.sum(x*x,dtype='d'))
        err=float(np.max(abs(y-x*gain)))
        if err>2/32768:
            raise ValueError(f'Normalización no lineal. Error {err}')
        return gain,stats[0],err


def render(out,op):
    out.mkdir(exist_ok=True,parents=True)
    pistas=[np.zeros((n(DURACION),2),'f') for _ in CANALES]
    voces,env=montar_voces(pistas)
    fx=foley.montar(pistas[1])
    cues=musica(pistas[0],op)
    automatizar(*pistas[:2],env)
    print('Pasajes montados. Normalizando',flush=True)
    g,med,err=normalizar(pistas,out)
    print('Ganancia',g,'error',err,flush=True)
    for x,k in zip(pistas,CANALES):
        x*=g
        escribir(out/('STEM_'+k+'.wav'),x)
    escribir(out/'STEM_M_AND_E.wav',pistas[0]+pistas[1])
    control=dict(titulo=CARTELAS['titulo'],sr=SR,segundos=DURACION,
                 hasta_fin=TOTAL,opcion=op,cues=cues,ganancia=g,desviacion=err,
                 ebu={k:v for k,v in med.items() if k.startswith('ebu')},
                 voces=voces,efectos=fx,master=medir(out/'MASTER_PROVISIONAL.wav'))
    guardar(out/'sesion.json',control)
    print(control['master'])


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--salida',type=Path,default=D/'exportacion')
    ap.add_argument('--cierre',choices=['1','2'],default=PASAJES['creditos']['elegida'])
    args=ap.parse_args()
    render(args.salida,args.cierre)
