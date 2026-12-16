"""La versión tridimensional de «Cuentan»: las tomas que Codex no hizo en P-006.

Se corre con Blender 4.5 LTS, sin interfaz, desde la raíz:

    blender -b --factory-startup -P storyboard/tridimensional/tomas3d.py -- [--tomas E03,E12] [--muestras 16] [--ancho 1600]

E01, E02 y E08 salen de storyboard/aspecto/aspecto.py: son la versión A que eligió el autor
(storyboard/aspecto/resultado.md). Este script hace las otras once, con las piezas de Codex
(espacios.py, figuras.py, materia.py) y las nuevas de piezas.py. Las cámaras son las del libro
técnico (escenas.py); E11 usa la cámara A de E01, para conservar la rima del despertar.

Los cuadros salen en storyboard/tridimensional/render/, a 1600 × 1200.
"""
import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

import addon_utils
import bpy
from mathutils import noise, Vector as V

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI), str(RAIZ/"storyboard")]
import escenas as base  # noqa: E402
import espacios  # noqa: E402
import figuras  # noqa: E402
import piezas  # noqa: E402
from materia import bloque, mate, rocas  # noqa: E402

ASPECTO = json.loads((RAIZ/"storyboard/aspecto/parametros.json").read_text())
ZP = None  # cota de la plaza de Codex, se calcula al construir


def configurar(sc, args):
    configurar_render(sc, args)
    sc.world = bpy.data.worlds.new("Ambiente")
    sc.world.use_nodes = True


def configurar_render(sc, args):
    r, cy = sc.render, sc.cycles
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = args.ancho, args.ancho*3//4, 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    r.image_settings.compression = 88
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    cy.device, cy.samples, cy.use_adaptive_sampling = "CPU", args.muestras, False
    cy.seed = 7007
    cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.volume_bounces = 4, 3, 1
    cy.sample_clamp_indirect = 3
    r.threads_mode = "AUTO"


def mundo(sc, color, fuerza):
    fondo = sc.world.node_tree.nodes["Background"].inputs
    fondo["Color"].default_value = (*color, 1)
    fondo["Strength"].default_value = fuerza


def camara(sc, lugar, mira, lente):
    return base.camara(sc, sc.collection, "Cámara " + sc.name, lugar, mira, lente)


def en_plaza(x, y, h):
    return (x, y, ZP + h)


def sentada(c, ella, lugar, giro, cabeza=None):
    """figuras.sentada() de Codex, llevada a otro lugar. La raíz es el padre de la pelvis."""
    addon_utils.enable("rigify", default_set=True)
    pelvis = figuras.sentada(c, ella)
    raiz = pelvis.parent
    raiz.location, raiz.rotation_euler = lugar, (0, 0, giro)
    return raiz


def de_pie(c, nombre, lugar, giro, variante, **kw):
    r = base.vacio(nombre, c, lugar, giro)
    cab = figuras.en_pie(c, r, variante, **kw)
    return r, cab


# ---------------------------------------------------------------- interiores de la chujlla

def chujlla(c):
    espacios.interior(c, True)


def e03(sc, c):
    """Noche. La mecha y las brasas; la harina en el umbral; ella, de espaldas, mira la puerta."""
    chujlla(c)
    piezas.puerta_tablas(c)
    piezas.harina(c)
    piezas.brasas(c, 5)
    piezas.mecha(c, 6)
    sentada(c, True, (-.73, .82, .125), .34)
    mundo(sc, (0, 0, 0), 0)
    sc.view_settings.exposure = 2.4
    camara(sc, (-1.4, 1.2, 1.05), (0, -1.3, .7), 24)


def e09(sc, c):
    """Noche. Solo las brasas; ella, en el rincón; la puerta cerrada."""
    chujlla(c)
    piezas.puerta_tablas(c)
    piezas.brasas(c, 4)
    sentada(c, True, (-1.12, -.82, 0), 2.21)  # de cara al cuarto, encogida en el rincón
    mundo(sc, (0, 0, 0), 0)
    sc.view_settings.exposure = 3.0
    camara(sc, (1.3, 1.0, 1.33), (-1.1, -.85, .3), 20)


