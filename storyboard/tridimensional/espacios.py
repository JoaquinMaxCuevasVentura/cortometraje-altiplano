"""Construcción provisional a escala de plano. La geometría no acredita una época.

Copia de pruebas/P-006_codex_3d/codex/espacios.py (Codex, commit b550823)."""
from math import cos, sin, tau
from random import uniform as U

from mathutils import Vector as V

import escenas as base
from materia import bloque, hebras, mate, paño, polvo, rocas, tono, tubo


def materiales():
    return (mate("Tierra", (.26,.162,.095), 6, .026, .98),
            mate("Vigas", (.095,.052,.028), 12, .008, .9),
            mate("Paja", (.39,.245,.116), 13, .006),
            mate("Basalto", (.108,.091,.081), 9, .012, .98))


def cascajo(c, x, y, ancho, fondo, z, n, patio=False):
    suelo, madera, paja, piedra = materiales()
    for i, m in enumerate((piedra, madera, suelo, paja)):
        grava, briznas = [], []
        for _ in range(n):
            a, b = x+U(-ancho,ancho), y+U(-fondo,fondo)
            r = U(.002, .009) * (2 if patio else 1)
            if not patio and (abs(a) > ancho-.17 or abs(b) > fondo-.17):
                r *= 3
            grava.append(((a,b,z), (r*1.7,r,r*.63)))
            if i == 3:
                dx, dy = U(-.09,.09), U(-.065,.065)
                briznas.append(([(a,b,z+.001),(a+.6*dx,b+.4*dy,z+.003),
                                 (a+dx,b+dy,z+.002)], [.001,.0014,.0006]))
        rocas(c,"Guijo",grava,m,1)
        if briznas:
            hebras(c,"Tallos rotos",briznas,paja,caras=3)


def muro(c, p, largo, alto, giro, mat, piedra, zocalo=True, grueso=.32):
    """El origen corre por la cara vista. Las hiladas asoman a través del revoque."""
    r = base.vacio("Lienzo", c, p, giro)
    bloque(c,"Tierra apisonada",(0,grueso/2,alto/2),(largo+.018,grueso,alto+.02),mat,.022,r)
    piedras, grietas = [], []
    if zocalo:
        for k in range(2):
            a = -largo/2
            while a < largo/2-.09:
                w = min(U(.16,.49),largo/2-a)
                piedras.append(((a+w/2,U(.012,.07),.045+k*.114+U(-.025,.025)),
                                (w*.52,.092,U(.063,.121))))
                a += w
        rocas(c,"Arranque",piedras,piedra,2,r)
    # Surcos finos, quebrados al secarse el barro.
    oscuro = mate(mat.name+" · oquedad", tono(mat.diffuse_color[:3], .26))
    for _ in range(round(4*largo)):
        x, z = U(-.49,.49)*largo, U(.15,alto)
        puntos = []
        pendiente = U(-.016,.016)
        for j in range(16):
            puntos.append((x,0,z))
            z -= U(.004,.035)
            x += U(-.019,.019)+pendiente
            if z<.04 or abs(x)>largo/2:
                break
        if len(puntos)>2:
            grietas.append((puntos,[U(.0007,.0024)*(1-j/len(puntos)) for j in range(len(puntos))]))
    if grietas:
        hebras(c,"Fisuras",grietas,oscuro,r,caras=4)
    return r


