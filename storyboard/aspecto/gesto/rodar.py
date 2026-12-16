"""Caché de poses en vídeo. Un fotograma por postura, sin interpolación."""
from pathlib import Path
import sys
import subprocess
import argparse

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from actuar import preparar, W
from tiempos import cadencia, ENTRA, SALE, BORDE, EV_DETALLE


def toma(sc, f, destino):
    sc.frame_set(f)
    sc.render.filepath=str(destino)
    bpy.ops.render.render(write_still=True)


def rodar(detalle,ancho,muestras,recorte):
    sc,cam=preparar(ancho)
    r=sc.render
    poses=cadencia()
    if detalle:
        sc.camera=cam
        sc.view_settings.exposure+=EV_DETALLE
        poses=[f for f in poses if ENTRA<=f<SALE]
    letra='D' if detalle else 'G'
    if not detalle and recorte:
        sc.cycles.samples=6
        toma(sc,1,W/'casa.png')
        r.use_border=True
        r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=BORDE
        r.use_crop_to_border=False
    sc.cycles.samples=muestras
    sc.cycles.denoising_prefilter='FAST'
    if recorte:
        sc.cycles.glossy_bounces=1
        sc.cycles.diffuse_bounces=2
    ruta=W/(letra+'-paso.png')
    # La caché solo guarda cuadros originales. El montaje repone sus duraciones.
    proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate','24',
         '-vcodec','png','-i','-','-c:v','libx264','-pix_fmt','yuv444p','-threads','1',
         '-preset','veryfast','-crf','11',str(W/(letra+'-poses.mkv'))],stdin=subprocess.PIPE)
    try:
        for j,f in enumerate(poses):
            toma(sc,f,ruta)
            proc.stdin.write(ruta.read_bytes())
            print('POSE',letra,j+1,len(poses),f,flush=True)
    finally:
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('Falló la caché de poses')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--detalle',action='store_true')
    parser.add_argument('--ancho',type=int,default=480)
    parser.add_argument('--muestras',type=int,default=2)
    parser.add_argument('--completo',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    rodar(args.detalle,args.ancho,args.muestras,not args.completo)
