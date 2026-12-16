"""Composición independiente de negativos EXR para las diecinueve imágenes de Cuentan."""
from pathlib import Path
import argparse
import json
import sys
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from negativo import DESTINO, AQUI, INICIOS, APOYOS
from nodos import construir, placa


def preparar(codigo, p):
    path = DESTINO / codigo
    datos = json.loads(path.with_suffix('.json').read_text())
    familia, = [f for f in p['familias'].values() if codigo in f['tomas']]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = codigo
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 1
    sc.render.fps = 24
    sc.frame_end = 256
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 2
    sc.render.resolution_x = datos['ancho']
    sc.render.resolution_y = datos['alto']
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = datos['vista']
    sc.view_settings.look = datos['aspecto']
    sc.view_settings.exposure = datos['exposicion']
    sc.view_settings.gamma = datos['gamma']
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.use_nodes = sc.render.use_compositing = True
    sc.node_tree.nodes.clear()
    im = bpy.data.images.load(str(path.with_suffix('.exr')))
    assert tuple(im.size) == (datos['ancho'], datos['alto'])
    im.pack()
    lamina = placa(*im.size, p['semilla'])
    etapas = construir(sc, im, p, familia, lamina)
    sc.frame_set(1)
    return sc, etapas


def guardar(sc, destino):
    destino.mkdir(exist_ok=True, parents=True)
    sc.render.filepath = '//copias/'+sc.name+'_'
    area = max(bpy.context.screen.areas, key=lambda a:a.width*a.height)
    area.type = 'NODE_EDITOR'
    area.ui_type = 'CompositorNodeTree'
    with bpy.context.temp_override(area=area, region=next(i for i in area.regions if i.type == 'WINDOW')):
        bpy.ops.node.view_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(destino / (sc.name+'.blend')), compress=True)


def imprimir(sc, etapas, salida, controles):
    salida.mkdir(exist_ok=True, parents=True)
    sc.render.filepath = str(salida/(sc.name+'.png'))
    for nombre in controles:
        node = sc.node_tree.nodes.new('CompositorNodeOutputFile')
        node.base_path = str(salida / nombre)
        node.file_slots[0].path = sc.name + '_'
        node.format.file_format = 'PNG'
        node.format.color_mode = 'RGB'
        sc.node_tree.links.new(etapas[nombre], node.inputs[0])
    bpy.ops.render.render(write_still=True)
    assert Path(sc.render.filepath).is_file()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tomas', nargs='*')
    ap.add_argument('--parametros', type=Path, default=AQUI/'revelado.json')
    ap.add_argument('--guardar', action='store_true')
    ap.add_argument('--controles', default='A,Gris,GB')
    ap.add_argument('--salida', type=Path)
    args = ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    p = json.loads(args.parametros.read_text())
    destino = (args.salida or DESTINO.parent/p['version']).resolve()
    for codigo in args.tomas or INICIOS+APOYOS:
        assert codigo in INICIOS+APOYOS
        sc, etapas = preparar(codigo, p)
        if args.guardar:
            guardar(sc, destino/'blender')
        imprimir(sc, etapas, destino/'render', filter(bool,args.controles.split(',')))
        print('COPIA', codigo, flush=True)


if __name__ == '__main__':
    main()