def interior(c, noche):
    tierra, madera, paja, piedra = materiales()
    ax, ay, h = (1.60,1.30,1.49) if noche else (1.90,1.50,1.63)
    barro = mate("Hollín" if noche else "Arcilla",
                 (.125,.087,.063) if noche else (.38,.236,.135), 4.5,.016,.65)
    bloque(c,"Piso",(0,0,-.08),(20,20,.16),tierra)
    cascajo(c,0,0,ax,ay,0,460)
    muro(c,(0,ay,0),2*ax+.38,h,0,barro,piedra)
    muro(c,(-ax,0,0),2*ay+.43,h,tau/4,barro,piedra)
    if noche:
        muro(c,(ax,0,0),2*ay+.43,h,-tau/4,barro,piedra)
    else:
        muro(c,(0,-ay,0),2*ax+.36,h,tau/2,barro,piedra)
    mitad = ax if noche else ay
    for s in (-1,1):
        t = s*(mitad+.37)/2
        xy = (t,-ay,0) if noche else (ax,t,0)
        muro(c,xy,mitad-.36,h,tau/2 if noche else -tau/4,barro,piedra)
    origen = base.vacio("Único vano",c,(0,-ay,0) if noche else (ax,0,0),0 if noche else tau/4)
    bloque(c,"Dintel",(0,-.13,1.39),(.99,.39,.11),madera,.018,origen)
    bloque(c,"Cierre",(0,-.15,1.65),(.82,.34,.44),barro,.02,origen)
    for s in (-1,1):
        tubo(c,"Marco",[(s*.37,.01,0),(s*.38,0,.72),(s*.365,0,1.36)],
             [.048,.038,.052],madera,origen,caras=9)
    # Techo bajo con viguetas irregulares, ataduras y haces que sobresalen.
    bloque(c,"Cubierta",(0,0,h+.095),(2*ax+.53,2*ay+.55,.15),madera)
    fibras, cuerdas = [], []
    for i in range(-3,4):
        x = i*ax/3 + U(-.05,.05)
        tubo(c,"Tirante",[(x,-ay-.1,h-.04),(x+.022,.12,h-.071),(x-.01,ay+.1,h-.04)],
             [.059,.048,.069],madera,caras=10)
        for y in (-ay+.18,ay-.14):
            for j in range(5):
                cuerdas.append(([(x+.062*cos(a*tau/16),y+j*.008,h-.05+.06*sin(a*tau/16))
                                 for a in range(17)],.004))
    for _ in range(2500):
        x,y = U(-ax,ax), U(-ay,ay)
        z = h + U(-.027,.017)
        fibras.append(([(x-.43,y,z),(x,y+.018,z-.013),(x+.3,y+U(-.03,.03),z-U(0,.06))],
                       [.007,.011,.002]))
    hebras(c,"Paja ahumada",fibras,mate("Paja ahumada",(.145,.086,.042)),caras=4)
    hebras(c,"Ataduras",cuerdas,paja,caras=5)
    polvo(c,(0,0,.91),(2*ax+.3,2*ay+.3,2),.018 if noche else .019)
    if noche:
        hogar(c)
    else:
        losa(c)


def hogar(c):
    tierra, madera, paja, piedra = materiales()
    bloque(c,"Camastro",(-.60,.82,.061),(1.93,.87,.128),tierra,.038)
    for i in range(6):
        bloque(c,"Adobe",(-1.39+.319*i,.42,.062),(.317,.10,U(.115,.14)),tierra,.014)
    ceniza = mate("Ceniza",(.225,.215,.208),23,.01,.96)
    carbon = mate("Carbón",(.023,.019,.015),28,.009,.91)
    rocas(c,"Ceniza",[((0,-.1,0),(.232,.226,.027))],ceniza,3)
    for i in range(11):
        a = tau*i/11
        rocas(c,"Piedras frías",[((.237*cos(a),-.1+.232*sin(a),.032),
              (U(.057,.087),U(.051,.078),U(.041,.078)))],piedra if i%3 else carbon)
    restos = []
    for _ in range(190):
        a,r = U(0,tau),U(.005,.173)
        d = U(.002,.014)
        restos.append(((r*sin(a),r*cos(a)-.1,U(.012,.027)),(d*1.6,d,d)))
    rocas(c,"Rescoldo apagado",restos,carbon,1)
    for _ in range(6):
        x,y = U(-.1,.02),U(-.19,-.02)
        tubo(c,"Tizón",[(x-.04,y,.025),(x,y,.04),(x+.085,y+.04,.035)],
             [.014,.016,.009],carbon)
    bloque(c,"Repisa",(-1.51,-.32,1.03),(.2,.63,.054),madera)
    tubo(c,"Sebo",[(-1.47,-.35,1.056),(-1.46,-.35,1.13)],[.037,.026],paja)
    for j in range(2):
        x = .03+j*.045
        tubo(c,"Cordel",[(x,.78,1.47),(.065,.84,1.24),(.068,.84,1.16)],.004,paja)
    tubo(c,"Mango suspendido",[(.067,.84,1.24),(.10,.89,.78)],[.018,.024],madera,caras=10)
    bloque(c,"Útil de labor",(.10,.88,.80),(.157,.033,.086),piedra,.009).rotation_euler.y = -.14


def losa(c):
    mat = mate("Laja",(.19,.181,.16),16,.012,.86)
    # Cara útil casi horizontal. Mantener visible el borde delante de las rodillas.
    rocas(c,"Piedra plana",[((.033,.013,.042),(.231,.172,.068))],mat,3)
    rocas(c,"Tokoro · marca provisional",[((.095,.002,.114),(.061,.027,.021))],
          mate("Objeto oscuro",(.046,.031,.021),20,.005))
    # Suelo exterior y horizonte seco, visibles por la puerta.
    for i in range(2):
        rocas(c,"Lomas",[((13+4*i,4+j*1.9,-1.02),(4,4,U(1.25,1.91)+i*.5))
                            for j in range(-6,7)],mate("Lejanía",(.39,.28,.19)),2)
    ichu(c,[(U(2.6,6),U(-.6,2),0) for _ in range(28)])


