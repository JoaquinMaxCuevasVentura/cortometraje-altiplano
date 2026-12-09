"""El inicio de cada escena de la escaleta (guion/escaleta.fountain), modelado en gris.

Se corre con Blender 4.5 LTS, sin interfaz:

    blender -b -P storyboard/escenas.py -- [--escenas 1,3] [--muestras 48] [--ancho 1600]
                                           [--guardar] [--sin-render]

Arma tres decorados (la chujlla, la casa del curandero y el pueblo), una escena de
Blender por cada escena de la escaleta (E01 a E10) con su cámara, su luz y sus
figuras, y deja en storyboard/inicios/:

    E01_valores.png   el render en grises, sin líneas
    E01_lineas.png    solo las líneas (Freestyle), en negro sobre blanco

Con --guardar escribe también storyboard/escenas.blend, para abrirlo en Blender y
mover las cámaras a mano. El formato es 1.33:1 (D-010, B).

De dónde sale cada forma está en storyboard/LEEME.md. Lo que no tiene fuente es un
volumen provisional: está ahí para encuadrar, no para decir cómo era.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector, noise

AQUI = Path(__file__).resolve().parent
INICIOS = AQUI / "inicios"


# ---------------------------------------------------------------- argumentos
def argumentos() -> dict:
    resto = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    op = {"escenas": None, "muestras": 48, "ancho": 1600, "guardar": False, "render": True}
    i = 0
    while i < len(resto):
        a = resto[i]
        if a == "--escenas":
            op["escenas"] = [int(n) for n in resto[i + 1].split(",")]
            i += 1
        elif a == "--muestras":
            op["muestras"] = int(resto[i + 1])
            i += 1
        elif a == "--ancho":
            op["ancho"] = int(resto[i + 1])
            i += 1
        elif a == "--guardar":
            op["guardar"] = True
        elif a == "--sin-render":
            op["render"] = False
        i += 1
    return op


# ---------------------------------------------------------------- materiales
def material(nombre: str, valor: float, rugosidad: float = 0.9) -> bpy.types.Material:
    """Gris neutro: el valor es lo único que importa para dibujar encima."""
    m = bpy.data.materials.get(nombre) or bpy.data.materials.new(nombre)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (valor, valor, valor, 1)
    bsdf.inputs["Roughness"].default_value = rugosidad
    m.diffuse_color = (valor, valor, valor, 1)
    return m


def material_tierra() -> bpy.types.Material:
    """Tierra con grietas solo en las sementeras (y < -25): «se agrietan como paredes
    envejecidas» (Botelho, 1982 [1945]: 56, según el fichero del autor)."""
    m = bpy.data.materials.new("tierra")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 1.0
    coord = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    campo = n.new("ShaderNodeMapRange")          # 0 en el pueblo, 1 en las sementeras
    campo.inputs["From Min"].default_value = -22
    campo.inputs["From Max"].default_value = -40
    voro = n.new("ShaderNodeTexVoronoi")
    voro.feature = "DISTANCE_TO_EDGE"
    voro.inputs["Scale"].default_value = 1.6
    grieta = n.new("ShaderNodeMapRange")         # 1 en la grieta
    grieta.inputs["From Min"].default_value = 0.0
    grieta.inputs["From Max"].default_value = 0.035
    grieta.inputs["To Min"].default_value = 1.0
    grieta.inputs["To Max"].default_value = 0.0
    mult = n.new("ShaderNodeMath")
    mult.operation = "MULTIPLY"
    color = n.new("ShaderNodeMix")
    color.data_type = "RGBA"
    color.inputs["A"].default_value = (0.46, 0.46, 0.46, 1)
    color.inputs["B"].default_value = (0.12, 0.12, 0.12, 1)
    alto = n.new("ShaderNodeMath")
    alto.operation = "SUBTRACT"
    alto.inputs[0].default_value = 1.0
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.8
    bump.inputs["Distance"].default_value = 0.04
    l.new(coord.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs["Y"], campo.inputs["Value"])
    l.new(coord.outputs["Object"], voro.inputs["Vector"])
    l.new(voro.outputs["Distance"], grieta.inputs["Value"])
    l.new(grieta.outputs["Result"], mult.inputs[0])
    l.new(campo.outputs["Result"], mult.inputs[1])
    l.new(mult.outputs["Value"], color.inputs["Factor"])
    l.new(color.outputs["Result"], bsdf.inputs["Base Color"])
    l.new(mult.outputs["Value"], alto.inputs[1])
    l.new(alto.outputs["Value"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


# ---------------------------------------------------------------- geometría
def coleccion(nombre: str) -> bpy.types.Collection:
    c = bpy.data.collections.get(nombre) or bpy.data.collections.new(nombre)
    return c


def objeto(nombre, bm, col, mat=None, padre=None, liso=False):
    if liso:
        for f in bm.faces:
            f.smooth = True
    malla = bpy.data.meshes.new(nombre)
    bm.to_mesh(malla)
    bm.free()
    ob = bpy.data.objects.new(nombre, malla)
    if mat:
        ob.data.materials.append(mat)
    col.objects.link(ob)
    if padre:
        ob.parent = padre
    return ob


def caja(nombre, col, centro, medidas, mat=None, rot_z=0.0, padre=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(medidas), verts=bm.verts)
    ob = objeto(nombre, bm, col, mat, padre)
    ob.location = centro
    ob.rotation_euler.z = rot_z
    return ob


def cono(nombre, col, base, r1, r2, alto, mat=None, padre=None, segmentos=24):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segmentos,
                          radius1=r1, radius2=r2, depth=alto)
    ob = objeto(nombre, bm, col, mat, padre, liso=True)
    ob.location = (base[0], base[1], base[2] + alto / 2)
    return ob


def esfera(nombre, col, centro, radio, mat=None, padre=None, escala=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=radio)
    ob = objeto(nombre, bm, col, mat, padre, liso=True)
    ob.location = centro
    ob.scale = escala
    return ob


def cilindro_entre(nombre, col, a, b, radio, mat=None, padre=None):
    a, b = Vector(a), Vector(b)
    eje = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=radio, radius2=radio, depth=eje.length)
    ob = objeto(nombre, bm, col, mat, padre, liso=True)
    ob.location = (a + b) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(eje)
    return ob


def prisma(nombre, col, puntos, grosor, mat=None, padre=None):
    """Un polígono en el plano XZ, extruido en Y (los hastiales del techo)."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, -grosor / 2, z)) for x, z in puntos]
    cara = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[cara])
    bmesh.ops.translate(bm, vec=(0, grosor, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nombre, bm, col, mat, padre)


def vacio(nombre, col, lugar=(0, 0, 0), rot_z=0.0):
    e = bpy.data.objects.new(nombre, None)
    e.location = lugar
    e.rotation_euler.z = rot_z
    col.objects.link(e)
    return e


# ---------------------------------------------------------------- la chujlla
def chujlla(col, nombre, *, ancho=3.2, fondo=2.6, alto=1.5, cumbrera=2.2, grosor=0.35,
            puerta="sur", puerta_ancho=0.7, puerta_alto=1.35, muro=None, paja=None,
            lugar=(0, 0, 0), rot_z=0.0, cruz=False, interior=True):
    """Muros de adobe y piedra, techo de paja a dos aguas, una sola puerta.
    Botelho, 1982 [1945]: 29-32 y 10, según la guía de los seis pasteles del autor."""
    raiz = vacio(nombre, col, lugar, rot_z)
    muro = muro or material("muro_hollin", 0.16)
    paja = paja or material("paja", 0.30)
    ax, fy, g = ancho / 2, fondo / 2, grosor

    def pared(lado, largo, eje_x, fijo):
        """Un muro, partido en tres si lleva la puerta."""
        if lado != puerta:
            if eje_x:
                caja(f"{nombre}_muro_{lado}", col, (0, fijo, alto / 2), (largo, g, alto), muro, padre=raiz)
            else:
                caja(f"{nombre}_muro_{lado}", col, (fijo, 0, alto / 2), (g, largo, alto), muro, padre=raiz)
            return
        tramo = (largo - puerta_ancho) / 2
        for signo in (-1, 1):
            c = signo * (puerta_ancho / 2 + tramo / 2)
            if eje_x:
                caja(f"{nombre}_muro_{lado}{signo}", col, (c, fijo, alto / 2), (tramo, g, alto), muro, padre=raiz)
            else:
                caja(f"{nombre}_muro_{lado}{signo}", col, (fijo, c, alto / 2), (g, tramo, alto), muro, padre=raiz)
        dintel = alto - puerta_alto
        if eje_x:
            caja(f"{nombre}_dintel", col, (0, fijo, puerta_alto + dintel / 2), (puerta_ancho, g, dintel), muro, padre=raiz)
        else:
            caja(f"{nombre}_dintel", col, (fijo, 0, puerta_alto + dintel / 2), (g, puerta_ancho, dintel), muro, padre=raiz)

    pared("sur", ancho + 2 * g, True, -fy - g / 2)
    pared("norte", ancho + 2 * g, True, fy + g / 2)
    pared("oeste", fondo, False, -ax - g / 2)
    pared("este", fondo, False, ax + g / 2)
    # Hastiales: el muro sube en triángulo bajo la cumbrera, en los lados este y oeste.
    for signo in (-1, 1):
        h = prisma(f"{nombre}_hastial{signo}", col, [(-fy - g, alto), (fy + g, alto), (0, cumbrera)], g, muro, raiz)
        h.rotation_euler.z = math.pi / 2
        h.location = (signo * (ax + g / 2), 0, 0)
    # Techo de paja: dos faldones con alero.
    alero, espesor = 0.35, 0.22
    run = fy + g + alero
    caida = (cumbrera - alto) * run / (fy + g)
    largo = math.hypot(run, caida)
    ang = math.atan2(caida, run)
    for signo in (-1, 1):
        f = caja(f"{nombre}_faldon{signo}", col, (0, signo * run / 2, cumbrera - caida / 2 + espesor / 2),
                 (ancho + 2 * g + 2 * alero, largo, espesor), paja, padre=raiz)
        f.rotation_euler.x = -signo * ang
    if cruz:  # «con cruz y una pequeña huaca de barro cocido» (Botelho, 1982 [1945]: 10)
        cruz_mat = material("barro", 0.40)
        caja(f"{nombre}_cruz_v", col, (0, 0, cumbrera + 0.35), (0.06, 0.06, 0.55), cruz_mat, padre=raiz)
        caja(f"{nombre}_cruz_h", col, (0, 0, cumbrera + 0.45), (0.06, 0.32, 0.06), cruz_mat, padre=raiz)
        esfera(f"{nombre}_huaca", col, (0.45, 0, cumbrera + 0.12), 0.1, cruz_mat, padre=raiz)
    if interior:
        suelo = material("suelo_tierra", 0.32)
        caja(f"{nombre}_suelo", col, (0, 0, -0.05), (ancho, fondo, 0.1), suelo, padre=raiz)
    return raiz


def interior_huanca(col):
    """Lo de dentro de la chujlla: brasero al centro, camastro «de apenas la altura de
    un adobe», la repisa con la mecha de sebo, vigas con herramientas (Botelho, 1982
    [1945]: 29-32, según la guía del autor)."""
    madera = material("madera", 0.28)
    piedra = material("piedra", 0.35)
    manta = material("manta", 0.42)
    for i in range(9):  # el brasero: un anillo de piedras
        a = i / 9 * math.tau
        p = esfera(f"brasero_{i}", col, (0.22 * math.cos(a), -0.1 + 0.22 * math.sin(a), 0.03), 0.05, piedra,
                   escala=(1.4, 1.0, 0.6))
        p.rotation_euler.z = a + 0.4 * math.sin(3 * i)
    caja("camastro", col, (-0.6, 0.82, 0.06), (1.9, 0.86, 0.12), piedra)
    caja("camastro_manta_base", col, (-0.6, 0.82, 0.15), (1.85, 0.82, 0.06), manta)
    caja("repisa", col, (-1.52, -0.35, 1.08), (0.16, 0.5, 0.04), madera)
    cono("mecha_de_sebo", col, (-1.52, -0.35, 1.10), 0.03, 0.025, 0.07, material("sebo", 0.8))
    for x in (-1.0, 0.0, 1.0):
        caja(f"viga_{x}", col, (x, 0, 1.48), (0.1, 2.9, 0.1), madera)
    cilindro_entre("herramienta_1", col, (1.05, -0.6, 1.43), (1.1, -0.7, 0.75), 0.02, madera)
    cilindro_entre("herramienta_2", col, (0.05, 0.6, 1.43), (0.1, 0.7, 0.85), 0.02, madera)
    caja("herramienta_2_hoja", col, (0.1, 0.72, 0.84), (0.16, 0.03, 0.1), material("hierro", 0.2))


def puerta_cerrada(col, nombre="puerta", lugar=(0, -1.3, 0.66), medidas=(0.64, 0.06, 1.3)):
    return caja(nombre, col, lugar, medidas, material("madera", 0.28))


# ---------------------------------------------------------------- figuras
def figura(col, nombre, pose, lugar=(0, 0, 0), rot_z=0.0, ropa=None, piel=None):
    """Maniquíes. La ropa de 1920 está por documentar: aquí solo cuentan el bulto y la pose."""
    r = vacio(nombre, col, lugar, rot_z)
    ropa = ropa or material("ropa", 0.38)
    piel = piel or material("piel", 0.55)
    if pose == "mujer_de_pie":
        cono(f"{nombre}_pollera", col, (0, 0, 0), 0.34, 0.17, 0.78, ropa, r)
        cono(f"{nombre}_manta", col, (0, 0, 0.78), 0.25, 0.13, 0.5, ropa, r)
        esfera(f"{nombre}_cabeza", col, (0, 0, 1.4), 0.11, piel, r)
    elif pose in ("hombre_de_pie", "yatiri"):
        for s in (-1, 1):
            cilindro_entre(f"{nombre}_pierna{s}", col, (s * 0.09, 0, 0), (s * 0.09, 0, 0.86), 0.07, ropa, r)
        cono(f"{nombre}_poncho", col, (0, 0, 0.82), 0.36, 0.13, 0.58, ropa, r)
        esfera(f"{nombre}_cabeza", col, (0, 0, 1.52), 0.11, piel, r)
        if pose == "yatiri":  # el brazo en alto, con la prueba en la mano
            cilindro_entre(f"{nombre}_brazo", col, (0.18, 0, 1.3), (0.3, 0.05, 1.95), 0.045, ropa, r)
            cilindro_entre(f"{nombre}_prueba", col, (0.3, 0.05, 1.95), (0.31, 0.05, 2.07), 0.03,
                           material("vidrio", 0.75), r)
    elif pose == "cura":
        cono(f"{nombre}_sotana", col, (0, 0, 0), 0.28, 0.17, 1.38, material("sotana", 0.05), r)
        esfera(f"{nombre}_hombros", col, (0, 0, 1.36), 0.2, material("sotana", 0.05), r, escala=(1, 0.7, 0.45))
        esfera(f"{nombre}_cabeza", col, (0, 0, 1.56), 0.11, material("palido", 0.85), r)
    elif pose in ("sentada", "sentado"):
        cono(f"{nombre}_falda", col, (0, 0, 0), 0.42, 0.2, 0.32, ropa, r)
        cono(f"{nombre}_torso", col, (0, 0, 0.3), 0.24 if pose == "sentado" else 0.22, 0.13, 0.48, ropa, r)
        esfera(f"{nombre}_cabeza", col, (0, 0, 0.9), 0.11, piel, r)
    elif pose == "acostada":
        esfera(f"{nombre}_bulto", col, (0.05, 0, 0.2), 0.5, material("manta", 0.42), r, escala=(1.5, 0.48, 0.3))
        caja(f"{nombre}_almohada", col, (-0.78, 0, 0.1), (0.3, 0.45, 0.1), material("manta", 0.42), padre=r)
        esfera(f"{nombre}_cabeza", col, (-0.8, 0.02, 0.24), 0.11, piel, r)
    elif pose == "sentada_en_cama":
        esfera(f"{nombre}_piernas", col, (0.25, 0, 0.17), 0.5, material("manta", 0.42), r, escala=(1.0, 0.5, 0.24))
        cono(f"{nombre}_torso", col, (-0.35, 0, 0.06), 0.22, 0.13, 0.58, ropa, r)
        esfera(f"{nombre}_cabeza", col, (-0.33, 0, 0.77), 0.11, piel, r)
    elif pose == "acurrucada":
        esfera(f"{nombre}_bulto", col, (0, 0, 0.32), 0.36, ropa, r, escala=(0.9, 1, 0.95))
        esfera(f"{nombre}_cabeza", col, (0.06, 0, 0.66), 0.11, piel, r)
    else:
        raise ValueError(pose)
    return r


# ---------------------------------------------------------------- el pueblo
def altura(x: float, y: float) -> float:
    """El pueblo en el llano; el cerro al norte; la cordillera lejos."""
    r = math.hypot(x, y)
    cerro = max(0.0, (y - 60) / 340) ** 1.6 * 140 if y > 60 else 0.0
    lejos = max(0.0, (r - 1400) / 1600) ** 1.3 * 650
    ondula = noise.noise(Vector((x / 180, y / 180, 0.5))) * (2.0 + 0.04 * max(0.0, r - 80))
    return cerro + lejos + ondula


def terreno(col, nombre, medio, segmentos, mat, hundir=0.0):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=segmentos, y_segments=segmentos, size=medio)
    for v in bm.verts:
        v.co.z = altura(v.co.x, v.co.y) - hundir
    return objeto(nombre, bm, col, mat, liso=True)


