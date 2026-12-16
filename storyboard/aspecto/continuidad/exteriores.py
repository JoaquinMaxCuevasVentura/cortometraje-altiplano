"""Los exteriores de la versión A. El paisaje fija la altura de cámara."""
from math import pi,atan2,sin,cos,radians,exp
import random
from random import uniform as u

import bpy
from mathutils import noise
import tomas
from tomas import base,espacios,figuras as f
from materia import mate,lana,bloque,rocas,tubo,perfil,paño,polvo


def escena(cod,args,p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(1920)
    noise.seed_set(1920)
    sc=bpy.context.scene
    sc.name=cod
    c=sc.collection
    sc.world=bpy.data.worlds.new("Cielo")
    sc.world.use_nodes=True
    tomas.configurar(sc,args)
    sc.render.use_compositing=False
    sc.render.resolution_x,sc.render.resolution_y=args.ancho,args.ancho*3//4
    sc.cycles.samples=args.muestras
    if cod in ("E04","E10"):
        pampa(c,cod)
        for k in ("camara","mira"):
            p[k][2]+=base.altura(*p[k][:2])
    elif cod=="E07":
        camino(sc,c)
    else:
        z=base.altura(9.5,7.85)
        plaza(sc,c,cod,z)
        for k in ("camara","mira"):
            p[k][2]+=z
    if p["sol"]:
        base.cielo_altiplano(sc,c,*p["sol"])
    base.camara(sc,c,"Inicio "+cod,p["camara"],p["mira"],p["mm"])
    return sc


def relieve(x,y):
    k=min(1,max(0,(y-80)/70))*min(1,((x-10)**2+(y-230)**2)/210)
    cresta=247+9*noise.noise((x*.053,11,1))+5*noise.noise((x*.18,12,1))
    p=(x*.032+y*.017,y*.053,3.7)
    vuelta=3.68*noise.fractal(p,.91,2.1,4)+.91*noise.noise((x*.31,y*.31,1))
    vuelta+=(4.4+1.81*noise.noise((x*.07,13,2)))*exp(-((y-245)/11)**2)
    return k*vuelta-max(0,y-cresta)**1.23*.51


def pampa(c,cod):
    base.pueblo(c)
    # El terreno «lejos» extiende indefinidamente la pendiente del cerro
    # local. Recortar esa prolongación antes de iluminar la ladera.
    c.objects["terreno_lejos"].hide_render=True
    for v in c.objects["terreno_cerca"].data.vertices:
        if v.co.y>80:
            x,y=v.co.x,v.co.y
            if cod=="E04":
                v.co.z+=min(1,(y-80)/60)*(10*noise.noise((x/42,y/37,4.0))+
                          3*noise.noise((x/9,y/12,1.0)))-max(0,y-217)**1.18*.46
            else:
                v.co.z+=relieve(x,y)
    if cod=="E10":
        c.objects["terreno_cerca"].data.materials[0]=mate("Tierra",(.327,.191,.084),.19,.27,.97)
    for nodo in c.objects["terreno_cerca"].data.materials[0].node_tree.nodes:
        if nodo.type=="MIX":
            nodo.inputs["A"].default_value=(.305,.197,.118,1)
            nodo.inputs["B"].default_value=(.078,.041,.020,1)
    horizonte=[]
    for i in range(360):
        x=-1200+i*7
        h=168+36*sin(i*.08)+16*sin(i*.28)+u(-6,6)
        horizonte.append([(x,382,-9),(x,826,h)])
    paño(c,"Fondo de la pampa",horizonte,mate("Sierra de fondo",(.237,.211,.204),.073,.15))
    adobe=mate("Adobe de lejos",(.411,.26,.165),2,.041,.91)
    techo=mate("Paja al sol",(.215,.128,.062),5,.084,.78)
    for o in c.objects:
        if o.type!="MESH" or not o.data.materials:
            continue
        mat=o.data.materials[0]
        if mat.name.startswith("adobe"):
            o.data.materials[0]=adobe
        if mat.name.startswith("paja"):
            o.data.materials[0]=techo
    if cod=="E04":
        espacios.ichu(c,[(x,y,base.altura(x,y)-.012) for x,y in
                       [(u(-16,24),u(-128,-66)) for _ in range(96)]])
        espacios.cascajo(c,6,-125,4,3,base.altura(6,-125),89,True)
    else:
        base.colgado(c,10,230)
        r=base.vacio("Al volver del agua",c,(34.35,40,base.altura(34.35,40)),3.68)
        f.en_pie(c,r,1)
        for k in range(3):
            piedras=[]
            for _ in range(1460):
                x,y=u(-100,84),u(140,222)
                a=u(.033,.203)*(k+1)
                if abs(x-10)<4 and abs(y-230)<4: continue
                piedras.append(((x,y,base.altura(x,y)+relieve(x,y)-a*.43),(a,a*u(.8,1.6),a*u(.3,.76))))
            rocas(c,"Cascajo en la ladera",piedras,mate("Marga",(.222,.139,.084),.6,.053),1)


def gente(c,nombre,x,y,z,objetivo,v,cura=False,brazo=0):
    r=base.vacio(nombre,c,(x,y,z),atan2(objetivo[1]-y,objetivo[0]-x)+pi/2)
    f.en_pie(c,r,v,brazo,cura)
    return r


def frasco(c,r,d,s):
    x,y,z=d
    cuerpo=mate("Vidrio ámbar",(.36,.16,.048))
    bs=cuerpo.node_tree.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value=.18
    bs.inputs["Transmission Weight"].default_value=.37
    perfil(c,"Frasco",[(z+a,b,b,x,y) for a,b in [(-.061,.048),(.087,.05),(.11,.027),(.13,.028)]],cuerpo,r)
    tubo(c,"Tapón",[(x,y,z+.127),(x,y,z+.145)],.027,mate("Tapón",(.069,.036,.013)),r)
    tubo(c,"Contenido",[(x,y,z-.05),(x,y,z+.06)],.042,mate("Contenido",(.74,.57,.32)),r)


def plaza(sc,c,cod,z):
    espacios.plaza(sc)
    for o in list(sc.objects):
        if o.type=="LIGHT" or o.name.startswith(("Filo","Estrellas","Hoguera","Rescoldo del cerro","Suspensión")):
            bpy.data.objects.remove(o,do_unlink=True)
    sc.node_tree.nodes.clear()
    sc.use_nodes=False
    sc.world=bpy.data.worlds.new("Cielo diurno")
    sc.world.use_nodes=True
    fondo(c,z)
    if cod=="E13":
        perro(c,(9.5,6.92,z),.89,True)
        return
    if cod=="E05":
        gente(c,"Pregunta",4.4,1.8,z,(7.6,5.4),2)
        gente(c,"Cura",7.6,5.4,z,(9.5,7.5),3,True)
        madera=mate("Leña",(.173,.089,.036),13,.015)
        for i in range(28):
            x,y,h=10.26,7.048+u(-.137,.137),z+.037+i*.009
            tubo(c,"Leña",[(x-u(.33,.55),y,h),(x,y+.014,h+.015),(x+u(.33,.55),y+.04,h)],
                 [.021,.039,.029],madera)
        for x in (10.05,10.46):
            tubo(c,"Soga",[(x,7.05+.19*cos(j*pi/12),z+.142+.157*sin(j*pi/12))
                            for j in range(25)],.013,lana("Soga",(.46,.307,.15)))
    if cod=="E06":
        anterior=f.antorcha
        try:
            f.antorcha=frasco
            gente(c,"Yatiri",2,-3,z,(8,-11),2,brazo=1)
        finally:
            f.antorcha=anterior
        for i,grados in enumerate([248,258,268,277,285,294,299,318,325,333,343,353,364,378,400,414,447,468,493,505,527]):
            a=radians(grados)
            radio=u(5.61,6.7)
            r=gente(c,"Ronda",2+radio*cos(a),-3+radio*sin(a),z,(2,-3),i%6)
            r.scale=(1,1,u(.94,1.065))
            r.rotation_euler.z+=u(-.34,.34)
        espacios.cascajo(c,2,-4,8,6,z,750,True)


def fondo(c,z,suavizar=False):
    from intemperie import cordillera
    cordillera(c,z,suavizar)


def perro(c,lugar,giro,sentado=False):
    r=base.vacio("Perro",c,lugar,giro)
    pelo=lana("Lomo",(.105,.069,.038))
    claro=lana("Pecho",(.312,.199,.093))
    negro=mate("Hocico",(.014,.011,.009))
    a=.185 if sentado else .41
    tubo(c,"Dorso",[(0,.343,a),(0,.229,a+.025),(0,.065,.381),(0,-.134,.417),
                     (0,-.266,.419),(0,-.292,.438)],[.064,.153,.112,.171,.152,.09],
                     pelo,r,caras=14,sub=2)
    tubo(c,"Cuello",[(0,-.189,.353),(0,-.251,.462),(0,-.327,.609),(0,-.342,.665)],
         [.119,.152,.094,.078],claro,r,caras=14,sub=1)
    cabeza=base.vacio("Oído",c,(0,-.344,.644),-.34 if sentado else .22)
    cabeza.parent=r
    base.esfera("Testa",c,(0,0,0),.104,pelo,cabeza,(.93,1.12,.94))
    tubo(c,"Morro",[(0,-.04,-.023),(0,-.097,-.027),(0,-.184,-.043)],
         [.08,.065,.038],claro,cabeza,caras=9,sub=1)
    base.esfera("Nariz",c,(0,-.176,-.031),.032,negro,cabeza,(1,.74,.69))
    for s in (-1,1):
        perfil(c,"Oreja",[(.019,.042,.051,s*.061,.022),(.08,.038,.037,s*.071,.019),
               (.162+.014*s,.003,.004,s*(.105-.017*s),.025+.019*s)],pelo,cabeza,n=10)
        base.esfera("Ojo",c,(s*.057,-.084,.021),.012,negro,cabeza)
        x,y=.077*s,-.24+s*.047
        tubo(c,"Mano",[(x,-.19,.439),(x,-.154,.307),(x,-.208,.195),
             (x,y,.094),(x,y-.011,.029)],[.075,.048,.031,.024,.022],claro,r,sub=1)
        v=.091*s
        w=.09 if sentado else .317+.064*s
        tubo(c,"Anca",[(v,.216,a+.032),(v,.136,a-.06),(v,.083 if sentado else .17,.118 if sentado else .251),
             (v,.257 if sentado else w,.085 if sentado else .162),(v,w,.032)],
             [.095,.099,.066,.034,.026],pelo,r,sub=1)
        for px,py in [(x,y-.034),(v,w-.017)]:
            for j in (-1,0,1):
                base.esfera("Apoyo de los dedos",c,(px+.017*j,py-.039+.006*abs(j),.013),
                            .012,claro,r,(1,1.62,1.07))
            base.esfera("Pata",c,(px,py,.026),.026,claro,r,(1.32,2,1))
    # Pelaje corto roto en el pecho y en la cruz. La postura cambia, el perro es el mismo.
    from materia import hebras
    azar=random.Random(409)
    filas=[]
    for i in range(204):
        a=azar.uniform(-1.53,1.53)
        h=azar.uniform(.408,.574)
        k=(h-.408)/.166
        radio=.133-.048*k
        x=sin(a)*radio
        y=-.221-.093*k-radio*cos(a)
        filas.append(([(x,y+.018,h+.036),(x*1.08,y-.006,h),(x*1.17,y-.004,h-azar.uniform(.014,.049))],
                      [.004,.004,.00021]))
    hebras(c,"Guedejas del pecho",filas,claro,r,caras=3)
    tubo(c,"Cola",[(0,.285,a+.017),(.043,.436,a-.068),(.088,.55,a*.36),
         (.141,.555,.062),(.209,.479,.037)],[.039,.054,.044,.031,.004],pelo,r,sub=2)


def camino(sc,c):
    tierra,_,_,piedra=espacios.materiales()
    bloque(c,"Pampa",(0,40,-.104),(155,122,.20),tierra)
    filas=[]
    for j in range(164):
        y=j*.32-5
        x=-.3+.22*sin(y*.53)+min(1,max(0,y-9)/10)*sin(y*.31)*1.73
        filas.append([(x-.77+u(-.16,.16),y,0),(x,y,.003),(x+.77+u(-.16,.16),y,0)])
    paño(c,"Senda",filas,mate("Tierra apisonada",(.59,.464,.329),6,.019))
    fondo(c,0,True)
    piedras=[]
    sitios=[]
    for _ in range(580):
        y=u(-1,33)
        x=random.choice((-1,1))*u(1.39 if y<9 else 2.65,12)-.3
        h=u(.06,.88)
        piedras.append(((x,y,0),(h*1.22,h*.9,h*u(.58,1.12))))
        sitios.append((x+h,y,0))
    piedras.extend([((.27,-.44,.052),(.32,.42,.81)),((1.592,-.58,0),(.41,.48,.94))])
    rocas(c,"Peñas",piedras,piedra,2)
    espacios.ichu(c,sitios[::4])
    espacios.cascajo(c,-.3,5,2,6,.005,352,True)
    for s in (-1,1):
        r=base.vacio("Vigía",c,(.814+s*.517,-.76,.0),pi+s*.39)
        f.abrigo(c,r,.69,lana("Paño",(.068,.045,.028)),lana("Orilla",(.135,.08,.04)),s*.96)
        f.cabeza(c,r,(0,-.076,.80),"vecino" if s==1 else "ella",(.14,.15*s,0),s==-1,True)
    perro(c,(-.3,6,.003),.93)
    base.luz(c,"Luna","SUN",(0,60,20),.7,mira=(0,0,0),color=(.48,.62,1))
    cielo=sc.world.node_tree.nodes["Background"]
    cielo.inputs["Color"].default_value=(.32,.45,.82,1)
    cielo.inputs["Strength"].default_value=.038
    polvo(c,(0,28,2.3),(60,50,7),.006)
