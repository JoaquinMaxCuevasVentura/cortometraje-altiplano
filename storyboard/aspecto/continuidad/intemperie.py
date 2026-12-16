"""Las huellas del viento y la sequía. Hipótesis de puesta según altiplano.md."""
from math import sin,cos,pi
from random import Random
import bpy
from mathutils import noise,Vector
from materia import mate,paño,rocas,hebras,bloque
from uso import refinar, pliegues


def grietas():
    """La costra se abre en manchas. Dos escalas de fractura y bordes desgranados."""
    suelo=mate("Sementera",(.312,.193,.105),3.9,.022,.68)
    nodos=suelo.node_tree.nodes
    unir=suelo.node_tree.links.new
    def nuevo(tipo,x,y):
        o=nodos.new("ShaderNode"+tipo)
        o.location=(x,y)
        return o
    def operar(tipo,a,b,x,y):
        o=nuevo("Math",x,y)
        o.operation=tipo
        unir(a,o.inputs[0])
        unir(b,o.inputs[1])
        return o.outputs[0]
    pos=nuevo("TexCoord",-1750,-700).outputs["Object"]
    desvio=nuevo("TexNoise",-1560,-960)
    desvio.inputs["Scale"].default_value=3.1
    desvio.inputs["Detail"].default_value=6
    desvio.inputs["Roughness"].default_value=.67
    unir(pos,desvio.inputs["Vector"])
    delta=nuevo("VectorMath",-1340,-910)
    delta.operation="SCALE"
    delta.inputs["Scale"].default_value=.241
    unir(desvio.outputs["Color"],delta.inputs[0])
    quebrado=nuevo("VectorMath",-1110,-720)
    quebrado.operation="ADD"
    unir(pos,quebrado.inputs[0])
    unir(delta.outputs[0],quebrado.inputs[1])
    trazos=[]
    for i,(escala,ancho) in enumerate([(2.66,.039),(8.7,.036)]):
        h=-660-i*520
        fractura=nuevo("TexVoronoi",-843,h)
        fractura.feature="DISTANCE_TO_EDGE"
        fractura.inputs["Scale"].default_value=escala
        unir(quebrado.outputs[0],fractura.inputs["Vector"])
        rango=nuevo("MapRange",-590,h)
        rango.inputs[2].default_value=ancho
        rango.inputs[3].default_value=1
        rango.inputs[4].default_value=0
        unir(fractura.outputs["Distance"],rango.inputs[0])
        viento=nuevo("TexNoise",-822,h-220)
        viento.inputs["Scale"].default_value=1.56+3*i
        viento.inputs["Detail"].default_value=5
        unir(pos,viento.inputs[0])
        roto=nuevo("MapRange",-586,h-233)
        roto.inputs[1].default_value=[.335,.46][i]
        roto.inputs[2].default_value=[.552,.68][i]
        roto.inputs[4].default_value=[1,.73][i]
        unir(viento.outputs[0],roto.inputs[0])
        trazos.append(operar("MULTIPLY",rango.outputs[0],roto.outputs[0],-330,h))
    borde=operar("MAXIMUM",*trazos,-110,-795)
    color=nuevo("MixRGB",97,-660)
    color.inputs[2].default_value=(.027,.012,.006,1)
    bs=nodos["Principled BSDF"]
    unir(borde,color.inputs[0])
    unir(bs.inputs["Base Color"].links[0].from_socket,color.inputs[1])
    unir(color.outputs[0],bs.inputs["Base Color"])
    relieve=nuevo("Bump",97,-890)
    relieve.invert=True
    relieve.inputs["Strength"].default_value=.72
    relieve.inputs["Distance"].default_value=.026
    unir(borde,relieve.inputs["Height"])
    unir(bs.inputs["Normal"].links[0].from_socket,relieve.inputs["Normal"])
    unir(relieve.outputs[0],bs.inputs["Normal"])
    return suelo


