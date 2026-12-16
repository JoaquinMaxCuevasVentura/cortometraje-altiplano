"""Cuerpos de prueba. Vestuario, peinados y proporciones son hipótesis de puesta.

Copia de pruebas/P-006_codex_3d/codex/figuras.py (Codex, commit b550823). Los cambios de
storyboard/tridimensional están marcados en cada función."""
from math import atan2, cos, exp, pi, sin, tau
from random import uniform as U

import bpy
from mathutils import Vector as V

import escenas as base
from materia import malla, bloque, claves, hebras, lana, mate, paño, perfil, tono, tubo


def piel(tipo):
    color = {"ella": (.365,.172,.091), "viejo": (.268,.106,.048),
             "cura": (.55,.34,.218), "vecino": (.3,.128,.062)}[tipo]
    return mate("Piel "+tipo, color, 55, .00055, .34)


def cabeza(c, padre, p, tipo, giro=(0,0,0), trenzas=False, lejos=False):
    """Frente hacia -Y. El relieve nasal y las órbitas nacen de la misma superficie."""
    r = base.vacio("Cabeza · "+tipo,c,p)
    r.parent, r.rotation_euler = padre,giro
    viejo = tipo=="viejo"
    piel_mat = piel(tipo)
    pelo = mate("Canas",(.088,.069,.056),50,.001) if viejo else mate("Cabello",(.021,.014,.011),38,.001)
    sombra = mate("Párpados",(.039,.014,.008))
    cortes = [(-.117,.020,.027,0,-.047),(-.109,.041,.045,0,-.037),
              (-.094,.058,.061,0,-.021),(-.077,.068,.081,0,-.008),
              (-.048,.075,.093,0,.0),(-.018,.083,.101,0,.007),
              (.008,.082,.105,0,.014),(.032,.081,.108,0,.011),
              (.061,.08,.103,0,.01),(.088,.073,.09,0,.012),
              (.108,.054,.066,0,.015),(.122,.025,.038,0,.011),(.124,.004,.01,0,.009)]
    def rasgos(a,j,x,y,z):
        if cos(a)>.03:
            def g(cx, cz, dx, dz):
                return exp(-((abs(x)-cx)/dx)**2-((z-cz)/dz)**2)
            y -= (.029*g(0,-.037,.014,.016) + .016*g(0,-.012,.011,.037)
                  + .009*g(.014,-.041,.009,.007) + .009*g(.039,-.023,.025,.021)
                  - .012*g(.033,.002,.024,.012) + .009*g(.03,.019,.024,.012)
                  + .006*g(0,-.065,.027,.015) + .007*g(0,-.098,.023,.014))
            if viejo:
                y += .011*g(.055,-.054,.02,.025)
        return x,y,z
    if not lejos:
        # Aumentar la densidad solo donde el rostro se ve a tamaño de lectura.
        densos = []
        for a,b in zip(cortes,cortes[1:]):
            densos.extend(tuple(u+(v-u)*j/7 for u,v in zip(a,b)) for j in range(7))
        cortes = densos+[cortes[-1]]
    perfil(c,"Rostro",cortes,piel_mat,r,n=32 if lejos else 112,forma=rasgos,sub=int(lejos))
    for s in (-1,1):
        base.esfera("Oreja",c,(s*.079,.003,-.016),.021,piel_mat,r,(.57,.82,1.48))
        if not lejos:
            tubo(c,"Ceja",[(s*.009,-.103,.014),(s*.027,-.102,.023),(s*.048,-.092,.024),
                            (s*.061,-.072,.012)],[.002,.006,.004,.0008],pelo,r,sub=1)
            tubo(c,"Ojos cerrados",[(s*.016,-.089,-.001),(s*.028,-.086,-.005),
                                     (s*.042,-.079,-.005),(s*.055,-.069,-.001)],
                 [.0008,.002,.0018,.0004],sombra,r,sub=1)
            base.esfera("Ala nasal",c,(s*.012,-.107,-.042),.007,piel_mat,r,(1.2,1,.7))
            base.esfera("Narina",c,(s*.009,-.111,-.046),.003,sombra,r,(1.5,1,.6))
    if not lejos:
        tubo(c,"Labios",[(-.026,-.089,-.07),(-.01,-.096,-.066),(0,-.096,-.068),
                         (.014,-.095,-.066),(.027,-.089,-.07)],[.001,.004,.004,.004,.001],
             mate("Labios",(.19,.06,.042)),r,sub=1)
        if viejo:
            bigote = []
            for s in (-1,1):
                for _ in range(55):
                    t = U(.001,.025)
                    bigote.append(([(s*t,-.099+t*.26,-.05-t*.25),
                                    (s*(t+.004),-.102+t*.22,-.061-t*.22),
                                    (s*(t+.009),-.099+t*.26,U(-.079,-.068)-t*.36)],
                                   [.0014,.0018,.0004]))
            hebras(c,"Bigote",bigote,pelo,r,caras=4)
            for j in range(3):
                tubo(c,"Surco",[(-.045,-.081,.034+j*.006),(0,-.104,.031+j*.006),
                                 (.045,-.081,.035+j*.006)],.0008,sombra,r,sub=2)
    # Masa occipital continua debajo de las mechas.
    base.esfera("Nuca",c,(0,.038,.046),.095,pelo,r,(.955,1.036,1.013))
    if not viejo:
        base.esfera("Partidura",c,(0,.001,.068),.091,pelo,r,(.971,1.14,.83))
    def linea(a,j,x,y,z):
        t = (1-cos(a))/2
        return x,y,z-(.148*t+.014*cos(4*a))*(1-j/5)**2
    perfil(c,"Pelo",[(.063 if viejo else .049,.088,.111,0,.011),(.072,.09,.111,0,.012),
                    (.092,.08,.099,0,.014),(.119,.055,.066,0,.014),
                    (.13,.033,.046,0,.015),(.134,.006,.009,0,.017)],pelo,r,forma=linea,sub=1)
    if trenzas:
        for s in (-1,1):
            tubo(c,"Recogido",[(s*.026,-.051,.113),(s*.072,.012,.089),
                               (s*.085,.056,.024),(s*.049,.086,-.017)],
                 [.03,.034,.036,.032],pelo,r,caras=10,sub=2)
        mechones = []
        for s in (-1,1):
            for k in range(3):
                puntos, radios = [], []
                for j in range(55):
                    t = j/54
                    a = k*tau/3+28*t
                    puntos.append((s*(.051+.047*t+.017*sin(6*t)+.015*cos(a)),
                                   .072+.129*sin(t*pi*.72)+.01*sin(a),.025-.526*t))
                    radios.append(.014-.007*t)
                mechones.append((puntos,radios))
        hebras(c,"Trenzas",mechones,pelo,r,caras=7)
    return r


