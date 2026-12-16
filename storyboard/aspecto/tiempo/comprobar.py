"""Volver a abrir las entregas de E02. Las tolerancias de distancia se expresan en metros."""
import sys
import json
from pathlib import Path
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reloj import (BASE, SALIDA, N, CORTE, FPS, CESE, DESFASE,
                   MANO, OJO, POSES)


def numeros(o):
    return tuple(x for fila in o.matrix_world for x in fila)


def firma(cam):
    return (*numeros(cam),cam.data.lens,cam.data.sensor_width)


def revisar(variante):
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'blender/E02.blend'))
    original=firma(bpy.context.scene.camera)
    sol0=numeros(bpy.context.scene.objects['Sol del este'])
    bpy.ops.wm.open_mainfile(filepath=str(SALIDA/f'E02-{variante}.blend'))
    sc=bpy.context.scene
    assert sc.frame_start==1 and sc.frame_end==N
    r=sc.render
    assert r.fps/r.fps_base==FPS and r.resolution_x*3==r.resolution_y*4
    assert not r.use_motion_blur
    tira=sc.sequence_editor.strips[0]
    assert tira.sound.packed_file and tira.frame_start==1 and tira.frame_final_duration==N
    o=sc.objects
    g=bpy.context.evaluated_depsgraph_get()
    fijos={n:numeros(o[n]) for n in ('Piso','Piedra plana','Tirante','Cielo por el este',
             'Apoyo · pelvis','Apoyo · pelvis.001','Pie recogido','Pie recogido.001',
             'Pie recogido.002','Pie recogido.003')}
    pieza=o['Tokoro · hipótesis de agarre']
    mano=o['Mano izquierda · presión']
    vertices=[v.co.copy() for v in pieza.evaluated_get(g).data.vertices]
    puntos=[v for v in vertices if v.z<.00005]
    muestra=[v for v in vertices if v.z>.016]
    apoyo=o['Apoyo · mano y tokoro']
    roca=o['Piedra plana']
    e_camara=e_z=e_muneca=e_mano=e_union=0.
    contactos=[]
    cambios=[]
    sol=None
    ultimo=None
    cierres=[]
    for f in range(1,N+1):
        sc.frame_set(f)
        es_mano=MANO[0]<=f<MANO[1]
        es_ojo=variante=='parpadeo' and OJO[0]<=f<OJO[1]
        nombre='Detalle · mano izquierda' if es_mano else 'Detalle · el parpadeo' if es_ojo else 'Inicio E02'
        assert sc.camera.name==nombre,(f,sc.camera.name)
        assert abs(sc.view_settings.exposure-(2.17 if es_mano else 2.09 if es_ojo else 1.69))<.0001
        assert all(numeros(o[k])==v for k,v in fijos.items()),f
        e_camara=max(e_camara,max(abs(a-b) for a,b in zip(original,firma(o['Inicio E02']))))
        actual=numeros(o['Sol del este'])
        if f<CORTE:
            assert max(abs(a-b) for a,b in zip(actual,sol0))<.0001
        if sol and sol!=actual:
            cambios.append(f)
        sol=actual
        if not o['Pestaña · 2'].hide_render:
            cierres.append(f)
        m=numeros(pieza)
        if ultimo and (f<=DESFASE+1 or f>CESE or f not in POSES):
            assert m==ultimo,(f,'Objeto fuera del tiempo de la fricción')
        ultimo=m
        if f not in POSES:
            continue
        muneca=apoyo.matrix_world@V((.099,.002,.092))
        arm=o['Esqueleto · viejo']
        e_muneca=max(e_muneca,(muneca-arm.matrix_world@arm.pose.bones['forearm.L'].tail).length)
        centro=pieza.matrix_world.translation
        ok,q,_,_=roca.ray_cast(centro+V((0,0,.2)),(0,0,-1))
        assert ok
        e_z=max(e_z,abs(q.z-centro.z))
        cuenta=0
        for v in puntos:
            p=pieza.matrix_world@v
            ok,q,_,_=roca.ray_cast(p+V((0,0,.2)),(0,0,-1))
            if ok and abs(q.z-p.z)<.0001:
                cuenta+=1
        contactos.append(cuenta)
        if DESFASE<f<CORTE:
            e_union=max(e_union,max(abs(x-y) for x,y in zip(numeros(apoyo),m)))
            assert e_union<1e-6,(f,e_union)
            if variante=='consulta':
                piel=BVHTree.FromObject(mano,g)
                e_mano=max(e_mano,min(piel.find_nearest(p)[-1] for p in muestra))
    assert e_camara<1e-4 and e_muneca<1e-4 and e_z<1e-4 and e_mano<.0005
    assert min(contactos)>0
    assert cambios==[CORTE],cambios
    assert cierres==[986,987,988,989],cierres
    datos=dict(cuadros=N,formato='4:3',cambio_sol=cambios,parpado_cerrado=cierres,
               error_camara=e_camara,error_union=e_union,error_altura=e_z,minimo_apoyos=min(contactos),
               error_muneca=e_muneca,sonido_empacado=True)
    if variante=='consulta':
        datos['maxima_distancia_minima_mano_pieza']=e_mano
    print('CONTROL',variante,datos,flush=True)
    return datos


if __name__=='__main__':
    datos={k:revisar(k) for k in ('consulta','parpadeo')}
    (SALIDA/'geometria.json').write_text(json.dumps(datos,indent=2)+'\n')
