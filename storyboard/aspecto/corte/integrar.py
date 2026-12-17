"""Integración no destructiva sobre los catorce editables de Ritmo, Blender 4.5."""
import argparse
import json
import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

L = Path(__file__).resolve().parent
A = L.parent
sys.path[:0] = [str(p) for p in (L, A/'encuadres', A/'escala', A/'werwulf',
                                  A.parent, A.parents[1]/'pruebas/P-006_codex_3d/codex')]
from camaras import PLANOS, UMBRAL
from contacto import brazo, apretar
from cotejar import variante, medir
from nodos import placa

NUEVAS = ('E01','E04','E06','E07','E08','E09','E13b')
DETALLE = ((-.247,-.104,.48),(-.308,.50,.361),68)


def escalonar():
    for accion in bpy.data.actions:
        for capa in accion.layers:
            for tramo in capa.strips:
                for canales in tramo.channelbags:
                    for fc in canales.fcurves:
                        for pt in fc.keyframe_points:
                            pt.interpolation='CONSTANT'


def clave(c,f):
    for obj,atributo in [(c,'location'),(c,'rotation_euler'),(c.data,'lens')]:
        obj.keyframe_insert(data_path=atributo,frame=f)


def insertar(sc,poses,a,b,plano,nombre):
    c = sc.camera
    sc.frame_set(a-1)
    # La cámara también puede haber sido totalmente estática hasta aquí.
    clave(c,a-1)
    sc.frame_set(b)
    clave(c,b)
    sc.frame_set(a)
    sitio,mira,lente = plano
    c.location = sitio
    c.rotation_euler = (V(mira)-V(sitio)).to_track_quat('-Z','Y').to_euler()
    c.data.lens = lente
    clave(c,a)
    poses.update((a,b))
    sc.timeline_markers.new(nombre,frame=a)
    sc.timeline_markers.new('Regreso · '+nombre,frame=b)


def aire(sc,poses):
    c = sc.camera
    sc.frame_set(721)
    inicio = c.location.copy()
    q = c.rotation_euler.to_quaternion()
    _,fin,blanco,lente = PLANOS['E09f']
    assert c.data.lens == lente
    final = (V(blanco)-V(fin)).to_track_quat('-Z','Y')
    c.animation_data_clear()
    c.rotation_mode = 'QUATERNION'
    for f in range(721,866,2):
        x = (f-721)/144
        x = x*x*(3-2*x)
        c.location = inicio.lerp(V(fin),x)
        c.rotation_quaternion = q.slerp(final,x)
        for prop in ('location','rotation_quaternion'):
            c.keyframe_insert(data_path=prop,frame=f)
        if f>721:
            poses.add(f)
    sc.timeline_markers.new('Se despeja el lateral',frame=721)
    sc.timeline_markers.new('Se detiene la cámara',frame=865)


def intervenir(sc,poses,base):
    e = sc.name
    if e=='E01':
        brazo(sc)
        insertar(sc,poses,793,889,DETALLE,'El cardenal')
        return poses
    if e=='E04':
        variante(sc,'D')
        for i,f in enumerate((217,361)):
            sc.frame_set(f)
            m = medir(sc,i)
            assert abs(m['luz_libre']-1.45)<1e-4
            assert 1.27<m['figuras'][1]['figura_sobre_vano']<1.30
        return {f for f in poses if 217<=f<481}
    if e=='E06':
        insertar(sc,poses,1033,1153,UMBRAL,'Desde la casa · tarde')
        return {1033,1153}
    if e=='E07':
        apretar(sc)
        insertar(sc,poses,1105,1225,PLANOS['E07d'][1:],'Segunda llamada')
        return {f for f in poses if 1105<=f<1537}
    if e=='E08':
        insertar(sc,poses,865,1033,UMBRAL,'Desde la casa · noche')
        with bpy.data.libraries.load(str(base/'E06/E06.blend'),link=False) as (_,dst):
            dst.objects = [f'Lomo {i}' for i in range(3)]
        for cerro in dst.objects:
            sc.collection.objects.link(cerro)
            for f,oculto in ((1,True),(865,False),(1033,True)):
                for canal in ('hide_render','hide_viewport'):
                    setattr(cerro,canal,oculto)
                    cerro.keyframe_insert(data_path=canal,frame=f)
        return {f for f in poses if 865<=f<=1033}
    if e=='E09':
        aire(sc,poses)
        return {f for f in poses if f>=723}
    if e=='E13b':
        c = sc.camera.data
        c.animation_data_clear()
        c.dof.focus_distance = .925
        sc.timeline_markers.clear()
        sc.timeline_markers.new('Las huellas ya están',frame=1)
        poses.clear()
        poses.add(1)
        return {1}
    raise ValueError(e)