def iglesia(col):
    """Una iglesia de adobe con campanario («aquella atalaya»: Botelho, 1982 [1945]: 79,
    según la guía del autor). La forma es provisional: falta documentar las iglesias
    rurales del altiplano hacia 1920."""
    adobe = material("adobe", 0.62)
    teja = material("paja", 0.30)
    raiz = vacio("iglesia", col, (0, 0, altura(0, 16)))
    nave = chujlla(col, "nave", ancho=16, fondo=7, alto=5, cumbrera=7.4, grosor=0.8, puerta="oeste",
                   puerta_ancho=1.6, puerta_alto=3.0, muro=adobe, paja=teja, interior=False, cruz=False)
    nave.rotation_euler.z = math.pi / 2   # la cumbrera corre de sur a norte; la puerta mira al sur
    nave.parent = raiz
    nave.location = (0, 16, 0)
    torre = vacio("torre", col)
    torre.parent = raiz
    torre.location = (-5.2, 7.4, 0)
    caja("torre_cuerpo", col, (0, 0, 4.5), (3.2, 3.2, 9), adobe, padre=torre)
    for s in (-1, 1):  # el cuerpo de campanas, abierto
        caja(f"torre_pilar_a{s}", col, (s * 1.3, -1.3, 10), (0.6, 0.6, 2), adobe, padre=torre)
        caja(f"torre_pilar_b{s}", col, (s * 1.3, 1.3, 10), (0.6, 0.6, 2), adobe, padre=torre)
    caja("torre_remate", col, (0, 0, 11.2), (3.4, 3.4, 0.4), adobe, padre=torre)
    cono("torre_cupula", col, (0, 0, 11.4), 1.4, 0.2, 1.6, adobe, torre)
    cilindro_entre("campana", col, (0, 0, 10.4), (0, 0, 9.9), 0.35, material("hierro", 0.2), torre)
    caja("cruz_v", col, (0, 0, 13.6), (0.12, 0.12, 1.2), material("hierro", 0.2), padre=torre)
    caja("cruz_h", col, (0, 0, 13.8), (0.7, 0.12, 0.12), material("hierro", 0.2), padre=torre)
    caja("iglesia_puerta", col, (0, 7.6, 1.5), (1.5, 0.12, 3.0), material("madera", 0.28), padre=raiz)
    return raiz