def cordillera(c,z,tenue=False):
    """Un solo contorno para la plaza. El primer lomo oculta el borde del piso."""
    for k in range(3):
        filas=[]
        color=[(.245,.148,.084),(.218,.159,.128),(.187,.161,.163)][k]
        for j in range(421):
            a=2*pi*j/420
            ca,sa=cos(a),sin(a)
            def n(f,b):
                return noise.noise((ca*f,sa*f,7*k+b))
            h=3.9+3.36*k+2.41*n(4,0)+1.31*n(11,4)+.87*n(26,6)+.52*n(58,8)
            r=46+24*k+3.3*n(7,1)
            fila=[]
            for i in range(13):
                t=i/11
                d=r*(.335+.665*t)
                b=(h*t+(1.1*n(9,1+t)+.43*n(21,5+t))*sin(pi*t))
                zz=-1.42+b*(.82 if tenue else 1)+.28*noise.noise((d*.24*ca,d*.24*sa,k))
                fila.append((d*ca,d*sa,z+zz if i<12 else z-4))
            filas.append(fila)
        # Dejar despejado el borde del caserío oriental, incluidas las casas del fondo.
        if c.objects.get("Plaza"):
            for fila in filas:
                for i,(x,y,h) in enumerate(fila):
                    f=min(1,max(0,(x-13.3)/3),max(0,(y-8)/5),max(0,(29-y)/6),max(0,(35-x)/6))
                    if f>0:
                        fila[i]=(x,y,h-f*max(0,h-z+.26))
        paño(c,"Lomo "+str(k),filas,mate("Estrato "+str(k),color,.28,.19,.69),sub=1)


def pampa(sc,cod):
    c=sc.collection
    terreno=sc.objects["terreno_cerca"]
    if cod=="E04":
        terreno.data.materials[0]=grietas()
        # Evitar que las piedras floten en la ondulación cercana.
        from mathutils.bvhtree import BVHTree
        import bmesh
        b=bmesh.new()
        b.from_mesh(terreno.data)
        suelo=BVHTree.FromBMesh(b)
        b.free()
        azar=Random(734)
        from tomas import base
        z0=base.altura(6,-125)
        for o in list(c.objects):
            if not o.name.startswith(("Guijo","Tallos rotos")):
                continue
            for v in o.data.vertices:
                x,y,z=v.co
                punto=suelo.ray_cast(Vector((x,y,30)),Vector((0,0,-1)))[0]
                if punto:
                    v.co.z+=punto.z-z0
        palos=[]
        grava=[]
        for i in range(132):
            x,y=azar.uniform(-4,14),azar.uniform(-129.55,-108)
            p=suelo.ray_cast(Vector((x,y,30)),Vector((0,0,-1)))[0]
            if p is None:
                continue
            z=p.z
            for _ in range(azar.randint(3,13)):
                a,b=x+azar.gauss(0,.114),y+azar.gauss(0,.068)
                h=azar.uniform(.003,.023)
                grava.append(((a,b,z-.001),(1.65*h,.69*h,h*.48)))
            for _ in range(azar.randint(2,7)):
                a,b=x+azar.gauss(0,.076),y+azar.gauss(0,.047)
                h=azar.uniform(.025,.136)
                dx=azar.uniform(-.012,.069)
                palos.append(([(a,b,z-.009),(a+dx*.4,b,z+h*.78),(a+dx,b+.017,z+h)],[.0028,.002,.0008]))
        hebras(c,"Tallos vencidos",palos,mate("Tallo",(.184,.11,.046)),caras=3)
        rocas(c,"Costra deshecha",grava,mate("Terrones",(.236,.145,.085),19,.021),1)
    else:
        # La subdivisión interpola la silueta angular de la cuadrícula de cuatro metros.
        sub=terreno.modifiers.new("Ladera erosionada","SUBSURF")
        sub.levels=sub.render_levels=2
        # Asentar cada fragmento en la ladera efectiva, ya subdividida.
        from mathutils.bvhtree import BVHTree
        grafo=bpy.context.evaluated_depsgraph_get()
        superficie=BVHTree.FromObject(terreno,grafo)
        for o in c.objects:
            if not o.name.startswith("Cascajo en la ladera"):
                continue
            m=o.data
            # Una icosfera del nivel 1 tiene doce vértices.
            assert len(m.vertices)%12==0
            for j in range(0,len(m.vertices),12):
                vs=[m.vertices[k] for k in range(j,j+12)]
                p=sum((v.co for v in vs),Vector())/12
                punto=superficie.ray_cast(Vector((p.x,p.y,260)),Vector((0,0,-1)))[0]
                if punto is not None:
                    alto=max(v.co.z for v in vs)-p.z
                    for v in vs:
                        v.co.z+=punto.z-p.z-.27*alto
            m.update()
        sc.objects["colgado_sotana"].data.materials[0]=mate("Paño lejano",(.013,.011,.009),19,.026)
        sc.objects["colgado_cabeza"].data.materials[0]=mate("Rostro a distancia",(.125,.075,.042))
        for nombre in ("poste","travesano"):
            sc.objects[nombre].data.materials[0]=mate("Madera a la intemperie",(.085,.045,.026),4,.065)
    frio=mate("Ladera contra el cielo",(.206,.177,.15),.059,.29)
    sierra=sc.objects["Fondo de la pampa"]
    sierra.data.materials[0]=frio
    for v in sierra.data.vertices:
        if v.co.z>0:
            v.co.z=105+noise.fractal((v.co.x*.004,0,6),.91,2,5)*41
    sub=sierra.modifiers.new("Perder los vértices del fondo","SUBSURF")
    sub.levels=sub.render_levels=2


