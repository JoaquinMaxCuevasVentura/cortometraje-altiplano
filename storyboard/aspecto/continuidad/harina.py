"""Un mismo barrido de la mano. El paso solo altera el último cuadro."""
from math import sin,cos
import numpy as np
import bpy
from materia import mate, malla

# Metros en el suelo. El interior está hacia +Y.
PASOS = [(-.08,-1.225,-.16,.93),(.038,-1.061,.21,1.02),
         (-.027,-.887,-.12,.99),(.088,-.726,.25,1.04)]


def deposito(huellas):
    rng=np.random.default_rng(1312)
    x,y=np.meshgrid(np.linspace(-.614,.614,521),np.linspace(-1.50,-.36,481))

    def ruido(paso):
        """Campo suave a una distancia dada entre muestras, sin baldosas."""
        u=(x-x.min())/paso
        v=(y-y.min())/paso
        i,j=u.astype(int),v.astype(int)
        a=rng.normal(size=(j.max()+2,i.max()+2))
        du,dv=u-i,v-j
        du,dv=du*du*(3-2*du),dv*dv*(3-2*dv)
        return ((1-dv)*((1-du)*a[j,i]+du*a[j,i+1])+
                dv*((1-du)*a[j+1,i]+du*a[j+1,i+1]))

    # La mano va de izquierda a derecha y vuelve más cerca de la habitación.
    # La caída se ensancha cuando se vacía el puño.
    u=x+.021*ruido(.071)+.006*ruido(.017)
    v=y+.018*ruido(.085)+.009*ruido(.022)
    polvo=np.zeros_like(x)
    for i in range(21):
        t=i/20
        a=-.243+.479*t
        b=-1.129-.086*sin(3.75*t)+.013*sin(12*t)
        w=.056+.053*t
        polvo+=(.159+.041*cos(11*t))*np.exp(-.5*(((u-a)/w)**2+((v-b)/(.078+.029*t))**2))
        a=.191-.367*t
        b=-.913+.105*cos(t*3.1)+.059*sin(t*6.7)
        polvo+=(.13-.024*t)*np.exp(-.5*(((u-a)/(.07+.03*t))**2+((v-b)/.106)**2))

    # Colas del gesto, polvo escapado entre los dedos y pequeños derrames.
    for a,b,sx,sy,pend,k in [(-.125,-.88,.13,.073,-.59,.51),(.075,-.706,.085,.088,.17,.53),
            (.284,-.973,.113,.025,.51,.22),(-.292,-1.085,.08,.03,-.42,.28),
            (-.18,-.754,.088,.021,.68,.15),(.21,-.7,.051,.025,1.05,.17)]:
        polvo+=k*np.exp(-.5*(((u-a)/sx)**2+((v-b-pend*(u-a))/sy)**2))
    fino=ruido(.0042)
    # Pequeños abanicos laterales con intervalos de tierra descubierta.
    for a,b,angulo,r,largo in [(-.18,-1.005,-.41,.032,.22),(.177,-.849,.62,.036,.185),
                               (.163,-1.041,.13,.025,.212),(-.072,-.803,-.84,.026,.184)]:
        lado=np.sign(a)
        for _ in range(7):
            t=rng.uniform(.18,1)
            cx=a+lado*largo*t
            cy=b+angulo*t*largo+rng.normal(0,.012)
            polvo+=.28*(1.2-t)*np.exp(-.5*(((u-cx)/r)**2+((v-cy)/(.54*r))**2))
    polvo*=np.exp(.41*ruido(.041)+.29*ruido(.012)+.39*fino+.23*ruido(.0027))
    # Las tablas interceptan la caída. Queda polvo a los dos lados de las rendijas.
    polvo*=np.clip((y+1.303+.006*fino)/.054,0,1)
    polvo*=np.clip((.37-np.abs(x)+.5*(y+1.27))/.046,0,1)
    polvo*=np.clip((.611-np.abs(x))/.054,0,1)*np.clip((-.37-y)/.07,0,1)
    polvo*=np.clip(1.44-2.47*np.abs(x),.15,1)
    polvo=polvo**1.50
    campo=polvo.copy()
    presion=np.zeros_like(x)
    if huellas:
        for i,(cx,cy,ang,tam) in enumerate(PASOS):
            dx,dy=(x-cx)/tam,(y-cy)/tam
            a=cos(ang)*dx-sin(ang)*dy+.00057*fino
            b=sin(ang)*dx+cos(ang)*dy+.00068*fino
            # Tres lóbulos del cojinete y cuatro dedos. El borde cede en vez de cortarse.
            distancia=np.full_like(x,100)
            for h,k,rx,ry in [(0,-.003,.016,.014),(-.011,-.009,.011,.009),
                          (.011,-.009,.011,.009),(-.026,.014,.0072,.0098),
                          (-.009,.028,.0074,.012),(.008,.030,.0074,.011),(.025,.016,.007,.01)]:
                u1=a-h+.21*np.sign(h)*(b-k)
                r=np.hypot(u1/(rx*rng.uniform(.91,1.11)),(b-k)/ry)
                distancia=np.minimum(distancia,r)
            carga=np.clip((1.18-distancia)/.39,0,1)
            presion=np.maximum(presion,carga)
            polvo*=1-carga*(.992+.007*cos(4*i))
            polvo+=np.minimum(campo,1)*.47*np.exp(-((distancia-1.29)/.29)**2)*np.clip(.8+.4*fino,0,1.2)
            # Arrastre desigual al retirar la pata hacia dentro.
            polvo+=.19*np.exp(-.5*(((a-.008)/.013)**2+((b-.048)/.009)**2))*np.clip(1+fino,0,2)

    opacidad=1-np.exp(-polvo*3.24)
    z=.0029*(1-np.exp(-.61*polvo))+.00013*opacidad*fino
    z=np.where(opacidad>.003,np.maximum(z,.000025),-.00009)
    return x,y,z,opacidad,campo,presion


