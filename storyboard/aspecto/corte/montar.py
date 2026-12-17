"""Reemplazar grupos cerrados de vídeo. Copiar la pista AAC íntegra y las demás tomas."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess as sp
from tempfile import TemporaryDirectory

from PIL import Image

RAIZ = Path(__file__).resolve().parents[3]
HOJA = json.loads((RAIZ/'storyboard/montaje.json').read_text(encoding='utf8'))
CREDITOS = json.loads((RAIZ/'sonido/cartelas.json').read_text(encoding='utf8'))
FPS = HOJA['fps']
# Intervalos en cuadros absolutos, fin exclusivo. Cada extremo es un I de 63504bc.
PASAJES = [('E01',888,2078),('E04',5904,6168),('E06',8400,8880),
           ('E07',10122,10704),('E08',11928,12408),('E09',13344,14208),
           ('E13b',17568,18048)]
INICIO = {}
suma = 0
for tomo in HOJA['tomas']:
    INICIO[tomo['codigo']] = suma
    suma += tomo['duracion']*FPS
TOTAL = suma+CREDITOS['duracion_s']*FPS


def ejecutar(*args):
    sp.run(['ffmpeg','-v','error','-nostdin','-y',*args],check=True)


def info(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams']


def banda(p):
    return sp.check_output(['ffmpeg','-v','error','-i',p,'-map','0:a','-c','copy',
                            '-f','hash','-hash','sha256','-']).strip()


def pasaje(raiz,carpeta,e,a,b):
    inicio = INICIO[e]-1
    reloj = json.loads((raiz/e/'reloj.json').read_text(encoding='utf8'))
    tabla = {inicio+f:raiz/e/f'{f:04}.png' for f in reloj['poses']}
    toma = next(t for t in HOJA['tomas'] if t['codigo']==e)
    assert reloj['cuadros']==toma['duracion']*FPS
    if 'transicion' in toma:
        tr = toma['transicion']
        tabla[inicio+1+reloj['cuadros']-round(tr['dur']*FPS)] = None
    tabla[a]=tabla[max(f for f in tabla if f<=a)]
    marcas = sorted(f for f in tabla if a<=f<b)
    lista = ['ffconcat version 1.0']
    for f,g in zip(marcas,marcas[1:]+[b]):
        p = tabla[f]
        if p is None:
            img = Image.new('RGB',(960,720),'black')
        else:
            with Image.open(p) as im:
                assert 3*im.width==4*im.height
                img = im.convert('RGB').resize((960,720),Image.Resampling.BICUBIC)
        nombre = f'{e}-{f}.png'
        img.save(carpeta/nombre,compress_level=1)
        lista.extend([f"file '{nombre}'",'option framerate 24',f'duration {(g-f)/FPS:.9f}'])
    lista.extend([f"file '{nombre}'",'option framerate 24'])
    concat = carpeta/(e+'.ffconcat')
    concat.write_text('\n'.join(lista)+'\n',encoding='utf8')
    salida = carpeta/(e+'.mp4')
    ruido = CREDITOS['grano_poses']
    filtro = (f'format=yuv420p,noise=c0_seed=1920:c0s={ruido}:c0f=t:'
              f"enable='lt(n,{len(marcas)-int(tabla[marcas[-1]] is None)})',"
              'fps=24,setsar=1')
    ejecutar('-f','concat','-safe','0','-i',concat,'-vf',filtro,'-frames:v',str(b-a),
             '-an','-c:v','libx264','-preset','veryfast','-threads','2','-g','480',
             '-crf','19','-video_track_timescale','12288',salida)
    assert int(info(salida)[0]['nb_frames'])==b-a
    return salida


def montar(raiz,base,dest):
    assert FPS==24 and TOTAL==21168 and dest.resolve()!=base.resolve()
    v,audio = info(base)
    assert (v['width'],v['height'],int(v['nb_frames']),v['r_frame_rate'])==(960,720,TOTAL,'24/1')
    limites = [0]+[f for _,a,b in PASAJES for f in (a,b)]+[TOTAL]
    with TemporaryDirectory() as zona:
        tmp=Path(zona)
        # FFmpeg puede desplazar los PTS iniciales por los B frames. Utilizar
        # la duración de cada tramo en cuadros, nunca la duración del contenedor.
        marcas=','.join(f'{f/FPS:.9f}' for f in limites[1:-1])
        ejecutar('-i',base,'-map','0:v','-c','copy','-f','segment','-segment_times',
                 marcas,'-reset_timestamps','1',tmp/'%02d.mp4')
        lineas = ['ffconcat version 1.0']
        for i,(a,b) in enumerate(zip(limites,limites[1:])):
            pieza = tmp/f'{i:02}.mp4'
            assert int(info(pieza)[0]['nb_frames'])==b-a, 'Cambió la copia de referencia'
            if i%2:
                e=PASAJES[i//2][0]
                pieza=pasaje(raiz,tmp,e,a,b)
                print(e,a,b,flush=True)
            lineas.extend([f"file '{pieza.name}'",f'duration {(b-a)/FPS:.9f}'])
        indice=tmp/'todas.ffconcat'
        indice.write_text('\n'.join(lineas)+'\n',encoding='utf8')
        nueva=tmp/'completa.mp4'
        ejecutar('-f','concat','-safe','0','-i',indice,'-i',base,
                 '-map','0:v:0','-map','1:a:0','-map_metadata','1','-c','copy',
                 '-movflags','+faststart',nueva)
        v,audio = info(nueva)
        assert int(v['nb_frames'])==TOTAL and float(v['duration'])==float(audio['duration'])==882
        assert banda(nueva)==banda(base)
        pts = json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
                         '-show_packets','-show_entries','packet=pts','-of','json',nueva]))['packets']
        assert sorted(int(p['pts']) for p in pts)==list(range(0,TOTAL*512,512))
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(nueva,dest)
        print('Cuadros',TOTAL,'Audio',banda(dest).decode())


def resumen(pelicula,destino):
    """Ocho extractos sin alterar el tiempo interno de cada pasaje."""
    tramos=[(65,13),(244,14),(361,12),(424,16),(440,18),(503,21),(560,32),(730,16)]
    entradas=[]
    for inicio,duracion in tramos:
        entradas.extend(['-ss',str(inicio),'-t',str(duracion),'-i',pelicula])
    nodos=''.join(f'[{i}:v]scale=640:480:flags=lanczos,setsar=1[v{i}];' for i in range(len(tramos)))
    nodos+=''.join(f'[v{i}][{i}:a]' for i in range(len(tramos)))+'concat=n=8:v=1:a=1[v][a]'
    ejecutar(*entradas,'-filter_complex_threads','2','-filter_complex',nodos,'-map','[v]','-map','[a]',
             '-c:v','libx264','-preset','veryfast','-crf','19','-threads','2',
             '-c:a','aac','-b:a','128k','-movflags','+faststart',destino)
    v,a=info(destino)
    assert float(v['duration'])==float(a['duration'])==142


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('escenas',type=Path)
    p.add_argument('referencia',type=Path)
    p.add_argument('destino',type=Path)
    p.add_argument('--resumen',type=Path)
    args=p.parse_args()
    if args.resumen and args.resumen.resolve() in (args.destino.resolve(),args.referencia.resolve()):
        p.error('Reservar otro archivo para el resumen')
    montar(args.escenas,args.referencia,args.destino)
    if args.resumen:
        resumen(args.destino,args.resumen)
