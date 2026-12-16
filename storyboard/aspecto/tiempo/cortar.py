"""Dos cortes alineados. El texto es una pista opcional y el audio se codifica una sola vez."""
from pathlib import Path
import hashlib
import json
import subprocess as sp
import sys
import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parent))
from reloj import (BASE, SALIDA, PRIVADO, INICIO, N, FPS, CORTE, MANO, OJO,
                   POSES, CENTRO, ANTES, DESPUES, intervalo, toma)
from montar import leer, reserva, info, FF

GESTO=PRIVADO/'gesto'
AUDIO=SALIDA/'Consulta.m4a'
TEXTO=SALIDA/'E02.srt'


def tiempo(segundos):
    m,ms=divmod(round(segundos*1000),60000)
    return f'00:{m:02}:{ms//1000:02},{ms%1000:03}'


def sonido():
    lineas=[]
    for i,voz in enumerate(toma['subs'],1):
        inicio=tiempo(voz['t'])
        fin=tiempo(voz['t']+voz['d'])
        lineas.extend([str(i),inicio+' --> '+fin,voz['texto'],''])
    TEXTO.write_text('\n'.join(lineas)+'\n',encoding='utf-8')
    sp.run([*FF,'-y','-ss',str(INICIO),'-i',str(BASE/'Cuentan.wav'),'-t',str(N//FPS),
            '-c:a','aac','-b:a','224k','-ar','48000',str(AUDIO)],check=True)


def png(ruta):
    with Image.open(ruta) as x:
        return np.asarray(x.convert('RGB'))


def componer():
    base=png(GESTO/'casa.png')
    tarde=png(SALIDA/'pared.png')
    # La pequeña variación de los dedos en el plano de ambos solo se
    # recalcula en el editable. El detalle sí se volvió a filmar completo.
    conjunto=leer(GESTO/'G-poses.mkv')
    assert len(conjunto)==len(CENTRO) and conjunto.shape[1:]==base.shape
    imagenes=dict(zip(CENTRO,reserva(base,conjunto)))
    for f in ANTES+DESPUES:
        cuadro=png(SALIDA/'casa'/f'{f:04}.png')
        imagenes[f]=reserva(base if f<CORTE else tarde,[cuadro])[0]
    for f in intervalo(CENTRO,MANO):
        imagenes[f]=png(SALIDA/'mano'/f'{f:04}.png')
    return imagenes


def escribir(variante,imagenes):
    ruta=SALIDA/f'E02-{variante}.mp4'
    alto,ancho=imagenes[1].shape[:2]
    # Separar las predicciones en los dos cortes ópticos y en el salto del sol.
    comando=[*FF,'-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{ancho}x{alto}',
             '-r',str(FPS),'-i','-','-i',str(AUDIO),
             '-map','0:v','-map','1:a','-c:a','copy',
             '-c:v','libx264','-preset','fast','-pix_fmt','yuv420p',
             '-qp','17','-g','48','-force_key_frames','31.5,34.5,39.5,41.5,52',
             '-sc_threshold','0','-bf','0','-threads','2','-movflags','+faststart',str(ruta)]
    # El regreso del segundo inserto cae dentro de una retención de la pose 995.
    claves=sorted(set(POSES)|set(OJO))
    with sp.Popen(comando,stdin=sp.PIPE) as p:
        for a,b in zip(claves,claves[1:]+[N+1]):
            if variante=='parpadeo' and OJO[0]<=a<OJO[1]:
                x=png(SALIDA/'ojos'/f'{a:04}.png')
            else:
                x=imagenes[max(f for f in POSES if f<=a)]
            p.stdin.write(x.tobytes()*(b-a))
        p.stdin.close()
        if p.wait():
            raise RuntimeError('Falló la codificación de '+variante)
    print('COPIA',variante,ruta.stat().st_size,flush=True)
    return ruta


def firmar(video):
    v,a=info(video)
    assert v['avg_frame_rate']=='24/1' and int(v['nb_frames'])==N
    assert v['width']*3==v['height']*4 and float(v['duration'])==N/FPS
    assert (a['channels'],int(a['sample_rate']),float(a['duration']))==(2,48000,70)
    assert TEXTO.is_file() and TEXTO.read_text(encoding='utf-8').count('-->')==2
    data=sp.check_output([*FF,'-i',str(video),'-map','0:a','-c:a','copy','-f','adts','-'])
    firma=hashlib.sha256(data).hexdigest()
    fotogramas=sp.check_output([*FF,'-i',str(video),'-map','0:v','-f','framemd5','-'],text=True)
    return firma,[x for x in fotogramas.splitlines() if not x.startswith('#')]


def cotejar(rutas):
    (ha,a),(hb,b)=map(firmar,rutas)
    assert ha==hb and len(a)==len(b)==N
    distintos=[i for i,(x,y) in enumerate(zip(a,b),1) if x!=y]
    assert distintos==list(range(*OJO)),(len(distintos),distintos[:5],distintos[-5:])
    datos=dict(cuadros=N,segundos=N/FPS,audio_sha256=ha,
               diferencias=[distintos[0],distintos[-1]],corte_luz=CORTE)
    (SALIDA/'montaje.json').write_text(json.dumps(datos,indent=2)+'\n')
    print(datos)


if __name__=='__main__':
    sonido()
    imagenes=componer()
    rutas=[escribir(x,imagenes) for x in ['consulta','parpadeo']]
    cotejar(rutas)
