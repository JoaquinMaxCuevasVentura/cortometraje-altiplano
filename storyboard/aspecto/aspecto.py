"""Cámara y luz en Blender 4.5 LTS. La serie de tres estados queda archivada. Desde la raíz, ver resultado.md."""
import argparse
import json
from pathlib import Path
import struct
import sys
import time
import bpy

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI), str(RAIZ/"pruebas/P-006_codex_3d/codex")]
import tomas
import luz


def construir(cod,args,p):
    sc = tomas.construir(cod, args)
    if sc.node_tree:
        sc.node_tree.nodes.clear()  # Eliminar el halo heredado de la plaza en esta copia.
    sc.use_nodes = False
    sc.render.use_compositing = False
    sc.render.resolution_x, sc.render.resolution_y = args.ancho, args.ancho*3//4
    sc.cycles.samples = args.muestras
    luz.camara(sc,p[cod])
    luz.iluminar(sc,p[cod])
    if args.fase in ("todo", "luz", "componer"):
        luz.pigmento(sc)  # Solo para reconstruir la serie histórica.
    return sc


def procesar(cod,args,p):
    inicio = time.monotonic()
    cache = args.cache / (cod+".exr") if args.cache else None
    if args.fase=="componer":
        with cache.open("rb") as f:
            cabecera = f.read(16384)
        marca = b"dataWindow\x00box2i\x00"
        if marca not in cabecera or (b"Inicio "+cod.encode()) not in cabecera:
            raise ValueError("Falta el negativo de la cámara indicada")
        x,y,x1,y1 = struct.unpack_from("<4i",cabecera,cabecera.index(marca)+len(marca)+4)
        if (x1-x+1,y1-y+1)!=(args.ancho,args.ancho*3//4):
            raise ValueError("Resolución distinta en el negativo")
    if args.fase=="componer" and not args.guardar:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.name = cod
        tomas.configurar(sc,args)
        sc.render.resolution_x,sc.render.resolution_y = args.ancho,args.ancho*3//4
        sc.view_settings.exposure = p[cod]["exposicion"]
        tomas.camara(sc,cod)  # Blender requiere una cámara incluso si solo se compone.
    else:
        sc = construir(cod,args,p)
    r = sc.render
    if args.fase in ("camara", "escena"):
        # A sale directamente de Cycles, con los materiales y la exposición elegidos.
        if args.guardar:
            r.filepath = "//render/"+cod+"_A_luz_"
            bpy.ops.wm.save_as_mainfile(filepath=str(args.guardar/(cod+".blend")),compress=True)
        if args.fase == "camara":
            r.filepath = str(args.salida/(cod+"_A_luz.png"))
            bpy.ops.render.render(write_still=True)
    elif args.fase == "luz":
        r.image_settings.file_format = "OPEN_EXR_MULTILAYER"
        r.image_settings.color_depth = "16"
        r.image_settings.exr_codec = "ZIP"
        r.filepath = str(cache)
        bpy.ops.render.render(write_still=True)
    else:
        import capas
        capas.ejecutar(sc,args,p,cache)
    print(cod, args.fase, f"{time.monotonic()-inicio:.2f} s",flush=True)


def destino(path):
    if path is None:
        return None
    path = path.resolve()
    if path.is_relative_to(RAIZ) and not path.is_relative_to(AQUI):
        raise ValueError("Directorio fuera de storyboard/aspecto")
    path.mkdir(exist_ok=True, parents=True)
    return path


def main():
    if bpy.app.version[:2] != (4,5):
        raise RuntimeError("Usar Blender 4.5 LTS")
    ap = argparse.ArgumentParser()
    ap.add_argument("--tomas", default="E01,E02,E08")
    ap.add_argument("--ancho", default=1280,type=int)
    ap.add_argument("--muestras", type=int, default=16)
    ap.add_argument("--fase",choices=("camara","escena","luz","componer","todo"), default="camara",
                    help="camara genera A, escena guarda el editable. luz, componer y todo reproducen el archivo")
    ap.add_argument("--cache",type=Path)
    ap.add_argument("--salida",type=Path)
    ap.add_argument("--guardar",type=Path)
    ap.add_argument("--apagar",default="",help="grano,halo,vineta,inestabilidad")
    ap.add_argument("--parametros",type=Path,default=AQUI/"parametros.json")
    ap.add_argument("--perfil",choices=("prueba","produccion"),default="prueba")
    ap.add_argument("--backend",default="OPTIX",choices=("OPTIX","CUDA","HIP","ONEAPI","METAL"))
    ap.set_defaults(detalle=False)
    args = ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if args.ancho%4 or args.ancho<128 or args.muestras<1:
        ap.error("Ancho múltiplo de 4 y al menos una muestra")
    if args.fase=="escena" and not args.guardar:
        ap.error("Indica --guardar para las escenas editables")
    if args.apagar and args.fase not in ("componer","todo"):
        ap.error("--apagar solo se usa en la serie histórica")
    if args.salida is None and args.fase not in ("escena","luz"):
        args.salida = AQUI/"privado"/"camara" if args.fase=="camara" else AQUI/"render"
    if args.fase in ("luz","componer") and not args.cache:
        ap.error("Se requiere --cache para separar las etapas")
    for campo in ("cache","guardar","salida"):
        setattr(args,campo,destino(getattr(args,campo)))
    p=json.loads(args.parametros.read_text())
    args.apagar = set(filter(None,args.apagar.split(",")))
    if args.apagar - {"grano","halo","vineta","inestabilidad"}:
        ap.error("Efecto desconocido")
    for cod in args.tomas.split(","):
        if cod not in tomas.CODIGOS:
            ap.error("Solo E01, E02 y E08")
        procesar(cod,args,p)

if __name__ == "__main__":
    main()