def pueblo(col):
    terreno(col, "terreno_cerca", 300, 150, material_tierra())
    terreno(col, "terreno_lejos", 9000, 160, material("tierra_lejos", 0.42), hundir=1.5)
    iglesia(col)
    adobe = material("adobe", 0.62)
    # Tres chujllas «que rodean al patio» (Botelho, 1982 [1945]: 30, según el fichero).
    grupos = [(-30, -12, 0.3), (32, -8, -0.2), (-20, 26, 0.1), (26, 30, 0.5), (-50, 8, -0.4),
              (52, 16, 0.2), (-64, 74, 0.0), (8, 96, 0.3), (72, 84, -0.3), (-10, 140, 0.2)]
    for k, (gx, gy, gr) in enumerate(grupos):
        for j, (dx, dy, dr) in enumerate([(0, 4.6, 0.0), (-4.6, 0, math.pi / 2), (4.6, 0, -math.pi / 2)]):
            c, s = math.cos(gr), math.sin(gr)
            x, y = gx + c * dx - s * dy, gy + s * dx + c * dy
            chujlla(col, f"casa_{k}_{j}", lugar=(x, y, altura(x, y) - 0.1), rot_z=gr + dr, muro=adobe,
                    interior=False, cruz=True)


# ---------------------------------------------------------------- escenas de Blender
def escena(nombre: str, op: dict, *, mundo=(0.0, 0.0), exposicion=0.0) -> bpy.types.Scene:
    sc = bpy.data.scenes.get("Scene")
    if sc is not None:
        sc.name = nombre
    else:
        sc = bpy.data.scenes.new(nombre)
    r = sc.render
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = op["muestras"]
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    r.resolution_x = op["ancho"]
    r.resolution_y = round(op["ancho"] * 3 / 4)   # 1.33:1
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "BW"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = exposicion
    # Líneas: siluetas, bordes y contornos, en una pasada aparte.
    r.use_freestyle = True
    r.line_thickness_mode = "ABSOLUTE"
    r.line_thickness = 1.3 * op["ancho"] / 1600
    capa = sc.view_layers[0]
    capa.use_freestyle = True
    capa.freestyle_settings.as_render_pass = True
    capa.freestyle_settings.crease_angle = math.radians(140)
    ls = capa.freestyle_settings.linesets[0] if capa.freestyle_settings.linesets else capa.freestyle_settings.linesets.new("lineas")
    ls.select_by_visibility = True
    ls.select_silhouette = ls.select_border = ls.select_crease = ls.select_external_contour = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new(f"lineas_{nombre}")
    ls.linestyle.color = (0, 0, 0)
    # El mundo: un gris (valor, fuerza).
    w = bpy.data.worlds.new(f"mundo_{nombre}")
    w.use_nodes = True
    fondo = w.node_tree.nodes["Background"]
    fondo.inputs["Color"].default_value = (mundo[0], mundo[0], mundo[0], 1)
    fondo.inputs["Strength"].default_value = mundo[1]
    sc.world = w
    return sc


