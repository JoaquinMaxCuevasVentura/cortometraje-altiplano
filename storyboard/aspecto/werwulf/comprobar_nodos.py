"""Abre los .blend empacados y prueba el paso directo y los ocho grupos."""
import bpy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import numpy as np

AQUI = Path(__file__).resolve().parent
D = AQUI.parent/'privado'/'werwulf'/json.loads((AQUI/'revelado.json').read_text())['version']


def leer(f):
    im = bpy.data.images.load(str(f), check_existing=False)
    im.colorspace_settings.name = 'Non-Color'
    v = np.empty(len(im.pixels), 'f')
    im.pixels.foreach_get(v)
    bpy.data.images.remove(im)
    return np.rint(v.reshape((-1,4))[:,:3]*255).astype('i2')


def probar(c, tmp):
    bpy.ops.wm.open_mainfile(filepath=str(D/'blender'/(c+'.blend')))
    sc = bpy.context.scene
    salida = tmp/'control.png'
    sc.render.filepath = str(salida)
    sc.render.image_settings.compression = 0
    sc.frame_set(1)
    arbol = sc.node_tree
    assert all(n.image.packed_file for n in arbol.nodes if n.type=='IMAGE')
    def copia():
        bpy.ops.render.render(write_still=True)
        return leer(salida)
    referencia = leer(D/'render'/(c+'.png'))
    assert np.array_equal(copia(),referencia)
    llave = arbol.nodes['A  0   /   W  1'].inputs[0]
    llave.default_value = 0
    assert np.array_equal(copia(),leer(D/'render'/'A'/(c+'_0001.png')))
    llave.default_value = 1
    for i in range(1,9):
        nodo, = [n for n in arbol.nodes if n.name.startswith(f'{i:02} ·')]
        nodo.mute = True
        error = abs(copia()-referencia)
        print('ETAPA',c,nodo.name, float(error.mean()), int(error.max()),flush=True)
        assert error.max()>0
        nodo.mute = False
    assert np.array_equal(copia(), referencia)
    print('CONFORME',c,flush=True)


with TemporaryDirectory() as carpeta:
    for codigo in ('E01','E02','E08'):
        probar(codigo, Path(carpeta))
