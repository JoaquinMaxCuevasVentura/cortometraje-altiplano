"""Control en Blender y preparación de los catorce originales para empaquetar."""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'tiempo'))
from reloj import POSES, OJO, SALIDA, hoja, FPS


def firma(c):
    return [x for fila in c.matrix_world for x in fila]+[c.data.lens,c.data.sensor_width]


def contacto(sc, nombre, a, b):
    raiz=sc.objects[nombre]
    plantas=[o for o in raiz.children if o.name.startswith('Apoyo · suela')]
    assert len(plantas)==2
    def posiciones():
        return [o.matrix_world@sum((Vector(p) for p in o.bound_box),Vector())/8 for o in plantas]
    sc.frame_set(round(a*FPS)+1)
    previo=posiciones()
    peor=0.
    for f in range(round(a*FPS)+2,round(b*FPS)+2):
        sc.frame_set(f)
        actual=posiciones()
        # Entre dos poses debe permanecer en su sitio por lo menos una planta.
        peor=max(peor,min((x-y).length for x,y in zip(actual,previo)))
        previo=actual
    assert peor<.0001,(sc.name,nombre,peor)
    return peor


def leña(sc):
    def caja(o):
        puntos=[o.matrix_world@Vector(p) for p in o.bound_box]
        return [(min(v[i] for v in puntos),max(v[i] for v in puntos)) for i in (1,2)]
    obstaculo=[caja(o) for o in sc.objects if o.name.startswith(('Leña','Soga')) and o.type=='MESH']
    cerca=min(y[0] for y,z in obstaculo)
    lejos=max(y[1] for y,z in obstaculo)
    cima=max(z[1] for y,z in obstaculo)
    pies=[o for o in sc.objects['Cura'].children if o.name.startswith('Apoyo · suela')]
    for pie in pies:
        sc.frame_set(775)
        assert caja(pie)[0][1]<cerca
        cruces=[]
        for f in range(776,806):
            sc.frame_set(f)
            (a,b),(z,_)=caja(pie)
            if a<lejos and b>cerca:
                cruces.append(z-cima)
        print('LEÑA',pie.name,cruces,flush=True)
        assert a>lejos and min(cruces)>0


def revisar(raiz):
    bpy.context.preferences.filepaths.save_version=0
    inicio=None
    for t in hoja['tomas']:
        cod=t['codigo']
        if not cod.startswith('E'):
            continue
        carpeta=raiz/cod
        consulta=cod=='E02'
        archivo=SALIDA/'E02-parpadeo.blend' if consulta else carpeta/(cod+'.blend')
        bpy.ops.wm.open_mainfile(filepath=str(archivo),load_ui=False,use_scripts=False)
        sc=bpy.context.scene
        sc.frame_set(1)
        assert sc.render.fps/sc.render.fps_base==FPS
        assert sc.frame_start==1 and sc.frame_end==t['duracion']*FPS
        assert not sc.render.use_motion_blur and sc.render.resolution_x*3==sc.render.resolution_y*4
        if consulta:
            # La pista empacada era de otra mezcla. La copia usa el máster de hoy.
            sc.sequence_editor_clear()
            for sonido in list(bpy.data.sounds):
                bpy.data.sounds.remove(sonido,do_unlink=True)
            sc['voz']='La mezcla actual va aparte, desde 01:27.'
            sc.node_tree.nodes['08 · Grano'].mute=True
            reloj=dict(cuadros=sc.frame_end,poses=sorted(set(POSES)|set(OJO)),
                       marcas={m.name:m.frame for m in sc.timeline_markers})
        else:
            reloj=json.loads((carpeta/'reloj.json').read_text(encoding='utf8'))
            for f in reloj['poses']:
                assert (carpeta/f'{f:04}.png').stat().st_size>0
            if sc.use_nodes:
                assert sc.node_tree.nodes['08 · Grano'].mute
        if cod=='E01':
            inicio=firma(sc.camera)
        if cod=='E11':
            error=max(abs(x-y) for x,y in zip(inicio,firma(sc.camera)))
            assert error<1e-4
            print('RIMA',error,flush=True)
        apoyos={'E05':[('Cura',8,11.75),('Cura',32.25,34.75)],
                'E08':[('Cura',13.25,15.25),('Plaza 06',50,51)],
                'E10':[('Al volver del agua',11.5,14.625)]}
        for nombre,a,b in apoyos.get(cod,[]):
            print('APOYO',cod,nombre,a,contacto(sc,nombre,a,b),flush=True)
        if cod=='E05':
            leña(sc)
        if cod=='E07':
            assert not any(1+66*FPS<=f<1+74*FPS for f in reloj['poses'])
            for f,perro in [(74*FPS,True),(74*FPS+1,False)]:
                sc.frame_set(f)
                assert sc.objects['Dorso'].hide_render!=perro
                assert sc.objects['Bonete'].hide_render==perro
        if cod=='E09':
            assert max(reloj['poses'])<1+42*FPS
        if cod!='E02':
            for dato in (sc.camera,sc.camera.data):
                anim=dato.animation_data
                if anim and anim.action:
                    for capa in anim.action.layers:
                        for tramo in capa.strips:
                            for canales in tramo.channelbags:
                                assert all(k.interpolation=='CONSTANT' for c in canales.fcurves for k in c.keyframe_points)
        sc.frame_set(1)
        dest=raiz/'editables'/cod
        dest.mkdir(parents=True,exist_ok=True)
        sc.render.filepath='//poses/'
        sc['nota']='[HIPÓTESIS SIN FUENTE LOCAL] Puesta de prueba. Ver ritmo/resultado.md.'
        (dest/'reloj.json').write_text(json.dumps(reloj,ensure_ascii=False,indent=2),encoding='utf8')
        bpy.ops.wm.save_as_mainfile(filepath=str(dest/(cod+'.blend')),compress=False)
        print('ESCENA',cod,sc.frame_end,len(reloj['poses']),flush=True)


if __name__=='__main__':
    revisar(Path(sys.argv[sys.argv.index('--')+1]).resolve())
