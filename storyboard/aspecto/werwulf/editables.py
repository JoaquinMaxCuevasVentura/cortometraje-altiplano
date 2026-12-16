"""Entrega de composición. Verificar las diecinueve copias al volver a abrirlas."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys
import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from seleccion import AQUI, D, DESTINO, SELECCION


def pixeles(path):
    im = bpy.data.images.load(str(path), check_existing=False)
    im.colorspace_settings.name = 'Non-Color'
    v = np.empty(len(im.pixels), 'f')
    im.pixels.foreach_get(v)
    bpy.data.images.remove(im)
    return np.rint(v*255).astype('i2')


def verificar(f, c, variante, tmp):
    bpy.ops.wm.open_mainfile(filepath=str(f))
    sc = bpy.context.scene
    assert all(n.image.packed_file for n in sc.node_tree.nodes if n.type=='IMAGE')
    if variante=='A':
        sc.node_tree.nodes['A  0   /   W  1'].inputs[0].default_value = 0
        f = tmp/(c+'.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
    salida = tmp/'muestra.png'
    sc.render.filepath = str(salida)
    sc.render.image_settings.compression = 0
    bpy.ops.render.render(write_still=True)
    error = np.max(abs(pixeles(salida)-pixeles(DESTINO/'render'/(c+'.png'))))
    assert error <= (1 if variante=='A' else 0), (c,error)
    if variante=='Tierra-mas':
        sc.node_tree.nodes['Tierra  0   /   Tierra +  1'].inputs[0].default_value = 0
        bpy.ops.render.render(write_still=True)
        assert np.array_equal(pixeles(salida), pixeles(D/'T'/'render'/(c+'.png')))
    print('VERIFICADO', c, variante, error, flush=True)
    return f


archivo = DESTINO/'Cuentan-composicion.zip'
with ZipFile(archivo,'w') as z:
    for c, variante in SELECCION.items():
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp)
            if variante in ('T','Tierra-mas'):
                with ZipFile(D/variante/'Cuentan-Tierra.zip') as entrada:
                    f = Path(entrada.extract('Blender/'+c+'.blend', ruta))
            else:
                f = D/('W2' if variante=='A' else variante)/'blender'/(c+'.blend')
            z.write(verificar(f,c,variante,ruta), 'Blender/'+c+'.blend')
    for f in ('seleccion.json','austera.json','revelado.json','tierra.json','tierra_mas.json'):
        z.write(AQUI/f,f)
with ZipFile(archivo) as z:
    assert z.testzip() is None
    assert len(z.namelist())==24
    print('ARCHIVO',archivo,flush=True)