def e11(sc, c):
    """Amanecer. La cámara y la luz A de E01: alguien se incorpora en el camastro."""
    chujlla(c)
    for ob in list(sc.objects):
        if ob.name.startswith(("Jergón", "Manta doblada")):
            bpy.data.objects.remove(ob, do_unlink=True)
    piezas.camastro_vacio(c)
    sentada(c, True, (-.05, .8, .2), -math.pi/2)  # del lado de la almohada, mirando a los pies
    p = ASPECTO["E01"]
    a = base.luz(c, "Amanecer", "AREA", (.18, -2.52, 1.01), p["vatios"], mira=(-.35, .66, .37),
                 color=tuple(p["puerta"]))
    a.data.shape, a.data.size, a.data.size_y = "RECTANGLE", 1.18, 1.76
    mundo(sc, (0, 0, 0), 0)
    sc.view_settings.exposure = p["exposicion"]
    camara(sc, tuple(p["camara"]), tuple(p["mira"]), p["mm"])


def e12(sc, c):
    """Noche. La puerta cerrada, de frente; la luna solo por las rendijas, sobre la harina."""
    chujlla(c)
    piezas.puerta_tablas(c, rendija=.0045)
    piezas.harina(c)
    base.luz(c, "Luna afuera", "AREA", (0, -2.3, .8), 45, mira=(0, 0, .55), color=(.62, .72, 1), tam=1.4)
    base.luz(c, "Luna alta", "SUN", (5, -30, 18), .5, mira=(0, 0, 0), color=(.62, .72, 1))
    mundo(sc, (.004, .006, .012), 1)
    sc.view_settings.exposure = 2.6
    camara(sc, (-.25, .75, .55), (0, -1.3, .65), 32)


def e13b(sc, c):
    """Mañana. Inserto: la harina del umbral con pisadas de perro que entran."""
    chujlla(c)
    piezas.puerta_tablas(c, abierta=True)
    piezas.harina(c, huellas=True)
    base.luz(c, "Mañana", "AREA", (0, -3.2, 1.1), 260, mira=(0, -.6, 0), color=(1, .9, .76), tam=1.2)
    mundo(sc, (0, 0, 0), 0)
    sc.view_settings.exposure = 1.0
    camara(sc, (.35, -.35, .62), (0, -1.08, 0), 35)


def e03a(sc, c):
    """Noche, continuo de E03. Desde el vano, hacia afuera: la pampa con luna y nadie."""
    chujlla(c)
    piezas.puerta_tablas(c, abierta=True)
    piezas.harina(c)
    tierra = mate("Tierra de puna", (.2, .135, .085), 6, .02, .85)
    bloque(c, "Pampa", (0, -150, -.09), (400, 300, .16), tierra)
    espacios.ichu(c, [(random.uniform(-14, 14), random.uniform(-40, -3), 0) for _ in range(140)])
    for k in range(3):
        rocas(c, "Loma", [((-150 + 150*k, -320 - 40*k, -60), (190, 80, 85))],
                                    mate("Loma de noche", (.05, .04, .035)), 3)
    base.luz(c, "Luna", "SUN", (40, -20, 18), 1.0, mira=(0, 0, 0), color=(.62, .72, 1))
    mundo(sc, (.02, .03, .06), .7)
    sc.view_settings.exposure = 1.6
    camara(sc, (0, -.95, 1.1), (0, -30, .9), 20)


def e02b(sc, c):
    """Día, más tarde. La versión A de E02 que eligió el autor, con el sol ya en la pared: la
    misma casa, la misma cámara; solo cambia la dirección del sol (guion, escena 2)."""
    sys.path.append(str(RAIZ/"pruebas/P-006_codex_3d/codex"))
    import tomas as t006
    import luz_aspecto
    opciones = argparse.Namespace(perfil="prueba", backend="OPTIX", detalle=False)
    t006.construir("E02", opciones)
    sc = bpy.context.scene
    configurar_render(sc, ARGS)
    luz_aspecto.camara(sc, ASPECTO["E02"])
    luz_aspecto.iluminar(sc, ASPECTO["E02"])
    sol = sc.objects["Sol del este"]
    sol.rotation_euler = V((-1.9, 1.35, -.12)).to_track_quat("-Z", "Y").to_euler()
    sol.data.color = (1, .78, .55)
    return sc