def superficie():
    # Conservar el grano del piso entre los granos. Ambas texturas se leen en metros.
    piso=bpy.data.objects["Piso"]
    mat=piso.data.materials[0].copy()
    mat.name="Tierra con harina de quinua"
    nodos=mat.node_tree.nodes
    conectar=mat.node_tree.links.new
    for nodo in nodos:
        if nodo.type=="TEX_COORD":
            nodo.object=piso
    def nodo(tipo,xy):
        o=nodos.new("ShaderNode"+tipo)
        o.location=xy
        return o
    apoyo=nodo("Attribute",(-590,550))
    apoyo.attribute_name="Compresión"
    tierra=nodos["Principled BSDF"].inputs["Base Color"]
    desgaste=nodo("MixRGB",(-290,490))
    desgaste.blend_type="MULTIPLY"
    desgaste.inputs[2].default_value=(.39,.34,.29,1)
    conectar(apoyo.outputs["Fac"],desgaste.inputs[0])
    conectar(tierra.links[0].from_socket,desgaste.inputs[1])
    conectar(desgaste.outputs[0],tierra)
    cobertura=nodo("Attribute",(-820,-540))
    cobertura.attribute_name="Depósito"
    grano=nodo("TexNoise",(-820,-780))
    grano.inputs["Scale"].default_value=522
    grano.inputs["Detail"].default_value=2
    conectar(nodo("TexCoord",(-1040,-740)).outputs["Object"],grano.inputs["Vector"])
    def operacion(tipo,a,b,xy):
        o=nodo("Math",xy)
        o.operation=tipo
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):
                o.inputs[i].default_value=v
            else:
                conectar(v,o.inputs[i])
        return o.outputs[0]
    # Motas discontinuas en la periferia. El centro opaco sigue teniendo grano fino.
    resto=operacion("SUBTRACT",1,cobertura.outputs["Fac"],(-620,-460))
    moteado=operacion("SUBTRACT",grano.outputs["Fac"],.5,(-620,-740))
    ganancia=operacion("MULTIPLY",resto,6.3,(-435,-470))
    variacion=operacion("MULTIPLY",moteado,ganancia,(-240,-590))
    suma=operacion("ADD",1,variacion,(-50,-580))
    factor=operacion("MULTIPLY",cobertura.outputs["Fac"],suma,(140,-420))
    factor.node.use_clamp=True
    relieve=nodo("Bump",(-216,-892))
    relieve.inputs["Distance"].default_value=.00052
    relieve.inputs["Strength"].default_value=.49
    conectar(grano.outputs[0],relieve.inputs["Height"])
    harina=nodo("BsdfDiffuse",(135,-760))
    harina.inputs["Color"].default_value=(.92,.825,.675,1)
    harina.inputs["Roughness"].default_value=.16
    conectar(relieve.outputs["Normal"],harina.inputs["Normal"])
    mezcla=nodo("MixShader",(473,-160))
    conectar(factor,mezcla.inputs[0])
    conectar(nodos["Principled BSDF"].outputs[0],mezcla.inputs[1])
    conectar(harina.outputs[0],mezcla.inputs[2])
    nodos["Material Output"].location=(714,-160)
    conectar(mezcla.outputs[0],nodos["Material Output"].inputs["Surface"])
    return mat


