"""Versión sin red de la mesa de comparación. Solo transcodifica las vistas para transporte."""
from pathlib import Path
import base64
import io
import json
from PIL import Image
from seleccion import SELECCION, DESTINO

AQUI = Path(__file__).resolve().parent
D = AQUI.parent/'privado'/'werwulf'
p = json.loads((AQUI/'revelado.json').read_text())
t = json.loads((AQUI/'tierra.json').read_text())


def uri(mime, datos):
    return 'data:'+mime+';base64,'+base64.b64encode(datos).decode('ascii')


def vista(png):
    with Image.open(png) as im:
        buf = io.BytesIO()
        im.save(buf,'WEBP',quality=91,method=3)
        return uri('image/webp',buf.getvalue())


def armar():
    fuerte = json.loads((AQUI/'tierra_mas.json').read_text())
    datos, imagenes = {}, {}
    ruta = D/p['version']/'render'
    for f,grupo in p['familias'].items():
        for c in grupo['tomas']:
            datos[c] = {etapa:('Retorno {retorno:.2f} · Óxido {oxido:.2f} · Siena {siena:.3f}'
                        .format(**ajustes[f]).replace('.',',')) for etapa,ajustes in [('T',t),('P',fuerte)]}
            imagenes[c] = {m:vista(ruta/m/(c+'_0001.png')) for m in ['Gris','GB']}
            imagenes[c]['A'] = vista(AQUI.parent/'continuidad'/'render'/(c+'_A_luz.png'))
            imagenes[c]['W'] = vista(ruta/(c+'.png'))
            imagenes[c]['P'] = vista(D/'Tierra-mas'/'render'/(c+'.png'))
            imagenes[c]['T'] = vista(D/'T'/'render'/(c+'.png'))
    elegidas = {}
    for c, nombre in SELECCION.items():
        elegidas[c] = {'A':'A','W1':'W1','W2':'W','T':'T','Tierra-mas':'P'}[nombre]
        if nombre=='W1':
            imagenes[c]['W1'] = vista(D/'W1'/'render'/(c+'.png'))
    assert set(imagenes) == set(elegidas) and len(elegidas)==19
    pagina = (AQUI/'comparar.html').read_text()
    for nombre in ('InterTight-Variable.ttf','CourierPrime-Regular.ttf'):
        enlace = '../../../diseno/tipos/'+nombre
        pagina = pagina.replace(enlace,uri('font/ttf',(AQUI/enlace).read_bytes()))
    paquete = json.dumps(dict(datos=datos,imagenes=imagenes,elegidas=elegidas), ensure_ascii=False)
    (DESTINO/'Cuentan.html').write_text(pagina.replace('const adjunto = null;',
                                                   'const adjunto = '+paquete+';'))


if __name__ == '__main__':
    armar()
