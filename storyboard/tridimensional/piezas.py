"""Piezas nuevas de la versión tridimensional: lo que las tres tomas de Codex no necesitaban.

Lo escribió Claude sobre las piezas de Codex (espacios.py, figuras.py, materia.py). Tiene
fuente lo que lo dice al margen; lo demás es hipótesis de puesta, como en P-006 (informe, C):
la forma de la puerta, del perro, de la torre y de las piedras, y la ropa.
"""
from math import cos, exp, pi, radians, sin, tau
from random import uniform as U

import bmesh
import bpy
from mathutils import noise, Vector as V

import escenas as base
import espacios
from materia import bloque, hebras, lana, mate, paño, perfil, rocas, tono, tubo


# ---------------------------------------------------------------- la chujlla

def puerta_tablas(c, abierta=False, rendija=.007, giro=-1.35):
    """La única puerta (Botelho, según la guía del autor): tablas con rendijas en el vano sur.
    La bisagra va en la jamba izquierda; abierta, gira hacia afuera y no barre la harina."""
    m = mate("Tablas", (.15, .095, .058), 14, .005, .7)
    ancho, n = .70, 5
    w = (ancho - (n-1)*rendija)/n
    r = base.vacio("Puerta de tablas", c, (-.35, -1.325, 0), giro if abierta else 0)
    for i in range(n):
        bloque(c, "Tabla", (w/2 + i*(w+rendija) + U(-.002, .002), 0, .69),
               (w, .036, 1.31 + U(-.012, .004)), m, .006, r)
    for z in (.24, 1.08):
        bloque(c, "Travesaño", (ancho/2, .034, z), (ancho-.05, .03, .085), m, .008, r)
    return r


def harina(c, parcial=1.0, huellas=False):
    """Harina de quinua en el umbral, «para ver si buelve el difunto, por las pisadas»
    (Arriaga, 1621: 34). Con huellas: pisadas de perro que entran (guion, escena 13A)."""
    m = mate("Harina de quinua", (.6, .53, .41), 55, .0009, .3)
    pisada = mate("Harina pisada", (.3, .22, .15), 30, .0006, .4)
    x0, x1, y0, y1 = -.33, -.33 + .66*parcial, -1.235, -.935
    nx, ny = int(140*parcial) + 2, 70
    centros = [(-.07, -1.2), (.06, -1.12), (-.06, -1.04), (.07, -.96)] if huellas else []
    def en_huella(x, y):
        for cx, cy in centros:
            if ((x-cx)/.021)**2 + ((y-cy)/.025)**2 < 1:
                return True
            for dx, dy in ((-.019, .03), (-.007, .037), (.007, .037), (.019, .03)):
                if (x-cx-dx)**2 + (y-cy-dy)**2 < .0087**2:
                    return True
        return False
    filas = []
    for j in range(ny+1):
        fila = []
        for i in range(nx+1):
            x, y = x0 + (x1-x0)*i/nx, y0 + (y1-y0)*j/ny
            borde = min(i, nx-i, j, ny-j)
            z = .0004 + min(1, borde/7)*(.0018 + .0016*noise.noise(V((x*45, y*45, 1))) + .0008*noise.noise(V((x*160, y*160, 2))))
            if en_huella(x, y):
                z = .0002
            # El borde se deshace como un polvo tirado a mano.
            if borde < 3:
                x += U(-.006, .006)
                y += U(-.006, .006)
            fila.append((x, y, z))
        filas.append(fila)
    capa = paño(c, "Harina", filas, m)
    capa.data.materials.append(pisada)
    w = nx
    for cara in capa.data.polygons:
        i, j = cara.index % w, cara.index // w
        if en_huella(x0 + (x1-x0)*(i+.5)/nx, y0 + (y1-y0)*(j+.5)/ny):
            cara.material_index = 1
    sueltos = [((U(x0-.06, x1+.06), U(y0-.05, y1+.06), .0006), (U(.002, .007),)*2 + (.0006,))
               for _ in range(420)]
    despejar(x0 - .07, x1 + .07, y0 - .07, y1 + .07)
    rocas(c, "Harina suelta", sueltos, m, 1)
    return capa


