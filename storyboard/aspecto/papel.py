"""Campos del soporte. Se calculan en Blender y se empaquetan sin fotos ni pinceles externos."""
import bpy
import numpy as np


def lamina(nombre, *capas):
    h,w = capas[0].shape
    im = bpy.data.images.new(nombre, width=w, height=h, alpha=False)
    im.colorspace_settings.name = 'Non-Color'
    matriz = np.ones((h,w,4), dtype=np.float32)
    for i,c in enumerate(capas):
        matriz[:,:,i] = np.clip(c,0,1)
    im.pixels.foreach_set(matriz.ravel())
    im.update()
    im.pack()
    return im


def soporte(ancho, semilla=8401):
    """El diente permanece fijo. Las pasadas tienden a la horizontal abajo."""
    w,h = ancho, ancho*3//4
    azar = np.random.default_rng(semilla)
    v,u = np.indices((h,w),dtype=np.float32)
    x,y = u*1280/w,v*960/h
    ruido = lambda: azar.standard_normal((h,w),dtype=np.float32)

    def campo(i,j,a=x,b=y):
        # Interpolación cúbica en los bordes de la celda para no dibujar la cuadrícula.
        m = azar.standard_normal((257,257), dtype=np.float32)
        ix,iy = np.floor(a/i).astype('int32'),np.floor(b/j).astype('int32')
        fx,fy = a/i-ix,b/j-iy
        fx,fy = fx*fx*(3-2*fx),fy*fy*(3-2*fy)
        ix,iy = ix%256,iy%256
        return ((1-fy)*((1-fx)*m[iy,ix]+fx*m[iy,ix+1]) +
                fy*((1-fx)*m[iy+1,ix]+fx*m[iy+1,ix+1])).astype('float32')

    grano = .5 + .173*ruido() + .055*campo(1.6,1.6)
    optica = (.54*((x-640)/640)**2+.46*((y-480)/480)**2)**1.34
    diente = .5 + .135*ruido() + .12*campo(1.9,2.4) + .058*campo(5,2)
    a = lamina("Soporte · plata, caída, diente",grano,optica,diente)
    piso = np.clip((395-y)/112,0,1)
    # La presión y la torsión varían a lo largo de cada pasada de barra.
    dx = x + 21*campo(96,155)+1.7*campo(15,14)
    dy = y + 18*campo(140,81)+2.0*campo(28,18)
    sesgo = 0.16+campo(238,250)*.19
    largo = dx+sesgo*y
    ancho_trazo = dy-.19*x
    horizontal = campo(42,3.1,x,dy*.34+.66*y)
    vertical = campo(3.8,36,largo,dy)
    grueso = campo(9,51,largo,ancho_trazo)
    gesto = (1-piso)*(.66*vertical+.34*grueso) + piso*horizontal
    filo = (1-piso)*campo(1.24,19,largo,dy) + piso*campo(18,1.45,x,dy)
    tiza = gesto*.69 + filo*.31
    def temblor():
        return .5 + .1*campo(16,16) + .123*campo(4,4) + .08*filo + .036*ruido()
    b = lamina("Papel · arrastre y cera",temblor(),temblor(),.5+.31*tiza)
    surco = np.maximum(0,filo-.78)*np.clip(.64+.55*campo(64,43),0,1)
    # Veladura de E01 sobre el paño que aún cubre el costado.
    halo = ((dx-623)/66)**2+((dy-508)/46)**2
    mancha = np.exp(-halo)*np.clip(.88+.17*grueso,0,1)
    raspado = campo(1.04,10,x+3*campo(31,17),y)
    c = lamina("Incisión · surco, veladura, mecha",surco,mancha,
               np.clip(.46+.46*raspado+.14*grueso,0,1))
    distancia = np.minimum(np.minimum(u,w-1-u),np.minimum(v,h-1-v))
    borde = np.clip(distancia/max(3,8*w/1280),0,1)
    return a,b,c,lamina("Margen del soporte",borde,borde,borde)