def mano(c, padre, p, tipo, s, angulo=0, flex=.035):
    """Muñeca a nudillos hacia -Y, palma abajo, dedos en reposo."""
    r = base.vacio("Muñeca",c,p)
    r.parent = padre
    r.rotation_euler = (flex,0,angulo)
    m = piel(tipo)
    base.esfera("Dorso",c,(0,-.043,0),.043,m,r,(.99,1.42,.47))
    for j,l in enumerate((.058,.077,.084,.073)):
        x = s*(.029-.019*j)
        puntos = [(x,-.067,.001),(x,-.091,.001),(x*1.08,-.081-.57*l,-.009),
                  (x*1.14,-.078-.9*l,-.024),(x*1.13,-.08-l,-.037+j*.003)]
        tubo(c,"Dedo",puntos,[.010,.011,.0095,.008,.005],m,r,caras=8,sub=1)

    tubo(c,"Pulgar",[(-s*.019,-.014,0),(-s*.042,-.042,-.006),
        (-s*.055,-.069,-.012),(-s*.057,-.094,-.024)],[.017,.017,.012,.009],m,r,caras=9,sub=1)
    # Fundir falanges y dorso sin dejar juntas a la vista en los insertos.
    piezas = list(r.children)
    datos = []
    caras = []
    grafo = bpy.context.evaluated_depsgraph_get()
    for pieza in piezas:
        ev = pieza.evaluated_get(grafo)
        k = len(datos)
        datos.extend(ev.matrix_local@v.co for v in ev.data.vertices)
        caras.extend([k+i for i in f.vertices] for f in ev.data.polygons)
    palma = malla(c,"Mano",datos,caras,m,r)
    for pieza in piezas:
        bpy.data.objects.remove(pieza,do_unlink=True)
    bpy.context.view_layer.objects.active = palma
    palma.data.remesh_voxel_size = .00165
    bpy.ops.object.voxel_remesh()
    palma.modifiers.new("Pliegues de piel","SMOOTH").iterations = 4
    for f in palma.data.polygons:
        f.use_smooth = True
    return r


