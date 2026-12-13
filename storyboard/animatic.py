"""Los cuadros del animatic de «Cuentan»: las tomas con movimiento y los cuadros que faltaban.

Se corre con Blender 4.5 LTS, sin interfaz:

    blender -b -P storyboard/animatic.py -- --toma E01 [--muestras 8] [--ancho 960] [--prueba]

Usa los decorados, las figuras y las cámaras de escenas.py, sin cambiarlos, y agrega
lo que piden el guion y el libro técnico (libro/datos/storyboard.json):

    E01   acercamiento muy lento al costado de la mujer, al final de la toma
    E05   el cura cruza la plaza hasta su puerta; la cámara lo sigue con un paneo
    E08   el cura sale al umbral y se quita el bonete; acercamiento lento; alguien da un paso
    E02b  la misma casa: la luz ya no está en el suelo, está en la pared (cuadro fijo)
    E03a  afuera de la chujlla, de noche: nadie (cuadro fijo)
    E05b  la puerta de la casa cural, con la leña y sin el cura (cuadro fijo)
    E07b  en el camino, donde estaba el perro, está el cura (cuadro fijo)

Las tomas que se mueven se renderizan a pocos cuadros por segundo (8 o 4); el montaje
(storyboard/montaje.py) funde cada cuadro con el siguiente para llegar a 24.
Los cuadros quedan en storyboard/animatic/cuadros/, fuera de git.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import escenas as E  # noqa: E402

CUADROS = AQUI / "animatic" / "cuadros"

# Tiempos en segundos desde el inicio de cada toma (montaje.json usa los mismos).
MOVIMIENTOS = {
    "E01": {"fps": 8, "desde": 28.0, "hasta": 48.0},
    "E05": {"fps": 8, "desde": 4.0, "hasta": 22.0},
    "E08": {"fps": 4, "desde": 8.0, "hasta": 55.0},
}


def argumentos() -> dict:
    resto = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    op = {"toma": None, "muestras": 8, "ancho": 960, "prueba": False, "escenas": None, "guardar": False, "render": True}
    i = 0
    while i < len(resto):
        a = resto[i]
        if a in ("--toma", "--muestras", "--ancho"):
            op[a[2:]] = resto[i + 1] if a == "--toma" else int(resto[i + 1])
            i += 1
        elif a == "--prueba":
            op["prueba"] = True
        i += 1
    return op


def propios(codigo: str):
    """Los objetos de la colección propia de una toma: cámara, luces y figuras."""
    return list(bpy.data.collections[f"{codigo}_camara_luz_figuras"].objects)


def buscar(codigo: str, empieza: str, tipo: str | None = None):
    for ob in propios(codigo):
        if ob.name.startswith(empieza) and (tipo is None or ob.type == tipo):
            return ob
    raise KeyError(f"{codigo}: {empieza}")


def apuntar(ob, mira):
    ob.rotation_euler = (Vector(mira) - ob.location).to_track_quat("-Z", "Y").to_euler()


def clave(ob, cuadro: float, *rutas):
    for r in rutas:
        ob.keyframe_insert(data_path=r, frame=cuadro)


def preparar(sc, fps: int, segundos: float):
    sc.render.fps = fps
    sc.frame_start = 1
    sc.frame_end = 1 + round(segundos * fps)
    sc.render.use_freestyle = False   # el animatic no lleva la pasada de líneas
    sc.render.use_persistent_data = True   # no rearma la escena en cada cuadro
    sc.cycles.max_bounces = 3               # para el animatic alcanza; los cuadros fijos ya tienen 6
    sc.use_nodes = False


# ---------------------------------------------------------------- movimientos

def mover_E01(sc, m):
    """Acercamiento muy lento: la cámara avanza hacia el costado de la mujer hasta que el
    cuadro mide el 72 % del inicial (la marca de la lámina E01)."""
    cam = sc.camera
    c0, mira = Vector((1.3, -1.0, 0.55)), Vector((-0.6, 0.8, 0.25))
    c1 = c0 + (mira - c0) * 0.28
    total = m["hasta"] - m["desde"]
    for t, lugar in ((0, c0), (total, c1)):
        cam.location = lugar
        apuntar(cam, mira)
        clave(cam, 1 + t * m["fps"], "location", "rotation_euler")


def mover_E05(sc, m):
    """El cura cruza la plaza desde donde está el comunario hasta el umbral de la casa
    cural; la cámara, quieta, gira para seguirlo (paneo)."""
    cura = buscar("E05", "cura", "EMPTY")
    cam = sc.camera
    a, b = Vector((5.1, 2.7)), Vector((9.5, 7.55))
    total = m["hasta"] - m["desde"]
    rumbo = math.atan2(b.y - a.y, b.x - a.x)
    pasos = int(total) + 1
    for k in range(pasos + 1):
        t = total * k / pasos
        u = t / total
        u = u * u * (3 - 2 * u)                   # arranca y llega despacio
        p = a.lerp(b, u)
        z = E.altura(p.x, p.y)
        cura.location = (p.x, p.y, z)
        cura.rotation_euler = (0, 0, rumbo if k < pasos else math.pi / 2)
        clave(cura, 1 + t * m["fps"], "location", "rotation_euler")
        adelante = p + (b - a).normalized() * 0.6  # el cuadro deja aire hacia donde camina
        apuntar(cam, (adelante.x, adelante.y, E.altura(adelante.x, adelante.y) + 1.25))
        clave(cam, 1 + t * m["fps"], "rotation_euler")


def mover_E08(sc, m):
    """El cura sale de la casa al umbral, se quita el bonete y lo sostiene con las dos
    manos. La cámara se acerca despacio durante la súplica. Al final, alguien da un paso."""
    f = m["fps"]
    cuadro = lambda t: 1 + (t - m["desde"]) * f
    cura = buscar("E08", "cura", "EMPTY")
    bonete = next(o for o in cura.children if "bonete" in o.name)
    adentro, umbral = Vector((9.5, 9.3)), Vector((9.5, 7.85))
    for t, p in ((m["desde"], adentro), (10.0, adentro), (14.0, umbral)):
        cura.location = (p.x, p.y, E.altura(p.x, p.y))
        clave(cura, cuadro(t), "location")
    for t, lugar in ((20.0, (0, 0, 1.7)), (24.0, (0.26, 0, 1.12))):   # +x local: hacia la gente
        bonete.location = lugar
        clave(bonete, cuadro(t), "location")
    cam = sc.camera
    c0 = Vector((9.5, -4.5, E.altura(9.5, -4.5) + 2.0))
    mira = Vector((9.5, 8.0, E.altura(9.5, 8.0) + 2.0))
    c1 = c0 + (mira - c0) * 0.30
    for t, lugar in ((m["desde"], c0), (14.0, c0), (50.0, c1), (m["hasta"], c1)):
        cam.location = lugar
        apuntar(cam, mira)
        clave(cam, cuadro(t), "location", "rotation_euler")
    # Alguien da un paso: el comunario más cercano al eje de la cámara avanza medio metro.
    gente = [o for o in propios("E08") if o.type == "EMPTY" and o.name.startswith("comunario")]
    uno = min(gente, key=lambda o: abs(o.location.x - 9.5) + 0.1 * abs(o.location.y - 2.3))
    p0 = uno.location.copy()
    hacia = (Vector((9.5, 7.85, p0.z)) - p0).normalized() * 0.5
    for t, p in ((50.0, p0), (52.0, p0 + hacia)):
        uno.location = p
        clave(uno, cuadro(t), "location")


# ---------------------------------------------------------------- cuadros fijos nuevos

def cuadro_E02b(sc):
    """La misma casa, más tarde: el sol, bajo, entra casi horizontal y pega en la pared."""
    sol = buscar("E02", "sol_por_la_puerta")
    sol.location = (6, -4, 1.6)          # bajo y de costado: entra por la puerta y cruza
    apuntar(sol, (0, 1.5, 1.0))          # hasta la pared del fondo, la que se ve


def cuadro_E03a(sc):
    """Desde el umbral, hacia afuera: la pampa con luna, nadie."""
    for ob in propios("E03"):
        if ob.name.startswith(("puerta", "mujer", "harina")):
            ob.hide_render = True
    cam = sc.camera
    cam.location = (0.0, -0.95, 1.1)     # adentro: el vano de la puerta enmarca la pampa
    apuntar(cam, (0.0, -30.0, 0.9))
    cam.data.lens = 20
    luna = E.luz(bpy.data.collections["E03_camara_luz_figuras"], "luna_afuera", "SUN", (40, -20, 18), 1.3,
                 mira=(0, 0, 0), color=(0.72, 0.8, 1.0))
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.06, 0.09, 1)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
    sc.view_settings.exposure = 2.0
    return luna


def cuadro_E05b(sc):
    """La puerta de la casa cural con la leña: el cura ya entró."""
    buscar("E05", "cura", "EMPTY").location = (9.5, 12.5, -5)  # adentro, fuera de cuadro
    cam = sc.camera
    apuntar(cam, (9.6, 7.6, E.altura(9.6, 7.6) + 1.25))


def cuadro_E07b(sc):
    """Donde estaba el perro, el cura: de pie, mirando hacia las piedras."""
    for ob in propios("E07"):
        if ob.name.startswith("perro"):
            ob.hide_render = True
            for hijo in ob.children_recursive:
                hijo.hide_render = True
    E.figura(bpy.data.collections["E07_camara_luz_figuras"], "cura_camino", "cura", (-0.3, 6.0, 0),
             rot_z=math.atan2(-2.2 - 6.0, 1.1 + 0.3))


FIJOS = {"E02b": ("E02", cuadro_E02b), "E03a": ("E03", cuadro_E03a), "E05b": ("E05", cuadro_E05b), "E07b": ("E07", cuadro_E07b)}
MOVER = {"E01": mover_E01, "E05": mover_E05, "E08": mover_E08}


def main():
    op = argumentos()
    toma = op["toma"]
    if toma not in MOVER and toma not in FIJOS:
        raise SystemExit(f"--toma: una de {', '.join([*MOVER, *FIJOS])}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    base = FIJOS[toma][0] if toma in FIJOS else toma
    op["escenas"] = [int(base[1:3])]
    escenas = E.armar(op)
    sc = next(s for s in escenas if s.name == base)
    for otra in list(bpy.data.scenes):
        if otra != sc:
            bpy.data.scenes.remove(otra)
    destino = CUADROS / toma
    destino.mkdir(parents=True, exist_ok=True)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "BW"
    if toma in FIJOS:
        preparar(sc, 24, 0)
        FIJOS[toma][1](sc)
        sc.render.filepath = str(destino / "0001.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print(f"Cuadro {toma}")
        return
    m = MOVIMIENTOS[toma]
    preparar(sc, m["fps"], m["hasta"] - m["desde"])
    MOVER[toma](sc, m)
    if op["prueba"]:
        for cuadro in (sc.frame_start, sc.frame_end):
            sc.frame_set(cuadro)
            sc.render.filepath = str(destino / f"prueba_{cuadro:04d}.png")
            bpy.ops.render.render(write_still=True, scene=sc.name)
        return
    sc.render.filepath = str(destino / "####")
    sc.render.use_overwrite = False   # si se corta, sigue donde quedó
    sc.render.use_placeholder = True
    bpy.ops.render.render(animation=True, scene=sc.name)
    print(f"Toma {toma}: {sc.frame_end} cuadros")


if __name__ == "__main__":  # intermedios.py importa los movimientos sin renderizar
    main()
