"""Plastilina local y lana. Sin UV, extensiones ni expresiones de Python en el .blend."""
import json
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

AQUI = Path(__file__).resolve().parent
W = AQUI.parent / 'werwulf'
sys.path.insert(0, str(W))
from nodos import construir, placa


def escalonar(datos):
    if datos.animation_data and datos.animation_data.action:
        for curva in datos.animation_data.action.fcurves:
            for k in curva.keyframe_points:
                k.interpolation = 'CONSTANT'


def huellas(mat, poses, cera):
    """El anillo de la yema permanece en sitio. Solo varía una impresión superficial."""
    t = mat.node_tree
    bs = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    p = bs.inputs
    if cera:
        p['Subsurface Weight'].default_value = .092
        p['Subsurface Scale'].default_value = .0021
        p['Roughness'].default_value = .62
        p['Specular IOR Level'].default_value = .255
    else:
        p['Sheen Weight'].default_value = .21
        p['Sheen Roughness'].default_value = .73

    def nodo(tipo, titulo, x, y):
        n = t.nodes.new('ShaderNode'+tipo)
        n.label, n.location = titulo, (bs.location.x+x, bs.location.y+y)
        return n

    def unir(a, b):
        t.links.new(a,b)

    tex = nodo('TexCoord','La huella viaja con la pieza',-1350,-670)
    vec = tex.outputs['Generated']
    grumo = nodo('TexNoise','Presión de la esteca',-1090,-1000)
    grumo.noise_dimensions = '4D'
    unir(vec, grumo.inputs[0])
    grumo.inputs['Scale'].default_value = 12 if cera else 57
    grumo.inputs['Detail'].default_value = 2.5
    rng = random.Random(1920+sum(map(ord,mat.name)))
    for f in poses:
        w = grumo.inputs['W']
        w.default_value = .44 + rng.uniform(-.075,.075)
        w.keyframe_insert(data_path='default_value',frame=f)
    escalonar(t)
    normal = p['Normal'].links[0].from_socket if p['Normal'].is_linked else None

    def relieve(x,titulo,altura,fuerza,distancia,base):
        b = nodo('Bump',titulo,x,-680)
        b.inputs['Distance'].default_value = distancia
        b.inputs['Strength'].default_value = fuerza
        unir(altura,b.inputs['Height'])
        if base is not None:
            unir(base,b.inputs['Normal'])
        return b.outputs['Normal']

    if cera:
        # Una célula alargada por impresión, con crestas partidas donde acaba la yema.
        escala = nodo('VectorMath','Compresión oblicua',-1090,-650)
        escala.operation = 'MULTIPLY'
        escala.inputs[1].default_value = (3.4,4.6,2.8)
        unir(vec,escala.inputs[0])
        yema = nodo('TexVoronoi','Centros de las yemas',-875,-645)
        yema.voronoi_dimensions = '3D'
        yema.inputs['Scale'].default_value = 1
        unir(escala.outputs[0],yema.inputs[0])
        anillos = nodo('ValToRGB','Crestas discontinuas',-650,-655)
        cr = anillos.color_ramp
        cr.elements[0].color=(.45,.45,.45,1)
        cr.elements[1].color=(.45,.45,.45,1)
        cr.interpolation='EASE'
        for i in range(13):
            nivel = .45 + (-1)**i*.44*(1-i/14)
            cr.elements.new(.053+i*.033).color=(nivel,nivel,nivel,1)
        unir(yema.outputs['Distance'],anillos.inputs[0])
        normal = relieve(-357,'Impresión',anillos.outputs[0],.34,.00058,normal)
    normal = relieve(-150,'Hundimientos' if cera else 'Fibra corta',grumo.outputs[0],
                     .38 if cera else .18, .0013 if cera else .0007, normal)
    unir(normal,p['Normal'])


def materiales(sc, poses):
    usados = {mat for o in sc.objects if not o.hide_render and o.type=='MESH'
              for mat in o.data.materials if mat and mat.use_nodes}
    for m in usados:
        nombre = m.name.split('.')[0]
        cera = nombre.startswith(('Piel ','Fieltro ','Bonete','Objeto oscuro'))
        if cera or nombre.startswith(('Frazada','Hilo ','Granate','Ribete','Paño ',
                                      'Lana oscura','Tierra de sombra','Sotana')):
            if any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes):
                huellas(m,poses,cera)


def foco(cam, distancia, apertura):
    dof = cam.data.dof
    dof.use_dof = True
    dof.focus_distance = distancia
    dof.aperture_fstop = apertura
    dof.aperture_blades = 8


def fotografia(sc, codigo, ancho):
    r = sc.render
    r.use_motion_blur = False
    r.resolution_x,r.resolution_y,r.resolution_percentage = ancho,ancho*3//4,100
    r.fps,r.fps_base = 24,1
    r.use_persistent_data = True
    r.image_settings.file_format,r.image_settings.color_mode = 'PNG','RGB'
    r.image_settings.compression = 12
    sc.cycles.use_animated_seed = False
    sc.use_nodes = r.use_compositing = True
    sc.node_tree.nodes.clear()
    nodo = sc.node_tree.nodes.new('CompositorNodeRLayers')
    if codigo=='E01': # Selección A
        sc.node_tree.links.new(nodo.outputs[0],sc.node_tree.nodes.new('CompositorNodeComposite').inputs[0])
        return
    p = json.loads((W/('revelado.json' if codigo=='E13b' else 'austera.json')).read_text())
    familia, = [f for f in p['familias'].values() if codigo in f['tomas']]
    etapas=construir(sc,nodo.outputs[0],p,familia,placa(ancho,r.resolution_y,p['semilla']))
    if codigo=="E13b":
        from tierra import incorporar
        clave=next(k for k,v in p["familias"].items() if v==familia)
        incorporar(sc,etapas,json.loads((W/"tierra_mas.json").read_text())[clave])


if __name__=='__main__':
    (AQUI.parent/'privado'/'gesto').mkdir(parents=True,exist_ok=True)
    for cod in sys.argv[sys.argv.index('--')+1:]:
        base=AQUI.parent/'privado'/'continuidad'/'revision'/'blender'
        bpy.ops.wm.open_mainfile(filepath=str(base/(cod+'.blend')))
        sc=bpy.context.scene
        sc.frame_set(1)
        if cod=='E13b':
            cam=sc.camera
            eje=cam.matrix_world.to_quaternion() @ V((0,0,-1))
            d=-cam.location.z/eje.z
            foco(cam,d,3.5)
        else:
            nombre='Cabeza · ella' if cod=='E01' else 'Cabeza · cura'
            d=(sc.objects[nombre].matrix_world.translation-sc.camera.location).length
            foco(sc.camera,d,1.15 if cod=='E01' else .85)
            materiales(sc,range(1,49,3))
        print('FOCO',cod,d,flush=True)
        fotografia(sc,cod,768)
        sc.cycles.samples=9
        sc.render.filepath=str(AQUI.parent/'privado'/'gesto'/(cod+'.png'))
        bpy.ops.render.render(write_still=True)
