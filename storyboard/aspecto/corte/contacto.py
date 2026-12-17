"""Piel bajo el borde de la lana y respuesta de la tela al contacto."""
from math import cos, sin, exp, pi, tau
import bpy
from mathutils import Vector as V, Matrix, Euler
from materia import paño


def perfil(sc, nombre, cortes, material, padre, marca=False):
    filas = []
    for x,y,z,ry,rz in cortes:
        fila = []
        for i in range(128):
            a = i*tau/128
            v = y + ry*cos(a)
            h = z + rz*sin(a)
            if marca:
                v += .002*sin(29*x+4*a)+.001*sin(56*x-8*a)
            else:
                h += .004*sin(56*x+8*a)
            fila.append((x,v,h))
        filas.append(fila)
    return paño(sc.collection,nombre,filas,material,padre,cerrado=True,tapas=True,sub=1)


def costado(sc, padre):
    piel = bpy.data.materials['Piel ella'].copy()
    piel.name = 'Costado · cardenal bajo la piel'
    # Pigmento en la propia superficie. El borde se pierde en el tono de la piel.
    arbol = piel.node_tree
    n = arbol.nodes
    color = n['Principled BSDF'].inputs['Base Color']
    anterior = color.links[0].from_socket
    a = n.new('ShaderNodeAttribute')
    a.attribute_name = 'Cardenal'
    mezcla = n.new('ShaderNodeMixRGB')
    mezcla.inputs[2].default_value = (.092,.025,.035,1)
    arbol.links.new(anterior,mezcla.inputs[1])
    arbol.links.new(a.outputs['Fac'],mezcla.inputs[0])
    arbol.links.new(mezcla.outputs[0],color)
    f = [(-.62,.684,.319,.135,.101),(-.5,.658,.33,.148,.121),
         (-.44,.664,.34,.164,.133),(-.31,.666,.349,.153,.134),
         (-.24,.67,.356,.16,.145),(-.14,.70,.368,.168,.137),(-.082,.72,.38,.11,.102)]
    # La interpolación densa permite una marca irregular sin geometría añadida.
    cortes = []
    for p,q in zip(f,f[1:]):
        cortes.extend(tuple(x+(y-x)*i/18 for x,y in zip(p,q)) for i in range(18))
    ob = perfil(sc,'Costado derecho',cortes+[f[-1]],piel,padre,True)
    pesos = ob.data.attributes.new('Cardenal','FLOAT','POINT')
    for v,valor in zip(ob.data.vertices,pesos.data):
        x,y,z = v.co
        u = (x+.338)/.042
        w = (z-.375-.21*(x+.338))/.022
        d = (u+.135*sin(3*w))**2 + (w+.16*sin(4*u))**2
        valor.value = min(.91,(.70+.09*sin(280*x+211*z)+.13*cos(107*x-126*z))*exp(-d*.68)
                          +.23*exp(-((u+.7)**2+(w-.4)**2)*2)) if y<.62 else 0
    perfil(sc,'Camisa recogida',[
        (-.203,.679,.352,.157,.143),(-.206,.679,.352,.162,.149),
        (-.19,.678,.355,.169,.152),(-.17,.685,.36,.161,.149),
        (-.123,.69,.36,.155,.136),(-.09,.713,.36,.134,.122),
        (-.055,.726,.369,.135,.108)],bpy.data.materials['Hilo de óxido'],padre)


