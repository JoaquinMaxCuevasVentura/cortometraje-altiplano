"""Variantes independientes sobre el editable E04, en Blender 4.5 LTS."""
import argparse
import json
from math import atan, hypot
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V

# Metros desde el piso exterior. La luz libre se mide sobre el umbral.
# [HIPÓTESIS SIN FUENTE LOCAL] C reproduce la propuesta inicial. D conserva la casa baja.
MEDIDAS = {'C': (2., 2.90, .80, 1.70, 0.), 'D': (1.82, 2.24, .76, 1.45, .06)}
CUADROS = (217, 325, 361, 409)


def terreno(sc, p):
    suelo = sc.objects['terreno_cerca']
    ok, q, _, _ = suelo.ray_cast((p.x, p.y, 30), (0, 0, -1))
    assert ok
    return q.z


def altura(sc, casa):
    p = casa.matrix_world @ V((0, -1.65, 0))
    return terreno(sc, p) - p.z


def ajustar(sc, casa, eje, medidas):
    muro, cumbre, ancho, luz, umbral = medidas
    base = altura(sc, casa)
    alto, cima = muro + base, cumbre + base
    dintel = luz + umbral + base
    for ob in casa.children:
        nombre = ob.name.removeprefix(casa.name+'_')
        if nombre.startswith('muro_'):
            ob.location.z = alto/2
            ob.scale.z = alto/1.50
            if nombre.startswith('muro_sur'):
                ob.location.x = (1 if ob.location.x > 0 else -1)*(3.90+ancho)/4
                ob.scale.x = (3.90-ancho)/3.20
        elif nombre == 'dintel':
            ob.location.z = (dintel+alto)/2
            ob.scale.z = (alto-dintel)/.15
            ob.scale.x = ancho/.70
        elif nombre.startswith('hastial'):
            ob.scale.z = (cima-alto)/.70
            ob.location.z = alto-1.50*ob.scale.z
        elif nombre.startswith('faldon'):
            pendiente = (cima-alto)/1.65
            ob.rotation_euler.x = (-1 if ob.location.y > 0 else 1)*atan(pendiente)
            ob.scale.y = hypot(1,pendiente)/hypot(1,.70/1.65)
            ob.location.z = cima-pendiente+.11
        elif nombre.startswith(('cruz_', 'huaca')):
            ob.location.z += cima-2.20
        elif nombre.startswith('Paja del alero'):
            # Cambiar solo la caída. Mantener las irregularidades y las puntas.
            for v in ob.data.vertices:
                u = min(1, abs(v.co.y)/2.076)
                # La paja debe quedar por encima de ambos faldones.
                v.co.z += cima-2.2 + u*((alto-1.5)-(cima-2.2)) + .045 + .036*u
    # La hoja gira sobre su eje original, independiente de la raíz de la casa.
    eje.location = casa.matrix_world @ V((-ancho/2, -1.54, base+umbral+.005))
    giro = casa.rotation_euler.to_matrix()
    for pieza in eje.children:
        p = giro.inverted() @ pieza.location
        p.x *= ancho/.70
        p.z *= (luz-.01)/1.35
        pieza.location = giro @ p
        pieza.scale.x *= ancho/.70
        pieza.scale.z *= (luz-.01)/1.35
    if umbral:
        # Pieza fija de tierra, sin cambiar el arco del portazo.
        um = sc.objects[casa.name+'_dintel'].copy()
        sc.collection.objects.link(um)
        um.name = 'Umbral de tierra'
        um.location = (0, -1.475, (base+umbral)/2)
        um.scale.z = (base+umbral)/.15


def familia(sc, i):
    return sorted((o for o in sc.objects if o.name.startswith('Familia')),
                  key=lambda o: o.name)[2*i:2*i+2]


def variante(sc, opcion):
    for i, f in enumerate((217,361)):
        sc.frame_set(f)
        casa = sc.objects[f'casa_{i}_0']
        m = casa.matrix_world.copy()
        lado = 1 if i == 0 else -1
        if opcion in MEDIDAS:
            ajustar(sc, casa, sc.objects['Eje' if i == 0 else 'Eje.001'], MEDIDAS[opcion])
        if opcion == 'D':
            for j, persona in enumerate(familia(sc,i)):
                p = m @ V(((-.64-.61*j)*lado, -2.24-.27*j, 0))
                p.z = terreno(sc,p)
                persona.location = p
        if opcion != 'A':
            c = sc.camera
            c.location = m @ V((1.80*lado,-10.35,1.36))
            mira = m @ V((-.16*lado,-2.2,1.17))
            c.rotation_euler = (mira-c.location).to_track_quat('-Z','Y').to_euler()
            c.data.lens = 55
            for dato, prop in ((c,'location'),(c,'rotation_euler'),(c.data,'lens')):
                dato.keyframe_insert(data_path=prop,frame=f)
    for accion in bpy.data.actions:
        for capa in accion.layers:
            for tramo in capa.strips:
                for canales in tramo.channelbags:
                    for fc in canales.fcurves:
                        for pt in fc.keyframe_points:
                            pt.interpolation = 'CONSTANT'