def piedras(sc):
    azar=Random(719)
    c=sc.collection
    macizo=sc.objects["Peñas"]
    # Cada peña se inclina, se quiebra y se hunde de manera distinta.
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(macizo.data)
    for v in bm.verts:
        v.tag=False
    pedrisco=[]
    for v in bm.verts:
        if v.tag:
            continue
        vs=[v]
        v.tag=True
        for p in vs:
            for e in p.link_edges:
                otro=e.other_vert(p)
                if not otro.tag:
                    otro.tag=True
                    vs.append(otro)
        centro=sum((p.co for p in vs),Vector())/len(vs)
        largo=max((p.co-centro).length for p in vs)
        sesgo=azar.uniform(-.51,.6)
        ang=azar.uniform(-pi,pi)
        esc=azar.uniform(.72,1.16)
        for p in vs:
            x,y,h=p.co-centro
            r=noise.noise((p.co.x*8,p.co.y*5,h*6))
            p.co.x=centro.x+x*cos(ang)-y*sin(ang)+h*sesgo
            p.co.y=centro.y+x*sin(ang)+y*cos(ang)
            p.co.z=centro.z+esc*h+.15*x+.117*largo*r
        if centro.y<14 and abs(centro.x)<5:
            for _ in range(azar.randint(6,17)):
                a=azar.uniform(-pi,pi)
                d=largo*azar.uniform(.57,1.32)
                radio=azar.uniform(.018,.119)
                x=centro.x+d*cos(a)
                if abs(x+.3)<.76:
                    continue
                pedrisco.append(((x,centro.y+d*sin(a),-.004),(radio*1.5,radio,.69*radio)))
    bm.to_mesh(macizo.data)
    bm.free()
    macizo.data.update()
    rocas(c,"Piedras desprendidas",pedrisco,mate("Esquirlas",(.094,.079,.073),19,.01),1)
    sc.objects["Senda"].data.materials[0]=mate("Surco del paso",(.48,.343,.238),4,.02,.86)
    for o in c.objects:
        if o.name.startswith("Guijo"):
            for v in o.data.vertices:
                v.co.z-=.0037


