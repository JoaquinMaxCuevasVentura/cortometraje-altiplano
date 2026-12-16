"""Cotejos de las copias con A y de la variación temporal en el H.264."""
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
P = json.loads((AQUI/'revelado.json').read_text())
D = AQUI.parent/'privado'/'werwulf'/P['version']
R = D/'render'


def imagen(ruta):
    with Image.open(ruta) as im:
        assert im.width*3 == im.height*4
        return np.asarray(im.convert('RGB'), dtype='i2')


def imagenes():
    filas = []
    for c in sorted(c for f in P['familias'].values() for c in f['tomas']):
        a = imagen(AQUI.parent/'continuidad'/'render'/(c+'_A_luz.png'))
        nuevo, gris, orto = [imagen(R/m/(c+'_0001.png')) for m in ('A','Gris','GB')]
        w = imagen(R/(c+'.png'))
        assert a.shape == w.shape == nuevo.shape == gris.shape == orto.shape
        assert (R/(c+'.png')).stat().st_size < 3_000_000
        delta = abs(a-nuevo)
        fila = dict(cuadro=c, maximo_A=int(delta.max()), media_A=float(delta.mean()),
                    diferencia_grises=float(abs(gris-orto).mean()),
                    diferencia_W=float(abs(a-w).mean()),
                    casi_negro_pct=float(100*(w.max(axis=2)<5).mean()))
        print(c, *(round(v, 4) for v in list(fila.values())[1:]), flush=True)
        assert delta.max() <= 1 and fila['diferencia_grises']>0 and fila['diferencia_W']>0
        tonos = {}
        for nombre, im in [('W',w), ('T',imagen(D.parent/'T'/'render'/(c+'.png'))),
                           ('T+',imagen(D.parent/'Tierra-mas'/'render'/(c+'.png'))), ('A',a)]:
            tonos[nombre] = round(float(np.ptp(im, axis=2).mean()), 4)
        fila['separacion'] = tonos
        print('COLOR', c, tonos)
        filas.append(fila)
    assert len(filas)==len({x['cuadro'] for x in filas})==19
    return filas


def movimiento(directorio=D):
    ruta = str(directorio/'Grano-24p.mp4')
    meta = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                                             '-of','json',ruta]))['streams'][0]
    assert (meta['nb_frames'],meta['r_frame_rate']) == ('144','24/1')
    cmd = ['ffmpeg','-v','error','-threads','1','-i',ruta,'-f','rawvideo','-pix_fmt','gray','-']
    salida = {}
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        for c in ('E01','E02','E08'):
            medias, cambios = [], []
            for i in range(48):
                actual = np.frombuffer(proc.stdout.read(1280*960),dtype='u1').astype('i2')
                assert len(actual)==1280*960
                medias.append(actual.mean())
                if i:
                    cambios.append(abs(actual-previo).mean())
                previo = actual
            deriva = float(np.ptp(medias))
            salida[c] = dict(oscilacion_media=deriva, cambio_minimo=float(min(cambios)))
            print(c,salida[c])
            assert deriva<1 and min(cambios)>.1
    assert proc.returncode==0
    return salida


if __name__ == '__main__':
    medicion = dict(cuadros=imagenes(), grano=movimiento(),
                    grano_mas=movimiento(D.parent/'Tierra-mas'))
    (D/'control.json').write_text(json.dumps(medicion,indent=2)+'\n')
