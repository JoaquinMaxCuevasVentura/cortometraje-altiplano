"""Volver a fotografiar los editables sin reconstruir decorados ni actuación."""
import argparse
import json
from pathlib import Path
import sys

import bpy


def reponer(op):
    if bpy.app.version[:2] != (4, 5):
        raise RuntimeError('Usar Blender 4.5 LTS')
    hojas = sorted(op.directorio.glob('E*/reloj.json'))
    if not hojas or set(op.escenas) - {p.parent.name for p in hojas}:
        raise ValueError('Faltan escenas en la carpeta de edición')
    for hoja in hojas:
        d = hoja.parent
        if op.escenas and d.name not in op.escenas:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(d/(d.name+'.blend')), load_ui=False, use_scripts=False)
        sc = bpy.context.scene
        reloj = json.loads(hoja.read_text(encoding='utf8'))
        assert sc.frame_end == reloj['cuadros'] and sc.render.fps/sc.render.fps_base == 24
        sc.render.resolution_x = op.ancho
        sc.render.resolution_y = op.ancho*3//4
        sc.render.resolution_percentage = 100
        sc.render.image_settings.file_format = 'PNG'
        sc.render.image_settings.color_mode = 'RGB'
        sc.render.image_settings.color_depth = '8'
        sc.render.use_persistent_data = True
        sc.cycles.device = op.dispositivo
        if op.muestras:
            sc.cycles.samples = op.muestras
        for f in reloj['poses']:
            if op.primera and f != 1:
                continue
            sc.frame_set(f)
            sc.render.filepath = str(d/f'{f:04}.png')
            bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('directorio',type=Path)
    ap.add_argument('escenas',nargs='*')
    ap.add_argument('--ancho',type=int,default=320)
    ap.add_argument('--muestras',type=int)
    ap.add_argument('--dispositivo',choices=('CPU','GPU'),default='CPU')
    ap.add_argument('--primera',action='store_true')
    op = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    op.directorio = op.directorio.resolve()
    assert op.ancho > 0 and op.ancho%8 == 0 and (op.muestras is None or op.muestras > 0)
    reponer(op)