def manga(c, padre, hombro, codo, muñeca, mat):
    a,b,d = map(V, (hombro,codo,muñeca))
    puntos = [a,a.lerp(b,.22),a.lerp(b,.76),b,b.lerp(d,.16),b.lerp(d,.3),
              b.lerp(d,.67),b.lerp(d,.79),b.lerp(d,.83),d,d.lerp(b,-.02)]
    return tubo(c,"Manga",puntos,[.087,.099,.078,.082,.069,.079,.055,.062,.05,.048,.046],
                mat,padre,caras=14,sub=2)


def tela(c, r, nombre, cortes, mat, feston, pliegue=.022, n=96, fase=0, flecos=False):
    """Cada corte acumula holgura al descender y conserva el borde cosido."""
    def pliegues(a,j,x,y,z):
        t = 1-j/(len(cortes)-1)
        u = a+.08*sin(a*4+z*6+fase)
        d = pliegue*(.3+.7*t)*(.8*sin(12*u+fase)+.46*cos(21*a+4*z)+.6*cos(7*a-6*z))
        dz = (.021*sin(3*a+fase)+.01*sin(7*a))*t + .008*sin(a*2+fase)
        return x+d*sin(a), y-d*cos(a), z+dz
    ob = perfil(c,nombre,cortes,mat,r,n,pliegues,sub=1,tapas=False)
    if feston:
        ob.data.materials.append(feston)
        for face in ob.data.polygons:
            if face.index//n in (1,3):
                face.material_index = 1
    if flecos:
        hilos = []
        for i in range(n):
            v = ob.data.vertices[i].co.copy()
            hilos.append(([v,v+V((.003,.002,-.026)),v+V((U(-.01,.01),.004,U(-.066,-.04)))],
                          [.003,.003,.001]))
        return ob,hebras(c,"Flecos",hilos,mat,r,caras=4)
    return ob


def abrigo(c, r, h, mat, borde, fase, ancho=1, flecos=True):
    """Manta o poncho sobre la caja torácica. h marca la base del cuello."""
    cortes = []
    for dz,x,y,offset in [(-.459,.304,.228,-.036),(-.439,.305,.228,-.036),
                          (-.43,.304,.225,-.035),(-.411,.3,.221,-.03),
                          (-.386,.297,.222,-.025),(-.36,.296,.216,-.023),
                          (-.285,.277,.205,-.019),(-.158,.269,.177,-.009),
                          (-.067,.251,.144,0),(-.025,.202,.125,.0),
                          (-.003,.143,.122,-.012),(.021,.09,.094,-.032),
                          (.032,.083,.084,-.032)]:
        cortes.append((h+dz,x*ancho,y,0,offset))
    return tela(c,r,"Manta",cortes,mat,borde,.022,96,fase,flecos)


def metarig(c, r, h, puntos):
    """Adaptar el humano básico de Rigify como armadura de deformación directa."""
    bpy.ops.object.armature_basic_human_metarig_add()
    arm = bpy.context.object
    arm.name = "Esqueleto · "+r.name
    arm.parent = r
    bpy.ops.object.mode_set(mode="EDIT")
    huesos = arm.data.edit_bones
    for b in huesos:
        b.use_connect = False
    nodos = [(0,.04,.12),(0,.025,.28),(0,0,h-.22),(0,-.02,h-.10),
             (0,-.04,h),(0,-.05,h+.038),(0,-.061,h+.069),(0,-.068,h+.235)]
    cadenas = {}
    for i,(a,b) in enumerate(zip(nodos,nodos[1:])):
        cadenas["spine" if i==0 else f"spine.{i:03}"] = a,b
    for s,(hombro,codo,muñeca,rodilla,tobillo) in puntos.items():
        lado = ".L" if s>0 else ".R"
        muslo = (.094*s,.01,.135)
        for nom,a,b in [("shoulder",nodos[3],hombro),("upper_arm",hombro,codo),
                        ("forearm",codo,muñeca),("hand",muñeca,V(muñeca)+V((0,-.11,0))),
                        ("pelvis",nodos[0],muslo),("thigh",muslo,rodilla),
                        ("shin",rodilla,tobillo),("foot",tobillo,(s*.016,-.335,.052))]:
            cadenas[nom+lado] = a,b
    for b in list(huesos):
        if b.name not in cadenas:
            huesos.remove(b)
    for nom,(a,b) in cadenas.items():
        huesos[nom].head, huesos[nom].tail = a,b
        huesos[nom].roll = 0
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.show_in_front = False
    arm.data.display_type = "STICK"
    return arm


