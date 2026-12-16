"""Desgaste y apoyos en las copias. No altera la cámara ni las fuentes de luz."""
from math import sin,cos,exp,pi
from random import Random
import bmesh
from mathutils import noise
from materia import hebras, mate, tubo, lana


def refinar(o,cortes,forma,suave=False):
    m=o.data
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=cortes,use_grid_fill=True)
    for v in bm.verts:
        forma(v.co)
    if suave:
        for cara in bm.faces:
            cara.smooth=True
    bm.to_mesh(m)
    bm.free()
    m.update()


def lomo(o):
    # La presión achata el centro. La orilla se abulta, se dobla y cede.
    doble=o.name.startswith("Manta doblada")
    a,b,h=(v/2 for v in o.dimensions)
    vuelta=round((o.location.z-.225)/.035) if doble else 0
    def deformar(p):
        u,v,w=p.x/a,p.y/b,p.z/h
        borde=u**4+v**4
        peso=exp(-((u+.19)**2+(v+.25)**2)*2.8)
        if doble:
            # Replegar la superficie alrededor de los cantos, dejando aire en el doblez.
            p.x*=1-.13*v**6-.057*w**4
            p.y*=1-.076*u**6-.05*w**4
            p.z*=1-.24*u**6-.24*v**6
            p.z+=.003*sin(4*u+1.71*v)+.002*cos(9*v-3*u)+.002*sin(v*18)*u*u
            p.z+=.004*w-.011*peso-.009*borde+.0024*sin(13*u+v+vuelta)
            p.x+=.006*sin(v*3+.42)+.003*cos(v*14)+.006*(1-vuelta)
            p.y+=.008*sin(u*4+v*.7)+.011*sin(3*u+1.3*vuelta)
            p.z+=.004*cos(vuelta*2.5+u*4)*v**3
            if vuelta==2:
                p.z+=.017*(1-peso)*(1-u**4)*(1-v**4)*max(w,0)
                p.y-=.023*exp(-((u-.43)/.47)**2)*v**4
        else:
            p.x*=1-.007*w**4-.018*v**8
            p.y*=1-.025*w**4-.041*u**8
            p.z*=1-.17*u**8-.13*v**8
            p.z+=.006*sin(p.x*9+v)+.003*sin(p.x*22+v*4)+.009*w*(1-borde*.72)
            p.y+=.012*sin(8*u+v)+.007*cos(27*u)+.009*v*(1-w*w)
            p.x+=.006*sin(5*v)
    refinar(o,15 if doble else 23,deformar)
    if doble and vuelta==2:
        flecos=[]
        azar=Random(719)
        for _ in range(85):
            u=azar.uniform(-.85,.89)
            x=a*u
            y=-b+.012*u**6+.008*sin(u*4-.7)+.011*sin(3*u+2.6)-.023*exp(-((u-.43)/.47)**2)
            z=-.011+.003*sin(4*u-1.71)+.003*sin(13*u+2)
            fin=azar.uniform(.02,.062)
            flecos.append(([(x,y+.032,z+.007),(x,y-.001,z),(x+.003,y-.005,z-.014),
                            (x+azar.uniform(-.008,.014),y-.011,z-fin)],[.002,.0025,.0018,.00062]))
        hebras(o.users_collection[0],"Orilla deshilachada",flecos,o.data.materials[0],o,caras=4)
    for mod in o.modifiers:
        if mod.type=="BEVEL":
            mod.width=.008 if doble else .023
    sub=o.modifiers.new("Relleno y orilla","SUBSURF")
    sub.levels=sub.render_levels=1


