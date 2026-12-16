"""P-006 · Inicios en Blender 4.5 LTS. Uso y perfiles en INFORME.md."""
import argparse
import json
import math
from pathlib import Path
import random
import sys
import time

import addon_utils
import bpy
from mathutils import noise, Vector

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI), str(RAIZ/"storyboard")]
import escenas as base
import espacios
import figuras

FICHAS = {f["codigo"]: f for f in json.loads((RAIZ/"libro/datos/storyboard.json").read_text())}
CODIGOS = ("E01", "E02", "E08")


def configurar(sc, args):
    r, cy = sc.render, sc.cycles
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1600, 1200, 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1
    r.fps, sc.frame_end = 24, 97
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.image_settings.compression = 88
    r.use_stamp = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    cy.seed, cy.use_animated_seed = 6006, False
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces = 4, 3
    cy.volume_bounces = 1
    cy.sample_clamp_indirect = 3
    if args.perfil == "prueba":
        cy.device = "CPU"
        r.threads_mode, r.threads = "FIXED", 2
        cy.samples, cy.use_adaptive_sampling = 12, False
    else:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = args.backend
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == args.backend
        gpu = [d.name for d in prefs.devices if d.use and d.type == args.backend]
        if not gpu:
            raise RuntimeError(f"Se necesita una GPU {args.backend}. Perfil de producción cancelado.")
        print("GPU", gpu, flush=True)
        cy.device = "GPU"
        cy.samples, cy.use_adaptive_sampling = 256, True
        cy.adaptive_threshold, cy.adaptive_min_samples = .012, 32
        cy.max_bounces, cy.diffuse_bounces = 8, 5
        cy.volume_bounces = 2


def camara(sc, codigo):
    f = FICHAS[codigo]
    pos, mira = list(f["camara"]), list(f["mira"])
    if codigo == "E08":
        for p in (pos,mira):
            p[2] += base.altura(*p[:2])
    return base.camara(sc,sc.collection,"Inicio "+codigo,pos,mira,int(f["lente"].split()[0]))


def medir(sc):
    sc.frame_set(1)
    bpy.context.view_layer.update()
    c = sc.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
    r = sc.render
    return (c.matrix_world.copy(), c.data.lens, c.data.sensor_width,
            r.resolution_x, r.resolution_y, r.resolution_percentage,
            r.pixel_aspect_x, r.pixel_aspect_y, c.data.shift_x, c.data.shift_y,
            c.data.sensor_fit, c.data.type)