def cielo_altiplano(sc, col, elevacion, azimut, sol=4.0, fuerza=0.3):
    """Cielo físico (Nishita) a 3.800 m, la altura del altiplano, y un sol aparte.
    azimut: 0 = este, 90 = norte, 180 = oeste, 270 = sur."""
    n, l = sc.world.node_tree.nodes, sc.world.node_tree.links
    cielo = n.new("ShaderNodeTexSky")
    cielo.sky_type = "NISHITA"
    cielo.altitude = 3800
    cielo.sun_disc = False
    cielo.sun_elevation = math.radians(elevacion)
    cielo.sun_rotation = math.radians(90 - azimut)
    l.new(cielo.outputs["Color"], n["Background"].inputs["Color"])
    n["Background"].inputs["Strength"].default_value = fuerza
    e, a = math.radians(elevacion), math.radians(azimut)
    hacia_el_sol = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    datos = bpy.data.lights.new(f"sol_{sc.name}", "SUN")
    datos.energy = sol
    datos.angle = math.radians(0.6)
    ob = bpy.data.objects.new(f"sol_{sc.name}", datos)
    col.objects.link(ob)
    ob.rotation_euler = (-hacia_el_sol).to_track_quat("-Z", "Y").to_euler()


def camara(sc, col, nombre, lugar, mira, lente=28):
    datos = bpy.data.cameras.new(nombre)
    datos.lens = lente
    datos.sensor_width = 36
    datos.clip_start = 0.05
    datos.clip_end = 12000
    cam = bpy.data.objects.new(nombre, datos)
    col.objects.link(cam)
    cam.location = lugar
    cam.rotation_euler = (Vector(mira) - Vector(lugar)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    return cam


def luz(col, nombre, tipo, lugar, potencia, *, mira=None, color=(1, 1, 1), radio=0.05, tam=1.0):
    datos = bpy.data.lights.new(nombre, tipo)
    datos.energy = potencia
    datos.color = color
    if tipo in ("POINT", "SPOT"):
        datos.shadow_soft_size = radio
    if tipo == "AREA":
        datos.size = tam
    ob = bpy.data.objects.new(nombre, datos)
    col.objects.link(ob)
    ob.location = lugar
    if mira:
        ob.rotation_euler = (Vector(mira) - Vector(lugar)).to_track_quat("-Z", "Y").to_euler()
    return ob


def compositor_lineas(sc, codigo):
    """Composite = valores sin líneas; un archivo aparte con las líneas sobre blanco."""
    sc.use_nodes = True
    t = sc.node_tree
    for nodo in list(t.nodes):
        t.nodes.remove(nodo)
    capas = t.nodes.new("CompositorNodeRLayers")
    capas.scene = sc
    salida = t.nodes.new("CompositorNodeComposite")
    t.links.new(capas.outputs["Image"], salida.inputs["Image"])
    blanco = t.nodes.new("CompositorNodeRGB")
    blanco.outputs[0].default_value = (1, 1, 1, 1)
    sobre = t.nodes.new("CompositorNodeAlphaOver")
    t.links.new(blanco.outputs[0], sobre.inputs[1])
    t.links.new(capas.outputs["Freestyle"], sobre.inputs[2])
    archivo = t.nodes.new("CompositorNodeOutputFile")
    archivo.base_path = str(INICIOS)
    archivo.format.file_format = "PNG"
    archivo.format.color_mode = "BW"
    archivo.format.color_management = "OVERRIDE"
    archivo.format.view_settings.view_transform = "Standard"
    archivo.format.view_settings.look = "None"
    archivo.format.view_settings.exposure = 0.0   # la exposición de la escena no toca el blanco del papel
    archivo.file_slots[0].path = f"{codigo}_lineas_"
    t.links.new(sobre.outputs[0], archivo.inputs[0])


def armar(op: dict) -> list[bpy.types.Scene]:
    noise.seed_set(1920)
    set_chujlla = coleccion("decorado_chujlla")
    chujlla(set_chujlla, "chujlla", cruz=False)
    interior_huanca(set_chujlla)
    exterior = coleccion("decorado_alrededor_chujlla")
    caja("suelo_afuera", exterior, (0, 0, -0.06), (60, 60, 0.1), material("suelo_tierra", 0.32))
    esfera("cerro_afuera", exterior, (6, -40, -6), 22, material("tierra_lejos", 0.42), escala=(2.2, 1, 0.9))

    set_curandero = coleccion("decorado_curandero")
    chujlla(set_curandero, "casa_curandero", ancho=3.8, fondo=3.0, alto=1.6, cumbrera=2.4, puerta="este",
            muro=material("muro_curandero", 0.24))
    caja("suelo_afuera_c", set_curandero, (0, 0, -0.06), (60, 60, 0.1), material("suelo_tierra", 0.32))
    esfera("piedra_del_tokoro", set_curandero, (0, 0.25, 0.04), 0.16, material("piedra", 0.35), escala=(1.3, 1, 0.45))
    cilindro_entre("tokoro", set_curandero, (0.05, 0.25, 0.1), (0.12, 0.22, 0.13), 0.025, material("hierro", 0.2))

    set_pueblo = coleccion("decorado_pueblo")
    pueblo(set_pueblo)

    escenas = []

    def nueva(n, decorados, **kw):
        sc = escena(f"E{n:02d}", op, **kw)
        for d in decorados:
            sc.collection.children.link(d)
        propia = coleccion(f"E{n:02d}_camara_luz_figuras")
        sc.collection.children.link(propia)
        escenas.append(sc)
        return sc, propia

    # E01 · INT. CHUJLLA DE LA MUJER - AMANECER. Despierta con dolor.
    sc, c = nueva(1, [set_chujlla, exterior], mundo=(0.55, 0.35), exposicion=0.6)
    figura(c, "mujer", "acostada", (-0.6, 0.82, 0.12), rot_z=math.pi)
    camara(sc, c, "cam_E01", (1.3, -1.0, 0.55), (-0.6, 0.8, 0.25), lente=22)
    luz(c, "amanecer", "AREA", (0, -3.2, 1.1), 260, mira=(-0.4, 0.6, 0.0), color=(0.8, 0.85, 1.0), tam=1.2)

    # E02 · INT. CASA DEL CURANDERO - DÍA. Ella pierde la cuenta del tiempo.
    sc, c = nueva(2, [set_curandero], mundo=(0.6, 0.6), exposicion=1.6)
    figura(c, "curandero", "sentado", (0.65, 0.25, 0), rot_z=math.pi)
    figura(c, "mujer", "sentada", (-0.65, 0.25, 0))
    camara(sc, c, "cam_E02", (-1.55, -1.25, 0.65), (0.1, 0.35, 0.55), lente=22)
    luz(c, "sol_por_la_puerta", "SUN", (6, 0, 6), 6.0, mira=(0, 0.2, 0), color=(1.0, 0.96, 0.9))
    luz(c, "rebote", "AREA", (2.6, 0, 0.9), 120, mira=(0, 0.2, 0.4), tam=0.8)

    # E03 · INT. CHUJLLA DE LA MUJER - NOCHE. Llaman a la puerta.
    sc, c = nueva(3, [set_chujlla, exterior], mundo=(0.0, 0.0), exposicion=1.2)
    puerta_cerrada(c)
    figura(c, "mujer", "sentada_en_cama", (-0.4, 0.82, 0.12))
    camara(sc, c, "cam_E03", (-1.4, 1.2, 1.05), (0.0, -1.3, 0.7), lente=24)
    luz(c, "mecha_de_sebo", "POINT", (-1.45, -0.35, 1.22), 6, color=(1.0, 0.7, 0.4), radio=0.02)
    luz(c, "brasas", "POINT", (0, -0.1, 0.12), 5, color=(1.0, 0.45, 0.2), radio=0.2)

    # E04 · EXT. SEMENTERAS DEL PUEBLO - DÍA. La sequía.
    sc, c = nueva(4, [set_pueblo], exposicion=0.0)
    cielo_altiplano(sc, c, 28, 20, fuerza=0.45)
    camara(sc, c, "cam_E04", (6, -130, altura(6, -130) + 0.7), (0, 0, altura(0, 0) + 28), lente=26)

    # E05 · EXT. IGLESIA DEL PUEBLO - DÍA. El cura recién llegado; la comunidad lo mira.
    sc, c = nueva(5, [set_pueblo], exposicion=-1.3)
    cielo_altiplano(sc, c, 58, 160)
    figura(c, "cura", "cura", (0, 7.2, altura(0, 7.2)), rot_z=0)
    for k, (x, y) in enumerate([(-3.2, -22), (-1.6, -23.5), (0.4, -22.6), (2.3, -24), (-4.6, -24.8)]):
        figura(c, f"comunario_{k}", "mujer_de_pie" if k % 2 else "hombre_de_pie", (x, y, altura(x, y)),
               rot_z=math.radians(180 + (k - 2) * 6))
    camara(sc, c, "cam_E05", (-3.0, -29.5, altura(-3, -29.5) + 1.55), (0, 7.5, altura(0, 7.5) + 2.2), lente=40)

    # E06 · EXT. PLAZA DEL PUEBLO - TARDE. El yatiri da un culpable.
    sc, c = nueva(6, [set_pueblo], exposicion=0.9)
    cielo_altiplano(sc, c, 10, 185)
    figura(c, "yatiri", "yatiri", (2, -3, altura(2, -3)), rot_z=math.radians(38))
    for k, grados in enumerate(g for g in range(248, 372, 9) if abs(g - 308) > 9):
        a = math.radians(grados)
        x, y = 2 + 6.5 * math.cos(a), -3 + 6.5 * math.sin(a)
        figura(c, f"comunario_{k}", "mujer_de_pie" if k % 3 else "hombre_de_pie", (x, y, altura(x, y)),
               rot_z=math.atan2(-3 - y, 2 - x) + math.pi / 2)
    figura(c, "cura", "cura", (0, 7.2, altura(0, 7.2)))
    camara(sc, c, "cam_E06", (8.8, -11.7, altura(8.8, -11.7) + 1.9), (1.5, -2, altura(1.5, -2) + 1.4), lente=30)

    # E07 · INT. CHUJLLA DE LA MUJER - NOCHE. El linchamiento se oye.
    sc, c = nueva(7, [set_chujlla, exterior], mundo=(0.0, 0.0), exposicion=1.6)
    puerta_cerrada(c)
    figura(c, "mujer", "acurrucada", (-1.15, -0.85, 0), rot_z=math.radians(40))
    camara(sc, c, "cam_E07", (1.3, 1.0, 1.33), (-1.1, -0.85, 0.3), lente=20)
    luz(c, "brasas", "POINT", (0, -0.1, 0.1), 4, color=(1.0, 0.4, 0.15), radio=0.2)

    # E08 · INT. CHUJLLA - AMANECER. Alguien despierta (la misma cámara que E01).
    sc, c = nueva(8, [set_chujlla, exterior], mundo=(0.55, 0.35), exposicion=0.6)
    figura(c, "alguien", "sentada_en_cama", (-0.6, 0.82, 0.12), rot_z=math.pi + math.radians(15))
    camara(sc, c, "cam_E08", (1.3, -1.0, 0.55), (-0.6, 0.8, 0.25), lente=22)
    luz(c, "amanecer", "AREA", (0, -3.2, 1.1), 260, mira=(-0.4, 0.6, 0.0), color=(0.8, 0.85, 1.0), tam=1.2)

    # E09 · INT. CHUJLLA - NOCHE. La campanilla.
    sc, c = nueva(9, [set_chujlla, exterior], mundo=(0.0, 0.0), exposicion=2.0)
    puerta_cerrada(c, medidas=(0.6, 0.06, 1.26))  # holgada: la luna entra por las rendijas
    camara(sc, c, "cam_E09", (-0.25, 0.75, 0.55), (0.0, -1.3, 0.65), lente=32)
    luz(c, "luna", "AREA", (0, -2.2, 0.8), 40, mira=(0, 0, 0.6), color=(0.75, 0.8, 1.0), tam=1.0)

    # E10 · EXT. PUEBLO - MAÑANA. Aparece el cura.
    sc, c = nueva(10, [set_pueblo], exposicion=0.0)
    cielo_altiplano(sc, c, 16, 10)
    figura(c, "cura", "cura", (0, 7.2, altura(0, 7.2)))
    camara(sc, c, "cam_E10", (0, -42, altura(0, -42) + 1.6), (0, 8, altura(0, 8) + 3.2), lente=35)

    return [s for s in escenas if op["escenas"] is None or int(s.name[1:]) in op["escenas"]]


def main():
    op = argumentos()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    escenas = armar(op)
    if op["guardar"]:
        bpy.ops.wm.save_as_mainfile(filepath=str(AQUI / "escenas.blend"), compress=True)
        print(f"Guardado {AQUI / 'escenas.blend'}")
    if not op["render"]:
        return
    INICIOS.mkdir(exist_ok=True)
    for sc in escenas:
        compositor_lineas(sc, sc.name)
        sc.render.filepath = str(INICIOS / f"{sc.name}_valores.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        for f in INICIOS.glob(f"{sc.name}_lineas_*.png"):  # el nodo de archivo añade el cuadro
            f.replace(INICIOS / f"{sc.name}_lineas.png")
        print(f"Render {sc.name}")


main()