def ichu(c, sitios):
    hebras_sec = []
    for x,y,z in sitios:
        for _ in range(45):
            a, h = U(0,tau), U(.07,.32)
            u, v = U(.04,.2)*sin(a), U(.04,.2)*cos(a)
            hebras_sec.append(([(x+.17*u,y+.17*v,z-.02),(x+.45*u,y+.45*v,z+h*.71),
                                (x+u+.04,y+v,z+h)],[.003,.003,.0004]))
    hebras(c,"Ichu",hebras_sec,materiales()[2],caras=3)



def cerros(c,z):
    """Dos filos irregulares a distinta profundidad. Fuegos en la falda más cercana."""
    def forma(t):
        return (.264+.047*sin(10*t+1.2)+.029*cos(16*t-.51)+.009*sin(40*t)
                +.004*cos(81*t+.7)+.002*sin(126*t))
    for k,(d,color) in enumerate([(96,(.0018,.003,.0058)),(135,(.0051,.009,.014))]):
        filas = []
        for h in (-.08,0):
            filas.append([])
            for j in range(401):
                t = j/300-.66
                a = forma(t) if not k else .332+.042*sin(7*t-1)+.022*cos(19*t+.12)+.01*sin(43*t)+.004*cos(93*t)
                filas[-1].append((9.5+t*d,d-4.5,z+d*(a+U(-.004,.004) if h==0 else h)))
        paño(c,"Filo",filas,base.material_luz("Bruma "+str(k),.55,color))
    for t in (-.247,.092,.452):
        x,y,h = 9.5+t*85,80.5,z+85*(forma(t)-.032)
        base.esfera("Hoguera",c,(x,y,h),.187,base.material_luz("Leña lejana",7,(1,.31,.044)),
                    escala=(1,.73,1.25))
        rocas(c,"Rescoldo del cerro",[((x+U(-.59,.59),y,h+U(-.19,.3)),(.1,.08,.21))
              for _ in range(8)],base.material_luz("Hogar lejano",1.5,(1,.16,.012)),1)
    # Puntos de la bóveda. Sin emisores que aporten luz al suelo.
    puntos = []
    for _ in range(190):
        x,y,h = 9.5+U(-101,101),169,z+U(40,81)
        s = U(.022,.081)
        puntos.append(((x,y,h),(s,s,s)))
    rocas(c,"Estrellas",puntos,base.material_luz("Puntos",.32,(.6,.72,1)),1)