def medir(sc, i):
    casa = sc.objects[f'casa_{i}_0']
    dintel = sc.objects[casa.name+'_dintel']
    p = casa.matrix_world @ V((0,-1.65,0))
    p.z = terreno(sc,p)
    q = p.copy()
    q.z = min((dintel.matrix_world @ V(v)).z for v in dintel.bound_box)
    def imagen(v):
        return world_to_camera_view(sc,sc.camera,v).y
    umbral = next((o for o in casa.children if o.name.startswith('Umbral de tierra')),None)
    if umbral:
        p.z = max((umbral.matrix_world @ V(v)).z for v in umbral.bound_box)
    vano = imagen(q)-imagen(p)
    datos = dict(enterrado=altura(sc,casa), luz_libre=q.z-p.z,
                 fraccion_vano=vano, figuras=[])
    dg = bpy.context.evaluated_depsgraph_get()
    for persona in familia(sc,i):
        assert abs(terreno(sc,persona.location)-persona.location.z) < .0001
        puntos = []
        for obj in persona.children_recursive:
            if obj.type == 'MESH' and not obj.hide_render:
                ev = obj.evaluated_get(dg)
                mw = ev.matrix_world
                puntos.extend(mw @ v.co for v in ev.data.vertices)
        bajo, alto = min(puntos,key=lambda v:v.z), max(puntos,key=lambda v:v.z)
        # El contorno proyectado incluye el sombrero y los pies.
        proy = sc.camera.calc_matrix_camera(dg,x=4,y=3) @ sc.camera.matrix_world.inverted()
        ys = [(v.y/v.w+1)/2 for v in (proy @ p.to_4d() for p in puntos)]
        h = max(ys)-min(ys)
        datos['figuras'].append(dict(altura=alto.z-bajo.z, fraccion=h, figura_sobre_vano=h/vano))
    return datos


def ejecutar(args):
    assert bpy.app.version[:2] == (4,5)
    args.salida.mkdir(exist_ok=True,parents=True)
    for opcion in args.variantes:
        bpy.ops.wm.open_mainfile(filepath=str(args.escena),load_ui=False,use_scripts=False)
        sc = bpy.context.scene
        assert sc.name == 'E04' and sc.frame_end == 960 and sc.render.fps == 24
        variante(sc,opcion)
        sc.render.resolution_x = args.ancho
        sc.render.resolution_y = args.ancho*3//4
        sc.render.resolution_percentage = 100
        # La viñeta empacada en el editable mide 320 × 240. Igualar su
        # tamaño al render. Su canal de grano permanece silenciado.
        if sc.use_nodes:
            sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'werwulf'))
            from nodos import placa
            sc.node_tree.nodes['R grano · G caída'].image = placa(
                sc.render.resolution_x,sc.render.resolution_y,1920)
        sc.cycles.samples = args.muestras
        sc.render.image_settings.file_format = 'PNG'
        datos = {}
        cuadros = CUADROS
        if args.secuencia:
            reloj = json.loads(args.escena.with_name('reloj.json').read_text(encoding='utf8'))
            cuadros = [k for k in reloj['poses'] if 217 <= k < 481]
            assert set(CUADROS) <= set(cuadros)
        for f in cuadros:
            sc.frame_set(f)
            i = int(f >= 361)
            eje = sc.objects['Eje.001' if i else 'Eje']
            if f in CUADROS:
                assert abs(eje.rotation_euler.z - (1.39 if f in (217,361) else 0)) < 1e-4
            if f in (217,361):
                datos[f] = medir(sc,i)
                print('ESCALA',opcion,f,datos[f],flush=True)
            if args.abiertas and f in (325,409):
                continue
            sc.render.filepath = str(args.salida / f'{opcion}-{f}.png')
            bpy.ops.render.render(write_still=True)
        (args.salida / f'{opcion}.json').write_text(json.dumps(datos,indent=2),encoding='utf8')
        if args.guardar and opcion!='A':
            sc.frame_set(1)
            sc.render.filepath = '//poses/'
            bpy.ops.wm.save_as_mainfile(filepath=str(args.salida/f'E04-{opcion}.blend'),compress=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('escena',type=Path)
    ap.add_argument('salida',type=Path)
    ap.add_argument('--variantes',default='ABCD')
    ap.add_argument('--ancho',type=int,default=480)
    ap.add_argument('--muestras',type=int,default=6)
    modo=ap.add_mutually_exclusive_group()
    modo.add_argument('--abiertas',action='store_true')
    modo.add_argument('--secuencia',action='store_true')
    ap.add_argument('--guardar',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert args.ancho%8==0 and set(args.variantes)<=set('ABCD')
    args.escena,args.salida=args.escena.resolve(),args.salida.resolve()
    ejecutar(args)
