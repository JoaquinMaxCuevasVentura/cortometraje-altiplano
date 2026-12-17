"""Copia de escucha o de animación. Las dos comparten reloj, mezcla y cierre."""
import argparse
import json
import subprocess as sp
from shutil import copyfile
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


def poses(directorio,cod,toma,tmp):
    """Intervalos cerrados por la siguiente pose. Una ausencia debe parar el montaje."""
    raiz=directorio/cod
    reloj=json.loads((raiz/'reloj.json').read_text(encoding='utf8'))
    n=toma['duracion']*FPS
    if not reloj['poses'] or n!=reloj['cuadros'] or reloj['poses']!=sorted(set(reloj['poses'])) or reloj['poses'][0]!=1:
        raise ValueError('Reloj incompleto en '+cod)
    cortes={f-1:raiz/f'{f:04}.png' for f in reloj['poses']}
    tr=toma.get('transicion')
    if tr:
        cortes[n-round(FPS*tr['dur'])]=tmp/(tr['tipo']+'.png')
    indices=sorted(cortes)
    if indices[-1]>=n:
        raise ValueError('Una pose excede la duración de '+cod)
    for a,b in zip(indices,indices[1:]+[n]):
        p=cortes[a]
        if not p.is_file():
            raise FileNotFoundError(p)
        yield p,b-a


def copia(out,tmp,cuadros,animacion=None,master=None):
    master=master or out/'MASTER_PROVISIONAL.wav'
    if not master.is_file():
        raise FileNotFoundError(master)
    fuentes=[]
    ultimo=0
    def fija(nombre,s):
        nonlocal ultimo
        if nombre in ('negro','blanco'):
            p=tmp/(nombre+'.png')
            if animacion and ultimo>=TOTAL*FPS:
                p=tmp/'fondo.png'
                if not p.exists():
                    ejecutar('-f','lavfi','-i',f'color=black:s={W}x{H}','-frames:v',1,p)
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
    w,h=W,H
    if animacion:
        from PIL import Image
        with Image.open(animacion/'E01/0001.png') as foto:
            w,h=foto.size
        if 3*w!=4*h:
            raise ValueError('Las poses deben ser 4:3')
    ejecutar('-f','lavfi','-i',f'color=black:s={w}x{h}','-frames:v',1,tmp/'negro.png')
    ejecutar('-f','lavfi','-i',f'color=0xf0f0f0:s={w}x{h}','-frames:v',1,tmp/'blanco.png')
    grupos=[]
    def cerrar():
        if fuentes:
            grupos.append(fuentes.copy())
        fuentes.clear()
    for cod,t in T.items():
        assert ultimo==INICIO[cod]*FPS
        if cod in ('TITULO','VOZ','FIN'):
            fija('negro',t['duracion'])
            continue
        mov=PRIV/'tiempo/E02-parpadeo.mp4'
        if animacion and (cod!='E02' or (animacion/'E02/reloj.json').is_file()):
            for p,k in poses(animacion,cod,t,tmp):
                fuentes.append((p,k))
                ultimo+=k
            continue
        if cod=='E02' and (mov.exists() or animacion):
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
        # Cada fundido está limitado a su tarjeta.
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
            for j,(p,k) in enumerate(grupo):
                # Todas las fuentes de la misma lista deben llegar a tamaño uniforme.
                # El blanco y los negros de transición se preparan en el tamaño de la toma.
                if animacion and i!=len(grupos)-1 and p.parent!=tmp:
                    nombre=f'pose_{i}_{j}.png'
                    copyfile(p,tmp/nombre)
                else:
                    nombre=p.name
                lines.extend([f"file '{nombre}'",f'option framerate {FPS}',f'duration {k/FPS:.9f}'])
            lines.extend([f"file '{nombre}'",f'option framerate {FPS}'])
            lista.write_text('\n'.join(lines)+'\n',encoding='utf8')
            opciones.extend(['-f','concat','-safe','0','-i',lista])
            frames=sum(k for _,k in grupo)
        else:
            opciones.extend(['-i',grupo])
            frames=T['E02']['duracion']*FPS
        filtros=''
        previos=''
        pelicula=''
        if animacion and i!=len(grupos)-1:
            # El grano de E02 ya está en su copia aprobada a 480. Reducirlo
            # antes de la capa común. Evitar todo ruido en negros y blanco.
            if not isinstance(grupo,list):
                previos='gblur=sigma=0.62,'
            nivel=CARTELAS['grano_poses']
            if nivel:
                exentos=[str(j) for j,(p,_) in enumerate(grupo) if p.parent==tmp] if isinstance(grupo,list) else []
                saltar='+'.join('eq(n,'+j+')' for j in exentos)
                solo=f":enable='not({saltar})'" if saltar else ''
                pelicula=f'noise=c0_seed=1920:c0s={nivel}:c0f=t{solo},'
        if i==len(grupos)-1:
            # Grano fino, monocromo, con semilla fija y fase nueva en cada fotograma.
            tramos='+'.join(f"between(t,{c['in_s']},{c['out_s']})" for c in CARTELAS['cartelas'])
            grano=f"noise=c0_seed=3524:c0s={CARTELAS['grano_35mm']}:c0f=t:enable='{tramos}'"
            filtros=','+','.join([grano,*fundidos])
        nodos.append(f'[{i}:v]{previos}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},'
                     f'setsar=1,format=yuv420p,{pelicula}fps={FPS},trim=end_frame={frames},setpts=PTS-STARTPTS{filtros}[g{i}]')
    nodos.append(''.join(f'[g{i}]' for i in range(len(grupos)))+f'concat=n={len(grupos)}:v=1:a=0[video]')
    p=out/'Lakani-phaxi.mp4'
    ejecutar(*opciones,'-i',master,'-filter_complex_threads',2,
             '-filter_complex',';'.join(nodos),'-map','[video]','-map',f'{len(grupos)}:a',
             '-r',str(FPS),'-fps_mode','cfr','-c:v','libx264','-threads',2,'-preset','veryfast','-crf',19 if animacion else 18,'-g',480,'-force_key_frames',TOTAL,
             '-c:a','aac','-b:a','192k','-metadata','title='+CARTELAS['titulo'],
             '-movflags','+faststart',p)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))
    for s in info['streams']:
        print(s['codec_name'],s['duration'],s['nb_frames'])
        assert abs(float(s['duration'])-ultimo/FPS)<.005
    assert int(info['streams'][0]['nb_frames'])==ultimo
    guia_srt(out)
    ejecutar('-ss',TOTAL,'-i',p,'-ss',TOTAL,'-i',master,'-map','0:v','-c:v','copy',
             '-map','1:a','-c:a','aac','-b:a','192k','-movflags','+faststart',out/'Creditos.mp4')


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--salida',type=Path,default=D/'exportacion')
    ap.add_argument('--cuadros',type=Path,default=PRIV/'werwulf/Seleccion/render')
    ap.add_argument('--animacion',type=Path,help='Directorio de poses con un reloj.json por toma')
    ap.add_argument('--master',type=Path,help='Mezcla continua de la copia de escucha')
    args=ap.parse_args()
    args.salida.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=args.salida.resolve()) as tmp:
        copia(args.salida.resolve(),Path(tmp),args.cuadros,args.animacion.resolve() if args.animacion else None,args.master)
