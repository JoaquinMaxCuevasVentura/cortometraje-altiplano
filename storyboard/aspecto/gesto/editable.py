"""Empacar el fragmento de sonido y verificar la copia después de reabrirla."""
import json
from pathlib import Path
import subprocess
import sys
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from actuar import preparar, W, R
from tiempos import ENTRA, SALE, cadencia, PARPADO, EV_DETALLE


def guardar():
    sc,cam=preparar(960)
    principal=sc.camera
    exp=sc.view_settings.exposure
    for marca in sc.timeline_markers:
        f=marca.frame
        if f in (1,ENTRA,SALE):
            marca.camera=cam if f==ENTRA else principal
            sc.view_settings.exposure=exp+(EV_DETALLE if f==ENTRA else 0)
            sc.view_settings.keyframe_insert(data_path='exposure',frame=f)
    for curva in sc.animation_data.action.fcurves:
        for punto in curva.keyframe_points:
            punto.interpolation='CONSTANT'
    sonido=W/'E02.flac'
    subprocess.run(['ffmpeg','-y','-v','error','-ss','114','-i',str(R/'Cuentan.wav'),
                    '-t','17','-c:a','flac',str(sonido)],check=True)
    seq=sc.sequence_editor_create()
    seq.strips.new_sound('01:54 · mezcla provisional',str(sonido),1,1)
    sc.render.use_sequencer=False
    sc.render.filepath='//fotogramas/E02_'
    sc.frame_set(1)
    sc.cycles.samples=12
    sc['referencia']='01:54 a 02:11 · 48 kHz · sin voces grabadas'
    sc['agarre']='HIPÓTESIS SIN FUENTE LOCAL'
    sc['detalle']='Desde 109 hasta 180 inclusive. Cámara y exposición locales en los marcadores.'
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'E02.blend'),compress=True)


def comprobar():
    bpy.ops.wm.open_mainfile(filepath=str(W/'E02.blend'))
    sc=bpy.context.scene
    assert sc.render.fps==24 and sc.frame_end==408 and not sc.render.use_motion_blur
    assert sc.sequence_editor.strips[0].sound.packed_file
    o=sc.objects
    g=bpy.context.evaluated_depsgraph_get()
    plano=o['Piedra plana']
    apoyo=o['Apoyo · mano y tokoro']
    instrumento=o['Tokoro · hipótesis de agarre']
    mano=o['Mano izquierda · presión']
    vertices=[v.co.copy() for v in instrumento.evaluated_get(g).data.vertices]
    base=[p for p in vertices if p.z<.00005]
    assert base
    piel=BVHTree.FromObject(mano,g)
    distancias=[piel.find_nearest(p)[-1] for p in vertices]
    print('DISTANCIA',min(distancias),sum(d<.0005 for d in distancias))
    assert min(distancias)<.0005
    min_yema=min(v.co.z for v in mano.evaluated_get(g).data.vertices)
    assert min_yema>0
    registro={}
    for n in ('Piedra plana','Piso','Tierra apisonada','Tirante','Inicio E02',
              'Apoyo · pelvis','Apoyo · pelvis.001','Pie recogido','Pie recogido.002',
              'Sol del este','Cielo por el este'):
        registro[n]=o[n].matrix_world.copy()
    maximo=0
    desajuste=0
    arm=o["Esqueleto · viejo"]
    previo=None
    anclas=[]
    poses=cadencia()
    for f in range(1,409):
        sc.frame_set(f)
        assert (sc.camera==o['Detalle · mano izquierda'])==(ENTRA<=f<SALE)
        assert all(o[n].matrix_world==v for n,v in registro.items())
        assert len([x for x in sc.objects if x.name.startswith('Pestaña ·') and not x.hide_render])==2
        estado=PARPADO[max(n for n in PARPADO if n<=f)]
        assert all(x.hide_render==(not x.name.startswith(f'Pestaña · {estado}'))
                   for x in sc.objects if x.name.startswith('Pestaña ·'))
        matriz=apoyo.matrix_world.copy()
        if f not in poses or f>313:
            assert matriz==previo,(f,'movimiento durante una retención')
        previo=matriz
        if f not in poses:
            continue
        # Cota del punto de apoyo central y de la huella efectiva sobre la laja.
        muneca=matriz@V((.099,.002,.092))
        extremo=arm.matrix_world@arm.pose.bones['forearm.L'].tail
        desajuste=max(desajuste,(muneca-extremo).length)
        punto=matriz.translation
        hit,pos,_,_=plano.ray_cast(punto+V((0,0,.2)),(0,0,-1))
        assert hit
        maximo=max(maximo,abs(pos.z-punto.z))
        contactos=0
        for p in base:
            q=matriz@p
            hit,pos,_,_=plano.ray_cast(q+V((0,0,.2)),(0,0,-1))
            if hit and abs(q.z-pos.z)<.0001:
                contactos+=1
        anclas.append(contactos)
    assert desajuste<.0001
    assert maximo<.0001 and min(anclas)>0
    datos=dict(cuadros=408,poses=len(poses),detalle=sum(ENTRA<=f<SALE for f in poses),
               error_maximo_apoyo_m=maximo,minimo_vertices_apoyados=min(anclas),
               distancia_minima_mano_objeto_m=min(distancias),altura_minima_dedo_m=min_yema,
               error_muneca_m=desajuste,sonido_empacado=True)
    print('CONTROL',datos,flush=True)
    (W/'control.json').write_text(json.dumps(datos,indent=2)+'\n')


if __name__=='__main__':
    guardar()
    comprobar()
