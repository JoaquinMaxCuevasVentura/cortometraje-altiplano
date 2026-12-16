"""La mano usa las mismas poses, cámara, grano y luz que en la consulta completa."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reloj import SALIDA, CENTRO, MANO, intervalo
from presion import detalle
import bpy

salida=SALIDA/'mano'
salida.mkdir(parents=True,exist_ok=True)
sc=detalle(480)
sc.cycles.denoising_prefilter='FAST'
sc.cycles.glossy_bounces=1
sc.cycles.diffuse_bounces=2
sc.cycles.samples=4
for f in intervalo(CENTRO,MANO):
    destino=salida/f'{f:04}.png'
    sc.frame_set(f)
    sc.render.filepath=str(destino)
    bpy.ops.render.render(write_still=True)
