"""Dos exposiciones de control a cuadro completo, una a cada lado del corte."""
from pathlib import Path
import sys
import bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reloj import SALIDA,CORTE
bpy.ops.wm.open_mainfile(filepath=str(SALIDA/'E02-consulta.blend'))
sc=bpy.context.scene
sc.render.resolution_percentage=80
sc.cycles.samples=8
for f,n in [(CORTE-1,'Antes'),(CORTE,'Despues')]:
    sc.frame_set(f)
    sc.render.filepath=str(SALIDA/(n+'.png'))
    bpy.ops.render.render(write_still=True)