def brasas(c, vatios=5, lugar=(0, -.1)):
    """Las brasas del brasero (Botelho, 1982 [1945]: 31-32, según el fichero): rescoldo vivo
    sobre el hogar apagado de Codex."""
    x, y = lugar
    vivas = []
    for _ in range(70):
        a, r = U(0, tau), U(0, .12)**.8
        d = U(.006, .017)
        vivas.append(((x + r*cos(a)*.9, y + r*sin(a)*.9, U(.018, .03)), (d*1.5, d, d*.7)))
    rocas(c, "Brasas vivas", vivas, base.material_luz("Brasa", 3.2, (1, .2, .025)), 1)
    return base.luz(c, "Brasas", "POINT", (x, y, .09), vatios, color=(1, .4, .15), radio=.14)


def mecha(c, vatios=6, inclinada=False):
    """La mecha de sebo en la repisa (Botelho, 1982 [1945]: 31, según el fichero). La llama se
    inclina en E03 «como si alguien hubiera pasado cerca» (guion, escena 3B)."""
    x, y, z = -1.462, -.35, 1.132
    llama = perfil(c, "Llama de sebo", [(0, .0003, .0003), (.007, .0055, .0055), (.017, .0062, .0062),
                   (.03, .0038, .0038), (.044, .0004, .0004)],
                   base.material_luz("Llama de sebo", 14, (1, .55, .2)), n=12, sub=1)
    llama.location = (x, y, z)
    if inclinada:
        llama.rotation_euler = (radians(-26), radians(18), 0)
    return base.luz(c, "Mecha de sebo", "POINT", (x + (.012 if inclinada else 0), y, z + .025), vatios,
                    color=(1, .6, .28), radio=.012)


def camastro_vacio(c):
    """La cama de E11: el jergón y las mantas de la dormida de Codex, sin el cuerpo, y una
    frazada echada a los pies."""
    lino = lana("Relleno", (.319, .204, .128))
    lana1 = lana("Frazada", (.182, .108, .068))
    bloque(c, "Jergón", (-.60, .829, .163), (1.924, .861, .103), lino, .05)
    for j in range(3):
        ob = bloque(c, "Manta doblada", (.134, .772, .225 + j*.035), (.37, .49, .048),
                    lino if j != 1 else lana1, .021)
        ob.rotation_euler.z = -.11 + j*.049
    filas = []
    for j in range(41):
        v = j/40
        fila = []
        for i in range(61):
            u = i/60
            x, y = -1.52 + u*.95, .41 + v*.84
            z = (.23 + .07*exp(-((x+.95)/.22)**2 - ((y-.83)/.3)**2) + .05*exp(-((x+.62)/.12)**2)
                 + .012*sin(19*x + 7*y) + .008*sin(33*y - 5*x))
            fila.append((x, y, z))
        filas.append(fila)
    return paño(c, "Frazada echada", filas, lana1, sub=1, espesor=.012)


# ---------------------------------------------------------------- figuras y objetos