def vincular(ob, arm, h):
    # El borde apoyado queda quieto. Peso creciente hacia las clavículas.
    grupo = ob.vertex_groups.new(name="spine.002")
    for v in ob.data.vertices:
        peso = max(0,min(1,(v.co.z-h+.405)/.31))
        grupo.add([v.index],peso,"REPLACE")
    ob.modifiers.new("Respiración", "ARMATURE").object = arm


def sentada(c, ella, detalle=False):
    tipo = "ella" if ella else "viejo"
    p = (-.69,.25,0) if ella else (.685,.345,0)
    r = base.vacio(tipo,c,p,1.73 if ella else -1.22)
    h = .772 if ella else .773
    lana1 = lana("Granate",(.188,.046,.027)) if ella else lana("Tierra de sombra",(.123,.075,.043))
    lana2 = lana("Ribete",(.375,.204,.098))
    oscuro = lana("Lana oscura",(.054,.039,.032))
    pelvis = base.esfera("Apoyo · pelvis",c,(0,.026,.145),.145,oscuro,r,(1.35,1.24,1))
    tronco = perfil(c,"Tórax",[(.15,.17,.14),(.3,.16,.125),(.53,.177,.141),
                  (h-.08,.212,.123,0,-.01),(h,.115,.097,0,-.031)],oscuro,r,sub=2)
    tubo(c,"Cuello",[(0,-.041,h-.075),(0,-.052,h+.114)],[.077,.065],piel(tipo),r,caras=18)
    posiciones = {}
    for s in (-1,1):
        rodilla = (s*.325,-.245,.101 if s==1 else .118)
        tobillo = (-s*.102,-.314 if s==1 else -.231,.077)
        hombro = (s*.18,0,h-.071)
        codo = (s*.248,-.061,.399)
        muñeca = (s*.178,-.271,.294 if s==1 else .313)
        frotar = detalle and not ella and s==1
        if not ella:
            muñeca = (s*.256,-.19,.228 if s==1 else .231)
        if frotar:
            hombro,codo,muñeca = (.182,-.155,.618),(.245,-.324,.384),(.124,-.518,.174)
        posiciones[s] = hombro,codo,muñeca,rodilla,tobillo
        tubo(c,"Piernas cruzadas",[(s*.082,.043,.157),(s*.21,-.08,.148),rodilla,
             (s*.339,-.288,.094),(s*.108,tobillo[1],.068),tobillo],
             [.112,.121,.115,.107,.082,.056],oscuro,r,caras=16,sub=2)
        base.esfera("Pie recogido",c,tobillo,.068,oscuro,r,(1.56,.89,.73))
        manga(c,r,hombro,codo,muñeca,lana1)
        if frotar:
            mano(c,r,muñeca,tipo,s,-.09,.15)
        else:
            mano(c,r,muñeca,tipo,s,-s*.72 if ella else s*.14,.32)
    if not ella:
        for s in (-1,1):
            base.esfera("Rodilla apoyada",c,(s*.256,-.235,.093),.094,oscuro,r,(1.34,1.14,1))
        base.esfera("Bajo el cruce",c,(0,-.19,.075),.075,oscuro,r,(3.26,1.89,1))
    if ella:
        tela(c,r,"Falda",[(.024,.40,.333,0,-.136),(.044,.418,.335,0,-.131),
            (.063,.417,.34,0,-.132),(.074,.414,.342,0,-.139),(.088,.414,.34,0,-.135),
            (.19,.417,.314,0,-.119),(.266,.379,.265,0,-.09),(.329,.22,.175)],
             oscuro,lana("Orla",(.141,.091,.052)),.029,fase=2)
    capa,_ = abrigo(c,r,h,lana1,lana2,.7 if ella else .12)
    tela(c,r,"Cuello vuelto",[(h-.127,.211,.145,0,-.022),(h-.12,.22,.148,0,-.023),
              (h-.11,.22,.15,0,-.022),(h-.09,.225,.15,0,-.022),(h-.083,.219,.15,0,-.022),
              (h-.018,.193,.137,0,-.028),(h+.024,.097,.106,0,-.038)],
              lana1,lana2,.018,fase=1.45)
    cab = cabeza(c,r,(0,-.074,h+.14),tipo,(.122 if ella else .165,.06,-.086),ella)
    arm = metarig(c,r,h,posiciones)
    for ob in (capa,tronco):
        vincular(ob,arm,h)
    for nombre,mov in [("spine.002",.022),("spine.006",-.047 if ella else .069)]:
        b = arm.pose.bones[nombre]
        b.rotation_mode = "XYZ"
        f = 36 if ella else 54
        claves(b,"rotation_euler",[(1,(0,0,0)),(f-19,(0,0,0)),(f,(mov,.01,0)),
                                    (f+12,(mov,.01,0)),(97,(.004,0,0))])
    # Cabeza y pelo siguen la nuca sin mover el pivote que toca el suelo.
    bpy.context.view_layer.update()
    mundo = cab.matrix_world.copy()
    cab.parent, cab.parent_type, cab.parent_bone = arm,"BONE","spine.006"
    cab.matrix_world = mundo
    return pelvis



