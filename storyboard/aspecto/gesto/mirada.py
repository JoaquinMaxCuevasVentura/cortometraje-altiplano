"""Comprobar dos reemplazos en detalle. Esta cámara no forma parte del montaje."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector as V

sys.dont_write_bytecode=True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from actuar import W, foco

bpy.ops.wm.open_mainfile(filepath=str(W/'E02.blend'))
sc=bpy.context.scene
sc.frame_set(336)
cam=sc.camera
p=sc.objects['Cabeza · ella'].matrix_world@V((-.032,-.08,0))
for marca in sc.timeline_markers:
    marca.camera=None
sc.animation_data_clear()
sc.camera=cam
cam.location=p+V((.033,-.471,.038))
cam.rotation_euler=(p-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=68
foco(cam,(p-cam.location).length,8)
sc.view_settings.exposure+=.4
sc.cycles.samples=4
sc.render.resolution_percentage=45
sc.cycles.denoising_prefilter='FAST'
for f in (335,338):
    sc.frame_set(f)
    sc.render.filepath=str(W/f'ojo{f}.png')
    bpy.ops.render.render(write_still=True)
