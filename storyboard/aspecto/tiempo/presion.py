"""Piezas de plastilina. La cara inferior del objeto conserva su plano de apoyo."""
from math import exp
from mathutils import Vector as V
from reloj import CENTRO, DESFASE, N, CORTE
import actuar as a


def modelar(sc):
    mano=sc.objects['Mano izquierda · presión']
    mano.shape_key_add(name='Reposo')
    dedos=[]
    for j,(nombre,y0) in enumerate(zip(('Índice','Medio','Anular','Meñique'),(.033,.011,-.012,-.034))):
        forma=mano.shape_key_add(name='Carga · '+nombre)
        for p in forma.data:
            x,y,z=p.co
            if x>.024 or abs(y-y0)>.026:
                continue
            perfil=exp(-((y-y0)/.0106)**4)
            falange=perfil*exp(-((x+.035)/.021)**2-((z-.044)/.026)**2)
            nudillo=perfil*exp(-((x+.009)/.023)**2-((z-.073)/.012)**2)
            # Hundir el dorso contra la resistencia de la piedra. Mantener
            # el volumen de las yemas y dejar la cara interna junto al objeto.
            p.co.x+=falange*(.0016+.00031*j)
            p.co.z-=.0027*falange
            p.co.z+=.0024*nudillo
            p.co.y+=.0012*falange*(y-y0)/.009
        dedos.append(forma)
    soltar=mano.shape_key_add(name='Abrir al alcanzar')
    for p in soltar.data:
        x,y,z=p.co
        if x<.013 and y<.047:
            k=max(0,min(1,(.012-x)/.043))*max(0,min(1,(.075-z)/.053))
            p.co+=V((-.032*k,.19*k*y,.021*k))
        elif y>.043:
            k=min(1,(y-.043)*41)
            p.co.y+=.007*k
            p.co.z+=.004*k
    energia=a.leer()
    for f in CENTRO:
        i=f-DESFASE-1
        for j,key in enumerate(dedos):
            esfuerzo=float(energia[max(0,i-(0,1,2,3)[j])])
            key.value=.06+(.94-.04*j)*esfuerzo**.65
            key.keyframe_insert(data_path='value',frame=f)
    for f,k in ((1,.18),(574,.18),(592,.48),(607,.88),(631,1),(637,.64),
                (640,.39),(643,.22),(646,.08),(649,0),(CORTE,.18)):
        soltar.value=k
        soltar.keyframe_insert(data_path='value',frame=f)
    a.escalonar(mano.data.shape_keys)


def desplazar(sc):
    # Desplazar una vez cada acción, también los cambios de material y el grano.
    for action in bpy.data.actions:
        for fc in action.fcurves:
            for punto in fc.keyframe_points:
                punto.co.x+=DESFASE
                punto.handle_left.x+=DESFASE
                punto.handle_right.x+=DESFASE
            fc.update()
    for m in sc.timeline_markers:
        m.frame+=DESFASE
    sc.frame_end=N
    sc.frame_set(649)


def detalle(ancho):
    sc,cam=a.preparar(ancho)
    desplazar(sc)
    modelar(sc)
    sc.camera=cam
    sc.view_settings.exposure+=.48
    return sc
