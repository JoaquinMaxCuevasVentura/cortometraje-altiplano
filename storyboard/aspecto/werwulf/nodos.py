"""Tratamiento W. Trabaja en RGB lineal de escena, antes de la vista AgX."""
from pathlib import Path
import sys
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from capas import Red  # Solo el cableado, sin las etapas B y C.

Y = (.2126, .7152, .0722)


def suma(r, canales, pesos):
    a, b, c = canales
    u, v, w = pesos
    return r.escalar(a, u, r.escalar(b, v, r.escalar(c, w)))


def rgb(r, valores):
    return r.nodo('CombineColor', 'RGB lineal', *valores, 1.).outputs[0]


def gris(r, fuente, pesos):
    y = suma(r, r.separar(fuente), pesos)
    return rgb(r, [y]*3)


def placa(ancho, alto, semilla):
    # Dos escalas de grano con energía acotada. La G contiene una máscara
    # elíptica fija. Solo se desplaza la R. Datos y bordes periódicos.
    rng = np.random.default_rng(semilla)
    fino = rng.normal(size=(alto, ancho)).astype('f')
    grueso = fino.copy()
    for eje in (0, 1):
        grueso = (np.roll(grueso, 1, eje)+2*grueso+np.roll(grueso, -1, eje))/4
    ruido = .64*fino + .36*grueso/grueso.std()
    y, x = np.ogrid[-1:1:alto*1j, -1:1:ancho*1j]
    a = np.ones((alto, ancho, 4), 'f')
    a[:, :, 0] = (.5 + ruido / (6*ruido.std())).clip(0, 1)
    a[:, :, 1] = ((x*x+y*y)/2)**1.55
    a[:, :, 2] = 0
    im = bpy.data.images.new('Grano sintético y periferia', width=ancho, height=alto,
                             alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(a.ravel())
    im.update()
    im.pack()
    return im


def grupo(r, titulo, datos, controles, hacer):
    """El primer enlace de cada grupo es su paso directo al silenciarlo con M."""
    t = bpy.data.node_groups.new(titulo, 'CompositorNodeTree')
    for nombre in datos:
        t.interface.new_socket(name=nombre, in_out='INPUT', socket_type='NodeSocketColor')
    for nombre, (v, bajo, alto) in controles.items():
        p = t.interface.new_socket(name=nombre, in_out='INPUT', socket_type='NodeSocketFloat')
        p.min_value, p.max_value, p.default_value = bajo, alto, v
    t.interface.new_socket(name='Imagen', in_out='OUTPUT', socket_type='NodeSocketColor')
    ini = t.nodes.new('NodeGroupInput')
    fin = t.nodes.new('NodeGroupOutput')
    red = Red(t)
    imagen = hacer(red, *(ini.outputs[k] for k in [*datos, *controles]))
    t.links.new(imagen, fin.inputs[0])
    red.orden()
    n = r.nodo('Group', titulo)
    n.node_tree = t
    for k, val in datos.items():
        r.conectar(val, n.inputs[k])
    return n.outputs[0]


def respuesta(r, im, rojo, azul):
    verde = r.math(1., 'SUBTRACT', azul)
    y = suma(r, r.separar(im), (rojo, verde, azul))
    y = r.math(y, 'DIVIDE', r.escalar(rojo, 1., 1.))
    return rgb(r, [y]*3)


def curva(r, im, contraste, pasos):
    # Pivote gris de escena. El hombro de las altas luces queda en AgX.
    y = r.math(r.separar(im)[0], 'MAXIMUM', 0.)
    v = r.math(r.escalar(y, 1/.18), 'POWER', contraste)
    return r.nodo('Exposure', 'Compensación de copia', rgb(r, [r.escalar(v, .18)]*3), pasos).outputs[0]


def devolver(r, mono, original, fraccion, s, fuego, exposicion, tr, tv, ta, *, primera=False):
    # Normalizar el croma ANTES y DESPUÉS del tinte mantiene Y del monocromo.
    canales = r.separar(original)
    y = r.math(suma(r, canales, Y), 'MAXIMUM', 1e-7)
    tono = [r.math(c, 'DIVIDE', y) for c in canales]
    calor = r.escalar(r.math(tono[0], 'SUBTRACT', tono[2]), 1.7, -.58, True)
    # Comparar el rebote de las brasas y las antorchas a igual brillo de copia.
    if primera:
        luz = r.escalar(y, 6., -.16, True)
    else:
        expuesta = r.math(y, 'MULTIPLY', r.math(2., 'POWER', exposicion))
        luz = r.escalar(expuesta, 4.5, -.055, True)
    llave = r.math(calor, 'MULTIPLY', luz)
    cantidad = r.escalar(llave, fuego, r.escalar(fraccion, s), True)
    cromas = []
    for c, t in zip(tono, (tr, tv, ta)):
        color = r.escalar(r.math(c, 'SUBTRACT', 1.), cantidad, 1.)
        cromas.append(r.math(color, 'MULTIPLY', t))
    normal = r.math(suma(r, cromas, Y), 'MAXIMUM', 1e-7)
    nivel = r.math(r.separar(mono)[0], 'DIVIDE', normal)
    return rgb(r, [r.math(x, 'MULTIPLY', nivel) for x in cromas])


def construir(sc, origen, p, familia, lamina):
    """Entrada de imagen EXR o socket Image de Render Layers. Da acceso a cada etapa."""
    r = Red(sc.node_tree)
    ancho = sc.render.resolution_x
    k = ancho / 1280
    opt = p['optica']
    if isinstance(origen, bpy.types.Image):
        n = r.nodo('Image', 'A · RGB de escena')
        n.image = origen
        original = n.outputs[0]
    else:
        original = origen

    control = r.grupo('Control · gris Rec.709', {'A': original}, lambda a,x: gris(a,x,Y))
    rojo, verde, azul = p['pesos_rgb']
    assert abs(rojo + verde + azul - 1) < 1e-6 and min(rojo, verde, azul) >= 0 and rojo < 1
    orto = grupo(r, '01 · Verde y azul', {'A': original},
                 {'Rojo extra': (rojo/(1-rojo), 0., 1.),
                  'Azul en G+B': (azul/(1-rojo), 0., 1.)}, respuesta)
    curva_bn = grupo(r, '02 · Densidad', {'Base': orto},
                     {'Pendiente': (familia['pendiente'], .65, 1.5),
                      'Copia EV': (familia['ev'], -2., 2.)}, curva)
    primera = p['version'] == 'W1'
    def revelar_color(red, mono, original, fraccion, saturacion, fuego, *resto):
        args = (0., *resto) if primera else resto
        return devolver(red, mono, original, fraccion, saturacion, fuego, *args, primera=primera)
    color = grupo(r, '03 · Vuelta del color', {'Plata': curva_bn, 'RGB': original},
                  {'Fracción': (familia['color'], 0., 1.),
                   'Saturación': (p['saturacion_rama'], 0., 3.),
                   'Ámbar': (familia['fuego'], 0., 1.),
                   **({} if primera else {'Vista EV': (sc.view_settings.exposure, -10., 10.)}),
                   **{a: (b, .3, 2.) for a,b in zip(('R','G','B'), familia['tinte'])}}, revelar_color)

    def difusion(t, x, cantidad):
        return t.mezclar(x, t.borrar(x, 3.7*k, 3.7*k), cantidad)

    def resplandor(t, x, cantidad):
        y = suma(t, t.separar(x), Y)
        luz = t.math(t.math(y,'SUBTRACT',.27),'MAXIMUM',0.)
        luz = t.math(luz,'MINIMUM',1.6)
        halo = t.borrar(rgb(t,[luz]*3), 17*k, 17*k)
        return t.mezclar(x, halo, cantidad, 'ADD')

    def borde(t, x, mascara, cantidad):
        peso = t.escalar(t.separar(mascara)[1], cantidad)
        return t.mezclar(x, t.borrar(x, 5.6*k, 5.6*k), peso)

    def caida(t, x, mascara, cantidad):
        peso = t.escalar(t.separar(mascara)[1], cantidad)
        return t.mezclar(x, (0,0,0,1), peso)

    def plata(t, x, textura, amplitud):
        n = t.nodo('Translate','Desplazamiento por cuadro', textura)
        n.wrap_axis, n.interpolation = 'BOTH', 'NEAREST'
        rng = np.random.default_rng(p['semilla']+1)
        for f in range(1, 258):
            for i, limite in enumerate((ancho, sc.render.resolution_y), 1):
                n.inputs[i].default_value = int(rng.integers(limite))
                n.inputs[i].keyframe_insert(data_path='default_value', frame=f)
        for fc in t.t.animation_data.action.fcurves:
            fc.modifiers.new('CYCLES')
            for key in fc.keyframe_points:
                key.interpolation = 'CONSTANT'
        ruido = t.escalar(t.separar(n.outputs[0])[0], 6., -3.)
        ganancia = t.escalar(ruido, amplitud, 1.)
        return t.mezclar(x, rgb(t, [ganancia]*3), 1., 'MULTIPLY')

    memoria = r.nodo('Image','R grano · G caída')
    memoria.image = lamina
    mapa = memoria.outputs[0]
    x = grupo(r,'04 · Difusión',{'RGB':color},{'Mezcla':(familia['difusion'],0.,1.)},difusion)
    x = grupo(r,'05 · Halo',{'RGB':x},{'Luz':(opt['halo'],0.,.5)},resplandor)
    x = grupo(r,'06 · Periferia',{'RGB':x,'Mapa':mapa},{'Suavidad':(opt['periferia'],0.,1.)},borde)
    x = grupo(r,'07 · Viñeta',{'RGB':x,'Mapa':mapa},{'Caída':(opt['vineta'],0.,1.)},caida)
    w = grupo(r,'08 · Grano',{'RGB':x,'Mapa':mapa},{'Amplitud':(p['grano'],0.,.28)},plata)
    salida = r.mezclar(original, w, 1., nombre='A  0   /   W  1')
    r.nodo('Composite','Cuentan', salida)
    r.orden()
    return {'A': original, 'Gris': control, 'GB': orto, 'Plata': curva_bn,
            'Color': color, 'Limpia': x, 'W': salida}
