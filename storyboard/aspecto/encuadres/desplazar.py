"""Recorrido alternativo en E09. No escribe el editable ni modifica la mezcla."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from camaras import PLANOS

raiz, salida = [Path(arg).resolve() for arg in sys.argv[sys.argv.index('--')+1:]]
salida.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(raiz/'E09'/'E09.blend'), load_ui=False, use_scripts=False)
sc = bpy.context.scene
assert bpy.app.version[:2] == (4,5) and sc.name == 'E09' and sc.render.fps == 24
cam = sc.camera
sc.frame_set(1+30*24)
origen = cam.location.copy()
rot = cam.rotation_euler.to_quaternion()
_, hasta, centro, lente = PLANOS['E09f']
final = (Vector(centro)-Vector(hasta)).to_track_quat('-Z','Y')
assert cam.data.lens == lente
cam.animation_data_clear()
cam.rotation_mode = 'QUATERNION'
sc.cycles.device = 'CPU'
sc.cycles.samples = 4
sc.render.resolution_x, sc.render.resolution_y = 320, 240
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
# Desde 09:20 a 09:52. Solo calcular los cambios efectivos de actuación o cámara.
for f in (673, *range(723,866,2), 874, 913, 1003):
    sc.frame_set(f)
    x = min(1,max(0,(f-721)/144))
    x = x*x*(3-2*x)
    cam.location = origen.lerp(Vector(hasta),x)
    cam.rotation_quaternion = rot.slerp(final,x)
    sc.render.filepath = str(salida/f'aire-{f}.png')
    bpy.ops.render.render(write_still=True)
