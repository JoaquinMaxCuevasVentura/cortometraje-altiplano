"""La casa conserva el desgaste y las relaciones espaciales de E01."""
from harina import harina
from random import Random
from math import sin,cos
import bpy
from tomas import base,figuras as f
from materia import bloque, mate, lana, tubo, hebras, rocas


def despertar(c, atras):
    # La nuca tapa la cara en E11. El guion deja la identidad sin resolver.
    r = base.vacio("Alguien" if atras else "Mujer",c,
                   (-.41,.80,.21) if atras else (-.57,.74,.21),
                   -2.08 if atras else .11)
    h = .685
    paño = lana("Sarga",(.109,.057,.037))
    banda = lana("Cinta de orilla",(.25,.126,.06))
    f.tela(c,r,"Ropa recogida",[(.0,.225,.30,0,-.09),(.025,.247,.32,0,-.10),
           (.14,.22,.287,0,-.092),(.29,.164,.165)],paño,banda,.013)
    busto = base.vacio("Inclinación",c)
    busto.parent = r
    busto.rotation_euler.x = .19 if atras else .105
    f.abrigo(c,busto,h,paño,banda,.79,.94)
    tubo(c,"Cuello",[(0,-.033,h-.07),(0,-.048,h+.10)],[.072,.058],f.piel("ella"),busto)
    cab = f.cabeza(c,busto,(0,-.055,h+.12),"ella",(.10 if atras else -.09,.04,-.15),not atras)
    if atras:
        pelo = mate("Cabello",(.02,.016,.014))
        azar = Random(110)
        filas=[]
        for _ in range(135):
            x=azar.uniform(-.074,.074)
            y=.104-4.5*x*x
            t=azar.uniform(.19,.34)
            filas.append(([(x*.67,y-.023,.077),(x,y+.01,.005),(x*.92,y+.015,-.09),
                          (x*1.3,y+.036,-.175),(x*1.53+.01,y+.051,-t)],
                         [.01,.012,.009,.008,.0009]))
        hebras(c,"Pelo recogido por el hombro",filas,pelo,cab,sub=1,caras=4)
    for s in (-1,1):
        mano = (s*.245,-.081,.049) if atras else (s*.21,-.396,.201)
        f.manga(c,r,(s*.16,-.10,h-.08),(s*.228,-.033,.31),mano,paño)
        f.mano(c,r,mano,"ella",s,s*.12,.04 if atras else .42)


def cuarto(sc,cod,p):
    c = sc.collection
    for o in sc.objects["Durmiente"].children_recursive:
        o.hide_render = o.hide_viewport = True
    cobija = sc.objects["Frazada sobre el hombro"]
    for o in (cobija,sc.objects["Flecos de la cama"]):
        o.hide_render = o.hide_viewport = False
        o.scale.x = .65
        o.location.x = -.525
    if cod in ("E11","E03"):
        despertar(c,cod=="E11")
    if cod!="E11":
        umbral(sc,cod,p)


def umbral(sc,cod,p):
    c=sc.collection
    sc.objects["Amanecer"].hide_render=True
    roble=mate("Tablas",(.119,.059,.026),12,.009)
    if cod!="E13b":
        from uso import refinar
        bordes=[-.353,-.191,-.082,.057,.219,.351]
        for i,(a,b) in enumerate(zip(bordes,bordes[1:])):
            tabla=bloque(c,"Tabla",((a+b)*.5,-1.30+.003*cos(3*i),.677),(b-a-(.006 if i in (2,3) else .0035),.06,1.333),roble,.0012)
            def veta(q):
                q.x+=.0023*sin(q.z*6+i)+.0008*sin(q.z*23-2*i)+.0004*cos(q.z*82+i)
                q.y+=.003*cos(7*q.z+i)+.001*sin(49*q.x+i)
                q.z+=.004*sin(q.x*51+i)+.004*cos(11*i)
            refinar(tabla,20,veta)
            for j in range(4):
                x=a+.017+(b-a-.034)*abs(sin(1.48*j+i))
                h=.07+.91*abs(cos(3.7*j+1.47*i))
                tubo(c,"Fibra abierta",[(x+.001*sin(k*1.3+i),-1.331+.003*cos(3*i),h+.021*k)
                      for k in range(7)],[.0001,.0006,.0009,.001,.0007,.0003,.0001],
                      mate("Surco en madera",(.052,.031,.014)))
        for h in (.19,.99):
            bloque(c,"Tranca",(0,-1.25,h),(.64,.033,.09),roble,.01).rotation_euler.y=.024
        tubo(c,"Tirador",[(.231,-1.26,.61),(.21,-1.19,.565),(.221,-1.257,.53)],.013,roble,sub=1)
    if cod!="E09":
        harina(c,cod=="E13b")
    if "mecha" in p:
        base.luz(c,"Mecha","POINT",(-1.42,-.35,1.173),p["mecha"],color=(1,.494,.18),radio=.025)
        tubo(c,"Llama",[(-1.46,-.35,1.13),(-1.46,-.35,1.146),(-1.453,-.35,1.18)],
             [.004,.01,.0003],base.material_luz("Llama de sebo",11))
    if "brasas" in p:
        base.luz(c,"Brasas","POINT",(0,-.09,.128),p["brasas"],color=(1,.299,.096),radio=.073)
        azar=Random(12)
        rocas(c,"Ascua",[((azar.uniform(-.12,.115),azar.uniform(-.21,.013),azar.uniform(.031,.053)),
              (.014,.007,.009)) for _ in range(54)],base.material_luz("Carbón rojo",5,(1,.094,.013)),1)
    if cod=="E09":
        r=base.vacio("En el rincón",c,(-1.11,-.77,0),2.28)
        paño=lana("Sarga",(.126,.075,.049))
        orilla=lana("Orilla",(.247,.16,.107))
        f.tela(c,r,"Rodillas recogidas",[(.0,.27,.34,0,-.16),(.11,.274,.34,0,-.16),
              (.38,.206,.27,0,-.199),(.5,.145,.16,0,-.268),(.527,.102,.095,0,-.284)],paño,orilla)
        f.abrigo(c,r,.581,paño,orilla,.33)
        f.cabeza(c,r,(0,-.168,.659),"ella",(.92,.11,-.12),True)
        for s in (-1,1):
            mano=(s*.059,-.417,.411)
            f.manga(c,r,(s*.161,-.05,.519),(s*.235,-.318,.287),mano,paño)
            f.mano(c,r,mano,"ella",s,s*.95)
    if cod=="E12":
        base.luz(c,"Luna tras las tablas","AREA",(-.094,-2.27,.46),p["luna"],mira=(0,-.9,0),
                 color=(.46,.65,1),tam=.21)
    if cod=="E13b":
        base.luz(c,"Mañana","AREA",(-.57,-2.5,1.04),p["puerta"],mira=(0,-1,0),
                 color=(1,.879,.707),tam=.81)
