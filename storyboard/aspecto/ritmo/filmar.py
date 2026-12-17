"""Blender 4.5. Fotogramas de trabajo y escenas con las poses en tiempo real."""
import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

D = Path(__file__).resolve().parent
A = D.parent
P = A/'privado'
sys.path[:0] = [str(D), str(A/'werwulf'), str(A/'gesto'), str(A/'continuidad')]
sys.dont_write_bytecode = True


def leer(ruta):
    return json.loads(ruta.read_text(encoding='utf8'))


hoja = leer(A.parent/'montaje.json')
FPS = hoja['fps']
TOMAS = {t['codigo']:t for t in hoja['tomas'] if t['codigo'].startswith('E')}


def foto(t):
    return 1 + round(t*FPS)


def curva(a, b, n):
    """Reservar los extremos. Muestrear la acción, no el tiempo muerto."""
    for i in range(n+1):
        x = i/n
        yield a+(b-a)*x, x*x*(3-2*x)


class Rodaje:
    def __init__(self, codigo):
        self.codigo = codigo
        self.sc = bpy.context.scene
        self.o = self.sc.objects
        self.c = self.sc.camera
        self.base = self.c.location.copy(), self.c.rotation_euler.copy(), self.c.data.lens
        self.poses = {1}
        self.sc.timeline_markers.clear()
        self.sc.frame_start = 1
        self.sc.frame_end = FPS*TOMAS[codigo]['duracion']
        self.sc.render.fps = FPS
        self.sc.render.fps_base = 1
        self.sc.render.use_motion_blur = False
        self.sc.frame_set(1)

    def k(self, ob, t, **valores):
        if isinstance(ob, str):
            ob = self.o[ob]
        f = foto(t)
        assert 1 <= f <= self.sc.frame_end
        for canal, v in valores.items():
            setattr(ob, canal, v)
            ob.keyframe_insert(data_path=canal, frame=f)
        self.poses.add(f)

    def marca(self, t, nombre):
        self.sc.timeline_markers.new(nombre, frame=foto(t))

    def completo(self, t):
        p, r, l = self.base
        self.k(self.c, t, location=p, rotation_euler=r)
        self.k(self.c.data, t, lens=l)

    def plano(self, t, p, blanco, lente, nombre):
        self.marca(t, nombre)
        self.k(self.c, t, location=p, rotation_euler=(V(blanco)-V(p)).to_track_quat('-Z','Y').to_euler())
        self.k(self.c.data, t, lens=lente)

    def luz(self, nombre, puntos):
        l = self.o[nombre].data
        e = l.energy
        for t, x in puntos:
            self.k(l, t, energy=e*x)

    def grupo(self, nombre, origen, objetos):
        pivote = bpy.data.objects.new(nombre, None)
        self.sc.collection.objects.link(pivote)
        pivote.location = origen
        bpy.context.view_layer.update()
        for o in objetos:
            w = o.matrix_world.copy()
            o.parent = pivote
            o.matrix_world = w
        return pivote

    def ver(self, ob, t, visible):
        for obj in [ob, *ob.children_recursive]:
            if obj.type in ('MESH','LIGHT','CURVE'):
                self.k(obj,t,hide_render=not visible,hide_viewport=not visible)


def color(r):
    # Usar los nodos de la selección con entrada viva y sin dos granos superpuestos.
    from nodos import placa, construir
    from tierra import incorporar
    d = A/'werwulf'
    version = leer(d/'seleccion.json')[r.codigo]
    if version == 'A':
        return
    p = leer(d/('austera.json' if version=='W1' else 'revelado.json'))
    familia, = [k for k,v in p['familias'].items() if r.codigo in v['tomas']]
    sc = r.sc
    sc.use_nodes = sc.render.use_compositing = True
    sc.node_tree.nodes.clear()
    fuente = sc.node_tree.nodes.new('CompositorNodeRLayers')
    lamina = placa(sc.render.resolution_x,sc.render.resolution_y,p['semilla'])
    p['grano'] = 0.
    etapas = construir(sc,fuente.outputs['Image'],p,p['familias'][familia],lamina)
    if version in ('T','Tierra-mas'):
        incorporar(sc,etapas,leer(d/('tierra.json' if version=='T' else 'tierra_mas.json'))[familia])
    sc.node_tree.nodes['08 · Grano'].mute = True


def rodar(cod, args):
    import actuaciones
    archivo = P/'continuidad/revision/blender'/(cod+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(archivo),load_ui=False,use_scripts=False)
    r = Rodaje(cod)
    if bpy.app.version[:2]!=(4,5):
        raise RuntimeError('La prueba requiere Blender 4.5 LTS')
    sc = r.sc
    getattr(actuaciones, cod)(r)
    for accion in bpy.data.actions:
        # En 4.5 el objeto y los datos de cámara pueden compartir acción,
        # pero ocupan ranuras distintas. action.fcurves solo expone la primera.
        for capa in accion.layers:
            for tramo in capa.strips:
                for canales in tramo.channelbags:
                    for fc in canales.fcurves:
                        for pt in fc.keyframe_points:
                            pt.interpolation = 'CONSTANT'
    sc.render.resolution_x = args.ancho
    sc.render.resolution_y = args.ancho*3//4
    sc.render.resolution_percentage = 100
    sc.render.engine = 'CYCLES'
    sc.render.use_persistent_data = True
    sc.cycles.device = args.dispositivo
    sc.cycles.samples = args.muestras
    sc.cycles.use_animated_seed = sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = True
    sc.cycles.denoising_prefilter = 'FAST' if args.muestras < 8 else 'ACCURATE'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    sc.render.filepath = '//poses/'+cod+'/'
    color(r)
    sc.frame_set(1)
    salida = args.salida/cod
    salida.mkdir(parents=True,exist_ok=True)
    datos = dict(cuadros=sc.frame_end, poses=sorted(r.poses),
                 marcas={m.name:m.frame for m in sc.timeline_markers})
    (salida/'reloj.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2),encoding='utf8')
    print('POSES',cod,len(r.poses),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(salida/(cod+'.blend')),compress=True)
    for f in sorted(r.poses):
        if args.solo_claves or (args.prueba and f!=1 and f not in datos['marcas'].values()):
            continue
        sc.frame_set(f)
        sc.render.filepath = str(salida/f'{f:04}.png')
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('escenas',nargs='+',choices=[k for k in TOMAS if k!='E02'])
    ap.add_argument('--salida',type=Path,default=P/'ritmo')
    ap.add_argument('--ancho',type=int,default=320)
    ap.add_argument('--muestras',type=int,default=2)
    ap.add_argument('--dispositivo',choices=['CPU','GPU'],default='CPU')
    ap.add_argument('--prueba',action='store_true')
    ap.add_argument('--solo-claves',action='store_true')
    op = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    op.salida = op.salida.resolve()
    assert op.ancho%8==0 and op.muestras>0
    # El módulo de actuación comparte las constantes de este fichero.
    sys.modules['filmar'] = sys.modules[__name__]
    for codigo in op.escenas:
        rodar(codigo,op)