def dormida(c):
    """Camastro de E01. El peso se reparte entre almohada, hombro y pelvis."""
    lino = lana("Relleno",(.319,.204,.128))
    lana1 = lana("Frazada",(.182,.108,.068))
    ribete = lana("Hilo crudo",(.44,.325,.21))
    orla = lana("Hilo de óxido",(.136,.035,.019))
    bloque(c,"Jergón",(-.60,.829,.163),(1.924,.861,.103),lino,.05)
    for j in range(3):
        ob = bloque(c,"Manta doblada",(.134,.772,.225+j*.035),
                    (.37,.49,.048),lino if j!=1 else lana1,.021)
        ob.rotation_euler.z = -.11+j*.049
    r = base.vacio("Durmiente",c)
    # Postura lateral recogida. El eje de la cabeza se inclina hacia la almohada.
    cabeza(c,r,(.106,.713,.399),"ella",(-.09,1.493,.195))
    tubo(c,"Cuello",[(-.11,.778,.35),(.061,.713,.386)],[.071,.063],piel("ella"),r,caras=16)
    pelo = mate("Cabello",(.02,.016,.014))
    mechas = []
    for _ in range(86):
        u = U(-.035,.08)
        mechas.append(([(.141+u,.78,.416),(.251+u,.76,.392),(.262+u,.687,.316),
                        (.284+u,.586,.309),(.29+u,U(.45,.541),.244),
                        (.305+u,.422,U(.168,.222))],[.008,.009,.008,.005,.004,.001]))
    hebras(c,"Pelo suelto",mechas,pelo,r,caras=5,sub=1)
    manga(c,r,(-.163,.758,.308),(-.249,.571,.269),(-.004,.515,.25),orla)
    mano(c,r,(.0,.51,.254),"ella",1,1.43,.042)
    # Puntos de compresión de la manta sobre hombro, cadera, rodilla y pies.
    def g(x,x0,s):
        return exp(-((x-x0)/s)**2)
    filas = []
    for j in range(81):
        v = j/80
        fila = []
        for i in range(131):
            u = i/130
            x = -1.53+u*1.508 + u**6*(.073*sin(5*v)-.098*g(v,.245,.152))
            y = .314+.916*v+.014*cos(11*x+v*3)+.008*sin(36*x+v*6)
            centro = .811-.116*g(x,-.899,.27)
            altura = (.066+.103*g(x,-1.21,.24)+.199*g(x,-.876,.147)
                      +.241*g(x,-.575,.215)+.284*g(x,-.186,.19))
            caida = exp(-abs((y-centro)/(.254+.047*g(x,-.814,.24)))**2.5)
            z = .236+altura*caida-.163*g(v,-.018,.094)-.092*g(u,0,.043)
            z += (.019*sin(22*x+10*v+2*sin(8*v+5*x))+.012*sin(39*x-5*v+2*cos(x*7-v*8))
                  +.006*sin(63*x+8*v+4*sin(6*v))+.008*sin(42*v+5*x))
            z += .022*g(u,.97,.026)-.018*g(u,1,.015)
            fila.append((x,y,max(.022,z)))
        filas.append(fila)
    manta = paño(c,"Frazada sobre el hombro",filas,lana1,r,sub=1,espesor=.015)
    manta.data.materials.append(ribete)
    manta.data.materials.append(orla)
    for cara in manta.data.polygons:
        i,j = cara.index%130,cara.index//130
        if i in (4,7,11,14,110,115,119,121,126) or j in (3,7):
            cara.material_index = 1
        elif i in (8,9,10,111,112,113,114,122,123,124,125) or j in (4,5,6):
            cara.material_index = 2
    manta.shape_key_add(name="Reposo")
    aire = manta.shape_key_add(name="Inspiración")
    for v in aire.data:
        x,y,z = v.co
        v.co.z += .009*g(x,-.289,.181)*g(y,.796,.175)
    claves(aire,"value",[(1,0),(15,0),(43,1),(49,.99),(86,0),(97,0)])
    flecos = []
    for x,y,z in filas[0][3:-5]:
        flecos.append(([(x,y,z),(x+.005,y-.007,z-.021),(x+.009,y-.006,max(.002,z-U(.04,.073)))],
                       [.0035,.003,.001]))
    hebras(c,"Flecos de la cama",flecos,lana1,caras=4)



