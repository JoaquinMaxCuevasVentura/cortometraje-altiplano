"""Superficies y mallas en metros. Materiales creados en memoria para cada toma.

Copia de pruebas/P-006_codex_3d/codex/materia.py (Codex, commit b550823)."""
from math import cos, sin, tau
from random import uniform as U

import bmesh
import bpy
from mathutils import Vector as V

import escenas as base


def tono(rgb, k):
    return tuple(c * k for c in rgb)


def mate(nombre, rgb, escala=0, relieve=0.003, contraste=0.65, fibra=False):
    """Dos escalas de erosión. El color varía al nivel de la pieza y el grano."""
    if nombre in bpy.data.materials:
        return bpy.data.materials[nombre]
    m = base.material(nombre, 0, 0.89)
    n, enlazar = m.node_tree.nodes, m.node_tree.links.new
    bs = n["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    m.diffuse_color = (*rgb, 1)
    bs.inputs["Specular IOR Level"].default_value = 0.15
    if fibra:
        bs.inputs["Sheen Weight"].default_value = 0.23
        bs.inputs["Sheen Tint"].default_value = (*tono(rgb, 1.6), 1)
    if escala:
        pos = n.new("ShaderNodeTexCoord").outputs["Object"]
        macro, micro = [n.new("ShaderNodeTexNoise") for _ in range(2)]
        for nodo, s, detalle in ((macro, escala, 5), (micro, escala*13, 2)):
            enlazar(pos, nodo.inputs["Vector"])
            nodo.inputs["Scale"].default_value = s
            nodo.inputs["Detail"].default_value = detalle
            nodo.inputs["Roughness"].default_value = 0.71
        mezcla = n.new("ShaderNodeMixRGB")
        mezcla.inputs[0].default_value = 0.31
        enlazar(macro.outputs[0], mezcla.inputs[1])
        enlazar(micro.outputs[0], mezcla.inputs[2])
        r = n.new("ShaderNodeValToRGB")
        for i, x in enumerate((-1, 1)):
            stop = r.color_ramp.elements[i]
            stop.position = 0.50 + 0.18*x
            stop.color = (*tono(rgb, 1 + contraste*x), 1)
        enlazar(mezcla.outputs[0], r.inputs[0])
        enlazar(r.outputs[0], bs.inputs["Base Color"])
        bump = n.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.68
        bump.inputs["Distance"].default_value = relieve
        enlazar(mezcla.outputs[0], bump.inputs["Height"])
        enlazar(bump.outputs[0], bs.inputs["Normal"])
    return m


def lana(nombre, rgb):
    return mate(nombre, rgb, 26, 0.0016, 0.56, True)


def malla(c, nombre, vs, fs, mat, padre=None, suave=True, sub=0, espesor=0):
    datos = bpy.data.meshes.new(nombre)
    datos.from_pydata(vs, [], fs)
    datos.materials.append(mat)
    if suave:
        datos.polygons.foreach_set("use_smooth", [True]*len(fs))
    ob = bpy.data.objects.new(nombre, datos)
    c.objects.link(ob)
    ob.parent = padre
    if sub:
        mo = ob.modifiers.new("Continuidad", "SUBSURF")
        mo.levels = mo.render_levels = sub
    if espesor:
        mo = ob.modifiers.new("Dobladillo", "SOLIDIFY")
        mo.thickness = espesor
        mo.offset = 0
    return ob


def paño(c, nombre, filas, mat, padre=None, cerrado=False, tapas=False, **opts):
    """Retícula de trama continua. El primer índice recorre la altura."""
    h, w = len(filas), len(filas[0])
    caras = []
    for j in range(h-1):
        for i in range(w if cerrado else w-1):
            a, b = j*w+i, j*w+(i+1)%w
            caras.append((a, b, b+w, a+w))
    if tapas:
        caras.extend([tuple(reversed(range(w))), tuple(range((h-1)*w, h*w))])
    return malla(c, nombre, [v for fila in filas for v in fila], caras, mat, padre, **opts)


def perfil(c, nombre, cortes, mat, padre=None, n=32, forma=None, tapas=True, **opts):
    """Cortes horizontales de abajo arriba, (z, semiejes, desplazamiento opcional)."""
    filas = []
    for j, (z, rx, ry, *xy) in enumerate(cortes):
        cx, cy = xy or (0, 0)
        fila = []
        for i in range(n):
            a = tau*i/n
            x, y = rx*sin(a), -ry*cos(a)
            x, y, zz = forma(a, j, x, y, z) if forma else (x, y, z)
            fila.append((x+cx, y+cy, zz))
        filas.append(fila)
    return paño(c, nombre, filas, mat, padre, cerrado=True, tapas=tapas, **opts)


def hebras(c, nombre, caminos, mat, padre=None, caras=6, sub=0):
    """Reúne todos los recorridos (puntos, radios) de un material en una malla."""
    vs, fs = [], []
    circulo = [(cos(tau*i/caras), sin(tau*i/caras)) for i in range(caras)]
    for camino, radios in caminos:
        puntos = list(map(V, camino))
        normal = None
        for j, p in enumerate(puntos):
            eje = (puntos[min(j+1, len(puntos)-1)]-puntos[max(j-1, 0)]).normalized()
            if normal is None:
                normal = eje.orthogonal()
            normal = (normal - eje * eje.dot(normal)).normalized()
            otro = eje.cross(normal)
            r = radios[j] if isinstance(radios, (tuple, list)) else radios
            k = len(vs)
            vs.extend(p + r*(a*normal+b*otro) for a, b in circulo)
            if j:
                for i in range(caras):
                    a, b = k+i, k+(i+1)%caras
                    fs.append((a-caras, b-caras, b, a))
            else:
                fs.append(tuple(reversed(range(k, k+caras))))
        fs.append(tuple(range(k, k+caras)))
    return malla(c, nombre, vs, fs, mat, padre, sub=sub)


def tubo(c, nombre, camino, radios, mat, padre=None, **opts):
    return hebras(c, nombre, [(camino, radios)], mat, padre, **opts)


def bloque(c, nombre, p, dims, mat, radio=.018, padre=None):
    ob = base.caja(nombre, c, p, dims, mat, padre=padre)
    mo = ob.modifiers.new("Canto gastado", "BEVEL")
    mo.width, mo.segments = min(radio, min(dims)*.45), 3
    mo.harden_normals = True
    return ob


def rocas(c, nombre, piezas, mat, nivel=2, padre=None):
    bm = bmesh.new()
    for (x, y, z), (a, b, d) in piezas:
        vs = bmesh.ops.create_icosphere(bm, subdivisions=nivel, radius=1.)["verts"]
        ang = U(-.32, .32)
        for v in vs:
            def borde(t):
                return (1 if t > 0 else -1)*abs(t)**.73 * U(.87, 1.09)
            u, w, h = map(borde, v.co)
            v.co = (x + a*(u*cos(ang)-w*sin(ang)), y + b*(u*sin(ang)+w*cos(ang)), z+d*h)
    return base.objeto(nombre, bm, c, mat, padre, liso=nivel > 1)


def polvo(c, centro, dims, densidad):
    m = bpy.data.materials.new("Aire · polvo en suspensión")
    m.use_nodes = True
    nodos = m.node_tree.nodes
    nodos.remove(nodos["Principled BSDF"])
    vol = nodos.new("ShaderNodeVolumeScatter")
    vol.inputs["Density"].default_value = densidad
    vol.inputs["Anisotropy"].default_value = .32
    m.node_tree.links.new(vol.outputs[0], nodos["Material Output"].inputs["Volume"])
    base.caja("Suspensión", c, centro, dims, m)


def claves(ob, ruta, tiempos):
    for f, v in tiempos:
        setattr(ob, ruta, v)
        ob.keyframe_insert(data_path=ruta, frame=f)