def integrar(args,e):
    origen = args.origen/e
    salida = args.salida/e
    salida.mkdir(parents=True,exist_ok=True)
    archivo = e+'.blend'
    if e not in NUEVAS:
        for nombre in (archivo,'reloj.json'):
            shutil.copy2(origen/nombre,salida/nombre)
        return
    bpy.ops.wm.open_mainfile(filepath=str(origen/archivo),load_ui=False,use_scripts=False)
    sc = bpy.context.scene
    reloj = json.loads((origen/'reloj.json').read_text(encoding='utf8'))
    assert sc.name==e and sc.frame_end==reloj['cuadros'] and sc.render.fps==24
    poses = set(reloj['poses'])
    nuevas = intervenir(sc,poses,args.origen)
    escalonar()
    sc.frame_set(1)
    sc.render.use_motion_blur = False
    sc.render.filepath = '//poses/'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    reloj.update(poses=sorted(poses),marcas={m.name:m.frame for m in sc.timeline_markers},
                 renovadas=sorted(nuevas))
    (salida/'reloj.json').write_text(json.dumps(reloj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    bpy.ops.wm.save_as_mainfile(filepath=str(salida/archivo),compress=True)
    # Reabrir también antes del render para detectar diferencias al guardar.
    bpy.ops.wm.open_mainfile(filepath=str(salida/archivo),load_ui=False,use_scripts=False)
    sc = bpy.context.scene
    if args.solo_escenas:
        return
    sc.render.use_persistent_data = True
    sc.cycles.device = args.dispositivo
    for f in sorted(poses if args.completas else nuevas):
        sc.frame_set(f)
        ancho = max(512,args.ancho) if (e,f)==('E01',793) else args.ancho
        sc.cycles.samples = max(12,args.muestras) if (e,f)==('E01',793) else args.muestras
        sc.render.resolution_x = ancho
        sc.render.resolution_y = ancho*3//4
        if sc.use_nodes and 'R grano · G caída' in sc.node_tree.nodes:
            img = sc.node_tree.nodes['R grano · G caída']
            if tuple(img.image.size)!=(ancho,ancho*3//4):
                img.image = placa(ancho,ancho*3//4,1920)
        sc.render.filepath = str(salida/f'{f:04}.png')
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('origen',type=Path)
    p.add_argument('salida',type=Path)
    p.add_argument('escenas',nargs='*')
    p.add_argument('--solo-escenas',action='store_true')
    p.add_argument('--completas',action='store_true')
    p.add_argument('--ancho',type=int,default=320)
    p.add_argument('--muestras',type=int,default=4)
    p.add_argument('--dispositivo',choices=('CPU','GPU'),default='CPU')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    a.origen,a.salida = a.origen.resolve(),a.salida.resolve()
    assert a.origen!=a.salida and a.ancho>0 and a.ancho%8==0 and a.muestras>0
    assert bpy.app.version[:2]==(4,5)
    for e in a.escenas or sorted(x.parent.name for x in a.origen.glob('E*/reloj.json')):
        integrar(a,e)