def en_pie(c, r, variante, portador=0, cura=False, alzado=False, sostiene=None, bonete=True):
    """Aplomo desigual. Las plantas quedan en z=0 de cada raíz y no llevan claves.

    Agregado en storyboard/tridimensional: alzado levanta por encima de la cabeza la mano
    del portador (el yatiri con la prueba), sostiene cambia la antorcha por otro objeto y
    bonete=False deja al cura con la cabeza descubierta."""
    tipo = "cura" if cura else "vecino"
    falda = not cura and variante%3 == 1
    color = [(.169,.062,.038),(.102,.068,.052),(.059,.05,.05),
             (.207,.127,.071),(.09,.042,.028),(.116,.095,.076)]
    m = lana("Sotana",(.026,.022,.02)) if cura else lana("Paño "+str(variante),color[variante])
    orla = lana("Banda "+str(variante),color[(variante+3)%6])
    oscuro = lana("Pantalón",(.043,.036,.033))
    cuero = mate("Cuero",(.038,.024,.017),25,.003)
    h = 1.441 + (.024*(variante-2) if not cura else .026)
    carga = (-1)**variante
    for s in (-1,1):
        x = (.101 if cura else .11+.012*(variante%3))*s
        y = .06 if s==carga else -.044
        perfil(c,"Apoyo · suela",[(0,.047,.118,x,y-.04),(.03,.055,.131,x,y-.04),
               (.056,.055,.128,x,y-.038),(.085,.051,.085,x,y),(.124,.048,.052,x,y)],
               cuero,r,n=16)
        tubo(c,"Pierna",[(x,y,.07),(x,y,.139),(x*1.04,y-.016,.175),(x,y,.335),
             (x*.956,y-.071,.475),(x*.946,y-.038,.55),(.087*s,0,.82),(.07*s,0,.969)],
             [.081,.09,.077,.076,.089,.087,.105,.089],oscuro,r,caras=14,sub=1)
    if falda or cura:
        w = .231 if cura else .315
        tela(c,r,"Faldón",[(.081,w,w*.79),(.10,w,w*.8),(.114,w,w*.81),(.149,w,w*.82),
              (.168,w,w*.8),(.4,w*.91,w*.81),(.671,w*.79,w*.69),(.888,.158,.128),
              (1.056,.141,.116)],m if cura else oscuro,None if cura else orla,
              .024,64,1.35*variante)
    perfil(c,"Cuerpo",[(.811,.183,.128),(.91,.169,.138),(1.04,.153,.121),
                   (1.22,.164,.132,0,-.016),(h-.077,.23,.134,0,-.02),
                   (h-.041,.209,.122,0,-.021),(h,.116,.096,0,-.028)],m,r,sub=1)
    tubo(c,"Nuca",[(0,-.029,h-.043),(0,-.049,h+.099)],[.068,.054],piel(tipo),r,caras=14)
    if cura:
        perfil(c,"Alzacuello",[(h-.019,.084,.082,0,-.036),(h+.032,.077,.078,0,-.037)],
               lana("Lienzo",(.69,.61,.49)),r)
        for j in range(12):
            base.esfera("Botón",c,(0,-.151,1.37-j*.038),.009,oscuro,r)
    else:
        capa,fleco = abrigo(c,r,h,m,orla,variante*.88,1+.038*(variante-2))
        capa.rotation_euler.y = .063*carga
        capa.location.x = -.063*carga*h
        for ob in (capa,fleco):
            # La carga sobre una cadera alarga un costado del paño.
            for v in ob.data.vertices:
                v.co.z -= (.14+.09*sin(variante*3.64)+v.co.x*.19*carga)*max(0,(h-v.co.z)/.49)**2
        fleco.rotation_euler.y = capa.rotation_euler.y
        fleco.location.x = capa.location.x
    for s in (-1,1):
        a = (s*.176,-.014,h-.071)
        if s==portador and alzado:
            b, d = (s*.29,-.09,h+.02),(s*.33,-.16,h+.36)
        elif s==portador:
            b, d = (s*.301,-.18,h-.253),(s*.387,-.32,h-.025)
        elif cura:
            b, d = (s*.233,.0,1.13),(s*.184,-.177,.953) if s<0 else (.271,-.114,.88)
        else:
            b, d = (s*.237,-.027,h-.343),(s*.134,-.19,h-.53)
        manga(c,r,a,b,d,m)
        if s==portador:
            base.esfera("Puño",c,d,.054,piel(tipo),r,(.91,.92,1.14))
            for j in range(4):
                base.esfera("Dedos",c,(d[0]+s*.021,d[1]-.023,d[2]-.032+j*.021),
                            .012,piel(tipo),r,(2,1.8,1))
            (sostiene or antorcha)(c,r,d,s)
        elif cura:
            mano(c,r,d,tipo,s,-s*.15,.54 if s<0 else 1.23)
        else:
            base.esfera("Mano",c,d,.052,piel(tipo),r,(.75,.75,1.47))
    cab = cabeza(c,r,(0,-.068,h+.136),tipo,(.035,.042*carga,0),falda,not cura)
    if cura and bonete:
        fieltro = lana("Bonete",(.012,.011,.011))
        bloque(c,"Bonete",(0,.012,.097),(.187,.201,.086),fieltro,.021,cab)
        for a in (0,pi/2,pi):
            tubo(c,"Pliegue del bonete",[(0,0,.139),(.046*sin(a),.051*cos(a),.169),
                 (.084*sin(a),.091*cos(a),.13)],[.02,.013,.009],fieltro,cab,sub=1)
    elif not cura and variante not in (1,3):
        ala = .145+.017*(variante%4)
        fieltro = lana("Fieltro "+str(variante),tono(color[(variante+2)%6],.6))
        perfil(c,"Sombrero",[(.033,.085,.109),(.041,ala,ala*1.05),(.053,ala,ala*1.05),
               (.055,.107,.122),(.078,.102,.118),(.152,.09,.096),(.155,.061,.079),
               (.141,.01,.02)],fieltro,cab,n=40,sub=1)
        perfil(c,"Cinta",[(.057,.105,.122),(.077,.104,.12)],oscuro,cab)
    # Basculación del tronco alrededor del apoyo en la cadera.
    peso = base.vacio("Carga",c,(0,0,.83))
    peso.parent = r
    for ob in list(r.children):
        if ob == peso or ob.name.startswith(("Apoyo","Pierna","Faldón")):
            continue
        ob.parent = peso
        ob.location.z -= .83
    peso.rotation_euler = (.046 if cura else .055+.061*cos(3*variante),
                           .034 if cura else .069*carga, .02 if cura else .058*sin(variante))
    return cab