def perro(c, lugar, rumbo, sentado=False, nombre="Perro"):
    """El perro del camino y de la puerta (Branca, 2018: 289). El relato no dice cómo era:
    flaco, de pelo corto y color de tierra es una hipótesis. Mira hacia +x local."""
    pelo = lana("Pelo de perro", (.105, .083, .062))
    oscuro = lana("Pelo oscuro", (.04, .032, .027))
    r = base.vacio(nombre, c, lugar, rumbo)
    if sentado:
        cruz, cabeza = V((.07, 0, .43)), V((.2, 0, .64))
        tubo(c, "Lomo", [(-.17, 0, .12), (-.1, 0, .2), (-.02, 0, .32), cruz, cruz + V((.05, 0, .03))],
             [.085, .1, .1, .105, .095], pelo, r, caras=14, sub=2)
        for s in (-1, 1):
            base.esfera("Anca", c, (-.11, s*.075, .13), .1, pelo, r, (1.25, .62, .95))
            tubo(c, "Pata delantera", [(.08, s*.055, .4), (.1, s*.055, .22), (.11, s*.055, .03)],
                 [.045, .03, .025], pelo, r, caras=10, sub=1)
            base.esfera("Mano", c, (.13, s*.055, .018), .025, oscuro, r, (1.5, 1, .7))
            base.esfera("Pie", c, (.02, s*.11, .02), .028, oscuro, r, (2.2, 1, .7))
        cola = [(-.2, 0, .05), (-.16, .13, .02), (-.02, .2, .018)]
    else:
        cadera, cruz, cabeza = V((-.27, 0, .5)), V((.2, 0, .53)), V((.36, 0, .69))
        tubo(c, "Lomo", [cadera + V((-.04, 0, -.02)), cadera, (cadera+cruz)/2 + V((0, 0, -.02)), cruz,
             cruz + V((.05, 0, -.01))], [.08, .095, .085, .105, .095], pelo, r, caras=14, sub=2)
        for (x, y), delantera in (((.2, .065), 1), ((.2, -.065), 1), ((-.26, .06), 0), ((-.26, -.06), 0)):
            camino = ([(x, y, .47), (x+.01, y, .3), (x+.005, y, .12), (x+.03, y, .025)] if delantera else
                      [(x, y, .47), (x-.05, y, .3), (x+.02, y, .15), (x+.03, y, .025)])
            tubo(c, "Pata", camino, [.05, .035, .026, .022], pelo, r, caras=10, sub=1)
            base.esfera("Mano", c, (x+.05, y, .018), .024, oscuro, r, (1.5, 1, .7))
        cola = [(-.31, 0, .52), (-.4, 0, .46), (-.45, 0, .36), (-.44, 0, .27)]
    tubo(c, "Cola", cola, [.03, .025, .018, .012][:len(cola)], pelo, r, caras=8, sub=1)
    tubo(c, "Cuello", [cruz + V((.03, 0, 0)), cabeza + V((-.05, 0, -.02))], [.07, .055], pelo, r, caras=12, sub=1)
    base.esfera("Cabeza", c, tuple(cabeza), .072, pelo, r, (1.15, .9, .95))
    tubo(c, "Hocico", [cabeza + V((.04, 0, -.012)), cabeza + V((.14, 0, -.04))], [.045, .027], pelo, r,
         caras=12, sub=1)
    base.esfera("Trufa", c, tuple(cabeza + V((.145, 0, -.038))), .014, oscuro, r)
    for s in (-1, 1):
        tubo(c, "Oreja", [cabeza + V((-.01, s*.04, .05)), cabeza + V((-.03, s*.06, .12))], [.024, .003],
             oscuro, r, caras=8)
        base.esfera("Ojo", c, tuple(cabeza + V((.06, s*.035, .015))), .008, oscuro, r)
    return r


def frasco(c, r, d, s):
    """La prueba del yatiri: «un frasco pequeño, de vidrio. Adentro, algo espeso» (guion,
    escena 6). Reemplaza la antorcha en la mano alzada de figuras.en_pie()."""
    vidrio = bpy.data.materials.get("Vidrio") or base.material("Vidrio", .9, .04)
    bs = vidrio.node_tree.nodes["Principled BSDF"]
    bs.inputs["Transmission Weight"].default_value = 1
    bs.inputs["IOR"].default_value = 1.47
    o = V(d) + V((0, -.01, .045))
    tubo(c, "Frasco", [o, o + V((0, 0, .075)), o + V((0, 0, .095))], [.019, .019, .009], vidrio, r, caras=16)
    tubo(c, "Algo espeso", [o + V((0, 0, .004)), o + V((0, 0, .045))], [.016, .016],
         mate("Grasa", (.42, .3, .14), 30, .0004, .3), r, caras=14)
    tubo(c, "Tapón", [o + V((0, 0, .095)), o + V((0, 0, .112))], [.008, .007],
         mate("Corcho", (.25, .16, .08)), r, caras=10)


