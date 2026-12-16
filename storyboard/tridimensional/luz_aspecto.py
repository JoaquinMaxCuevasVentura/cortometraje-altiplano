"""Puesta en escena y pases que no alteran la iluminación.

Copia de storyboard/aspecto/luz.py (Codex, commit 492df52): la cámara y la luz A que eligió
el autor. Solo cambia la importación: usa escenas.py en lugar de tomas.py de P-006."""
from math import radians
import bpy
from mathutils import Vector
import escenas as base
import materia


def camara(sc, p):
    cod = sc.name
    lugar, mira = Vector(p["camara"]), Vector(p["mira"])
    if cod == "E08":
        for v in lugar, mira:
            v.z += base.altura(v.x, v.y)
    cam = sc.camera
    cam.data.lens = p["mm"]
    cam.location = lugar
    cam.rotation_euler = (mira - lugar).to_track_quat("-Z", "Y").to_euler()
    sc.view_settings.exposure = p["exposicion"]
    bpy.context.view_layer.update()
    assert (cam.matrix_world.translation - lugar).length < .0001
    assert (cam.matrix_world.to_quaternion() @ Vector((0,0,-1)) -
            (mira - lugar).normalized()).length < .0001
    print(cod, "sensor", cam.data.sensor_width, "mm", cam.data.lens,
          "desde", lugar, "hacia", mira, flush=True)


def cielo(sc):
    # El fondo solo lo ve la cámara. No manda radiación al recinto ni a la plaza.
    t = sc.world.node_tree
    visible = t.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"]
    sol = t.nodes["Background"]
    if sc.name == "E01":
        sol.inputs["Strength"].default_value = 0
    elif sc.name == "E02":
        sol.inputs["Color"].default_value = (.29, .53, .85, 1)
        sol.inputs["Strength"].default_value = 1.14
    else:
        sol.inputs["Color"].default_value = (.017, .044, .145, 1)
        for ob in sc.objects:
            if ob.name.startswith(("Filo", "Estrellas")):
                ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False
                ob.visible_volume_scatter = ob.visible_transmission = False
    mezcla = t.nodes.new("ShaderNodeMixShader")
    t.links.new(visible, mezcla.inputs[0])
    t.links.new(sol.outputs[0], mezcla.inputs[2])
    t.links.new(mezcla.outputs[0], t.nodes.get("World Output").inputs[0])


def iluminar(sc, p):
    cielo(sc)
    c = sc.collection
    if sc.name == "E01":
        a = sc.objects["Amanecer"]
        a.location = (.18, -2.52, 1.01)
        a.rotation_euler = (Vector((-.35,.66,.37)) - a.location).to_track_quat("-Z","Y").to_euler()
        a.data.shape, a.data.size, a.data.size_y = "RECTANGLE", 1.18, 1.76
    elif sc.name == "E02":
        # Quita el atajo de P-006. El único rebote será el de Cycles.
        bpy.data.objects.remove(sc.objects["Suelo iluminado"], do_unlink=True)
        sol = sc.objects["Sol del este"].data
        sol.color, sol.energy = p["sol"], p["irradiancia"]
        sc.objects["Sol del este"].rotation_euler = Vector(p["rayo"]).to_track_quat("-Z","Y").to_euler()
        a = sc.objects["Rebote de la puerta"]
        a.name = "Cielo por el este"
        a.data.shape, a.data.size, a.data.size_y = "RECTANGLE", 1.25, 1.7
        a.location = (2.54, -.27, 1.03)
        a.rotation_euler = (Vector((.2,.27,.6))-a.location).to_track_quat("-Z","Y").to_euler()
    else:
        luna = sc.objects["Luna"].data
        luna.energy, luna.color, luna.angle = p["irradiancia"], p["luna"], radians(.42)
        a = sc.objects["Vela"]
        # La puntual corresponde a la mecha en el interior, detrás de la figura.
        x,y,z = a.location
        materia.tubo(c, "Sebo", [(x,y,z-.22),(x,y,z-.03)], [.022,.018],
                     materia.mate("Sebo", (.52,.35,.17)))
        materia.tubo(c, "Mecha", [(x,y,z-.035),(x,y,z)], [.002,.002],
                     materia.mate("Mecha", (.01,.01,.01)))
        base.esfera("Ascua de la vela", c, (x,y,z), .009,
                          base.material_luz("Mecha viva",8,tuple(p["vela"])),
                          escala=(1,1,2.8))
        materia.bloque(c, "Repisa de sebo", (x,9.93,z-.245),(.25,.89,.05),
                       bpy.data.materials["Vigas"])
        for ob in sc.objects:
            if ob.type == "LIGHT" and ob.name.startswith("Antorcha"):
                ob.data.color = p["antorcha"]
    a.data.energy = p["vatios"]
    a.data.color = p["vela" if sc.name == "E08" else "puerta"]
    fuentes = [o for o in sc.objects if o.type == "LIGHT"]
    print("Fuentes",[(o.name, o.data.type, round(o.data.energy,3)) for o in fuentes],flush=True)
    assert len(fuentes) == {"E01":1, "E02":2, "E08":8}[sc.name]


