"""Comprobaciones de salida, de los .blend y de los interruptores. No escribe en los originales."""
from pathlib import Path
import argparse
import json
import sys
import tempfile
from mathutils import Vector,noise
import bpy
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(AQUI))
import aspecto


def leer(archivo):
    im = bpy.data.images.load(str(archivo),check_existing=False)
    try:
        w,h = im.size
        assert w*3==h*4 and w>0
        im.colorspace_settings.name = 'Non-Color'
        pixels = np.empty(w*h*4,dtype=np.float32)
        im.pixels.foreach_get(pixels)
        return np.rint(pixels.reshape(h,w,4)[:,:,:3]*255).astype(np.int16)
    finally:
        bpy.data.images.remove(im)


def auditar(cod, ruta, p, archivo):
    bpy.ops.wm.open_mainfile(filepath=str(ruta/(cod+".blend")))
    sc = bpy.context.scene
    assert sc.name==cod
    sc.frame_set(1)
    cam = sc.camera
    lugar,mira = Vector(p["camara"]),Vector(p["mira"])
    if cod=="E08":
        noise.seed_set(1920)
        for v in lugar,mira:
            v.z+=aspecto.tomas.base.altura(v.x,v.y)
    assert abs(cam.data.lens-p["mm"])<1e-4 and cam.data.sensor_width==36
    assert (cam.matrix_world.translation-lugar).length<1e-4
    assert (cam.matrix_world.to_quaternion() @ Vector((0,0,-1))-(mira-lugar).normalized()).length<1e-4
    luces = [o for o in sc.objects if o.type=="LIGHT"]
    assert len(luces)=={"E01":1,"E02":2,"E08":8}[cod]
    assert abs(sc.view_settings.exposure-p["exposicion"])<1e-4
    if not archivo:
        assert not sc.use_nodes and not sc.render.use_compositing
        assert not sc.node_tree or not sc.node_tree.nodes
        assert not sc.view_layers[0].aovs
        assert not any(i.packed_file for i in bpy.data.images)
        assert not any(n.type=="OUTPUT_AOV" for m in bpy.data.materials if m.node_tree
                       for n in m.node_tree.nodes)
        print(cod,"A · cámara, luz y exposición verificadas, sin composición ni pases de pastel",flush=True)
        return
    assert set(a.name for a in sc.view_layers[0].aovs)=={"Zonas","Cera"}
    assert sum(1 for n in sc.node_tree.nodes if n.type=="GROUP" and not n.mute)==6
    assert len([i for i in bpy.data.images if i.packed_file])==4
    assert [n for n in sc.node_tree.nodes if n.type=="R_LAYERS"]
    assert not [n for n in sc.node_tree.nodes if n.type=="IMAGE"]
    n = sc.node_tree.nodes["04 · inestabilidad"].node_tree.nodes["Arrastre subpíxel"]
    pasos=[]
    for f in (1,2,3,4,5):
        sc.frame_set(f)
        pasos.append(tuple(round(i.default_value,5) for i in n.inputs[1:3]))
    print(cod,"desplazamiento en px",pasos,flush=True)
    assert len(set(pasos))==5 and max(abs(x) for par in pasos for x in par)<1
    print(cod,"editable, cámara, focos, texturas y pases verificados",flush=True)


def interruptores(cod,carpeta,cache,p,render):
    """Cada salida B se compara con todas las operaciones encendidas sobre el mismo EXR."""
    import capas
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name=cod
    args=argparse.Namespace(perfil="prueba",salida=carpeta,apagar=set())
    aspecto.tomas.configurar(sc,args)
    sc.render.resolution_x, sc.render.resolution_y = 1280,960
    sc.view_settings.exposure = p[cod]["exposicion"]
    aspecto.tomas.camara(sc,cod)
    out = capas.componer(sc,args,p,cache/(cod+".exr"))
    t=sc.node_tree
    # Evitar recalcular C en cada cambio. B conserva todas sus entradas.
    t.nodes["06 · Pastel "+cod].mute=True
    t.nodes.remove(out)
    out = t.nodes.new("CompositorNodeOutputFile")
    out.base_path = str(carpeta)
    out.format.file_format,out.format.color_mode,out.format.color_depth = "PNG","RGB","8"
    out.file_slots[0].path="B_"
    t.links.new(t.nodes["05 · grano"].outputs[0],out.inputs[0])
    sc.frame_set(1)
    def version():
        bpy.ops.render.render()
        return leer(carpeta/"B_0001.png")
    completa=version()
    assert np.array_equal(completa,leer(render/(cod+"_B_color.png"))), "B no reproducible"
    for nombre in ("02 · halo","03 · vineta","04 · inestabilidad","05 · grano"):
        n=t.nodes[nombre]
        n.mute=True
        dif=np.abs(completa-version())
        n.mute=False
        print(cod,nombre,"píxeles que cambiaron",int((dif.max(axis=2)>0).sum()),
              "máx.",int(dif.max()),flush=True)
        assert dif.max()>0, nombre


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--render",type=Path,default=AQUI/"render")
    ap.add_argument("--editables",type=Path)
    ap.add_argument("--cache",type=Path)
    ap.add_argument("--archivo",action="store_true",help="Comprobar también B y C de la serie histórica")
    ap.add_argument("--tomas",default="E01,E02,E08")
    args=ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if args.cache and not args.archivo:
        ap.error("Usa --archivo para verificar los interruptores de la serie histórica")
    p=json.loads((AQUI/"parametros.json").read_text())
    for cod in args.tomas.split(","):
        assert cod in aspecto.tomas.CODIGOS
        if args.editables:
            auditar(cod,args.editables.resolve(),p[cod],args.archivo)
        if args.cache:
            with tempfile.TemporaryDirectory() as carpeta:
                interruptores(cod,Path(carpeta),args.cache.resolve(),p,args.render.resolve())
        imagenes=[]
        tipos = ("A_luz","B_color","C_pastel") if args.archivo else ("A_luz",)
        for tipo in tipos:
            ruta=args.render.resolve()/f"{cod}_{tipo}.png"
            imagen=leer(ruta)
            assert imagen.shape==(960,1280,3) and ruta.stat().st_size<=3000000
            assert np.std(imagen)>5
            imagenes.append(imagen)
        if not args.archivo:
            print(cod,"A · PNG 1280 × 960 verificado",flush=True)
            continue
        a,b,c=imagenes
        for par,x,y in (("A/B",a,b),("B/C",b,c)):
            delta=np.abs(x-y).mean()
            print(cod,par,"diferencia media RGB en 255",round(float(delta),3),flush=True)
            assert delta>0


if __name__=="__main__":
    main()
