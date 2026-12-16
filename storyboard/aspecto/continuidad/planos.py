"""Continuación de cámara y luz de los inicios. Blender 4.5 LTS."""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

AQUI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI),str(AQUI.parent)]
import aspecto
import tomas
from tomas import base, figuras, espacios
import interiores

ELEGIDAS = json.loads((AQUI.parent/"parametros.json").read_text())
PLAN = json.loads((AQUI/"tomas.json").read_text())


def firma(sc):
    sc.frame_set(1)
    bpy.context.view_layer.update()
    c = sc.camera
    a = sc.objects["Amanecer"]
    return [v for objeto in (c,a) for fila in objeto.matrix_world for v in fila]+[
        c.data.lens,c.data.sensor_width,c.data.shift_x,c.data.shift_y,
        sc.view_settings.exposure,sc.render.resolution_x,sc.render.resolution_y,
        sc.render.resolution_percentage,a.data.energy,a.data.size,a.data.size_y,*a.data.color]


def configurar(sc,cod,p):
    sc.name = cod
    sc.camera.name = "Inicio "+cod
    sc.camera.data.lens = p["mm"]
    sc.camera.location = p["camara"]
    sc.camera.rotation_euler = (Vector(p["mira"])-Vector(p["camara"])).to_track_quat("-Z","Y").to_euler()
    sc.view_settings.exposure = p["ev"]
    sc.frame_set(1)


def inicio(cod,args):
    p = json.loads(json.dumps(PLAN.get(cod)))
    if cod in ("E01","E02","E08"):
        sc = aspecto.construir(cod,args,ELEGIDAS)
    elif cod in ("E11","E03","E09","E12","E13b"):
        sc = aspecto.construir("E01",args,ELEGIDAS)
        if cod=="E11":
            antes = firma(sc)
            interiores.cuarto(sc,cod,p)
            sc.name,sc.camera.name = cod,"Inicio E11"
            error = max(abs(a-b) for a,b in zip(antes,firma(sc)))
            print("E01–E11 · desviación máxima",error,flush=True)
            assert error < .0001
        else:
            configurar(sc,cod,p)
            interiores.cuarto(sc,cod,p)
    else:
        import exteriores
        sc = exteriores.escena(cod,args,p)
        configurar(sc,cod,p)
    if cod in ("E01","E02","E11","E03","E09","E12"):
        import uso
        uso.interior(sc,cod)
    elif cod!="E13b":
        import intemperie
        intemperie.revisar(sc,cod)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    assert not sc.use_nodes and not sc.render.use_compositing
    assert not sc.view_layers[0].aovs
    assert sc.render.resolution_x*3==sc.render.resolution_y*4
    print(cod,sc.camera.data.lens,"mm",sc.camera.location[:],
          [(o.name,round(o.data.energy,2)) for o in sc.objects if o.type=="LIGHT" and not o.hide_render],flush=True)
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tomas",default=",".join(["E01","E02","E08",*PLAN]))
    ap.add_argument("--ancho",type=int,default=1280)
    ap.add_argument("--muestras",type=int,default=10)
    ap.add_argument("--salida",type=Path,default=AQUI/"render")
    ap.add_argument("--guardar",type=Path)
    ap.add_argument("--solo-escenas",action="store_true")
    ap.add_argument("--perfil",choices=("prueba","produccion"),default="prueba")
    ap.add_argument("--backend",default="OPTIX")
    ap.set_defaults(detalle=False,fase="camara")
    args = ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if bpy.app.version[:2]!=(4,5) or args.ancho%4 or args.ancho<128 or args.muestras<1:
        ap.error("Usar Blender 4.5, ancho múltiplo de cuatro y al menos una muestra")
    if args.solo_escenas and not args.guardar:
        ap.error("Falta --guardar")
    args.salida = aspecto.destino(args.salida)
    args.guardar = aspecto.destino(args.guardar)
    for cod in args.tomas.split(","):
        if cod not in PLAN and cod not in ("E01","E02","E08"):
            ap.error("Toma fuera de la continuación")
        t = time.monotonic()
        sc = inicio(cod,args)
        if args.guardar:
            sc.render.filepath = "//render/"+cod+"_"
            bpy.ops.wm.save_as_mainfile(filepath=str(args.guardar/(cod+".blend")),compress=True)
        if not args.solo_escenas:
            sc.render.filepath = str(args.salida/(cod+"_A_luz.png"))
            bpy.ops.render.render(write_still=True)
        print("LISTA",cod,round(time.monotonic()-t,2),flush=True)


if __name__=="__main__":
    main()
