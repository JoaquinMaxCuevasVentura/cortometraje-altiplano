"""Montar el tramo de E04 a velocidad real, con el audio del mismo intervalo."""
from pathlib import Path
import argparse
import json
import subprocess


def montar(reloj, carpeta, video):
    hoja = json.loads((Path(__file__).resolve().parents[2]/'montaje.json').read_text(encoding='utf8'))
    fps = hoja['fps']
    t = 0
    for region in hoja['tomas']:
        if region['codigo']=='E04':
            break
        t += region['duracion']
    datos = json.loads(reloj.read_text(encoding='utf8'))
    a, b = datos['marcas']['Rechazo 1'], datos['marcas']['El pueblo']
    assert (fps,t,a,b) == (24,237,217,481)
    fotos = [k for k in datos['poses'] if a<=k<b]
    lista = ['ffconcat version 1.0']
    for f,g in zip(fotos,fotos[1:]+[b]):
        nombre = f'D-{f}.png'
        if not (carpeta/nombre).is_file():
            raise FileNotFoundError(carpeta/nombre)
        lista.extend([f"file '{nombre}'",f'option framerate {fps}',f'duration {(g-f)/fps:.9f}'])
    lista.extend([f"file '{nombre}'",f'option framerate {fps}'])
    ruta = carpeta/'portazos.ffconcat'
    ruta.write_text('\n'.join(lista)+'\n', encoding='utf8')
    salida = carpeta/'E04-portazos.mp4'
    subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','0','-i',ruta,
                    '-ss',str(t+(a-1)/fps),'-i',video,'-map','0:v','-map','1:a','-t',str((b-a)/fps),
                    '-vf','format=yuv420p,noise=c0_seed=1920:c0s=3:c0f=t,fps=24,setsar=1',
                    '-c:v','libx264','-crf','17','-c:a','aac','-b:a','128k','-movflags','+faststart',salida],
                   check=True)
    v,audio = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',salida]))['streams']
    assert int(v['nb_frames'])==b-a and float(v['duration'])==float(audio['duration'])==11
    print(salida,v['nb_frames'],audio['duration'])


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('reloj',type=Path)
    ap.add_argument('carpeta',type=Path)
    ap.add_argument('video',type=Path)
    args=ap.parse_args()
    montar(args.reloj,args.carpeta,args.video)
