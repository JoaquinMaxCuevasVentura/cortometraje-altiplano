"""Calcular únicamente exposiciones nuevas. Los cortes conservan el reloj de montaje."""
import sys
from pathlib import Path
import bpy

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reloj import SALIDA, CORTE, ANTES, DESPUES, CENTRO, OJO, intervalo
from consulta import preparar
from tiempos import BORDE


def toma(sc,f,ruta):
    sc.frame_set(f)
    sc.render.filepath=str(ruta)
    bpy.ops.render.render(write_still=True)
    print('POSE',ruta.name,f,flush=True)


def rodar():
    sc=preparar(480)
    for nombre in ['casa','ojos']:
        (SALIDA/nombre).mkdir(exist_ok=True)
    sc.cycles.samples=6
    toma(sc,CORTE,SALIDA/'pared.png')
    sc.cycles.denoising_prefilter='FAST'
    sc.cycles.glossy_bounces=1
    sc.cycles.diffuse_bounces=2
    sc.cycles.samples=2
    r=sc.render
    r.use_border=True
    r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=BORDE
    r.use_crop_to_border=False
    for f in ANTES+DESPUES:
        toma(sc,f,SALIDA/'casa'/f'{f:04}.png')
    r.use_border=False
    sc.cycles.samples=4
    for f in intervalo(CENTRO,OJO):
        toma(sc,f,SALIDA/'ojos'/f'{f:04}.png')


if __name__=='__main__':
    rodar()
