"""Estudio E02 en metros. La forma del tokoro, el agarre y la ropa son hipótesis."""
import bpy
from math import cos, sin, pi, sqrt
from mathutils import Vector as V, Matrix as M

O=bpy.data.objects
MAT=bpy.data.materials
Z=V((0,0,1))
ALTO=.106
RADIO=.032


def objeto(n,data=None,padre=None):
    o=bpy.data.objects.new(n,data)
    bpy.context.scene.collection.objects.link(o)
    o.parent=padre
    return o


def malla(nombre, v, f, mat, padre=None, sub=0):
    data=bpy.data.meshes.new(nombre)
    data.from_pydata(v,[],f)
    data.update()
    o=objeto(nombre,data,padre)
    data.materials.append(mat)
    for p in data.polygons:
        p.use_smooth=True
    if sub:
        mod=o.modifiers.new('Borde modelado','SUBSURF')
        mod.levels=mod.render_levels=sub
    return o


def anillos(filas, n=20, eje=(0,1,0)):
    """Cada fila da el centro y dos radios. La normal sigue el recorrido."""
    v,f=[],[]
    for i,(p,a,b) in enumerate(filas):
        t=(V(filas[min(i+1,len(filas)-1)][0])-V(filas[max(0,i-1)][0])).normalized()
        u=(V(eje)-V(eje).dot(t)*t).normalized()
        w=t.cross(u)
        for j in range(n):
            ang=2*pi*j/n
            v.append(V(p)+a*cos(ang)*u+b*sin(ang)*w)
            if i:
                k=(i-1)*n+j
                h=(i-1)*n+(j+1)%n
                f.append((k,h,h+n,k+n))
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    return v,f


def plano_de_roce():
    roca=O['Piedra plana']
    # Asentar solo la cara de trabajo. Conservar mellas y espesor de la laja.
    for v in roca.data.vertices:
        if v.co.z>.077:
            v.co.z=ALTO
    roca.data.update()
    O['Tokoro · marca provisional'].hide_viewport=True
    O['Tokoro · marca provisional'].hide_render=True
    raiz=objeto('Apoyo · mano y tokoro')
    filas=[]
    for y,r in [(-.061,.08),(-.058,.62),(-.048,.9),(-.028,.99),
                (0,1),(.032,.98),(.049,.9),(.056,.61),(.059,.12)]:
        filas.append(((.001*sin(y*70),y,.026),r*RADIO,.026*r))
    # Corte inferior de uso, sin modificar la cota al girar en el plano.
    v,f=anillos(filas,36,(1,0,0))
    for p in v:
        p.z=max(0,p.z-.002)
    pieza=malla('Tokoro · hipótesis de agarre',v,f,MAT['Objeto oscuro'],raiz,2)
    pieza['estado']='HIPÓTESIS SIN FUENTE LOCAL · forma y agarre'
    return raiz


def mano(raiz):
    """Una pieza remallada. Nudillos, yemas y pulgar se funden con la palma."""
    v,f=[],[]
    def unir(filas):
        vs,fs=anillos([(V((x,y,z))*.001,a*.001,b*.001) for x,y,z,a,b in filas])
        f.extend([tuple(k+len(v) for k in cara) for cara in fs])
        v.extend(vs)
    unir([(145,3,122,36,29),(118,2,103,34,29),(93,1,89,31,24),
          (78,0,83,34,23),(57,0,74,40,23),(34,0,70,45,22),
          (13,-1,69,45,20),(-3,0,66,43,18),(-13,0,61,38,12),(-19,0,59,23,7)])
    piel=MAT['Piel viejo']
    # Mano izquierda, índice hacia el pulgar. Falanges de longitud desigual.
    for j,y in enumerate((31,10,-11,-31)):
        x=(-2,-5,-3,5)[j]
        z=(1,0,-1,-7)[j]
        r=(10.2,11.1,10.4,9.2)[j]
        u=y+(1.8-j)*1.3
        unir([(22,y,68,r+2,15),(2,y,69+z,r+1,16),(x-11,u,67+z,r+1,14),
              (x-25,u,56+z,r,11),(x-35,u,43+z,r+.4,10.4),
              (x-37,u,35+z,r-.65,9),(x-36,u,24+z,r-1,8.7),
              (x-33,u,17+z,r-1.2,8),(x-30,u,12+z*.5,r-3,6.6),
              (x-28,u,10+z*.45,2.6,3)])
    unir([(65,20,74,19,17),(48,35,58,18,19),(34,45,42,16,15),
          (20,55,34,14,13),(6,59,27,12,12),(-5,59,22,10,10),
          (-10,58,21,5,6)])
    palma=malla('Mano izquierda · presión',v,f,piel,raiz)
    bpy.context.view_layer.objects.active=palma
    palma.data.remesh_voxel_size=.00128
    bpy.ops.object.voxel_remesh()
    for p in palma.data.polygons:
        p.use_smooth=True
    palma.modifiers.new('Fundir marcas','SMOOTH').iterations=5
    # Tendones de poca altura y marcas de esteca sobre el dorso.
    for p in palma.data.vertices:
        x,y,z=p.co
        if z>.065 and -.025<x<.081:
            w=min(1,(z-.065)/.014)*sin(pi*(x+.025)/.106)
            p.co.z+=.0019*w*cos(300*(y+.23*x*y/.04)+.3*sin(66*x))
    return palma


