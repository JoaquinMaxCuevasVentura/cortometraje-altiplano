"""La misma habitación en dos horas discontinuas. Todo se guarda como claves nativas."""
import sys
from pathlib import Path
from math import pi, sin, cos, sqrt
import bpy
from mathutils import Vector as V, Matrix as M

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reloj import (ANTES, DESPUES, SALIDA, DESFASE, FIN_GESTO, CORTE,
                   MANO, OJO, FPS)
from presion import modelar, desplazar
import actuar as a
from tacto import foco, escalonar
from tiempos import EV_DETALLE


def paso(x):
    x=min(1.,max(0.,x))
    return x*x*(3-2*x)


def tramo(f,desde,hasta):
    return paso((f-desde)/(hasta-desde))


def nuca(arm,f,mirada):
    b=arm.pose.bones['spine.006']
    b.rotation_mode='XYZ'
    b.rotation_euler=mirada
    b.keyframe_insert(data_path='rotation_euler',frame=f)


def sol(sc):
    # E02b. El sol bajo alcanza la pared libre entre los dos perfiles.
    luz=sc.objects['Sol del este']
    for canal in ('location','rotation_euler'):
        luz.keyframe_insert(data_path=canal,frame=1)
    luz.location=(6,-4,1.6)
    luz.rotation_euler=(V((1.38,1.5,1))-luz.location).to_track_quat('-Z','Y').to_euler()
    for canal in ('location','rotation_euler'):
        luz.keyframe_insert(data_path=canal,frame=CORTE)
    escalonar(luz)


def curandero(sc):
    """El ojo abierto se adapta a la órbita del viejo. Cierre al escuchar."""
    o=sc.objects
    cara=o['Rostro.001']
    for parpado in list(o):
        if not parpado.name.startswith(('Pestaña · 0','Mirada · 0')):
            continue
        pieza=parpado.copy()
        pieza.data=parpado.data.copy()
        pieza.animation_data_clear()
        pieza.parent=cara.parent
        pieza.name='Él · '+parpado.name
        sc.collection.objects.link(pieza)
        for v in pieza.data.vertices:
            x,y,z=v.co
            hit,q,_,_=cara.ray_cast((x,-.26,z),(0,1,0))
            if hit:
                v.co.y=q.y-.0022
        for k,m in enumerate(pieza.data.materials):
            if m.name.startswith('Piel ella'):
                pieza.data.materials[k]=bpy.data.materials['Piel viejo']
        for f,estado in [(1,False),(247,True),(CORTE,False)]:
            pieza.hide_viewport=pieza.hide_render=estado
            for prop in ('hide_viewport','hide_render'):
                pieza.keyframe_insert(data_path=prop,frame=f)
        escalonar(pieza)
    for n in ('Ojos cerrados.002','Ojos cerrados.003'):
        for f,estado in [(1,True),(247,False),(CORTE,True)]:
            o[n].hide_viewport=o[n].hide_render=estado
            for prop in ('hide_viewport','hide_render'):
                o[n].keyframe_insert(data_path=prop,frame=f)
        escalonar(o[n])


def brazo_en_reposo(arm,hombro,agarre,f):
    # Al recoger la mano el codo va hacia atrás en vez de apuntar a la puerta.
    mano=agarre@V((.099,.002,.092))
    eje=mano-hombro
    longitud=eje.length
    assert .1<longitud<.57
    eje.normalize()
    t=tramo(f,592,646) if f<CORTE else 0.
    guia=V((.92,.23,-.21)).lerp(V((.68,-.77,-.28)),t)
    guia=(guia-guia.dot(eje)*eje).normalized()
    u=(.31**2-.26**2+longitud**2)/(2*longitud)
    codo=hombro+u*eje+sqrt(.31**2-u*u)*guia
    normal=eje.cross(guia).normalized()
    for nombre,origen,fin,y in [('upper_arm.L',hombro,codo,0),('forearm.L',codo,mano,.31)]:
        eje_y=(fin-origen).normalized()
        giro=M((normal,eje_y,normal.cross(eje_y))).transposed().to_4x4()
        a.anclar(arm,nombre,a.T(origen)@giro@a.T((0,-y,0)),f)
    a.anclar(arm,'hand.L',a.T(mano)@a.Z(pi/2+.28)@a.X(-.63)@a.T((0,-.57,0)),f)