def pigmento(sc):
    """Dos AOV RGB. Se pinta una vez en el objeto y se lee solo en composición."""
    for nombre in ("Cera", "Zonas"):
        aov = sc.view_layers[0].aovs.add()
        aov.name, aov.type = nombre, "COLOR"
    for m in bpy.data.materials:
        if not m.use_nodes or not m.users or m.name.startswith("Aire"):
            continue
        n = m.name
        piel = n.startswith(("Piel","Labios","Párpados"))
        cuerpo = piel or n.startswith(("Cabello","Canas","Hilo","Frazada","Granate",
                   "Lana","Orla","Ribete","Tierra de sombra","Paño","Banda","Sotana",
                   "Fieltro","Pantalón","Bonete","Lienzo","Cuero"))
        brasa = n.startswith(("Fuego","Chispas","Hogar lejano","Leña lejana","Mecha viva"))
        eje = (7,32,45) if n in ("Tierra","Laja","Basalto") else (
               (38,32,5) if not cuerpo else (18,6,48))
        nodos, conectar = m.node_tree.nodes, m.node_tree.links.new

        def nodo(tipo, x, y, etiqueta):
            o = nodos.new("ShaderNode"+tipo)
            o.label, o.location = etiqueta, (x,y)
            return o

        def pase(nombre, y):
            o = nodo("OutputAOV", 840, y, nombre)
            o.aov_name = nombre
            return o.inputs["Color"]

        z = pase("Zonas",-850)
        z.default_value = (float(cuerpo),float(piel),float(n=="Laja" or brasa),1)
        pos = nodo("TexCoord",-340,-1230,"Fijo en la pieza")
        v = nodo("VectorMath",-110,-1230,"Sentido del frotado")
        v.operation = "MULTIPLY"
        v.inputs[1].default_value = eje
        conectar(pos.outputs["Object"],v.inputs[0])
        canales = nodo("CombineColor",610,-1180,"Barra · relieve · presión")
        for j, (s, r, d) in enumerate(((1,.57,.68),(4,.72,.37),(.29,.53,1.4))):
            ruido = nodo("TexNoise",180,-950-410*j,("Cera","Diente local","Presión")[j])
            ruido.inputs["Scale"].default_value = s
            ruido.inputs["Detail"].default_value = 3
            ruido.inputs["Roughness"].default_value = r
            ruido.inputs["Distortion"].default_value = d
            conectar(v.outputs[0], ruido.inputs["Vector"])
            conectar(ruido.outputs["Fac"],canales.inputs[j])
        conectar(canales.outputs[0],pase("Cera",-1200))
