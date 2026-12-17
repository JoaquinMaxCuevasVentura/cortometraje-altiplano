"""Control sobre los editables reabiertos, independiente de las imágenes."""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector as V
L = Path(__file__).resolve().parent
sys.path[:0] = [str(L.parent/n) for n in ('ritmo','escala','encuadres')]
from revisar import firma, contacto, leña
from cotejar import medir
from camaras import PLANOS, UMBRAL

def comparar(a,b):
    error = max(abs(x-y) for x,y in zip(a,b))
    assert error<1e-4,error
    return error


def validar(d):
    tomas=json.loads((L.parents[1]/'montaje.json').read_text())['tomas']
    for tomo in tomas:
        e = tomo['codigo']
        if not e.startswith('E'):
            continue
        reloj=json.loads((d/e/'reloj.json').read_text())
        bpy.ops.wm.open_mainfile(filepath=str(d/e/(e+'.blend')),load_ui=False,use_scripts=False)
        s=bpy.context.scene
        c=s.camera
        s.frame_set(1)
        assert s.name==e and s.render.fps/s.render.fps_base==24
        assert s.frame_start==1 and s.frame_end==tomo['duracion']*24==reloj['cuadros']
        assert s.render.resolution_x*3==s.render.resolution_y*4 and not s.render.use_motion_blur
        assert reloj['poses']==sorted(set(reloj['poses'])) and reloj['poses'][0]==1
        assert reloj['poses'][-1]<=s.frame_end
        def cam(f):
            s.frame_set(f)
            return firma(c)
        def inserto(a,b,mm):
            antes=cam(a-1)
            primero=cam(a)
            assert c.data.lens==mm
            comparar(primero,cam(b-1))
            comparar(antes,cam(b))
            assert a in reloj['poses'] and b in reloj['poses']
            return primero
        if e=='E01':
            inicial=cam(1)
            inserto(793,889,68)
            for f in range(505,544,3):
                s.frame_set(f)
                o=s.objects['Manga']
                pesos=o.data.shape_keys.key_blocks
                assert sum(k.value for k in list(pesos)[1:])==1
                anillo=pesos[f'Puño {(f-505)//3:02}'].data
                centro=sum((anillo[i].co for i in range(140,154)),V())/14
                assert (centro-s.objects['Muñeca'].location).length<.013
        if e=='E04':
            for i,(a,b) in enumerate([(217,325),(361,409)]):
                s.frame_set(a)
                assert c.data.lens==55
                m=medir(s,i)
                assert abs(m['luz_libre']-1.45)<1e-4
                eje=s.objects['Eje.001' if i else 'Eje']
                assert abs(eje.rotation_euler.z-1.39)<1e-4
                s.frame_set(b)
                assert abs(eje.rotation_euler.z)<1e-4
            assert cam(481)[-2]==26
        if e=='E05':
            leña(s)
        if e=='E06':
            tarde=inserto(1033,1153,UMBRAL[2])
        if e=='E07':
            inserto(1105,1225,PLANOS['E07d'][-1])
            comparar(cam(1585),cam(1777))
            for f,perro in [(1776,True),(1777,False)]:
                s.frame_set(f)
                assert s.objects['Dorso'].hide_render!=perro
                assert s.objects['Bonete'].hide_render==perro
            s.frame_set(1492)
            assert s.objects['Manga.002'].data.shape_keys.key_blocks['Lana hundida'].value==1
        if e=='E08':
            print('PLAZA',comparar(tarde,inserto(865,1033,36)))
            for f,oculto in [(864,True),(865,False),(1032,False),(1033,True)]:
                s.frame_set(f)
                assert all(s.objects['Lomo '+str(i)].hide_render==oculto for i in range(3))
            assert reloj['marcas']['Paso']==1213
        if e=='E09':
            comparar(cam(1),cam(721))
            comparar(cam(865),cam(1440))
            assert max(reloj['poses'])<1009
            for f in range(721,866,2):
                comparar(cam(f),cam(f+1))
            assert (c.location-V(PLANOS['E09f'][1])).length<1e-4
        if e=='E11':
            print('DESPERTAR',comparar(inicial,cam(1)))
        if e=='E13b':
            for f in [1,97,121,145,432]:
                s.frame_set(f)
                assert c.data.dof.use_dof and abs(c.data.dof.focus_distance-.925)<1e-4
        for nombre,a,b in {'E05':[('Cura',8,11.75),('Cura',32.25,34.75)],
                           'E08':[('Cura',13.25,15.25),('Plaza 06',50,51)],
                           'E10':[('Al volver del agua',11.5,14.625)]}.get(e,[]):
            print('APOYO',e,nombre,contacto(s,nombre,a,b))
        print('COMPROBADA',e,len(reloj['poses']),flush=True)


if __name__=='__main__':
    validar(Path(sys.argv[sys.argv.index('--')+1]).resolve())