def hogar(sc):
    azar=Random(191)
    c=sc.collection
    for o in list(sc.objects):
        if o.name.startswith(("Jergón","Manta doblada")):
            lomo(o)
        if o.name.startswith(("Piedras frías","Ceniza")):
            # Retirar la regularidad del anillo sin taponar la concavidad.
            k=azar.uniform(-.019,.019)
            for v in o.data.vertices:
                x,y,z=v.co
                d=noise.noise((x*21,y*19,z*24))
                v.co.x+=k+.015*d
                v.co.y+=.014*sin(33*x+7*y)
                v.co.z=z*(.77+.24*cos(26*x+19*y))+.011*d
        if o.name.startswith("Adobe"):
            o.rotation_euler.y=azar.uniform(-.022,.022)
            o.location.y+=azar.uniform(-.012,.012)
            refinar(o,5,lambda p: setattr(p,"y",p.y+.009*noise.noise((p.x*31,p.z*29,o.location.x*4))))
    # Ceniza dispersa y carbón en lugar de un disco de color liso.
    polvo=mate("Ceniza fina",(.164,.151,.14),63,.002)
    restos=mate("Carbón quebrado",(.034,.028,.023),22,.005)
    from materia import rocas
    for material in (polvo,restos):
        grupo=[]
        for _ in range(218):
            d=azar.uniform(.175,.294)+.086*azar.random()**4
            a=azar.uniform(0,2*pi)
            r=azar.uniform(.0015,.009)
            grupo.append(((d*cos(a),-.1+d*sin(a),.001),(r*1.4,r,.47*r)))
        rocas(c,"Residuos de la lumbre",grupo,material,1)


def rostros(sc):
    azar=Random(971)
    for o in list(sc.objects):
        if o.name.startswith("Ceja"):
            # Disminuir el arco macizo sin alterar la línea de la mirada.
            for v in o.data.vertices:
                v.co.z=.018+(v.co.z-.018)*.72
                v.co.y+=.002
        if o.name.startswith("Cabeza ·") and not any(k.name.startswith("Sombrero") for k in o.children):
            viejo="viejo" in o.name
            hebras_pelo=[]
            for s in (-1,1):
                for _ in range(64):
                    a=azar.uniform(.36,1.36)
                    fila=[]
                    for j in range(8):
                        t=j/7
                        b=a+.65*t
                        z=.054+.014*viejo-.028*(1-cos(a))-.023*sin(a*3.8)+.062*t-.044*t*t
                        r=1+.035*sin(pi*t)+azar.uniform(-.009,.009)
                        fila.append((s*.087*sin(b)*r,.011-.108*cos(b)*r,z+azar.uniform(-.001,.001)))
                    hebras_pelo.append((fila,[.00065,.00092,.00097,.001,.001,.0008,.00047,.0001]))
            hebras(sc.collection,"Mechas de la sien",hebras_pelo,
                   mate("Canas sueltas",(.145,.115,.087)) if viejo else mate("Pelo fino",(.035,.021,.016)),
                   o,sub=1,caras=3)


def pliegues(sc):
    hechos=set()
    for o in list(sc.objects):
        nombre=o.name.split(".")[0]
        if nombre not in ("Manta","Flecos","Rodillas recogidas","Ropa recogida","Faldón","Pierna","Manga","Pollera"):
            continue
        if o.type!="MESH" or (nombre=="Faldón" and o.parent is None):
            continue
        if o.data in hechos:
            continue
        hechos.add(o.data)
        ind=sum(ord(letra) for letra in o.parent.name) if o.parent else 1
        for v in o.data.vertices:
            x,y,z=v.co
            paño=sin(22*x-10*z+.32*ind)+.46*sin(32*z+21*y)+.37*sin(43*x-39*z)
            s=min(1,max(0,z*9))
            v.co.y+=.0075*paño*s
            v.co.x+=.005*sin(31*y+21*z+ind)*s
            v.co.z+=s*.008*sin(16*x+8*y+ind)