def plaza(sc):
    c = sc.collection
    z = base.altura(9.5,7.85)
    tierra, madera, paja, piedra = materiales()
    cal = mate("Revoque",(.47,.362,.257),2.6,.044,.69)
    bloque(c,"Plaza",(9,10,z-.1),(72,58,.20),tierra)
    cascajo(c,9.5,4.8,7,4,z,520,True)
    ichu(c,[(U(12.85,16),U(6.4,10),z) for _ in range(19)] +
           [(U(3.2,6.17),U(6.4,9),z) for _ in range(21)])
    # Hueco central con las dos mochetas en sombra. Habitación tras la vela.
    for s in (-1,1):
        muro(c,(9.5+1.988*s,7.58,z),2.90,2.62,0,cal,piedra,grueso=.5)
        muro(c,(9.5+3.22*s,9.78,z),4.04,2.63,-s*tau/4,cal,piedra)
        bloque(c,"Jamba",(9.5+.538*s,7.577,z+1.019),(.106,.204,2.08),madera)
        tubo(c,"Puntal",[(9.5+s*3.22,7.32,z),(9.5+s*3.21,7.39,z+2.42)],
             [.064,.054],madera,caras=10)
    bloque(c,"Cargadero",(9.5,7.585,z+2.084),(1.56,.296,.201),madera,.031)
    bloque(c,"Sobrepuerta",(9.5,7.79,z+2.354),(1.092,.46,.39),cal,.021)
    bloque(c,"Fondo de vela",(9.5,10.51,z+1.37),(6.7,.45,2.84),cal)
    for i in range(6):
        bloque(c,"Hoja abierta",(10.08+.013*i,8.085+.154*i,z+.993),(.086,.147,1.97),madera)
    for j in range(3):
        bloque(c,"Piedra del umbral",(9.115+j*.385,7.524,z-.021),(.38,.36,.042),piedra)
    # Dos faldones de haces. El alero proyecta una sombra irregular.
    for s in (-1,1):
        o = bloque(c,"Faldón",(9.5,9.94+1.47*s,z+3.084),(7.56,3.23,.208),madera,.06)
        o.rotation_euler.x = -.398*s
    for k in range(4):
        haces = []
        for j in range(770):
            x = 5.69+j*.00992+U(-.013,.013)
            y = U(6.81,7.04)
            h = z+2.455+.42*(y-6.9)+U(-.076,.087)
            haces.append(([(x,y,h),(x+U(-.025,.025),7.94,h+.533),(x+U(-.085,.085),10,z+3.819)],
                          [.007,.028,.015]))
        hebras(c,"Alero",haces,mate("Haz "+str(k),tono((.305,.201,.103),.58+k*.22),8,.014),caras=4)
    for i in range(12):
        x = 5.88+.64*i
        tubo(c,"Cabio",[(x,6.975,z+2.406),(x,7.61,z+2.65)],[.065,.08],madera,caras=8)
    tubo(c,"Remate",[(9.5,9.95,z+3.66),(9.5,9.95,z+4.233)],.041,madera)
    tubo(c,"Travesaño",[(9.32,9.95,z+4.08),(9.68,9.95,z+4.08)],.038,madera)
    # Arranque lateral de la nave. El alero y dos contrafuertes rompen la silueta.
    muro(c,(2.39,8.16,z),6.24,4.76,0,cal,piedra)
    muro(c,(5.51,13.72,z),11.12,4.76,-tau/4,cal,piedra)
    for x in (2.86,4.98):
        ob = bloque(c,"Contrafuerte",(x,7.87,z+1.98),(.65,.77,4.18),cal,.093)
        ob.rotation_euler.x=-.121
        bloque(c,"Coronación",(x,8,z+4.08),(.76,.86,.163),piedra).rotation_euler.x=.19
    faldon = bloque(c,"Cubierta de la nave",(3.74,13.66,z+5.19),(4.96,11.99,.34),madera,.067)
    faldon.rotation_euler.y=.42
    hastial = base.prisma("Hastial",c,[(.52,4.68),(5.76,4.68),(.52,6.97)],.58,cal)
    hastial.location=(0,8.47,z)
    for i in range(10):
        x = 1.41+.482*i
        h = z+5.19-(x-3.74)*.447
        tubo(c,"Madero",[(x,7.57,h-.18),(x,8.6,h-.19)],.09,madera)
    for i in range(2):
        atados = []
        for j in range(390):
            x = 1.53+j*.0114
            h = z+5.19-(x-3.74)*.447
            atados.append(([(x,7.6+U(-.11,.09),h+U(.08,.22)),(x-.3,8.68,h+.32)],
                           [.012,.033]))
        hebras(c,"Paja de nave",atados,paja if i else madera,caras=4)
    for i in range(4):
        x = 15.13+3.4*i
        muro(c,(x,16+i,z),3.22,1.66,0,tierra,piedra)
        bloque(c,"Techos",(x,16.84+i,z+1.91),(3.67,2.52,.24),madera).rotation_euler.x=.36
    cerros(c,z)
    # Desvanecer el cielo hacia el cenit sin añadir otra luz al patio.
    t = sc.world.node_tree
    xyz = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Normal"],xyz.inputs[0])
    grad = t.nodes.new("ShaderNodeMapRange")
    grad.inputs["From Min"].default_value = -.41
    grad.inputs["From Max"].default_value = -.19
    grad.inputs["To Min"].default_value = .11
    grad.inputs["To Max"].default_value = .44
    t.links.new(xyz.outputs["Z"],grad.inputs["Value"])
    t.links.new(grad.outputs[0],t.nodes["Background"].inputs["Strength"])
    polvo(c,(9.5,6,1.65),(19,16,5),.008)
    base.luz(c,"Luna","SUN",(-40,-40,30),.12,mira=(0,0,0),color=(.47,.62,1))
    base.luz(c,"Vela","POINT",(9.24,9.54,z+1.24),60,color=(1,.52,.205),radio=.072)
    sc.use_nodes = True
    t = sc.node_tree
    t.nodes.clear()
    g = t.nodes.new("CompositorNodeGlare")
    g.glare_type = "FOG_GLOW"
    g.quality = "HIGH"
    g.inputs["Threshold"].default_value = .68
    g.inputs["Strength"].default_value = .61
    g.inputs["Size"].default_value = .36
    t.links.new(t.nodes.new("CompositorNodeRLayers").outputs["Image"],g.inputs["Image"])
    t.links.new(g.outputs["Image"],t.nodes.new("CompositorNodeComposite").inputs["Image"])
