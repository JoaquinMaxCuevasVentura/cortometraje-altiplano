"""Blender 4.5 · E02 · animación de reemplazo sin manejadores al reabrir."""
import sys
from pathlib import Path
from math import sin, cos, pi, sqrt
import subprocess
import numpy as np
import bpy
from mathutils import Vector as V, Matrix as M
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import modelar as md
from tiempos import ENTRA, SALE, PARPADO, cadencia
from tacto import foco, materiales, fotografia, escalonar

R=D.parent/'privado'/'continuidad'/'revision'
W=D.parent/'privado'/'gesto'
O=bpy.data.objects
T=M.Translation
X=lambda a:M.Rotation(a,4,'X')
Z=lambda a:M.Rotation(a,4,'Z')


def leer():
    # En esta ventana Efectos.wav contiene solo la fricción.
    raw=subprocess.check_output(["ffmpeg","-v","error","-ss","114","-i",str(R/"Efectos.wav"),
        "-t","17","-af","pan=mono|c0=c0","-ar","48000","-f","f32le","-"])
    s=np.frombuffer(raw,"<f4")
    rms=np.sqrt(np.mean(s.reshape(408,-1)**2,axis=1))
    assert not np.any(rms[312:]) and np.max(rms[:312])>0
    return rms/rms.max()


def pasadas(rms):
    # Encontrar los valles de la envolvente del efecto, no los cruces de la onda.
    e=np.convolve(rms,[.14,.22,.28,.22,.14],'same')
    v=[0]+[i for i in range(4,307) if e[i]<.035 and e[i-1]>e[i]<=e[i+1]]+[311]
    assert 14<=len(v)<=25,v
    recorrido=np.zeros(408)
    for j,(a,b) in enumerate(zip(v,v[1:])):
        velocidad=(.024+e[a:b])**.59
        u=np.cumsum(velocidad)/velocidad.sum()
        extremos=[(-1)**k*(.025+.031*e[min(311,i+7):min(312,i+22)].max())
                  for k,i in ((j,a),(j+1,b))]
        # En un valle la velocidad es mínima y el empuje cambia de sentido.
        recorrido[a:b]=extremos[0]+u*(extremos[1]-extremos[0])
    recorrido[311:]=recorrido[310]
    print('INVERSIONES',v,flush=True)
    return recorrido


def animar(obj,mat,f):
    obj.rotation_mode='QUATERNION'
    obj.location,obj.rotation_quaternion,obj.scale=mat.decompose()
    for canal in ('location','rotation_quaternion','scale'):
        obj.keyframe_insert(data_path=canal,frame=f)


def anclar(arm,nom,transformacion,f):
    b=arm.pose.bones[nom]
    # Transformación en coordenadas de reposo, relativa al padre.
    base=arm.matrix_world@b.bone.matrix_local
    animar(b,base.inverted()@transformacion@base,f)


def preparar_cuerpo(tipo):
    arm=O['Esqueleto · '+tipo]
    arm.animation_data_clear()
    for p in arm.pose.bones:
        p.matrix_basis=M.Identity(4)
    for o in list(O[tipo].children):
        k=o.name.split('.')[0]
        if k not in ('Manga','Tórax','Cuello vuelto','Cuello','Manta','Flecos') or o.hide_render:
            continue
        for mod in list(o.modifiers):
            if mod.type=='ARMATURE':
                o.modifiers.remove(mod)
        o.vertex_groups.clear()
        grupo=o.vertex_groups.new(name='spine.001')
        for v in o.data.vertices:
            z=v.co.z
            peso=max(0,min(1,(z-.21)/.28))
            if k=='Manga':
                peso=max(0,min(1,(z-.32)/.33))
            grupo.add([v.index],peso,'REPLACE')
        o.modifiers.new('Apoyo de cintura','ARMATURE').object=arm
    return arm


def huesos(arm,manga):
    # El nuevo paño está construido en reposo a lo largo de Y.
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode='EDIT')
    inv=arm.matrix_world.inverted()
    for nombre,y1,y2 in [('upper_arm.L',0,.31),('forearm.L',.31,.57),('hand.L',.57,.68)]:
        b=arm.data.edit_bones[nombre]
        b.use_connect=False
        b.parent=None
        b.head,b.tail=inv@V((0,y1,0)),inv@V((0,y2,0))
    bpy.ops.object.mode_set(mode='OBJECT')
    mod=manga.modifiers.new('Pliegue del codo','ARMATURE')
    mod.object=arm
    mod.use_deform_preserve_volume=True
    sub=manga.modifiers.new('Lana','SUBSURF')
    sub.levels=sub.render_levels=1


def brazo(arm,hombro,agarre,f):
    muneca=agarre@V((.099,.002,.092))
    eje=muneca-hombro
    longitud=eje.length
    assert .1<longitud<.57,(f,longitud)
    eje.normalize()
    guia=V((.68,-.77,-.28))
    guia=(guia-guia.dot(eje)*eje).normalized()
    u=(.31**2-.26**2+longitud**2)/(2*longitud)
    codo=hombro+u*eje+sqrt(.31**2-u*u)*guia
    normal=eje.cross(guia).normalized()
    for nom,a,b,y in [('upper_arm.L',hombro,codo,0),('forearm.L',codo,muneca,.31)]:
        Y=(b-a).normalized()
        Q=M((normal,Y,normal.cross(Y))).transposed().to_4x4()
        anclar(arm,nom,T(a)@Q@T((0,-y,0)),f)
    anclar(arm,'hand.L',T(muneca)@Z(pi/2+.28)@X(-.63)@T((0,-.57,0)),f)