def exterior_vano(sc):
    # Detrás de la puerta las lomas lejanas compartían la silueta de las piedras.
    from materia import paño
    for o in sc.objects:
        if o.name.startswith("Lomas"):
            o.hide_render=True
    for k in range(3):
        filas=[]
        for j in range(121):
            y=-23+.38*j
            x=14+k*7+.91*sin(y*.64+k)
            h=.58+.67*k+.6*noise.noise((y*.27,4*k,1))+.16*noise.noise((y*1.74,2,k))
            filas.append([(x-6,y,-.5),(x-2,y,h*.61),(x,y,h),(x+2,y,-.1)])
        paño(sc.collection,"Faldas por el vano",filas,
              mate("Cerros diurnos "+str(k),(.30+.03*k,.195+.043*k,.11+.058*k),1.7,.11),sub=1)


def interior(sc,cod):
    noise.seed_set(1920)
    if cod!="E02":
        hogar(sc)
        tizne(sc)
    else:
        exterior_vano(sc)
    rostros(sc)
    pliegues(sc)


def tizne(sc):
    """Hollín por encima de la lumbre, con menos depósito junto al piso."""
    import bpy
    mat=bpy.data.materials.get("Hollín")
    if not mat:
        return
    n,link=mat.node_tree.nodes,mat.node_tree.links.new
    def nodo(clase,x,y):
        o=n.new("ShaderNode"+clase)
        o.location=(x,y)
        return o
    p=nodo("NewGeometry",-1310,-670)
    sep=nodo("SeparateXYZ",-1080,-490)
    link(p.outputs["Position"],sep.inputs[0])
    ruido=nodo("TexNoise",-1080,-690)
    ruido.inputs["Scale"].default_value=2.9
    ruido.inputs["Detail"].default_value=6
    ruido.inputs["Roughness"].default_value=.68
    link(p.outputs["Position"],ruido.inputs[0])
    mezcla=nodo("Math",-840,-500)
    mezcla.operation="MULTIPLY_ADD"
    mezcla.inputs[1].default_value=.98
    link(ruido.outputs[0],mezcla.inputs[0])
    link(sep.outputs["Z"],mezcla.inputs[2])
    a=nodo("MapRange",-640,-500)
    a.inputs["From Min"].default_value=.79
    a.inputs["From Max"].default_value=1.94
    a.inputs["To Min"].default_value=.01
    a.inputs["To Max"].default_value=.85
    link(mezcla.outputs[0],a.inputs[0])
    col=nodo("MixRGB",-370,-450)
    col.blend_type="MULTIPLY"
    col.inputs[2].default_value=(.20,.16,.13,1)
    bs=n["Principled BSDF"].inputs["Base Color"]
    link(bs.links[0].from_socket,col.inputs[1])
    link(a.outputs["Result"],col.inputs[0])
    link(col.outputs[0],bs)
    # Ripio del jergón y costura que pierde tensión junto a los apoyos.
    azar=Random(731)
    hilos=[]
    for j in range(147):
        x=azar.uniform(-1.51,.328)
        y=.425+azar.uniform(-.02,.013)
        z=.131+azar.uniform(-.006,.014)
        lado=azar.uniform(-.065,.066)
        hilos.append(([(x,y,z),(x+lado*.5,.382,z-.005),
                       (x+lado,azar.uniform(.339,.383),z-azar.uniform(.014,.062))],
                      [.0019,.0017,.00042]))
    hebras(sc.collection,"Paja suelta al pie del jergón",hilos,mate("Briznas",(.26,.17,.076)),caras=4)
    puntos=[]
    for j in range(140):
        u=-.968+j*.01384
        x=-.6+.962*u
        y=.398+.012*sin(8*u-1)+.007*cos(27*u)-.009+.018*u**8
        z=.168+.009*sin(.962*u*9-1)+.005*sin(.962*u*22-4)+.0021*cos(j*.7)
        puntos.append((x,y,z))
    tubo(sc.collection,"Costura del jergón",puntos,.0023,lana("Costura",(.147,.082,.038)),caras=5)