def resolver(sc):
    o=sc.objects
    viejo=o['Esqueleto · viejo']
    ella=o['Esqueleto · ella']
    caida=o['Trenzas'].data.shape_keys.key_blocks['Peso de las trenzas']
    mano=o['Apoyo · mano y tokoro']
    pieza=o['Tokoro · hipótesis de agarre']
    # El objeto tiene su propio recorrido. Al levantar la mano no sube con ella.
    pieza.parent=None
    sujeto=a.cadencia()
    for original in sujeto:
        f=DESFASE+original
        sc.frame_set(f)
        a.animar(pieza,mano.matrix_world.copy(),f)
    escalonar(pieza)
    sc.frame_set(DESFASE+1)
    inicio=mano.matrix_world.copy()
    sc.frame_set(FIN_GESTO)
    fin=mano.matrix_world.copy()
    descanso=V((.553,.031,.187))
    for f in ANTES+DESPUES:
        t=(f-1)/FPS
        if f<DESFASE+1:
            escucha=tramo(f,220,259)
            ruido=tramo(f,409,425)-.47*tramo(f,452,513)
            enunciado=tramo(f,517,553)
            preparar=tramo(f,565,634)
            avanzar=tramo(f,580,641)
            bajar=tramo(f,606,646)
            agarre=descanso.lerp(inicio.translation,avanzar)
            agarre.z+=.097*sin(pi*avanzar)+.043*(avanzar-bajar)
            orientacion=a.Z(.27*(1-avanzar)+inicio.to_euler().z*avanzar)
            matriz=a.T(agarre)@orientacion
            angulo=(.072+.011*sin(1.22*t)+.049*escucha-.025*enunciado)*(1-preparar)+.568*preparar
            giro=-.049*preparar
            mira=(.025+.095*escucha+.016*sin(1.65*t)-.069*enunciado+.03*preparar,
                  .014+.06*ruido-.038*preparar,.122*ruido-.101*preparar)
            seguir=.014+.028*tramo(f,165,229)+.039*ruido-.024*enunciado+.018*preparar
            yaw=-.072-.039*ruido-.032*preparar
            inclinar=.031+.011*sin(1.65*t)+.012*preparar
            ladeo=.018+.053*ruido-.046*preparar
        elif f<CORTE:
            # Durante la reserva de la voz no se levanta el objeto.
            matriz=fin
            angulo=.54+.009*sin(1.54*(t-27))-.012*tramo(f,1153,1213)
            giro=-.045
            mira=(.039+.026*sin((t-27)*1.19),.02,.015*sin((t-27)*.75))
            seguir=.29+.015*tramo(f,1117,1177)
            yaw=-.177
            inclinar=.063+.009*sin((t-27)*1.67)
            ladeo=.034
        else:
            # El corte encuentra al hombre erguido, ya mirándola. Nunca se ve retirar la mano.
            matriz=a.T(descanso)@a.Z(.27)
            angulo=.042+.007*sin(1.34*t)
            giro=.032
            mira=(-.07+.012*sin(1.1*t),-.048,.061)
            levantar=tramo(f,1285,1318)
            volver=tramo(f,1369,1417)
            seguir=.32-.092*levantar-.204*volver+.018*tramo(f,1513,1657)
            yaw=-.156+.114*volver
            inclinar=.072-.044*volver+.009*sin(t*1.23)
            ladeo=.038-.082*levantar+.061*volver
        a.animar(mano,matriz,f)
        cuerpo=a.inclinar(viejo,angulo,giro,f)
        brazo_en_reposo(viejo,cuerpo@V((.735,.156,.689)),matriz,f)
        nuca(viejo,f,mira)
        a.inclinar(ella,inclinar,0,f)
        nuca(ella,f,(seguir,yaw,ladeo))
        caida.value=.045+2.30*seguir
        caida.keyframe_insert(data_path='value',frame=f)
    for ob in (mano,viejo,ella,caida.id_data):
        escalonar(ob)


def encuadres(sc,detalle):
    principal=sc.camera
    # El encuadre de control de la mirada queda disponible como segunda opción.
    sc.frame_set(DESFASE+336)
    p=sc.objects['Cabeza · ella'].matrix_world@V((-.032,-.08,0))
    ojo=a.md.objeto('Detalle · el parpadeo',principal.data.copy())
    ojo.location=p+V((.033,-.471,.038))
    ojo.rotation_euler=(p-ojo.location).to_track_quat('-Z','Y').to_euler()
    ojo.data.lens=68
    foco(ojo,(p-ojo.location).length,8)
    exp=sc.view_settings.exposure
    sc.timeline_markers.clear()
    marcas=[(1,'01:27 · la consulta',principal,0),
            (247,'Cierra los ojos',None,0),(409,'Chirrido',None,0),
            (541,'Es el kirki · reserva',None,0),(649,'01:54 · roce',None,0),
            (MANO[0],'Mano',detalle,EV_DETALLE),(MANO[1],'Ambos',principal,0),
            (OJO[0],'Mirada opcional',ojo,.4),(961,'Deja de frotar',None,0),
            (OJO[1],'Vuelta a ella',principal,0),(1081,'¿Pasa una hora? · reserva',None,0),
            (CORTE,'02:19 · el sol en la pared',principal,0)]
    for f,n,c,ev in marcas:
        m=sc.timeline_markers.new(n,frame=f)
        if c:
            m.camera=c
            sc.view_settings.exposure=exp+ev
            sc.view_settings.keyframe_insert(data_path='exposure',frame=f)
    escalonar(sc)
    sc.camera=principal
    sc.frame_set(1)


def preparar(ancho):
    SALIDA.mkdir(parents=True,exist_ok=True)
    sc,detalle=a.preparar(ancho)
    desplazar(sc)
    modelar(sc)
    resolver(sc)
    curandero(sc)
    sol(sc)
    encuadres(sc,detalle)
    return sc


if __name__=='__main__':
    sc=preparar(480)
    sc.cycles.samples=3
    sc.cycles.denoising_prefilter='FAST'
    for f in sys.argv[sys.argv.index('--')+1:]:
        sc.frame_set(int(f))
        sc.render.filepath=str(SALIDA/('previa-'+f+'.png'))
        bpy.ops.render.render(write_still=True)
