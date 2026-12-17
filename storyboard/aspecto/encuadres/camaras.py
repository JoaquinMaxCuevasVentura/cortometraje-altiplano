"""Cuadros de estudio independientes sobre las escenas animadas de Blender 4.5."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

UMBRAL = ((9.92, 7.19, 1.23), (7.25, -3., .99), 36)
PLAZA = ((9.92, 7.19, 1.23), (5.4, -3., 1.08), 32)
PLANOS = {
    'E08inicio': (36, *UMBRAL),
    'E08medio': (38, *UMBRAL),
    'E08fin': (42, *UMBRAL),
    'E06c': (43, *UMBRAL),
    'E08c': (39, *UMBRAL),
    'E09f': (40, (1.12, 1.17, 1.26), (-1.33, -.27, .45), 24),
    'E07d': (47, (.76, -1.76, 1.02), (-.54, 6., .42), 76),
    # Alternativas descartadas o pendientes de corrección de la figura.
    'E01b': (34, (.21, -.20, .53), (-.04, .54, .372), 58),
    'E09g': (40, (1.12, 1.17, 1.26), (-.4, -1.22, .38), 24),
    'E07luna': (62.125, (.748, -.27, .69), (.677, -.886, .50), 51),
    'E07luz': (62.125, (.914, -.56, 1.08), (.67, -.876, .488), 49),
    'E07alto': (62.125, (.815, -.98, 1.26), (.676, -.848, .477), 52),
    'E07mano': (62.125, (.81, -1.83, .82), (.643, -.845, .524), 62),
    'E07paño': (62.125, (.42, -1.72, .78), (.643, -.845, .495), 72),
    'E07cerca': (62.125, (.93, -1.90, .88), (.66, -.845, .535), 54),
    'E07e': (47, (1.035, -1.72, 1.02), (.30, 6., .38), 76),
    'E07f': (47, (.77, -1.63, 1.03), (.0, 6., .51), 57),
    'E09d': (38, (1.12, 1.17, 1.26), (-.528, -.91, .28), 24),
    'E09a': (38, (1.29, 1.03, 1.26), (-.86, -.85, .28), 24),
    'E09e': (38, (1.12, 1.17, 1.26), (-1.03, -.71, .28), 24),
    'E06b': (43, (9.92, 7.19, 1.23), (6., -3., .72), 40),
    'E08b': (39, (9.92, 7.19, 1.23), (6., -3., .72), 40),
    'E07b': (47, (.93, -1.59, .88), (-.3, 6., .48), 80),
    'E07c': (47, (.59, -1.52, .87), (-.05, 6., .57), 66),
    'E09b': (44, (1.09, 1.255, 1.26), (-1.13, -.49, .35), 24),
    'E09c': (44, (1.09, 1.255, 1.26), (-1.18, -.34, .44), 24),
    'E06': (43, *PLAZA),
    'E08': (39, *PLAZA),
    'E07': (47, (-.74, -.12, .85), (.48, -.715, .755), 62),
    'E09': (40, (1.29, 1.03, 1.26), (-.66, -1.02, .30), 24),
    'E01': (34, (.15, -.03, .61), (-.203, .521, .35), 60),
}


def prueba(origen, salida, nombre, ancho, muestras):
    codigo = nombre[:3]
    segundos, sitio, mira, lente = PLANOS[nombre]
    ruta = origen / codigo / (codigo+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(ruta), load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    assert sc.name == codigo and sc.render.fps == 24
    sc.frame_set(1+round(segundos*24))
    cam = sc.camera
    print('BASE', codigo, list(cam.location), cam.data.lens, cam.data.sensor_width, flush=True)
    if codigo in ('E06', 'E08'):
        puntos = {o.name: list(o.matrix_world.translation)
                  for o in sc.objects if o.name.startswith(('Ronda','Plaza ','Yatiri','Cura'))
                  and o.type == 'EMPTY' and not o.parent}
        (salida/(codigo+'.json')).write_text(json.dumps(puntos,indent=2),encoding='utf8')
    if codigo == 'E08' and nombre != 'E08':
        # El dorso de la plaza nocturna termina en un borde recto.
        # Reutilizar los tres lomos que sí se ven en la plaza de tarde.
        with bpy.data.libraries.load(str(origen/'E06'/'E06.blend'), link=False) as (_, dst):
            dst.objects = ['Lomo '+str(i) for i in range(3)]
        for lomo in dst.objects:
            sc.collection.objects.link(lomo)
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.location = sitio
    cam.rotation_euler = (Vector(mira)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = lente
    cam.data.dof.use_dof = False
    sc.cycles.samples = muestras
    sc.cycles.device = 'CPU'
    sc.render.resolution_x = ancho
    sc.render.resolution_y = ancho*3//4
    sc.render.resolution_percentage = 100
    if sc.use_nodes and 'R grano · G caída' in sc.node_tree.nodes:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'werwulf'))
        from nodos import placa
        sc.node_tree.nodes['R grano · G caída'].image = placa(ancho,ancho*3//4,1920)
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = str(salida / (nombre+'.png'))
    bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('origen',type=Path)
    p.add_argument('salida',type=Path)
    p.add_argument('tomas',nargs='*')
    p.add_argument('--ancho',type=int,default=400)
    p.add_argument('--muestras',type=int,default=6)
    args = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.salida.mkdir(exist_ok=True,parents=True)
    assert bpy.app.version[:2] == (4,5) and args.ancho%8 == 0
    for toma in args.tomas or PLANOS:
        prueba(args.origen.resolve(),args.salida.resolve(),toma,args.ancho,args.muestras)
