"""Cuatro pasajes de trabajo. Conservar el audio del mismo intervalo, sin cambiar el reloj."""
import argparse
import json
from pathlib import Path
import subprocess

# Nombre, entrada absoluta, duración, entrada del plano en el fragmento, poses y cuadros.
AIRE = [673, *range(723,866,2), 874, 913, 1003, 1441]
CORTES = [
    ('E06', 356, 19, 9, [('E06c',120)]),
    ('E07', 422, 38, 6, [('E07d',120)]),
    ('E08', 497, 28, 11, [('E08inicio',48),('E08medio',96),('E08fin',24)]),
    ('E09', 560, 32, 0, [('aire-'+str(a),b-a) for a,b in zip(AIRE,AIRE[1:])])
]


def fragmento(carpeta, pelicula, codigo, inicio, segundos, t, poses):
    n = sum(q for _,q in poses)
    assert t*24+n <= segundos*24
    lista = ['ffconcat version 1.0']
    for nombre,cuadros in poses:
        assert (carpeta/(nombre+'.png')).is_file()
        lista.extend([f"file '{nombre}.png'",'option framerate 24',f'duration {cuadros/24:.9f}'])
    lista.extend([f"file '{poses[-1][0]}.png'",'option framerate 24'])
    concat = carpeta/(codigo+'.ffconcat')
    concat.write_text('\n'.join(lista)+'\n', encoding='utf8')
    filtro = ('[0:v]scale=384:288,setsar=1[base];'
              f'[1:v]fps=24,scale=384:288,setsar=1,format=yuv420p,noise=c0_seed=1920:c0s=3:c0f=t,setpts=PTS+{t}/TB[plano];'
              f"[base][plano]overlay=enable='gte(n,{24*t})*lt(n,{24*t+n})':eof_action=repeat[v]")
    salida = carpeta/(codigo+'.mp4')
    subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-ss',str(inicio),'-t',str(segundos),
                    '-i',pelicula,'-f','concat','-safe','0','-i',concat,
                    '-filter_complex',filtro,'-map','[v]','-map','0:a','-t',str(segundos),
                    '-c:v','libx264','-preset','medium','-crf','21','-pix_fmt','yuv420p',
                    '-c:a','aac','-b:a','80k','-movflags','+faststart',salida],check=True)
    v,a = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',salida]))['streams']
    assert int(v['nb_frames'])==segundos*24 and float(v['duration'])==float(a['duration'])==segundos
    print(codigo,inicio,v['nb_frames'],a['duration'])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('carpeta',type=Path)
    p.add_argument('pelicula',type=Path)
    args=p.parse_args()
    for corte in CORTES:
        fragmento(args.carpeta,args.pelicula,*corte)
