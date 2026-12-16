"""Variante T de la prueba W. Se añade antes de la óptica y el grano."""
import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_STORED

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from revelar import preparar, guardar, imprimir
from negativo import INICIOS, APOYOS, DESTINO
from nodos import grupo, suma, rgb, Red, Y


from capas import lineal


def tintas(r, base, fuente, retorno, oxido, siena):
    # Conservar la luminancia ya revelada y obtener solo las proporciones
    # de cada canal de A. En el paño rojizo el detalle está casi en negro.
    canales = r.separar(fuente)
    y = r.math(suma(r, canales, Y), 'MAXIMUM', 1e-7)
    luz = suma(r, r.separar(base), Y)
    tono = [r.math(c, 'DIVIDE', y) for c in canales]
    rojo = r.escalar(r.math(tono[0], 'SUBTRACT', tono[1]), .9, -.3, True)
    # Recuperar más óxido que naranja. Preservar la plata de las luces altas.
    medio = r.math(1., 'DIVIDE', r.escalar(luz, 1.2, 1.))
    reserva = r.math(medio, 'MULTIPLY', r.escalar(rojo, oxido))
    f = r.escalar(retorno, medio, reserva, True)
    local = rgb(r, [r.math(x, 'MULTIPLY', luz) for x in tono])
    vuelta = r.mezclar(base, local, f, nombre='Color a igual luminancia')
    # El suelo recoge siena donde ya era cálido. La protección del blanco
    # actúa tanto por luminosidad como por falta de diferencia entre canales.
    calido = r.escalar(r.math(tono[0], 'SUBTRACT', tono[2]), 1.8, -.43, True)
    mascara = r.math(calido, 'MULTIPLY', r.escalar(medio, siena))
    paleta = json.loads((AQUI.parent/'parametros.json').read_text())['paleta_sRGB']
    pigmento = lineal(paleta['siena'])[:3]
    norma = sum(c*w for c,w in zip(pigmento, Y))
    tierra = rgb(r, [r.escalar(luz, c/norma) for c in pigmento])
    return r.mezclar(vuelta, tierra, mascara, nombre='Siena en los medios cálidos')


def incorporar(sc, etapas, valores, tenue=None):
    t = sc.node_tree
    base = etapas['Color']
    entrada = t.nodes['04 · Difusión'].inputs[0]
    t.links.remove(entrada.links[0])
    def mezcla(nombre, pesos):
        return grupo(Red(t), nombre, {'W':base, 'RGB':etapas['A']},
                     {'Retorno':(pesos['retorno'],0.,1.),'Óxido':(pesos['oxido'],0.,1.),
                      'Siena':(pesos['siena'],0.,.4)}, tintas)
    nuevo = mezcla('T · Color del lugar', valores)
    if tenue is not None:
        suave = mezcla('T · Primera intensidad', tenue)
        nuevo = Red(t).mezclar(suave,nuevo,1.,nombre='Tierra  0   /   Tierra +  1')
    t.links.new(nuevo, entrada)
    t.nodes['A  0   /   W  1'].label = 'A  0   /   Tierra  1'
    Red(t).orden()
    # Comparar W al silenciar T. El control de grises se conserva para inspección.
    etapas['T'] = etapas.pop('W')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tomas', nargs='*')
    ap.add_argument('--salida', type=Path, default=DESTINO.parent/'T')
    ap.add_argument('--parametros', type=Path, default=AQUI/'tierra.json')
    ap.add_argument('--comparar', action='store_true')
    ap.add_argument('--editables', action='store_true')
    args = ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    p = json.loads((AQUI/'revelado.json').read_text())
    ajustes = json.loads(args.parametros.read_text())
    destino = args.salida.resolve()
    destino.mkdir(exist_ok=True, parents=True)
    tomas = args.tomas or INICIOS+APOYOS
    for codigo in tomas:
        familia, = [f for f, d in p['familias'].items() if codigo in d['tomas']]
        sc, etapas = preparar(codigo, p)
        tenue = json.loads((AQUI/'tierra.json').read_text())[familia] if args.comparar else None
        incorporar(sc, etapas, ajustes[familia], tenue)
        if args.editables:
            # La carpeta de trabajo solo contiene una copia transitoria por vez.
            with TemporaryDirectory() as tmp:
                guardar(sc, Path(tmp))
                with ZipFile(destino/'Cuentan-Tierra.zip', 'w' if codigo == tomas[0] else 'a',
                             compression=ZIP_STORED) as z:
                    z.write(Path(tmp)/(codigo+'.blend'), 'Blender/'+codigo+'.blend')
        imprimir(sc, etapas, destino/'render', [])
        print('TIERRA',codigo,flush=True)


if __name__ == '__main__':
    main()