# ---------------------------------------------------------------- el pueblo

def pueblo_de_escenas(sc, c, elevacion, azimut, fuerza=.35, sol=5.5):
    base.pueblo(c)
    bpy.data.objects.remove(sc.objects["terreno_lejos"], do_unlink=True)
    piezas.terreno_lejano(c)
    piezas.colorear_pueblo()
    base.cielo_altiplano(sc, c, elevacion, azimut, sol=sol, fuerza=fuerza)
    piezas.sol_calido(sc, sol)


def e04(sc, c):
    """Día. Las sementeras partidas hasta el horizonte; el pueblo en el borde."""
    pueblo_de_escenas(sc, c, 28, 20)
    piezas.sementera(c, (6, -123), 14, 15, paso=.022)
    espacios.ichu(c, [(6 + random.uniform(-9, 9), -130 + random.uniform(3, 30), base.altura(6, -120))
                      for _ in range(24)])
    sc.view_settings.exposure = .6
    camara(sc, (6, -130, base.altura(6, -130) + .7), (0, 0, base.altura(0, 0) + 28), 26)


def e10(sc, c):
    """Amanecer. Teleobjetivo hacia la ladera: el poste y la figura colgada, pequeños."""
    pueblo_de_escenas(sc, c, 6, -25, fuerza=.3, sol=7.5)  # amanecer del este-sudeste: roza la ladera
    piezas.sol_calido(sc, 6.0, (.8, .87, 1))  # «Luz rasante, fría» (guion, escena 10)
    base.colgado(c, 10, 230)
    espacios.ichu(c, [(10 + random.uniform(-40, 40), random.uniform(170, 280), 0) for _ in range(260)])
    for ob in sc.objects:
        if ob.name.startswith("Ichu"):
            for v in ob.data.vertices:
                v.co.z += base.altura(v.co.x, v.co.y)
    piezas.colorear_pueblo()
    r, _ = de_pie(c, "Comunaria", (30, 40, base.altura(30, 40)), math.radians(200), 1)
    sc.view_settings.exposure = 1.0
    camara(sc, (40, 12, base.altura(40, 12) + 1.6), (11, 230, base.altura(11, 230) + 6), 85)


def e05(sc, c, con_cura=True):
    """Media mañana. Un comunario en primer término; el cura camina hacia su puerta; la leña.
    Sin cura, es E05b: ya entró y la leña queda sola en el umbral."""
    global ZP
    ZP = piezas.plaza_de_dia(sc, 40, 300)
    de_pie(c, "Comunario", en_plaza(4.4, 1.8, 0), math.atan2(3.6, 3.2) + math.pi/2, 2)  # de espaldas, hacia el cura
    rumbo = math.atan2(7.55 - 5.4, 9.5 - 7.6)
    if con_cura:
        de_pie(c, "Cura", en_plaza(7.6, 5.4, 0), rumbo + math.pi/2, 0, cura=True)
    piezas.atado_de_lena(c, 10.25, 7.2, ZP)
    sc.view_settings.exposure = .4
    camara(sc, en_plaza(2.6, -4.2, 1.6), en_plaza(8.4, 6.8, 1.3), 35)


def e06(sc, c):
    """Tarde. Detrás de la gente: el yatiri, en el hueco del círculo, alza el frasco."""
    global ZP
    ZP = piezas.plaza_de_dia(sc, 10, 185)
    piezas.torre(c, -2.3, 9.9, ZP)
    de_pie(c, "Yatiri", en_plaza(2, -3, 0), .66, 4, portador=1, alzado=True,
           sostiene=piezas.frasco)
    angulos = [g for g in range(244, 376, 8) if abs(g - 308) > 10]
    for k, g in enumerate(angulos):
        a = math.radians(g)
        x, y = 2 + 6.5*math.cos(a) + random.uniform(-.3, .3), -3 + 6.5*math.sin(a) + random.uniform(-.3, .3)
        mira = math.atan2(-3 - y, 2 - x)
        de_pie(c, f"Comunidad {k:02}", en_plaza(x, y, 0), mira + math.pi/2 + random.uniform(-.15, .15), k % 6)
    sc.view_settings.exposure = .9
    camara(sc, en_plaza(8.8, -11.7, 1.9), en_plaza(1.5, -2, 1.4), 30)