def originales():
    """Solo construye en memoria. No invoca main, compositor ni guardado de escenas.py."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tomas = base.armar(dict(escenas=[1,2,8], ancho=1600, muestras=1))
    referencia = {}
    for sc in tomas:
        bpy.context.window.scene = sc
        referencia[sc.name] = medir(sc)
    return referencia


def comparar(sc, original):
    nueva = medir(sc)
    a,b = original[0], nueva[0]
    dz = (a.translation-b.translation).length
    eje = Vector((0,0,-1))
    u,v = a.to_3x3()@eje, b.to_3x3()@eje
    ang = math.degrees(math.atan2(u.cross(v).length,u.dot(v)))
    m = max(abs(a[i][j]-b[i][j]) for i in range(4) for j in range(4))
    lente,sensor = [abs(original[i]-nueva[i]) for i in (1,2)]
    aspecto = nueva[3]*nueva[6]/(nueva[4]*nueva[7])
    print(f"{sc.name} Δmatriz={m:.8g} Δlente={lente:g} Δsensor={sensor:g} "
          f"Δcm={100*dz:.7g} Δgrados={ang:.7g} formato={nueva[3:8]} razón={aspecto:.10g}",
          flush=True)
    if (max(m,lente,sensor,ang,dz,abs(aspecto-4/3)) >= 1e-4 or nueva[3:] != original[3:]
            or nueva[3:6] != (1600,1200,100)):
        raise ValueError("Cámara fuera de tolerancia")


def apoyos(sc):
    """Seguir la misma muestra de la suela o de la pelvis durante la pausa."""
    muestras = []
    if sc.name=="E01":
        cama = sc.objects["Manta doblada.002"]
        cara = sc.objects["Rostro"]
        piso = max((cama.matrix_world@v.co).z for v in cama.data.vertices)
        objetos = [cara]
    else:
        piso = 0 if sc.name=="E02" else base.altura(9.5,7.85)
        objetos = [o for o in sc.objects if o.name.startswith("Apoyo ·")]
    for ob in objetos:
        v = min(ob.data.vertices,key=lambda a: (ob.matrix_world@a.co).z)
        p = ob.matrix_world@v.co
        muestras.append((ob,v.index,p))
    if len(muestras) != {"E01":1,"E02":2,"E08":58}[sc.name]:
        raise ValueError("Faltan apoyos")
    deriva = 0
    grafo = bpy.context.evaluated_depsgraph_get()
    for f in range(1,98):
        sc.frame_set(f)
        for ob,i,p in muestras:
            evaluado = ob.evaluated_get(grafo)
            q = evaluado.matrix_world@evaluado.data.vertices[i].co
            deriva = max(deriva,(q-p).length)
    sc.frame_set(1)
    dist = max(abs(p.z-piso) for _,_,p in muestras)
    print(f"{sc.name} apoyos={len(muestras)} cuadros=97 deriva={deriva:.8g} m "
          f"distancia vertical al plano de apoyo={dist:.8g} m",flush=True)
    # La almohada cede. En los demás casos se exige contacto con la cota del suelo.
    if deriva>=1e-4 or dist>(.012 if sc.name=="E01" else .0001):
        raise ValueError("Apoyo fuera de tolerancia")


def construir(codigo,args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    noise.seed_set(1920)
    random.seed(600+int(codigo[1:]))
    sc = bpy.context.scene
    sc.name = codigo
    c = sc.collection
    configurar(sc,args)
    camara(sc,codigo)
    sc.world = bpy.data.worlds.new("Ambiente")
    sc.world.use_nodes = True
    fondo = sc.world.node_tree.nodes["Background"].inputs
    if codigo == "E01":
        fondo["Color"].default_value = (.23,.31,.46,1)
        fondo["Strength"].default_value = .35
        sc.view_settings.exposure = 1.25
        espacios.interior(c,True)
        base.luz(c,"Amanecer","AREA",(0,-3.2,1.1),260,mira=(-.4,.6,0),
                 color=(.65,.8,1),tam=1.2)
        figuras.dormida(c)
    elif codigo == "E02":
        fondo["Color"].default_value = (.58,.67,.76,1)
        fondo["Strength"].default_value = .6
        sc.view_settings.exposure = 1.1
        espacios.interior(c,False)
        base.luz(c,"Sol del este","SUN",(6,0,6),6,mira=(0,-1.27,2.58),
                 color=(1,.88,.71)).data.angle = math.radians(.62)
        base.luz(c,"Rebote de la puerta","AREA",(2.6,0,.9),120,mira=(0,.2,.4),
                 color=(1,.91,.78),tam=.8)
        base.luz(c,"Suelo iluminado","AREA",(.015,-.675,.145),5.5,mira=(.62,.36,.81),
                 color=(1,.764,.56),tam=.65)
        addon_utils.enable("rigify",default_set=True)
        for ella in (True,False):
            figuras.sentada(c,ella,args.detalle)
    else:
        fondo["Color"].default_value = (.015,.031,.062,1)
        fondo["Strength"].default_value = .50
        sc.view_settings.exposure = 2.1
        espacios.plaza(sc)
        figuras.comunidad(c)
    sc.frame_set(1)
    return sc


def insertar_detalle(sc):
    """Estudios de montaje fuera de la comparación B. Conservar la cámara maestra."""
    z = base.altura(9.5,7.85)
    lugar,mira,mm = {
        "E01": ((.372,-.123,.34),(.045,.516,.254),86),
        "E02": ((-.223,-.89,.326),(.073,.04,.145),60),
        "E08": ((9.46,.91,z+.12),(9.112,1.93,z+.111),44),
    }[sc.name]
    cam = base.camara(sc,sc.collection,"Inserto "+sc.name,lugar,mira,mm)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (Vector(lugar)-Vector(mira)).length
    cam.data.dof.aperture_fstop = 4.5
    if sc.name=="E08":
        sc.view_settings.exposure += 1.8


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tomas",default=",".join(CODIGOS))
    parser.add_argument("--perfil",choices=("prueba","produccion"),default="prueba")
    parser.add_argument("--backend",choices=("OPTIX","CUDA","HIP","ONEAPI","METAL"),default="OPTIX")
    parser.add_argument("--verificar",action="store_true",help="Comprobar sin render")
    parser.add_argument("--previa",action="store_true")
    parser.add_argument("--detalle",action="store_true",help="Ensayo aparte de montaje")
    parser.add_argument("--salida",type=Path)
    parser.add_argument("--guardar",type=Path,help="Carpeta externa para .blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    codigos = args.tomas.split(",")
    if not set(codigos)<=set(CODIGOS):
        parser.error("Tomas admitidas E01,E02,E08")
    if args.detalle and (not args.salida or args.salida.resolve().is_relative_to(RAIZ)):
        parser.error("Los detalles necesitan una carpeta --salida externa")
    if (args.previa or args.perfil=="produccion") and not args.salida:
        parser.error("Indicar --salida para separar estas imágenes de la evaluación")
    if args.guardar and args.guardar.resolve().is_relative_to(RAIZ):
        parser.error("Guarda los .blend fuera del repositorio")
    salida = (args.salida or AQUI/"render").resolve()
    if args.salida and salida.is_relative_to(RAIZ):
        parser.error("Se protegen los originales del repositorio")
    referencia = originales()
    for codigo in codigos:
        t = time.monotonic()
        sc = construir(codigo,args)
        comparar(sc,referencia[codigo])
        if args.verificar:
            apoyos(sc)
        if args.detalle:
            insertar_detalle(sc)
        nombre = f"{codigo}_detalle" if args.detalle else codigo
        sc.render.filepath = str(salida/f"{nombre}.png")
        if args.guardar:
            args.guardar.mkdir(exist_ok=True,parents=True)
            bpy.ops.wm.save_as_mainfile(filepath=str(args.guardar.resolve()/f"{nombre}.blend"),compress=True)
        if args.verificar:
            continue
        salida.mkdir(exist_ok=True,parents=True)
        if args.previa:
            sc.render.resolution_percentage = 40
            sc.cycles.samples = 4
        inicio = time.monotonic()
        bpy.ops.render.render(write_still=True)
        print(f"{codigo} {sc.cycles.device} render={time.monotonic()-inicio:.2f}s "
              f"total={time.monotonic()-t:.2f}s",flush=True)


if __name__ == "__main__":
    main()