def harina(c,huellas):
    x,y,z,cobertura,campo,presion=deposito(huellas)
    # El centro de paso está apisonado. Las puntas de la grava asoman en los lados.
    for o in c.all_objects:
        if not o.name.startswith(("Guijo","Tallos rotos")) or o.type!="MESH":
            continue
        vertices=o.data.vertices
        puntos=np.empty(len(vertices)*3,dtype="f")
        vertices.foreach_get("co",puntos)
        a,b,h=puntos.reshape(-1,3).T
        distancia=np.abs(a-.038*np.sin(9*b))
        peso=np.clip((.313-distancia)/.134,0,1)*np.clip((.5-np.abs(b+.99))/.14,0,1)
        h[:]*=1-.985*peso
        vertices.foreach_set("co",puntos)
        o.data.update()
    filas,columnas=x.shape
    m=bpy.data.meshes.new("Harina al ras del suelo")
    m.vertices.add(x.size)
    m.vertices.foreach_set("co",np.stack([x,y,z],axis=-1).astype("f").ravel())
    k=np.arange(x.size,dtype="i").reshape(x.shape)[:-1,:-1].ravel()
    m.loops.add(4*len(k))
    m.loops.foreach_set("vertex_index",np.stack([k,k+1,k+columnas+1,k+columnas],axis=1).ravel())
    m.polygons.add(len(k))
    m.polygons.foreach_set("loop_start",np.arange(len(k),dtype="i")*4)
    m.polygons.foreach_set("use_smooth",np.ones(len(k),dtype=bool))
    m.update(calc_edges=True)
    attr=m.attributes.new("Depósito","FLOAT","POINT")
    attr.data.foreach_set("value",cobertura.astype("f").ravel())
    attr=m.attributes.new("Compresión","FLOAT","POINT")
    attr.data.foreach_set("value",presion.astype("f").ravel())
    m.materials.append(superficie())
    o=bpy.data.objects.new("Harina en el vano",m)
    c.objects.link(o)
    # Solo los grumos mayores necesitan volumen propio. Al alejarse son más escasos.
    rng=np.random.default_rng(3521)
    pesos=(campo**.32*np.exp(-campo*1.79)).ravel()
    centros=rng.choice(x.size,size=1190,p=pesos/pesos.sum())
    piezas=[]
    for k in centros:
        j,i=divmod(k,columnas)
        n=int(rng.integers(2,14))
        radios=rng.uniform(.00042,.00195,n)
        for a,b,r in zip(rng.normal(0,4,n),rng.normal(0,2,n),radios):
            l,h=int(j+b),int(i+a)
            if not (0<=l<filas and 0<=h<columnas) or y[l,h]<-1.29:
                continue
            if huellas and cobertura[l,h]<.28 and campo[l,h]>.33:
                continue
            piezas.append(((x[l,h],y[l,h],max(0,z[l,h])),(r,r*.77,r*.45)))
    # En una sola malla para que los miles de grumos no añadan objetos a la escena.
    molde=np.array([(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)])
    caras=np.array([(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)])
    centros,radios=np.asarray(piezas).transpose(1,0,2)
    vs=centros[:,None,:]+radios[:,None,:]*(molde+rng.uniform(-.24,.24,(len(piezas),6,3)))
    fs=caras+6*np.arange(len(piezas))[:,None,None]
    malla(c,"Grumos dispersos",vs.reshape(-1,3).tolist(),fs.reshape(-1,3).tolist(),
          mate("Polvo suelto",(.84,.709,.536)))