def antorcha(c,r,d,s):
    origen = V(d)
    eje = V((s*.14,-.07,1))
    cima = origen+eje*U(.442,.611)
    tubo(c,"Asta",[origen-eje*.5,origen,cima],[.016,.021,.033],mate("Asta",(.104,.057,.03)),r)
    tubo(c,"Atado",[cima-eje*.22,cima],[.038,.067],mate("Ceniza de tea",(.051,.032,.018)),r)
    luz = base.luz(c,"Antorcha","POINT",cima+V((0,0,.087)),35,color=(1,.35,.093),radio=.083)
    luz.parent = r
    for j in range(3):
        m = base.material_luz("Fuego "+str(j),[20,6,2][j],[(1,.46,.085),(1,.19,.024),(1,.082,.008)][j])
        alto = U(.17,.315)/(1+j*.48)
        llama = perfil(c,"Llama",[(0,.015,.021),(.048,.06,.048),(.116,.033,.041,.023,.01),
                   (alto*.86,.022,.017,-.008,0),(alto,.002,.004,.057,0)],m,r,n=10,sub=1)
        llama.location = cima+V((.042*(j-1),.02*j,-.026))
        claves(llama,"scale",[(1,(1,1,1))]+[(f,(U(.75,1.18),1,U(.61,1.32))) for f in range(5,98,4)])
    pavesas = []
    for _ in range(15):
        p = cima+V((U(-.057,.125),U(-.064,.068),U(.13,.39)))
        pavesas.append(([p,p+V((.006,0,U(.007,.034)))],[.0025,.0004]))
    hebras(c,"Pavesas",pavesas,base.material_luz("Chispas",4,(1,.26,.061)),r,caras=3)
    claves(luz.data,"energy",[(1,35)]+[(f,U(29,39)) for f in range(6,98,5)])