def plaza(sc,cod):
    c=sc.collection
    azar=Random(738)
    z=sc.objects["Plaza"].location.z+.1
    for o in list(c.objects):
        if o.name.split(".")[0]=="Faldón" and o.parent is None and o.location.y<9:
            o.location.y+=.158
            o.location.z+=.022
        if o.name.startswith("Alero"):
            for v in o.data.vertices:
                x,y,h=v.co
                carga=max(0,min(1,(9.7-y)/2.87))
                v.co.x+=carga*(.048*sin(3*x)+.036*sin(8*x+y)+.014*sin(18*x))
                v.co.z+=carga*(.059*cos(3.45*x)+.038*sin(x*10)-.047*cos(x*1.73)+.015*cos(x*31))
                v.co.y-=carga*.073*sin(x*6.3)
        if o.name.startswith(("Tierra apisonada","Contrafuerte","Sobrepuerta")):
            def desgaste(p):
                p.y+=.018*noise.fractal((p.x*2,p.z*2,o.location.x),1,2,3)
                p.x+=.008*noise.noise((p.z*3.1,p.y*2.7,o.location.y))
            refinar(o,12,desgaste)
        if o.name.split(".")[0]=="Carga":
            # No mover el origen de una llama ya aprobada.
            if any(h.type=="LIGHT" for h in o.children_recursive):
                continue
            o.rotation_euler.x+=azar.uniform(-.025,.122)
            o.rotation_euler.z+=azar.uniform(-.113,.113)
            o.rotation_euler.y+=azar.uniform(-.036,.038)
        if o.name.startswith("Sombrero"):
            for v in o.data.vertices:
                x,y,h=v.co
                v.co.z+=.011*sin(13*x+21*y)*max(0,1-(h-.056)*12)
    # Un viento común, con distinta resistencia al doblarse cada poncho.
    bpy.context.view_layer.update()
    hechos=set()
    for o in c.objects:
        if o.name.split(".")[0] not in ("Manta","Flecos") or o.data in hechos:
            continue
        hechos.add(o.data)
        hacia=o.matrix_world.to_3x3().inverted() @ Vector((1,.19,0))
        altura=max(v.co.z for v in o.data.vertices) if o.name.startswith("Manta") else 1.41
        for v in o.data.vertices:
            x,y,h=v.co
            borde=min(1,max(0,(altura-h-.21)/.44))
            t=(.49+.35*sin(8*x+6*y)+.15*sin(18*y))*borde*borde
            v.co+=hacia*(.092*t)
            v.co.z+=.062*t
    # Paja suelta sobre el borde, agrupada en mechones más vencidos.
    filas=[]
    for _ in range(98):
        x=azar.uniform(5.76,13.21)
        h=z+2.471+.059*cos(3.45*x)+.038*sin(x*10)-.047*cos(x*1.73)
        for _ in range(azar.randint(4,18)):
            a=x+azar.gauss(0,.032)
            d=azar.uniform(.043,.27)
            filas.append(([(a,7.33,h+.217),(a+.046,6.94,h+.022),
                  (a+.08+azar.uniform(-.035,.04),6.936-d*.43,h-d*.86)],[.009,.006,.001]))
    hebras(c,"Hebras del borde",filas,mate("Paja desteñida",(.338,.211,.097),9,.005),caras=3)
    # El desgaste se concentra en la base de la pared y deja paso a la puerta.
    granos=[]
    for x0 in [6.51,7.36,8.18,8.73,10.44,11.14,12.14,12.61]:
        for i in range(82):
            x=azar.gauss(x0,.22)
            y=7.32-abs(azar.gauss(0,.18))
            r=azar.uniform(.006,.043)
            granos.append(((x,y,z-.003),(1.37*r,r,.66*r)))
    rocas(c,"Tierra desprendida",granos,mate("Barro desprendido",(.263,.174,.12),9,.01),1)


def revisar(sc,cod):
    noise.seed_set(1920)
    if cod in ("E04","E10"):
        pampa(sc,cod)
    elif cod=="E07":
        piedras(sc)
    else:
        plaza(sc,cod)
    pliegues(sc)


def cerrar(sc):
    """El mismo batiente después del portazo y antes de las antorchas."""
    z=sc.objects["Plaza"].location.z+.1
    bordes=[-.501,-.365,-.198,-.068,.099,.221,.387,.506]
    for a,b in zip(bordes,bordes[1:]):
        o=bloque(sc.collection,"Batiente",(9.5+(a+b)*.5,7.606,z+.999),
                 (b-a-.0025,.081,2.014),bpy.data.materials["Vigas"],.003)
        refinar(o,11,lambda p:setattr(p,"y",p.y+.005*sin(5*p.z+8*a)+.003*cos(38*p.x)))
    for h in (.31,1.62):
        bloque(sc.collection,"Traviesa",(9.5,7.554,z+h),(.923,.037,.095),
               bpy.data.materials["Vigas"],.006).rotation_euler.y=.027