def inclinar(arm,angulo,giro,f):
    origen=arm.matrix_world
    pivote=T((0,.024,.245))
    mat=origen@pivote@Z(giro)@X(angulo)@pivote.inverted()@origen.inverted()
    anclar(arm,'spine.001',mat,f)
    return mat


def gesto(sc):
    sc.frame_start,sc.frame_end=1,408
    sc.frame_set(1)
    poses=cadencia()
    energia=leer()
    ruta=pasadas(energia)
    mano=md.plano_de_roce()
    md.mano(mano)
    manga=md.mangas()
    ojos=md.ojos()
    # La punta trenzada descansa en el manto al bajar la cabeza.
    trenzas=O["Trenzas"]
    trenzas.shape_key_add(name="Reposo")
    caida=trenzas.shape_key_add(name="Peso de las trenzas")
    for v in caida.data:
        z=max(0,-v.co.z)
        v.co.y-=.44*z
        v.co.x-=.131*z
        v.co.z-=.10*z
    viejo=preparar_cuerpo('viejo')
    ella=preparar_cuerpo('ella')
    huesos(viejo,manga)
    bpy.context.view_layer.update()
    for o,estado in ojos:
        for f,v in PARPADO.items():
            o.hide_render=o.hide_viewport=v!=estado
            for prop in ('hide_render','hide_viewport'):
                o.keyframe_insert(data_path=prop,frame=f)
        escalonar(o)
    for f in poses:
        i=f-1
        t=i/24
        r=ruta[i]
        soltar=np.interp(i,[0,285,311,325,380],[0,0,.23,.85,1])
        # La mano pierde presión al terminar. El objeto sigue apoyado.
        pos=(.105+r,-.051+.29*r+.005*sin(min(t,12.95)*1.55),md.ALTO)
        agarre=T(pos)@Z(.31+.55*r+.062*sin(min(t,12.95)*2.11))
        animar(mano,agarre,f)
        inclinacion=.548-.79*r+.018*sin(t*1.47)+.014*energia[i]-.023*soltar
        cuerpo=inclinar(viejo,inclinacion,-.049+.014*cos(2.3*t),f)
        h=cuerpo@V((.735,.156,.689))
        brazo(viejo,h,agarre,f)
        viejo.pose.bones['spine.006'].rotation_mode='XYZ'
        nuca=viejo.pose.bones['spine.006']
        nuca.rotation_euler=(.084+.042*sin(t*1.19)-.052*soltar,.02,.025*sin(t*.75))
        nuca.keyframe_insert(data_path='rotation_euler',frame=f)
        # Ella sigue la mano con retraso. La cabeza cae una fracción al parpadear.
        seguir=np.interp(i,[0,44,78,204,259,298,330,341,363,407],
                          [.06,.08,.22,.23,.25,.31,.32,.38,.31,.29])
        caida.value=.045+2.30*seguir
        caida.keyframe_insert(data_path="value",frame=f)
        inclinar(ella,.039+.012*sin(1.67*t)+.081*seguir,0,f)
        nuca=ella.pose.bones['spine.006']
        nuca.rotation_mode='XYZ'
        nuca.rotation_euler=(seguir,-.11-.23*seguir,.033+.008*cos(t*.94))
        nuca.keyframe_insert(data_path='rotation_euler',frame=f)
    escalonar(trenzas.data.shape_keys)
    for o in (viejo,ella,mano):
        escalonar(o)
    for f,n in [(1,'01:54 · carga'),(ENTRA,'Posible detalle'),(SALE,'Regreso'),
                (193,'Sigue el roce'),(313,'02:07 · mano quieta'),(338,'Parpadeo')]:
        sc.timeline_markers.new(n,frame=f)
    materiales(sc,poses)
    foco(sc.camera,2.16,3.4)
    cam=obj_detalle(sc)
    sc.frame_set(1)
    return cam


def obj_detalle(sc):
    data=sc.camera.data.copy()
    c=md.objeto('Detalle · mano izquierda',data)
    c.location=(-.165,-.550,.322)
    p=V((.105,-.043,.166))
    c.rotation_euler=(p-c.location).to_track_quat('-Z','Y').to_euler()
    data.lens=60
    foco(c,(V((.080,-.093,.146))-c.location).length,9.5)
    return c


def preparar(ancho=640):
    W.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(R/'blender/E02.blend'))
    sc=bpy.context.scene
    global O
    O=md.O=bpy.data.objects
    md.MAT=bpy.data.materials
    cam=gesto(sc)
    fotografia(sc,'E02',ancho)
    return sc,cam


if __name__=='__main__':
    sc,cam=preparar()
    principal=sc.camera
    sc.cycles.samples=3
    for f in sys.argv[sys.argv.index('--')+1:]:
        sc.camera=cam if f.startswith('D') else principal
        sc.frame_set(int(f[1:]))
        sc.render.filepath=str(W/(f+'.png'))
        bpy.ops.render.render(write_still=True)
