"""Los cuadros de entre medio: donde, dentro de una toma, cambia una pose o una forma.

Se corre con Blender 4.5 LTS, sin interfaz:

    blender -b -P storyboard/intermedios.py -- [--cuadros E01_t34,E03_t11] [--muestras 32] [--ancho 1600]

Sin --cuadros, los hace todos. Cada cuadro se llama como su toma y el segundo de la toma
en que pasa (los tiempos de storyboard/montaje.json): E02_t27 es la toma E02 en el
segundo 27. Los cuatro cuadros fijos del animatic (E02b, E03a, E05b, E07b) conservan
su nombre.

Usa los decorados, las cámaras y las luces de escenas.py y los movimientos de
animatic.py, sin cambiarlos. Solo agrega lo que pide el guion: la manta apartada, el
brazo que frota la piedra, la puerta abierta. Las figuras siguen siendo maniquíes: la
ropa de 1920 está por documentar (D-010, F 3), y el ente no se muestra (D-009, C).

Cada cuadro sale en storyboard/intermedios/, como los inicios: <cuadro>_valores.png
(los grises) y <cuadro>_lineas.png (las líneas sobre blanco).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import escenas as E  # noqa: E402
import animatic as A  # noqa: E402

INTERMEDIOS = AQUI / "intermedios"


def coleccion(codigo: str):
    return bpy.data.collections[f"{codigo}_camara_luz_figuras"]


def ocultar(ob):
    ob.hide_render = True
    for hijo in ob.children_recursive:
        hijo.hide_render = True


def en(codigo: str, t: float):
    """El cuadro de una toma con movimiento, en el segundo t de la toma."""
    def poner(sc):
        m = A.MOVIMIENTOS[codigo]
        A.MOVER[codigo](sc, m)
        sc.frame_set(round(1 + (t - m["desde"]) * m["fps"]))
    return poner


# ---------------------------------------------------------------- las poses

def E01_t34(sc):
    """«Se lleva la mano al vientre. Aparta la manta.» y «Lo mira.» La cámara, a mitad
    del acercamiento."""
    c, r = coleccion("E01"), A.buscar("E01", "mujer", "EMPTY")
    A.buscar("E01", "mujer_bulto").hide_render = True
    manta, ropa, piel = E.material("manta", 0.42), E.material("ropa", 0.38), E.material("piel", 0.55)
    # Coordenadas de la figura: la cabeza hacia -x; la cámara ve el lado +y.
    E.esfera("mujer_torso", c, (-0.36, 0, 0.17), 0.5, ropa, r, escala=(0.8, 0.4, 0.22))
    E.esfera("mujer_manta_abajo", c, (0.42, 0, 0.19), 0.5, manta, r, escala=(0.84, 0.5, 0.3))
    E.cilindro_entre("mujer_manta_borde", c, (0.02, -0.27, 0.23), (0.02, 0.27, 0.23), 0.07, manta, r)
    E.cilindro_entre("mujer_brazo", c, (-0.6, 0.2, 0.21), (-0.16, 0.07, 0.3), 0.042, ropa, r)
    E.esfera("mujer_mano", c, (-0.13, 0.06, 0.3), 0.045, piel, r)
    en("E01", 34)(sc)


def E02_t27(sc):
    """«Toma el tokoro y lo frota contra la piedra.» El curandero se inclina; la mano,
    sobre la piedra. La forma del tokoro no se conoce: queda la de escenas.py."""
    c, r = coleccion("E02"), A.buscar("E02", "curandero", "EMPTY")
    A.buscar("E02", "curandero_torso").rotation_euler.y = math.radians(22)   # +x: hacia la mujer
    A.buscar("E02", "curandero_cabeza").location = (0.14, 0, 0.84)
    E.cilindro_entre("curandero_brazo", c, (0.06, 0.15, 0.7), (0.5, 0.03, 0.15), 0.045, E.material("ropa", 0.38), r)
    E.esfera("curandero_mano", c, (0.52, 0.03, 0.14), 0.045, E.material("piel", 0.55), r)


def _sin_la_mujer_de_la_cama():
    ocultar(A.buscar("E03", "mujer", "EMPTY"))


def E03_t11(sc):
    """«La mujer esparce harina de quinua en el umbral, pareja.» De rodillas junto a la
    puerta; la harina, a medio tender."""
    c = coleccion("E03")
    _sin_la_mujer_de_la_cama()
    harina = A.buscar("E03", "harina")
    harina.scale.x = 0.6
    harina.location.x = -0.14
    # Entre el brasero y la harina no cabe una figura: se arrodilla a un lado del vano.
    r = E.figura(c, "mujer_rodillas", "sentada", (0.42, -0.72, 0))
    E.cilindro_entre("mujer_rodillas_brazo", c, (0.35, -0.82, 0.72), (0.08, -1.02, 0.08), 0.042, E.material("ropa", 0.38))
    E.esfera("mujer_rodillas_mano", c, (0.07, -1.03, 0.06), 0.045, E.material("piel", 0.55))
    return r


def E03_t45(sc):
    """«Ella se levanta. Abre.» La puerta, abierta hacia afuera (no barre la harina); la
    luna de E03a entra por el vano."""
    c = coleccion("E03")
    _sin_la_mujer_de_la_cama()
    A.buscar("E03", "puerta").hide_render = True
    giro = math.radians(-80)                           # la bisagra, en la jamba izquierda
    E.caja("puerta_abierta", c, (-0.32 + 0.32 * math.cos(giro), -1.3 + 0.32 * math.sin(giro), 0.66),
           (0.64, 0.06, 1.3), E.material("madera", 0.28), rot_z=giro)
    E.figura(c, "mujer_en_la_puerta", "mujer_de_pie", (0.66, -0.74, 0))   # junto al vano, sin pisar la harina
    E.luz(c, "luna_afuera", "SUN", (40, -20, 18), 1.3, mira=(0, 0, 0), color=(0.72, 0.8, 1.0))


def E03_t69(sc):
    """«Ella cierra. Se queda de espaldas a la puerta.» y «La mecha de sebo se inclina.»
    De pie, sin pisar la harina; la llama, torcida."""
    c = coleccion("E03")
    _sin_la_mujer_de_la_cama()
    E.figura(c, "mujer_de_espaldas", "mujer_de_pie", (0.66, -0.74, 0))
    llama = E.esfera("llama_inclinada", c, (-1.5, -0.32, 1.2), 0.03, E.material_luz("llama", 25), escala=(0.45, 0.45, 1.4))
    llama.rotation_euler.x = math.radians(35)
    A.buscar("E03", "mecha_de_sebo", "LIGHT").location.y += 0.04


def E07_t60(sc):
    """«Una de las personas cierra los ojos. La otra le aprieta el brazo para que no se
    duerma.» Una cabeza se inclina; un brazo cruza de una figura a la otra."""
    c = coleccion("E07")
    A.buscar("E07", "escondido_1_cabeza").location = (0.13, 0, 0.58)   # la cabeza, vencida
    E.cilindro_entre("brazo_que_aprieta", c, (1.33, -0.64, 0.68), (1.0, -0.52, 0.63), 0.045, E.material("ropa", 0.38))
    E.esfera("mano_que_aprieta", c, (0.98, -0.51, 0.63), 0.05, E.material("piel", 0.55))


CUADROS = {
    "E01_t34": ("E01", E01_t34),
    "E02_t27": ("E02", E02_t27),
    "E02b": ("E02", A.cuadro_E02b),
    "E03_t11": ("E03", E03_t11),
    "E03_t45": ("E03", E03_t45),
    "E03a": ("E03", A.cuadro_E03a),
    "E03_t69": ("E03", E03_t69),
    "E05_t5": ("E05", en("E05", 5)),
    "E05b": ("E05", A.cuadro_E05b),
    "E07_t60": ("E07", E07_t60),
    "E07b": ("E07", A.cuadro_E07b),
    "E08_t8": ("E08", en("E08", 8)),
    "E08_t24": ("E08", en("E08", 24)),
    "E08_t52": ("E08", en("E08", 52)),
}


def argumentos() -> dict:
    resto = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    op = {"cuadros": list(CUADROS), "muestras": 32, "ancho": 1600}
    for a, v in zip(resto, resto[1:]):
        if a == "--cuadros":
            op["cuadros"] = v.split(",")
        elif a in ("--muestras", "--ancho"):
            op[a[2:]] = int(v)
    desconocidos = [c for c in op["cuadros"] if c not in CUADROS]
    if desconocidos:
        raise SystemExit(f"--cuadros: no conozco {', '.join(desconocidos)}; son {', '.join(CUADROS)}")
    return op


def main():
    op = argumentos()
    INTERMEDIOS.mkdir(exist_ok=True)
    E.INICIOS = INTERMEDIOS   # el nodo de las líneas escribe aquí
    for codigo in op["cuadros"]:
        base, poner = CUADROS[codigo]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        escenas = E.armar({"escenas": [int(base[1:3])], "muestras": op["muestras"], "ancho": op["ancho"]})
        sc = next(s for s in escenas if s.name == base)
        for otra in list(bpy.data.scenes):
            if otra != sc:
                bpy.data.scenes.remove(otra)
        poner(sc)
        E.compositor_lineas(sc, codigo)
        sc.render.filepath = str(INTERMEDIOS / f"{codigo}_valores.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        for f in INTERMEDIOS.glob(f"{codigo}_lineas_*.png"):   # el nodo de archivo añade el número de cuadro
            f.replace(INTERMEDIOS / f"{codigo}_lineas.png")
        print(f"Intermedio {codigo}", flush=True)


if __name__ == "__main__":
    main()