def brazo(sc):
    padre = sc.objects['Durmiente']
    costado(sc,padre)
    manta = sc.objects['Frazada sobre el hombro']
    k = manta.data.shape_keys.key_blocks
    # Compensar el volumen bajo la manta también antes de descubrir el costado.
    for i,p in enumerate(k['Reposo'].data):
        x,y,z = p.co
        if -.78<x<-.03 and y<.72:
            d = min(1,(-x-.03)/.16,(x+.78)/.2)
            offset = min(0,.448-y)*min(1,max(0,(.51-z)/.10))*max(0,d)
            for key in k:
                key.data[i].co.y += offset
    for p,q in zip(k['Reposo'].data,k['Descubrir el costado'].data):
        x,y,z = p.co
        t = max(0,min(1,1+x/.89))
        a = t**1.5*exp(-((y-.566)/.285)**4)
        q.co.x = x-.358*a
        q.co.z = z+.024*a
        if q.co.x < -.35 and q.co.y < .68:
            margen = min(1,(-q.co.x-.35)/.07)
            q.co.y += min(0,.455-q.co.y)*min(1,max(0,(.504-q.co.z)/.075))*margen
    # Seguir el puño de la manga con la muñeca durante todo el recorrido.
    mano = sc.objects['Muñeca']
    mano.animation_data_clear()
    manga = sc.objects['Manga']
    manga.shape_key_add(name='Apoyo')
    for i in range(13):
        t = i/12
        x = t*t*(3-2*t)
        p = V((-.012,.48,.264)).lerp(V((-.167,.471,.372)),x)
        p += V((.018,-.057,.077))*sin(pi*x)
        giro = Euler((.045+.024*x, .17+1.18*x, 1.43-2.94*x))
        f = 505+i*3
        mano.location,mano.rotation_euler = p,giro
        for nombre in ('location','rotation_euler'):
            mano.keyframe_insert(data_path=nombre,frame=f)
        hombro = V((-.146,.68,.348))
        codo = V((-.243,.528,.255)).lerp(V((.018,.445,.277)),x)
        codo.y -= .069*sin(pi*x)
        puño = p+giro.to_matrix()@V((0,-.011,0))
        eje = [hombro,hombro.lerp(codo,.22),hombro.lerp(codo,.76),codo]
        eje += [codo.lerp(puño,t) for t in (.16,.3,.67,.79,.83,.96,1)]
        forma = manga.shape_key_add(name=f'Puño {i:02}')
        normal = V((0,0,1))
        radios = (.078,.084,.074,.071,.061,.069,.051,.058,.044,.042,.041)
        for j,o in enumerate(eje):
            rumbo = (eje[min(10,j+1)]-eje[max(0,j-1)]).normalized()
            normal = (normal-rumbo*normal.dot(rumbo)).normalized()
            cruz = rumbo.cross(normal)
            for m in range(14):
                a = m*tau/14
                forma.data[14*j+m].co = o+radios[j]*(normal*cos(a)+cruz*sin(a))
        for frame,v in ((f-3,0),(f,1),(f+3,0)):
            if (i==0 and frame<f) or (i==12 and frame>f):
                continue
            forma.value = v
            forma.keyframe_insert(data_path='value',frame=frame)
    # Los dedos terminan a distintas alturas al apoyarse.
    for v in sc.objects['Mano'].data.vertices:
        a,b,h = v.co
        v.co.y -= .006*exp(-((a+.009)/.013)**2)*max(0,min(1,(-b-.073)/.076))
    return mano


def apretar(sc):
    # La mano avanza hacia el brazo de la izquierda. El pulgar queda del lado
    # del hombro y los dedos rodean el codo. El borde de lana cede unos mm.
    tela = sc.objects['Manga.002']
    tela.shape_key_add(name='Suelta')
    presion = tela.shape_key_add(name='Lana hundida')
    for v in presion.data:
        x,y,z = v.co
        u = exp(-((z-.494)/.048)**2-((y+.921)/.067)**2)
        v.co.y += .012*u
        v.co.x -= .005*u
    mano = sc.objects['Mano.004']
    mano.shape_key_add(name='Abierta')
    cerrar = mano.shape_key_add(name='Falanges')
    for v in cerrar.data:
        x,y,z = v.co
        if x>.042:
            v.co.z -= .009*min(1,abs(y)/.074)
        elif y<-.084:
            ang = .55*min(1,(-.084-y)/.055)
            eje = V((0,-.084,0))
            v.co = eje+Matrix.Rotation(ang,3,'X')@(v.co-eje)
    for f,v in [(1468,0),(1483,.32),(1486,.87),(1492,1),(1498,.61),
                (1504,1),(1513,.85),(1519,.14),(1522,0)]:
        for k in (presion,cerrar):
            k.value = v
            k.keyframe_insert(data_path='value',frame=f)
