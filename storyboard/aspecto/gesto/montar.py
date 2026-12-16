"""Reconstruir las exposiciones y cotejar las dos copias sin modificar el animatic."""
from pathlib import Path
import hashlib
import json
import subprocess as sp
import numpy as np
from PIL import Image

from tiempos import ENTRA, SALE, BORDE, cadencia

D=Path(__file__).resolve().parent
W=D.parent/'privado'/'gesto'
R=W.parent/'continuidad'/'revision'
FF=['ffmpeg','-v','error','-threads','1']


def info(video):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams',
        '-of','json',str(video)]))['streams']


def leer(video):
    x=info(video)[0]
    datos=sp.check_output([*FF,'-i',str(video),'-map','0:v','-pix_fmt','rgb24',
                           '-f','rawvideo','-'])
    return np.frombuffer(datos,np.uint8).reshape(-1,x['height'],x['width'],3)


def reserva(base, imagenes):
    # Únicamente el borde fijo del decorado. El interior se recalcula en 3D.
    h,w=base.shape[:2]
    y,x=np.ogrid[0:h,0:w]
    a,b,c,d=BORDE
    margen=np.minimum(np.minimum(x-w*a,w*b-x),np.minimum(y-h*(1-d),h*(1-c)-y))
    mascara=np.clip((margen-3)/(w*.026),0,1).astype('f')[:,:,None]
    return [np.rint(base+(p.astype('f')-base)*mascara).astype('uint8') for p in imagenes]


def codificar(nombre,poses,imagenes):
    h,w=imagenes[0].shape[:2]
    ruta=W/(nombre+'.mp4')
    # GOP cerrado en cada corte. La misma señal y el mismo reloj de audio.
    comando=[*FF,'-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
             '-r','24','-i','-','-ss','114','-t','17','-i',str(R/'Cuentan.wav'),
             '-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','224k','-ar','48000',
             '-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-qp','17',
             '-g','36','-sc_threshold','0','-bf','0','-threads','2',
             '-movflags','+faststart',str(ruta)]
    with sp.Popen(comando,stdin=sp.PIPE) as p:
        for a,b,pixels in zip(poses,poses[1:]+[409],imagenes):
            p.stdin.write(pixels.tobytes()*(b-a))
        p.stdin.close()
        if p.wait():
            raise RuntimeError('Error al montar '+nombre)
    return ruta


def cotejar(rutas):
    firmas=[]
    for video in rutas:
        v,a=info(video)
        assert v['avg_frame_rate']=='24/1' and int(v['nb_frames'])==408
        assert v['width']*3==4*v['height'] and float(v['duration'])==17
        assert int(a['sample_rate'])==48000 and float(a['duration'])==17
        flujo=sp.check_output([*FF,'-i',str(video),'-map','0:a','-c','copy','-f','adts','-'])
        firmas.append(hashlib.sha256(flujo).hexdigest())
    assert firmas[0]==firmas[1]
    a,b=map(leer,rutas)
    distintos=np.nonzero(np.any(a!=b,axis=(1,2,3)))[0]+1
    assert list(distintos)==list(range(ENTRA,SALE)),distintos
    print('Dos copias de 408 cuadros · diferencias del',ENTRA,'al',SALE-1,'· AAC',firmas[0])
    # Plancha de control, sin añadir rótulos a los vídeos.
    filas=[a[[0,67,107]],b[[108,125,135]],b[[179,180,311]],b[[335,338,345]]]
    Image.fromarray(np.vstack([np.hstack(list(fila)) for fila in filas])).save(W/'control.jpg',quality=93)


def main():
    poses=cadencia()
    generales=leer(W/'G-poses.mkv')
    detalles=leer(W/'D-poses.mkv')
    assert len(generales)==len(poses)
    assert len(detalles)==sum(ENTRA<=f<SALE for f in poses)
    assert generales.shape[1:]==detalles.shape[1:]
    if np.max(generales[0,:8])<5:
        generales=reserva(np.array(Image.open(W/'casa.png').convert('RGB')),generales)
    alternos=iter(detalles)
    segundo=[next(alternos) if ENTRA<=f<SALE else x for f,x in zip(poses,generales)]
    rutas=[codificar('E02-ambos',poses,generales),codificar('E02-detalle',poses,segundo)]
    cotejar(rutas)


if __name__=='__main__':
    main()