def e13(sc, c):
    """Mañana. La puerta de la casa cural, de frente: solo el perro, sentado en el umbral."""
    global ZP
    ZP = piezas.plaza_de_dia(sc, 16, 10)
    piezas.perro(c, en_plaza(9.5, 7.35, 0), -math.pi/2, sentado=True)
    sc.view_settings.exposure = .7
    camara(sc, en_plaza(9.5, -7.0, 1.3), en_plaza(9.5, 7.8, 1.1), 50)


# ---------------------------------------------------------------- el camino

def e07(sc, c, cura=False):
    """Noche. Desde atrás de las piedras: dos escondidos y el perro en el camino; la luna a
    contraluz. Con cura, es E07b: donde estaba el perro, está el cura, mirando a las piedras."""
    piezas.camino_entre_piedras(c)
    sentada(c, True, (.75, -.55, -.22), math.pi + .08)   # agachados: se hunden tras las piedras
    sentada(c, False, (1.45, -.7, -.26), math.pi - .1)
    if cura:
        de_pie(c, "Cura en el camino", (0, 6.0, 0), 0, 0, cura=True)
    else:
        piezas.perro(c, (0, 6.0, 0), math.pi + .35)  # de perfil, la cabeza vuelta a medias hacia las piedras
    base.luz(c, "Luna", "SUN", (0, 60, 20), .45, mira=(0, 0, 0), color=(.6, .7, 1))
    mundo(sc, (.012, .02, .045), .8)
    sc.view_settings.exposure = 1.2
    camara(sc, (1.1, -2.2, 1.15), (-.3, 6.0, .4), 40)


CONSTRUIR = {"E03": e03, "E04": e04, "E05": e05, "E06": e06, "E07": e07, "E09": e09, "E10": e10,
             "E11": e11, "E12": e12, "E13": e13, "E13b": e13b,
             "E02b": e02b, "E03a": e03a, "E05b": lambda sc, c: e05(sc, c, False),
             "E07b": lambda sc, c: e07(sc, c, True)}
CODIGOS = tuple(CONSTRUIR)
ARGS = None


def construir(cod, args):
    global ARGS
    ARGS = args
    bpy.ops.wm.read_factory_settings(use_empty=True)
    noise.seed_set(1920)
    random.seed(700 + int(cod[1:3]))
    sc = bpy.context.scene
    sc.name = cod
    configurar(sc, args)
    sc = CONSTRUIR[cod](sc, sc.collection) or sc  # E02b arma su propia escena
    sc.name = cod
    sc.frame_set(1)
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tomas", default=",".join(CODIGOS))
    ap.add_argument("--muestras", type=int, default=16)
    ap.add_argument("--ancho", type=int, default=1600)
    ap.add_argument("--salida", type=Path, default=AQUI/"render")
    ap.add_argument("--guardar", type=Path, help="Carpeta para los .blend, fuera del repositorio")
    args = ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    args.salida.mkdir(parents=True, exist_ok=True)
    for cod in args.tomas.split(","):
        if cod not in CONSTRUIR:
            ap.error(f"Tomas: {', '.join(CODIGOS)}")
        t = time.monotonic()
        sc = construir(cod, args)
        if args.guardar:
            args.guardar.mkdir(parents=True, exist_ok=True)
            bpy.ops.wm.save_as_mainfile(filepath=str(args.guardar/f"{cod}.blend"), compress=True)
        sc.render.filepath = str(args.salida/f"{cod}.png")
        bpy.ops.render.render(write_still=True)
        print(f"Toma {cod}: {time.monotonic()-t:.1f} s", flush=True)


if __name__ == "__main__":
    main()