def comunidad(c):
    z = base.altura(9.5,7.85)
    r = base.vacio("Cura",c,(9.5,7.85,z))
    cab = en_pie(c,r,0,cura=True)
    claves(cab,"rotation_euler",[(1,(.061,.034,.042)),(44,(.061,.034,.042)),
                                 (70,(.097,.03,-.124)),(97,(.096,.029,-.12))])
    # x desde el eje de cámara, profundidad en la plaza, modelo, mano que lleva luz.
    sitios = [(-4.83,5.21,1,0),(-4.11,4.63,0,1),(-3.37,4.36,4,0),
              (-2.54,3.72,5,0),(-1.72,3.42,2,-1),(-.84,3.15,1,0),
              (.79,3.22,3,0),(1.55,3.43,4,0),(2.39,3.91,0,1),
              (3.17,4.31,2,0),(3.97,4.86,1,0),(4.73,5.47,3,-1),
              (-3.8,3.25,2,0),(-3.02,2.67,1,0),(-2.18,2.37,3,0),
              (-1.39,2.19,4,0),(-.58,1.93,0,0),(.62,1.84,4,0),
              (1.64,2.29,5,-1),(2.51,2.58,1,0),(3.5,2.9,0,0),(4.28,3.55,4,0),
              (-3.15,1.51,5,1),(-2.28,1.04,0,0),(-1.19,.75,1,0),
              (1.21,.9,3,0),(2.38,1.26,2,0),(3.18,1.76,5,0)]
    modelos = {}
    for i,(x,y,k,tea) in enumerate(sitios):
        a = pi + atan2(x,7.85-y) + U(-.137,.137)
        r = base.vacio(f"Plaza {i+1:02}",c,(9.5+x,y,z),a)
        r.scale = (U(.92,1.19),U(.96,1.11),U(.9,1.087))
        if tea or k not in modelos:
            cab = en_pie(c,r,k,tea)
            if not tea:
                # Evaluar una sola vez las subdivisiones de cada modelo compartido.
                grafo = bpy.context.evaluated_depsgraph_get()
                moldes = [(ob,bpy.data.meshes.new_from_object(ob.evaluated_get(grafo)))
                          for ob in r.children_recursive if ob.type=="MESH" and ob.modifiers]
                for ob,datos in moldes:
                    ob.modifiers.clear()
                    ob.data = datos
                modelos[k] = (r,cab)
        else:
            # Copiar la jerarquía, enlazar las mallas, individualizar la mirada.
            original, cabeza_base = modelos[k]
            copias = {original:r}
            for ob in original.children_recursive:
                nuevo = ob.copy()
                nuevo.animation_data_clear()
                c.objects.link(nuevo)
                copias[ob] = nuevo
            for ob,nuevo in copias.items():
                if ob != original:
                    nuevo.parent = copias[ob.parent]
            cab = copias[cabeza_base]
        giro = U(-.21,.21)
        t = U(.01,.11)
        cab.rotation_euler = (-t,t*.46,giro)
        if i%3==0:
            f = 12+i*2
            claves(cab,"rotation_euler",[(1,(-t,t*.46,giro)),(f,(-t,t*.46,giro)),
                 (f+17,(-t+.061,t*.38,giro+.114)),(97,(-t+.058,t*.38,giro+.113))])
