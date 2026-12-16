"""Copia de escucha con las cartelas, el plano animado de E02 y el resto del storyboard."""
import argparse
import json
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory

from base import CARTELAS, D, DURACION, INICIO, T, TOTAL, HOJA, leer_json
from creditos import preparar

ASPECTO=D.parent/'storyboard/aspecto'
PRIV=ASPECTO/'privado'
FPS=HOJA['fps']
W,H=960,720


def ejecutar(*opciones):
    sp.run(['ffmpeg','-v','error','-nostdin','-y',*map(str,opciones)],check=True)


def guia_srt(out):
    def tc(s):
        ms=round(s*1000)
        return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
    r=[]
    for e in leer_json('voces_guion.json'):
        if e.get('sin_palabras'):
            continue
        texto=e.get('subtitulo',e['texto'])
        r.extend([str(len(r)//4+1),tc(e['in_s'])+' --> '+tc(e['out_s']),texto,''])
    (out/'Lakani-phaxi.srt').write_text('\n'.join(r)+'\n',encoding='utf8')


def copia(out,tmp,cuadros):
    fuentes=[]
    ultimo=0
    def fija(nombre,s):
        nonlocal ultimo
        if nombre in ('negro','blanco'):
            p=tmp/(nombre+'.png')
        elif nombre.startswith('credito_'):
            p=out/'cartelas'/(nombre.removeprefix('credito_')+'.png')
        else:
            p=cuadros/(nombre+'.png')
            if not p.exists():
                p=ASPECTO/'continuidad/render'/(nombre+'_A_luz.png')
        if nombre not in ('negro','blanco'):
            listo=tmp/(nombre+'.png')
            if not listo.exists():
                ejecutar('-i',p,'-vf',f'scale={W}:{H}:flags=lanczos,format=rgb24','-frames:v',1,listo)
            p=listo
        k=round(s*FPS)
        fuentes.append((p.resolve(),k))
        ultimo+=k
    ejecutar('-f','lavfi','-i',f'color=black:s={W}x{H}','-frames:v',1,tmp/'negro.png')
    ejecutar('-f','lavfi','-i',f'color=0xf0f0f0:s={W}x{H}','-frames:v',1,tmp/'blanco.png')
    grupos=[]
    def cerrar():
        grupos.append(fuentes.copy())
        fuentes.clear()
    for cod,t in T.items():
        assert ultimo==INICIO[cod]*FPS
        if cod in ('TITULO','VOZ','FIN'):
            fija('negro',t['duracion'])
            continue
        mov=PRIV/'tiempo/E02-parpadeo.mp4'
        if cod=='E02' and mov.exists():
            cerrar()
            grupos.append(mov)
            ultimo+=t['duracion']*FPS
            continue
        cambios={x['t']:x['fuente'].split(':')[-1] for x in t['imagen']}
        if cod=='E08':
            cambios={0:'E08previa',12:'E08'}
        if 'transicion' in t:
            tr=t['transicion']
            cambios[t['duracion']-tr['dur']]=tr['tipo']
        limites=sorted([*cambios,t['duracion']])
        for a,b in zip(limites,limites[1:]):
            fija(cambios[a],b-a)
    assert ultimo==TOTAL*FPS
    cerrar()
    preparar(out/'cartelas')
    fundidos=[]
    d=CARTELAS['fundido_s']
    inicio=0
    for tarjeta in CARTELAS['cartelas']:
        a,b=tarjeta['in_s'],tarjeta['out_s']
        if inicio<a:
            fija('negro',a-inicio)
        fija('credito_'+tarjeta['id'],b-a)
        # Cada fundido está limitado a su tarjeta. La película no recibe grano añadido.
        entre=f"enable='between(t,{a},{b})'"
        fundidos.extend([f"fade=in:st={a}:d={d}:"+entre, f"fade=out:st={b-d}:d={d}:"+entre])
        inicio=b
    if inicio<CARTELAS['duracion_s']:
        fija('negro',CARTELAS['duracion_s']-inicio)
    cerrar()
    assert ultimo==DURACION*FPS
    # Un solo reloj de vídeo. La única fuente de audio es el máster completo.
    opciones=[]
    nodos=[]
    for i,grupo in enumerate(grupos):
        if isinstance(grupo,list):
            lista=tmp/f'{i}.txt'
            lines=[]
            for p,k in grupo:
                lines.extend([f"file '{p.name}'",f'option framerate {FPS}',f'duration {k/FPS:.9f}'])
            lines.extend([f"file '{p.name}'",f'option framerate {FPS}'])
            lista.write_text('\n'.join(lines)+'\n',encoding='utf8')
            opciones.extend(['-f','concat','-safe','0','-i',lista])
            frames=sum(k for _,k in grupo)
        else:
            opciones.extend(['-i',grupo])
            frames=T['E02']['duracion']*FPS
        filtros=''
        if i==len(grupos)-1:
            # Grano fino, monocromo, con semilla fija y fase nueva en cada fotograma.
            tramos='+'.join(f"between(t,{c['in_s']},{c['out_s']})" for c in CARTELAS['cartelas'])
            grano=f"noise=c0_seed=3524:c0s={CARTELAS['grano_35mm']}:c0f=t:enable='{tramos}'"
            filtros=','+','.join([grano,*fundidos])
        nodos.append(f'[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},'
                     f'setsar=1,format=yuv420p,fps={FPS},trim=end_frame={frames},setpts=PTS-STARTPTS{filtros}[g{i}]')
    nodos.append(''.join(f'[g{i}]' for i in range(len(grupos)))+f'concat=n={len(grupos)}:v=1:a=0[video]')
    p=out/'Lakani-phaxi.mp4'
    ejecutar(*opciones,'-i',out/'MASTER_PROVISIONAL.wav','-filter_complex_threads',2,
             '-filter_complex',';'.join(nodos),'-map','[video]','-map',f'{len(grupos)}:a',
             '-r',str(FPS),'-fps_mode','cfr','-c:v','libx264','-threads',2,'-preset','veryfast','-crf',18,'-g',480,'-force_key_frames',TOTAL,
             '-c:a','aac','-b:a','192k','-metadata','title='+CARTELAS['titulo'],
             '-movflags','+faststart',p)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))
    for s in info['streams']:
        print(s['codec_name'],s['duration'],s['nb_frames'])
        assert abs(float(s['duration'])-ultimo/FPS)<.005
    assert int(info['streams'][0]['nb_frames'])==ultimo
    guia_srt(out)
    ejecutar('-ss',TOTAL,'-i',p,'-ss',TOTAL,'-i',out/'MASTER_PROVISIONAL.wav','-map','0:v','-c:v','copy',
             '-map','1:a','-c:a','aac','-b:a','192k','-movflags','+faststart',out/'Creditos.mp4')


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--salida',type=Path,default=D/'exportacion')
    ap.add_argument('--cuadros',type=Path,default=PRIV/'werwulf/Seleccion/render')
    args=ap.parse_args()
    with TemporaryDirectory(dir=args.salida.resolve()) as tmp:
        copia(args.salida.resolve(),Path(tmp),args.cuadros)