def atado_de_lena(c, x, y, z):
    """El atado de leña que nadie entra (Molina, ed. 2010: 95, según los cuadernos)."""
    madera = mate("Leña", (.2, .13, .075), 18, .004, .8)
    for k in range(9):
        dy, dz = (k % 3 - 1)*.055 + U(-.01, .01), .04 + (k//3)*.05
        a = V((x - .48 + U(-.04, .04), y + dy, z + dz))
        b = V((x + .48 + U(-.04, .04), y + dy + U(-.03, .03), z + dz + U(-.01, .01)))
        tubo(c, "Leño", [a, (a+b)/2 + V((0, U(-.012, .012), U(-.01, .01))), b], [.026, .03, .024], madera, caras=9)
    for t in (-.22, .22):
        tubo(c, "Soga", [(x + t, y - .13, z + .02), (x + t, y - .14, z + .17), (x + t, y, z + .2),
             (x + t, y + .14, z + .17), (x + t, y + .13, z + .02)], .009, mate("Soga", (.34, .27, .17)), caras=6)


def torre(c, x, y, z):
    """La torre de la iglesia, «aquella atalaya» (Botelho, 1982 [1945]: 79, según la guía). Su
    forma, como la de toda la iglesia, es provisional."""
    cal = mate("Revoque", (.47, .362, .257), 2.6, .044, .69)
    piedra = espacios.materiales()[3]
    madera = espacios.materiales()[1]
    r = base.vacio("Torre", c, (x, y, z))
    bloque(c, "Cuerpo de la torre", (0, 0, 3.9), (3.0, 3.0, 7.8), cal, .05, r)
    bloque(c, "Zócalo de la torre", (0, 0, .35), (3.15, 3.15, .7), piedra, .04, r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bloque(c, "Pilar del campanario", (sx*1.2, sy*1.2, 8.8), (.6, .6, 2.0), cal, .04, r)
    bloque(c, "Cornisa", (0, 0, 9.95), (3.3, 3.3, .3), cal, .04, r)
    perfil(c, "Cupulín", [(10.1, 1.35, 1.35), (10.6, 1.1, 1.1), (11.2, .55, .55), (11.5, .08, .08)], cal, r,
           n=24, sub=1)
    tubo(c, "Campana", [(0, 0, 9.3), (0, 0, 8.85)], [.18, .32], mate("Bronce", (.16, .11, .06), 0), r, caras=16)
    tubo(c, "Yugo", [(-.9, 0, 9.45), (.9, 0, 9.45)], .05, madera, r)
    bloque(c, "Cruz", (0, 0, 12.0), (.09, .09, 1.0), madera, .01, r)
    bloque(c, "Brazo de la cruz", (0, 0, 12.2), (.55, .09, .09), madera, .01, r)
    return r


# ---------------------------------------------------------------- el pueblo de escenas.py, con materia

COLORES = {  # nombre en escenas.py: (nombre nuevo, color, escala, relieve, contraste)
    "adobe": ("Revoque", (.47, .362, .257), 2.6, .044, .69),
    "paja": ("Paja", (.39, .245, .116), 13, .006, .65),
    "barro": ("Barro cocido", (.3, .17, .09), 8, .004, .6),
    "madera": ("Vigas", (.095, .052, .028), 12, .008, .9),
    "hierro": ("Hierro", (.03, .03, .03), 0, .003, .6),
    "tierra_lejos": ("Llano lejano", (.27, .18, .11), 3, .02, .5),
    "sotana": ("Sotana", (.026, .022, .02), 26, .0016, .56),
    "palido": ("Piel cura", (.55, .34, .218), 0, .003, .6),
    "soga": ("Soga", (.34, .27, .17), 0, .003, .6),
}


def colorear_pueblo():
    """El pueblo de escenas.py lleva un gris por material: aquí recibe el color y el relieve de
    los materiales de Codex. La tierra conserva sus grietas en las sementeras (y < -25)."""
    for ob in bpy.data.objects:
        for slot in ob.material_slots:
            m = slot.material
            if m and m.name in COLORES:
                nombre, rgb, escala, relieve, contraste = COLORES[m.name]
                slot.material = mate(nombre, rgb, escala, relieve, contraste)
    tierra = bpy.data.materials.get("tierra")
    if tierra and "Relieve del llano" not in tierra.node_tree.nodes:
        n, l = tierra.node_tree.nodes, tierra.node_tree.links
        mezcla = next(x for x in n if x.type == "MIX")
        mezcla.inputs["A"].default_value = (.34, .215, .12, 1)
        mezcla.inputs["B"].default_value = (.07, .046, .03, 1)
        # Relieve y manchas de pasto seco en todo el llano, no solo en las sementeras.
        ruido = n.new("ShaderNodeTexNoise")
        ruido.name = "Relieve del llano"
        ruido.inputs["Scale"].default_value = .35
        ruido.inputs["Detail"].default_value = 8
        l.new(n["Texture Coordinate"].outputs["Object"], ruido.inputs["Vector"])
        relieve = n.new("ShaderNodeBump")
        relieve.inputs["Strength"].default_value = .5
        relieve.inputs["Distance"].default_value = .6
        l.new(ruido.outputs["Fac"], relieve.inputs["Height"])
        viejo = next(x for x in n if x.type == "BUMP" and x != relieve)
        l.new(relieve.outputs["Normal"], viejo.inputs["Normal"])
        pasto = n.new("ShaderNodeMix")
        pasto.data_type = "RGBA"
        pasto.inputs["B"].default_value = (.3, .25, .12, 1)
        mapa = n.new("ShaderNodeMapRange")
        mapa.inputs["From Min"].default_value, mapa.inputs["From Max"].default_value = .45, .7
        l.new(ruido.outputs["Fac"], mapa.inputs["Value"])
        l.new(mapa.outputs["Result"], pasto.inputs["Factor"])
        l.new(mezcla.outputs["Result"], pasto.inputs["A"])
        bsdf = n["Principled BSDF"]
        l.new(pasto.outputs["Result"], bsdf.inputs["Base Color"])


def sementera(c, centro, ancho=14.0, fondo=16.0, paso=.035):
    """Tierra partida en placas que se levantan por los bordes: las sementeras «se agrietan como
    paredes envejecidas» (Botelho, 1982 [1945]: 56, según el fichero). Malla densa solo cerca
    de la cámara; más lejos, las grietas del material de escenas.py."""
    m = mate("Tierra partida", (.3, .2, .122), 9, .006, .55)
    grieta = mate("Grieta", (.05, .033, .022))
    cx, cy = centro
    nx, ny = int(ancho/paso), int(fondo/paso)
    bm = bmesh.new()
    filas = []
    for j in range(ny+1):
        fila = []
        for i in range(nx+1):
            x, y = cx - ancho/2 + i*paso, cy - fondo/2 + j*paso
            d, _ = noise.voronoi(V((x/.55, y/.55, 0)), distance_metric="DISTANCE")
            borde = d[1] - d[0]
            z = (base.altura(x, y) + .012
                 + .022*exp(-((borde-.09)/.06)**2)      # el labio de la placa se curva
                 - .05*exp(-(borde/.04)**2))             # la grieta, de unos 2 cm
            fila.append(bm.verts.new((x, y, z)))
        filas.append(fila)
    caras = []
    for j in range(ny):
        for i in range(nx):
            caras.append(bm.faces.new((filas[j][i], filas[j][i+1], filas[j+1][i+1], filas[j+1][i])))
    ob = base.objeto("Sementera agrietada", bm, c, m, liso=True)
    ob.data.materials.append(grieta)
    for cara in ob.data.polygons:
        if cara.center.z < base.altura(cara.center.x, cara.center.y) - .005:
            cara.material_index = 1
    return ob


def camino_entre_piedras(c):
    """El camino de noche y sus piedras (Branca, 2018: 289). Las posiciones son las de
    escenas.py, para conservar las cámaras de E07 y E07b."""
    tierra = mate("Tierra de puna", (.2, .135, .085), 6, .02, .85)
    senda = mate("Senda", (.42, .36, .28), 9, .01, .55)
    basalto = espacios.materiales()[3]
    bloque(c, "Suelo", (0, 60, -.08), (400, 400, .16), tierra)
    filas = []
    for j in range(161):
        y = -3 + j*.5
        a = 1.3 + .9*exp(-((y-6)/2.5)**2)         # se abre donde se detiene el perro
        x0 = -.3 + .25*sin(y/7)
        filas.append([(x0 - a/2 + U(-.05, .05), y, .004), (x0, y, .006), (x0 + a/2 + U(-.05, .05), y, .004)])
    paño(c, "Camino", filas, senda)
    for k, (x, y, s) in enumerate([(.5, -.8, (.55, .45, .5)), (1.5, -1.0, (.6, .5, .55)),
                                   (2.6, .6, (.35, .3, .3)), (2.4, -.6, (.4, .4, .35)),
                                   (-1.6, 3.0, (.5, .4, .35)), (1.4, 5.5, (.4, .35, .3)),
                                   (-1.9, 8.5, (.7, .5, .45)), (1.8, 12.0, (.5, .4, .3)),
                                   (-2.2, 16.0, (.8, .6, .5)), (2.5, 20.0, (.6, .5, .4))]):
        rocas(c, "Peña", [((x, y, s[2]*.35), s)], basalto, 3)
    espacios.ichu(c, [(U(-6, 6), U(-1, 30), 0) for _ in range(70) if True])
    # Las lomas: una silueta a contraluz, sin emisión.
    for k in range(3):
        rocas(c, "Loma", [((-120 + 110*k + U(-20, 20), 240 + 30*k, -52), (160, 70, 75 + 12*k))],
              mate("Loma de noche", (.05, .04, .035)), 3)


def plaza_de_dia(sc, elevacion, azimut, fuerza_sol=5.5):
    """La plaza de Codex (espacios.plaza) sin la noche de E08: sin luna, vela, hogueras,
    estrellas ni halo; con el cielo físico de escenas.py y el pueblo alrededor."""
    espacios.plaza(sc)
    for ob in list(sc.objects):
        if ob.name.startswith(("Filo", "Hoguera", "Rescoldo del cerro", "Estrellas", "Luna", "Vela",
                                "Suspensión")):
            bpy.data.objects.remove(ob, do_unlink=True)
    sc.use_nodes = False
    sc.world = bpy.data.worlds.new("Día")
    sc.world.use_nodes = True
    c = sc.collection
    base.cielo_altiplano(sc, c, elevacion, azimut, sol=fuerza_sol, fuerza=.35)
    sol_calido(sc, fuerza_sol)
    plaza = sc.objects["Plaza"]
    plaza.scale = (300/72, 240/58, 1)
    terreno_lejano(c, "Llano y cerro", 4000, 220, hundir=.35)
    z = base.altura(9.5, 7.85)
    muro, paja = mate("Revoque", (.47, .362, .257), 2.6, .044, .69), mate("Paja", (.39, .245, .116), 13, .006, .65)
    for k, (gx, gy, gr) in enumerate([(-30, -12, .3), (32, -8, -.2), (-20, 26, .1), (26, 30, .5), (-50, 8, -.4),
                                      (52, 16, .2), (8, 44, .3), (-40, 40, -.3)]):
        for j, (dx, dy, dr) in enumerate([(0, 4.6, 0), (-4.6, 0, pi/2), (4.6, 0, -pi/2)]):
            cs, sn = cos(gr), sin(gr)
            x, y = gx + cs*dx - sn*dy, gy + sn*dx + cs*dy
            base.chujlla(c, f"Casa {k}-{j}", lugar=(x, y, z - .05), rot_z=gr + dr, muro=muro, paja=paja,
                         interior=False, cruz=True)
    for nombre in ("barro",):
        if nombre in bpy.data.materials:
            colorear_pueblo()
    return z


def despejar(x0, x1, y0, y1):
    """Quita el cascajo de Codex donde va la harina: la harina se tiende sobre tierra limpia."""
    for ob in list(bpy.data.objects):
        if ob.type != "MESH" or not ob.name.startswith(("Guijo", "Tallos rotos")):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        fuera = [v for v in bm.verts if x0 < (ob.matrix_world @ v.co).x < x1 and y0 < (ob.matrix_world @ v.co).y < y1]
        bmesh.ops.delete(bm, geom=fuera, context="VERTS")
        bm.to_mesh(ob.data)
        bm.free()


def altura_suave(x, y):
    """La altura de escenas.py con dos topes. Allí el cerro del norte crece sin límite (unos
    7 km de alto a 4 km) y la cordillera llega a casi 5 km: de lejos tapaban el cielo. Aquí el
    cerro se queda en unos 190 m y la cordillera no sube más de 2,3° sobre el horizonte."""
    r = (x*x + y*y) ** .5
    cerro = min(1.25, max(0.0, (y - 60) / 340)) ** 1.6 * 140 if y > 60 else 0.0
    if y > 485:
        cerro *= max(0.0, 1 - (y - 485) / 900)
    lejos = min(max(0.0, (r - 1400) / 1600) ** 1.3 * 650, .04 * max(0.0, r - 1400))
    ondula = noise.noise(V((x / 180, y / 180, .5))) * min(2.0 + .04 * max(0.0, r - 80), 30)
    return cerro + lejos + ondula


def terreno_lejano(c, nombre="Llano lejano", medio=9000, segmentos=240, hundir=1.5):
    m = mate("Llano lejano", (.3, .2, .11), 3, .02, .5)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=segmentos, y_segments=segmentos, size=medio)
    for v in bm.verts:
        v.co.z = altura_suave(v.co.x, v.co.y) - hundir
    return base.objeto(nombre, bm, c, m, liso=True)


def sol_calido(sc, energia=5.5, color=(1, .89, .74)):
    """El sol de escenas.cielo_altiplano es blanco; a 3.800 m y con el sol bajo, se entibia."""
    for ob in sc.objects:
        if ob.type == "LIGHT" and ob.data.type == "SUN" and ob.name.startswith("sol_"):
            ob.data.energy, ob.data.color = energia, color
    cielo = next((n for n in sc.world.node_tree.nodes if n.type == "TEX_SKY"), None)
    if cielo:
        cielo.dust_density = .35   # aire de altura: menos polvo, cielo más hondo
