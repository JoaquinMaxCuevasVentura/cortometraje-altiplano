"""Composición tipográfica de las cartelas de cierre. Coordenadas en un campo 4:3."""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from base import CARTELAS, D

TIPOS = D.parent / 'diseno/tipos'
FAMILIAS = {'romana': 'IMFePIrm28P', 'nombre': 'EBGaramond-Variable',
            'cursiva': 'EBGaramond-Italic-Variable'}
# Supermuestreo sobre el tamaño de las maquetas del autor.
K = 4
W, H = 1012, 759
SALIDA = (1440, 1080)


@lru_cache(None)
def tipo(familia, tam, peso):
    f = ImageFont.truetype(str(TIPOS / (FAMILIAS[familia]+'.ttf')), round(tam*K))
    if familia != 'romana':
        f.set_variation_by_axes([peso])
    return f


class Composicion:
    def __init__(self):
        self.tinta = Image.new('L', (W*K, H*K))
        self.d = ImageDraw.Draw(self.tinta)

    def linea(self, texto, y, tam, familia='nombre', x=W/2, ancla='m', espacio=0,
              tono=255, peso=800, limite=842):
        f = tipo(familia, tam, peso)
        largo = f.getlength(texto) + espacio*K*(len(texto)-1)
        if largo > limite*K:
            raise ValueError('La línea excede el margen de la cartela. Revisar «'+texto+'»')
        inicio = x*K - largo*{'m': .5, 'd': 1, 'i': 0}[ancla]
        # Línea de base común, también para descendentes, versales y acentos.
        base = y*K + f.getbbox('H', anchor='ls')[1]*(-.5)
        if not espacio:
            self.d.text((inicio, base), texto, font=f, fill=tono, anchor='ls')
        else:
            for i, letra in enumerate(texto):
                av = f.getlength(texto[:i+1])-f.getlength(letra)
                self.d.text((inicio+av+espacio*i*K, base), letra, font=f, fill=tono, anchor='ls')
        return inicio/K, (inicio+largo)/K

    def puntos(self, izq, der, y):
        if der-izq < 40:
            raise ValueError('No queda sitio para los puntos')
        for x in np.arange(izq+14, der-9, 10.35):
            self.d.rounded_rectangle(((x-1.4)*K, (y-.72)*K, (x+1.4)*K, (y+.72)*K),
                                     radius=.45*K, fill=226)

    def llave(self, x, y, alto):
        # Dos curvas que se unen en el pico central, sin deformar un glifo.
        for lado in (-1, 1):
            t = np.linspace(0, 1, 128)
            px = x+5+6*t**10-5*(1-t)**17
            py = y+lado*alto/2*np.sin(t*np.pi/2)
            self.d.line(list(zip(px*K, py*K)), fill=253, width=round(K*1.45))

    def revelar(self):
        """Curva ortocromática del fondo, papel marfil y dos radios de halación."""
        mascara = self.tinta.resize(SALIDA, Image.Resampling.LANCZOS)
        s = SALIDA[0]/W
        alfa = np.asarray(mascara.filter(ImageFilter.GaussianBlur(.32*s)), 'f')/255
        halo = np.zeros_like(alfa)
        for radio, fuerza in [(2.3, .18), (8.8, .38)]:
            halo += np.asarray(mascara.filter(ImageFilter.GaussianBlur(radio*s)), 'f')*(fuerza/255)
        halo *= CARTELAS['halacion']*(1-alfa)
        yy, xx = np.ogrid[-1:1:complex(SALIDA[1]), -1:1:complex(SALIDA[0])]
        r2 = (.97*xx)**2 + (.77*yy)**2
        # Caída suave de la luz. En el fondo el rojo apenas impresiona la emulsión.
        campo = np.exp(-1.75*r2**2).astype('f')
        fondo = 2 + campo*(.04*6 + .58*9 + .38*10)
        pix = fondo[:,:,None]*(1-alfa[:,:,None])
        pix = pix + alfa[:,:,None]*[239,233,217] + halo[:,:,None]*[248,223,195]
        return Image.fromarray(np.clip(np.rint(pix), 0, 255).astype('uint8'))


def componer(c):
    plancha = Composicion()
    linea = plancha.linea
    if c['id']=='titulo':
        linea(c['nombre'], 355, 58, 'romana', espacio=2)
        linea(c['subtitulo'], 415, 21, 'cursiva', espacio=.7, peso=500, tono=222)
    elif c['id']=='autor':
        linea(c['linea'], 355, 21, 'romana')
        linea(c['nombre'], 398, 26.5, espacio=1.0)
    elif c['id']=='voces':
        izq = linea(c['rotulo'], 382, 16, 'romana', 87, 'i', tono=218)[1]
        roles = c['filas']
        # El bloque se abre a la izquierda al introducir nombres más largos.
        largo = max(tipo('nombre', 17, 800).getlength(a)/K + .55*(len(a)-1) for _,a in roles)
        x = 923 - largo - 100
        plancha.puntos(izq, x-27, 387)
        plancha.llave(x-26, 382, 30*(len(roles)-1)+16)
        for i, (rol, actor) in enumerate(roles):
            y = 382+(i-(len(roles)-1)/2)*30
            linea(rol, y, 16, 'cursiva', x, 'i', tono=213, peso=500, limite=96)
            linea(actor, y, 17, x=923, ancla='d', espacio=.55)
    elif c['id']=='sonido':
        for i, (oficio, firma) in enumerate(c['filas']):
            y = 326+36*i
            a = linea(oficio, y, 16, 'nombre', 91, 'i', tono=229, peso=500)[1]
            b = linea(firma, y, 17, x=923, ancla='d', espacio=.65)[0]
            plancha.puntos(a, b, y+3)
    elif c['id']=='lecturas':
        linea(c['frase'], 310, 18, espacio=.95)
        linea(c['firma'], 339, 13.5, 'cursiva', tono=222, peso=500)
        for i, texto in enumerate(c['lineas']):
            linea(texto, 382+23*i, 14, 'nombre', tono=232, peso=500)
    elif c['id']=='pais':
        linea(c['linea'], 375, 22, espacio=.76)
        linea(c['fecha'], 408, 17, espacio=1.8, tono=222, peso=600)
        linea(c['pie'], 606, 12.5, espacio=1.52, tono=204, peso=600)
    else:
        raise ValueError(c['id'])
    return plancha.revelar()


def preparar(directorio):
    directorio.mkdir(exist_ok=True, parents=True)
    fin = 0
    for c in CARTELAS['cartelas']:
        a, b = c['in_s'], c['out_s']
        if not fin <= a < b <= CARTELAS['duracion_s'] or b-a <= 2*CARTELAS['fundido_s']:
            raise ValueError('Duración o cruce de cartelas en '+c['id'])
        componer(c).save(directorio/(c['id']+'.png'))
        fin = b


if __name__=='__main__':
    preparar(D/'exportacion/cartelas')
