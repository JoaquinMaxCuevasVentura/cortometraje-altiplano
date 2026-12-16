"""Cuadros de escucha de los cortes de animatic.py. No se añaden segundos."""
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from planos import AQUI,base,espacios
from exteriores import fondo,gente
from materia import bloque,mate,paño
from intemperie import cerrar
from mathutils import noise


def apuntar(objeto,p):
    objeto.rotation_euler=(Vector(p)-objeto.location).to_track_quat("-Z","Y").to_euler()


def ocultar(raiz):
    for o in [raiz,*raiz.children_recursive]:
        o.hide_render=True


def apoyo(nombre):
    cod=nombre[:3]
    raiz=AQUI.parent/"privado"
    carpeta=raiz/"continuidad"/"revision"
    bpy.ops.wm.open_mainfile(filepath=str(carpeta/"blender"/(cod+".blend")))
    random.seed(1920)
    sc=bpy.context.scene
    sc.frame_set(1)
    c=sc.collection
    if nombre=="E07b":
        ocultar(sc.objects["Perro"])
        gente(c,"Cura en el camino",-.3,6,.003,sc.camera.location,3,True)
    elif nombre=="E08previa":
        cura=sc.objects["Cura"]
        ocultar(cura)
        cerrar(sc)
    elif nombre=="E02b":
        sol=sc.objects["Sol del este"]
        sol.location=(6,-4,1.6)
        apuntar(sol,(0,1.5,1))
    elif nombre=="E05b":
        ocultar(sc.objects["Cura"])
        cerrar(sc)
        apuntar(sc.camera,(9.6,7.6,sc.objects["Cura"].location.z+1.25))
    elif nombre=="E03a":
        for o in sc.objects:
            if o.name.startswith(("Tabla","Tranca","Tirador","Fibra abierta")):
                o.hide_render=True
        sc.camera.location=(0,-.95,1.1)
        apuntar(sc.camera,(0,-30,.9))
        sc.camera.data.lens=20
        base.luz(c,"Luna de la pampa","SUN",(40,-20,18),.78,mira=(0,0,0),color=(.286,.52,1))
        cielo=sc.world.node_tree.nodes["Background"]
        cielo.inputs["Color"].default_value=(.048,.072,.12,1)
        cielo.inputs["Strength"].default_value=.5
        sc.view_settings.exposure=.61
        bloque(c,"Pampa",(0,-38,-.115),(90,72,.22),espacios.materiales()[0])
        filas=[]
        noise.seed_set(1920)
        for j in range(193):
            u=j*.225
            y=-1.36-u
            x=.006*u*u-.064*u+.143*noise.noise((u*.54,3,1))
            filas.append([(x+a*(.68+.144*noise.noise((y*3,a*8,2))),y,
                           .002-.01*a*a+random.uniform(-.003,.003)) for a in (-1,-.71,0,.71,1)])
        paño(c,"Senda vacía",filas,mate("Tierra apisonada",(.399,.266,.156),5,.019))
        espacios.cascajo(c,0,-5,2.7,3.4,-.002,306,True)
        espacios.ichu(c,[(random.choice((-1,1))*random.uniform(1.2,12),random.uniform(-26,-2.5),0)
                         for _ in range(110)])
        fondo(c,0,True)
    else:
        raise ValueError(nombre)
    sc.render.resolution_x,sc.render.resolution_y=832,624
    sc.cycles.samples=5
    sc.render.filepath=str(carpeta/"render"/(nombre+"_A_luz.png"))
    (carpeta/"render").mkdir(exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print("APOYO",nombre,flush=True)


for nombre in sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ("E07b","E08previa","E03a","E02b","E05b"):
    apoyo(nombre)