def mangas():
    O['Manga.003'].hide_render=O['Muñeca.003'].hide_render=True
    O['Mano.003'].hide_render=True
    for k in ('Manga.003','Muñeca.003','Mano.003'):
        O[k].hide_viewport=True
    # Secciones de reposo con holgura al codo y dos pliegues en el puño.
    filas=[(0,.077),(.048,.095),(.128,.08),(.215,.074),(.246,.079),
           (.265,.073),(.29,.085),(.307,.081),(.316,.078),(.342,.08),
           (.378,.074),(.402,.062),(.435,.067),(.447,.065),(.468,.054),
           (.489,.06),(.505,.052),(.516,.057),(.522,.055),(.528,.045),
           (.536,.048),(.552,.046),(.563,.047),(.566,.041),(.566,.035)]
    v,f=[],[]
    n=48
    for i,(y,r) in enumerate(filas):
        for j in range(n):
            a=2*pi*j/n
            d=r*(1+.062*cos(6*a+y*18)+.028*sin(11*a-y*24)+.055*sin(3*a-7*y))
            v.append((d*cos(a), y+.005*sin(3*a+y*12), -d*sin(a)))
            if i:
                k=(i-1)*n+j
                h=(i-1)*n+(j+1)%n
                f.append((k,h,h+n,k+n))
    o=malla('Manga · brazo que trabaja',v,f,MAT['Tierra de sombra'])
    o.data.materials.append(MAT['Ribete'])
    for face in o.data.polygons:
        face.material_index=int(face.index//n in (15,19))
    g,h=[o.vertex_groups.new(name=b) for b in ('upper_arm.L','forearm.L')]
    for p in o.data.vertices:
        peso=max(0,min(1,(p.co.y-.259)/.096))
        g.add([p.index],1-peso,'REPLACE')
        h.add([p.index],peso,'REPLACE')
    return o


def ojos():
    """Reemplazos de la abertura palpebral sobre el relieve de la cara."""
    for n in ('Ojos cerrados','Ojos cerrados.001'):
        O[n].hide_render=O[n].hide_viewport=True
    cara=O['Rostro']
    datos=[]
    for lado in (-1,1):
        for estado,alto in enumerate((.009,.0038,.00095)):
            # Un reborde estrecho y la pupila baja dentro de la ranura.
            for borde in (False,True):
                v,f=[],[]
                for j in range(25):
                    u=j/24
                    x=lado*(.016+u*.037)
                    a=sin(u*pi)**.8
                    z0=-.006*a-.0008+u*.002
                    for i in range(4):
                        z=z0+a*(alto+(.0016 if borde else 0)-i/3*(.002 if borde else alto))
                        hit,pos,_,_=cara.ray_cast((x,-.26,z),(0,1,0))
                        assert hit
                        v.append((x,pos.y-(.0015 if borde else .00035)-.0018*a,z))
                        if j and i:
                            k=len(v)-1
                            f.append((k-5,k-1,k,k-4))
                mat=MAT['Párpados']
                o=malla(('Pestaña' if borde else 'Mirada')+f' · {estado}',v,f,mat,cara.parent)
                if not borde and estado<2:
                    o.data.materials.append(MAT['Piel ella'])
                    for p in o.data.polygons:
                        p.material_index=int(p.index//3<5 or p.index//3>13)
                datos.append((o,estado))
    return datos
