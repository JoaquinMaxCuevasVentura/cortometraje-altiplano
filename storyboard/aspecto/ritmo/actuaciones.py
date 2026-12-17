"""Segundos locales, metros, radianes. Las pausas no necesitan claves duplicadas."""
from math import atan2, exp, pi, sin
from mathutils import Matrix
import bpy
from filmar import V, curva


def E01(r):
    import modelar
    ojos = modelar.ojos()
    for t, n in [(0,2),(11,1),(11.25,0),(11.75,1),(12,0),(32,1),(32.125,0)]:
        for o, estado in ojos:
            r.k(o,t,hide_render=n!=estado,hide_viewport=n!=estado)
    r.marca(11,'Abre los ojos')
    m = r.o['Frazada sobre el hombro']
    m.shape_key_add(name='Peso')
    pecho = m.shape_key_add(name='Aire bajo la lana')
    apartar = m.shape_key_add(name='Descubrir el costado')
    for p,q in zip(pecho.data,apartar.data):
        x,y,z = p.co
        p.co.z += .031*exp(-((x+.36)/.36)**2-((y-.72)/.27)**2)*min(1,max(0,(z-.24)/.26))
        q.co.x -= .16*exp(-((x+.26)/.29)**2-((y-.59)/.26)**2)
    for t,x in [(0,0),(3,.5),(4,1),(5,.6),(6,0),(10,.5),(11,1),(14,.6),(15,.2),(21,0)]:
        r.k(pecho,t,value=x)
    mano = r.o['Muñeca']
    p = mano.location.copy()
    for t,x in curva(21,22.5,12):
        r.k(mano,t,location=p+V((-.136*x,-.018*x,.107*x+.025*sin(x*pi))),
            rotation_euler=(-.3*x,-.13*x,1.43+1.15*x))
        r.k(apartar,t,value=x)
    r.k(mano,0,location=p,rotation_euler=(.042,0,1.43))
    r.k(apartar,0,value=0)
    r.marca(22.5,'La mano se detiene')
    for t,x in [(0,0),*curva(28,30,16)]:
        r.k(r.c,t,location=r.base[0].lerp(V((.25,.5,.34)),.24*x))
        r.k('Cabeza · ella',t,rotation_euler=(-.09+.26*x,1.493-.09*x,.195-.12*x))
    r.marca(30,'El costado')


def E11(r):
    # La pelvis y las dos manos siguen apoyadas en el jergón.
    mangas = [o for o in r.o['Alguien'].children if o.name.startswith('Manga')]
    for o in mangas:
        o.shape_key_add(name='Sentada')
    for t,x in [(0,-.94),(.25,-.92),(.375,-.75),(.5,-.38),(.625,.03),(.75,.32),
                (.875,.37),(1,.29),(1.25,.19),(1.5,.16),(1.75,.22),(2,.26),
                (2.375,.18),(2.75,.24),(3,.26),(3.5,.18),(4,.24),(4.75,.18),
                (5.5,.23),(6.25,.18),(7,.22),(8,.18),(9,.21),(16,.19),(22,.22),(27,.19)]:
        r.k('Inclinación',t,rotation_euler=(x,0,0))
        # Arrastrar el hombro con el torso. Dejar la mano clavada en la cama.
        for o in mangas:
            origen = o.data.shape_keys.key_blocks[0]
            pose = o.shape_key_add(name=f'Apoyo {t:g}',from_mix=False)
            for a,b in zip(origen.data,pose.data):
                u = min(1,max(0,(a.co.z-.10)/.42))
                b.co = a.co.lerp(Matrix.Rotation(x,3,'X')@a.co,u)
            r.k(pose,0,value=0)
            r.k(pose,t,value=1)
            if len(o.data.shape_keys.key_blocks)>2:
                r.k(o.data.shape_keys.key_blocks[-2],t,value=0)
        r.k('Cabeza · ella.001',t,rotation_euler=(.14-.34*x,.04,-.15 if t<22 else -.28))
    r.marca(.75,'Sobresalto')
    r.marca(9,'Se queda a escuchar')


def E09(r):
    for t,x in [(0,0),*curva(10,10.625,5),(18,.8),(18.125,.4),(18.375,.1),
                (24,.24),(28,.52),(36,.7),(36.375,.95),(38,1),(41.75,.83)]:
        r.k('Cabeza · ella.001',t,rotation_euler=(.92-x*.46,.11-.11*x,-.12+.38*x))
    r.luz('Brasas',[(0,1),(2,.92),(4,.82),(9,1.04),(18,.92),(24,.84),(33,.78),(38,.73),(41.75,.7)])
    r.marca(10.625,'Escucha')
    r.marca(41.75,'Fin de todo movimiento')


def E12(r):
    r.completo(0)
    r.plano(19,(-.17,-.47,.26),(.05,-1.046,.025),43,'Luz sin huellas')
    r.luz('Luna tras las tablas',[(0,1),(4,.91),(6,.76),(9,.69),(12,.64),
                                  (15,.69),(17,.84),(18,.93),(19,1.45),(21,1.8)])
    r.marca(12,'Penumbra')
    r.marca(21,'La rendija recupera luz')


def E13(r):
    for t,x in [(0,0),*curva(4,4.75,6),(6,1.04),*curva(14,15,8)]:
        if t>=14:
            x=1.04-1.27*x
        r.k('Oído',t,rotation_euler=(-.18*x,.12*x,-.34+.72*x))
    r.marca(4.75,'Oye')
    r.marca(15,'Vuelve')


def E13b(r):
    foco = r.c.data.dof
    foco.use_dof = True
    foco.focus_object = None
    foco.aperture_fstop = 1.6
    for t,x in [(0,0),*curva(4,6,16)]:
        r.k(foco,t,focus_distance=1.12-.39*x)
    r.marca(6,'Huella de dentro')


def centro(o):
    return sum((V(p) for p in o.bound_box),V())/8


def andar(r,raiz,origen,fin,pasos,inicio,intervalo=.625,altura=.075,cruce=False):
    """Las suelas alternan apoyo en el mundo. La pierna se flexiona entre cadera y pie."""
    a,b = V(origen),V(fin)
    paso = (b-a)/pasos
    suelas = sorted([o for o in raiz.children if o.name.startswith('Apoyo · suela')],key=lambda o:centro(o).x)
    piernas = sorted([o for o in raiz.children if o.name.startswith('Pierna')],key=lambda o:centro(o).x)
    assert len(suelas)==len(piernas)==2
    giro = raiz.rotation_euler.to_matrix().inverted()
    piernas_claves = []
    for pierna in piernas:
        if pierna.data.shape_keys:
            piernas_claves.append(list(pierna.data.shape_keys.key_blocks)[1:4])
            continue
        pierna.shape_key_add(name='Planta')
        canales = []
        for j in range(3):
            clave = pierna.shape_key_add(name=('Lado','Avance','Rodilla')[j])
            clave.slider_min = -1
            for p in clave.data:
                peso = min(1,max(0,(.86-p.co.z)/.69))
                if j==2:
                    p.co.y -= .85*sin(peso*pi)
                p.co[j] += peso
            canales.append(clave)
        piernas_claves.append(canales)
    carga = next((o for o in raiz.children if o.name.startswith('Carga')),None)
    if carga:
        reposo = carga.rotation_euler.copy()
    if cruce:
        falda = next(o for o in raiz.children if o.name.startswith('Faldón'))
        falda.shape_key_add(name='Reposo')
        alzar = falda.shape_key_add(name='Roce sobre el atado')
        for vertice in alzar.data:
            peso = max(0,1-vertice.co.z/.68)
            vertice.co.z += .25*peso
            vertice.co.y *= 1+.42*peso
    pies = [0.,0.]
    # El último apoyo reúne las plantas. El primer paso es medio paso.
    for i in range(pasos+1):
        lado = i%2
        anterior = pies[lado]
        for t,x in curva(inicio+i*intervalo,inicio+(i+1)*intervalo,round(intervalo*8)):
            u = (i+x)*pasos/(pasos+1)
            destino = (1.32,1.75,3,3)[i] if cruce else min(i+1,pasos)
            pies[lado] = anterior+(destino-anterior)*x
            r.k(raiz,t,location=a+paso*u)
            if cruce:
                r.k(alzar,t,value=min(1,(i+x)*2,max(0,3-i-x)))
            if carga:
                r.k(carga,t,rotation_euler=(reposo.x+.073*sin(pi*x),
                    reposo.y+(-1)**i*.059*sin(pi*x),reposo.z+.05*sin(pi*(i+x))))
            for j,pie in enumerate(pies):
                delta = giro@(paso*(pie-u))
                if j==lado:
                    # El pie despega antes del borde y vuelve al suelo al pasarlo.
                    alzada = sin(pi*x)
                    if cruce and i<2:
                        alzada = min(1,alzada*3.15)
                    delta.z += altura*alzada if not cruce or i<2 else .08*alzada
                r.k(suelas[j],t,location=delta)
                for clave, v in zip(piernas_claves[j],delta):
                    r.k(clave,t,value=v)


def E10(r):
    ob = r.o['Al volver del agua']
    # El borde inferior del tele deja fuera la base de la ladera. Un segundo
    # eje sobre el agua, a ras de la actividad del pueblo. Nunca al poste.
    import planos
    from materia import perfil, mate
    barro = mate('Agua · barro',(.206,.083,.044),12,.007)
    perfil(r.sc.collection,'Cántaro',[(.65,.072,.072,.185,.17),(.73,.144,.144,.185,.17),
           (.94,.178,.178,.185,.17),(1.08,.079,.079,.185,.17),(1.14,.081,.081,.185,.17)],barro,ob)
    p = ob.location.copy()
    r.completo(0)
    r.plano(10,(39,34,1.08),(34,40,.84),45,'Abajo')
    r.completo(17)
    r.marca(17,'Ladera')
    andar(r,ob,p,p+V((-.78,1.34,0)),4,11.5)
    for t,x in [(0,0),(10,0),(11,.34),(11.5,0)]:
        r.k('Cabeza · vecino',t,rotation_euler=(.22+x,-.06,0))


def E06(r):
    carga = r.o['Carga']
    brazo = max((o for o in carga.children if o.name.startswith('Manga')),key=lambda o:centro(o).x)
    piezas = [o for o in carga.children if o.name.startswith(('Frasco','Tapón','Contenido','Puño','Dedos'))]
    punto = carga.matrix_world@V((.176,-.014,.54))
    hombro = r.grupo('Subida del brazo',punto,[brazo,*piezas])
    hombro.parent = carga
    hombro.matrix_parent_inverse = carga.matrix_world.inverted()
    eje = carga.matrix_world.to_3x3()@V((1,0,0))
    for t,x in [(0,0),*curva(20,21.75,14)]:
        r.k(hombro,t,rotation_euler=Matrix.Rotation(1.26*(1-x),3,eje).to_euler())
    bpy.context.view_layer.update()
    frasco = r.o['Frasco']
    p = frasco.matrix_world@centro(frasco)
    r.completo(0)
    r.plano(24,p+V((.36,-1.23,.16)),p,82,'El frasco')
    r.completo(28)
    r.marca(28,'El que acusa')
    for i,cab in enumerate(o for o in r.o if o.name.startswith('Cabeza ·') and o.parent!=carga):
        p = cab.matrix_world.translation
        ang = atan2(7.6-p.y,9.5-p.x)+pi/2-cab.matrix_world.to_euler().z
        ang = max(-1.15,min(1.15,(ang+pi)%(2*pi)-pi))
        previo = cab.rotation_euler.copy()
        for t,x in [(0,0),*curva(38+i%5*.625,39+i%5*.625,8)]:
            r.k(cab,t,rotation_euler=(previo.x-.09*x,previo.y,previo.z+ang*x))
    r.marca(42,'La ronda')


def batiente(r):
    import planos
    from intemperie import cerrar
    cerrar(r.sc)
    for o in r.o:
        if o.name.startswith('Hoja abierta'):
            o.hide_render=True
    return r.grupo('Eje de la puerta',(10.,7.606,0),
                   [o for o in r.o if o.name.startswith(('Batiente','Traviesa'))])


def E05(r):
    cura = r.o['Cura']
    r.completo(0)
    # El atado se apoya en el paso de la sotana. Reducir su grosor.
    for o in r.o:
        if o.name.startswith(('Leña','Soga')) and o.type=='MESH':
            for v in o.data.vertices:
                v.co.x -= .78
                v.co.y = 7.06+.58*(v.co.y-7.05)
                v.co.z = -.086+.52*(v.co.z+.114)
    _,rot,_ = r.base
    for t,x in curva(8,11.75,30):
        r.k(r.c,t,rotation_euler=(rot.x-.031*x,0,rot.z-.082*x))
    andar(r,cura,cura.location.copy(),(9.47,6.59,-.086),5,8)
    for t,x in [(0,0),*curva(22,23,8)]:
        r.k('Cabeza · cura',t,rotation_euler=(.035+.63*x,-.042,.27*x))
    r.plano(24,(10.57,6.10,.32),(9.48,6.95,.02),45,'Leña en el umbral')
    r.marca(32.25,'El umbral')
    r.completo(33.5)
    # Dos apoyos sobrepasan el atado antes de recuperar la plaza.
    r.k(cura,32.25,rotation_euler=(0,0,pi))
    r.k(cura,0,rotation_euler=(0,0,2.406))
    cura.rotation_euler.z = pi
    andar(r,cura,(9.47,6.59,-.086),(9.47,8.39,-.086),3,32.25,.625,.232,cruce=True)
    r.ver(cura,0,True)
    r.ver(cura,35,False)
    hoja = batiente(r)
    for t,x in [(0,0),*curva(35.125,35.625,4)]:
        r.k(hoja,t,rotation_euler=(0,0,-1.54*(1-x)))
    r.marca(36,'Puerta cerrada')


def E04(r):
    import planos
    from exteriores import gente
    from materia import mate,bloque,hebras
    import random
    random.seed(2404)
    c = r.sc.collection
    r.completo(0)
    suelo = r.o['terreno_cerca']
    def tierra(x,y):
        ok,v,_,_ = suelo.ray_cast((x,y,30),(0,0,-1))
        assert ok
        return v.z
    r.plano(5,(6,-127,tierra(6,-127)+.31),(6,-125,tierra(6,-125)),47,'Costra')
    madera = mate('Madera al sol',(.123,.066,.038),14,.009)
    # El grupo pasa de una casa a la otra por elipsis. Dos ejes distintos.
    for i,t in enumerate((13.5,17)):
        casa = r.o[f'casa_{i}_0']
        mundo = casa.matrix_world
        def sitio(x,y,z):
            return mundo@V((x,y,z))
        # El techo lejano de la pampa se ve de cerca en estos dos cortes.
        tallos=[]
        azar=random.Random(603+i)
        for _ in range(1700):
            x=azar.uniform(-2.29,2.29)
            d=azar.uniform(-.043,.045)
            z=1.57+.023*sin(x*11)+azar.uniform(-.062,.035)
            y=-2.076+azar.uniform(-.065,.063)
            tallos.append(([(x,-.04,2.47+d),(x+d,-1.24,1.97+d),
                            (x+d,y+.06,z),(x,y,z-azar.uniform(.06,.18))],
                           [.008,.012,.012,.002]))
        hebras(c,'Paja del alero',tallos,mate('Paja vieja',(.189,.112,.051),8,.02),casa,caras=4)
        hoja=[]
        for j in range(5):
            tabla=bloque(c,'Puerta del pueblo',sitio(-.276+.138*j,-1.54,.675),(.136,.067,1.35),
                         madera,.006)
            tabla.rotation_euler.z=casa.rotation_euler.z
            hoja.append(tabla)
        for h in (.21,1.12):
            barra=bloque(c,'Cruce',sitio(0,-1.58,h),(.676,.048,.078),madera,.005)
            barra.rotation_euler.z=casa.rotation_euler.z
            hoja.append(barra)
        bisagra = r.grupo('Eje',sitio(-.35,-1.54,0),hoja)
        for tt,x in [(0,0),*curva(t-.5,t,4)]:
            r.k(bisagra,tt,rotation_euler=(0,0,1.39*(1-x)))
        lado = (1,-1)[i]
        for j,variante in enumerate((1,2)):
            a = sitio((-.51-.54*j)*lado,-2.57-.50*j,0)
            a.z = tierra(a.x,a.y)
            raiz = gente(c,'Familia',*a,casa.location,variante)
            if not j:
                planos.base.esfera('Bulto',c,(0,.22,1.13),.235,madera,raiz,(1.14,.78,1.12))
            # La cabeza y el paño están bajo el mismo pivote de torso.
            carga = next(o for o in raiz.children if o.name.startswith('Carga'))
            reposo = carga.rotation_euler.copy()
            for tt,x in [(0,0),*curva(t+.125+.125*j,t+.75+.125*j,5)]:
                r.k(carga,tt,rotation_euler=(reposo.x+.072*x,reposo.y,reposo.z+(.105 if j else -.088)*x))
        r.plano((9,15)[i],sitio(.82*lado,-6.85,1.19),sitio(-.39*lado,-2.2,.93),36,'Rechazo '+str(i+1))
        r.marca(t,'Portazo '+str(i+1))
    r.completo(20)
    r.marca(20,'El pueblo')


def E07(r):
    import planos
    import random
    from exteriores import gente
    random.seed(1920)
    cura = gente(r.sc.collection,'Cura en el camino',-.3,6,.003,r.c.location,3,True)
    perro = r.o['Perro']
    r.ver(cura,0,False)
    r.ver(cura,74,True)
    r.ver(perro,0,False)
    r.ver(perro,17,True)
    r.ver(perro,74,False)
    # Entra por el eje de la senda. Las dos diagonales cambian de apoyo.
    patas = []
    for o in perro.children:
        if not o.name.startswith(('Pata','Apoyo de los dedos','Mano','Anca')):
            continue
        p = centro(o)+o.location
        diagonal = int(p.x*p.y>0)
        if o.name.startswith(('Mano','Anca')):
            o.shape_key_add(name='Base')
            claves = []
            for j in (1,2):
                k = o.shape_key_add(name='Paso' if j==1 else 'Elevar')
                k.slider_min=-1
                for q in k.data:
                    q.co[j]+=min(1,max(0,(.36-q.co.z)/.25))
                claves.append(k)
        else:
            claves = []
        patas.append((o,diagonal,o.location.copy(),claves))
    piernas = [0.,0.]
    for i in range(9):
        antes = piernas[i%2]
        for t,x in curva(17+i*.5,17.5+i*.5,4):
            u = (i+x)*8/9
            piernas[i%2] = antes+(min(i+1,8)-antes)*x
            r.k(perro,t,location=(-.3,6+(8-u)*.205,.003),rotation_euler=(0,0,0))
            for ob,lado,p,claves in patas:
                delta = V((0,(u-piernas[lado])*.205,.062*sin(pi*x) if lado==i%2 else 0))
                if claves:
                    for k,v in zip(claves,delta[1:]):
                        r.k(k,t,value=v)
                else:
                    r.k(ob,t,location=p+delta)
    for t,x in [(0,0),*curva(23,24,8)]:
        r.k('Oído',t,rotation_euler=(.25-.52*x,.07*x,.14+.65*x))
    r.completo(0)
    r.marca(17,'Entrada del perro')
    r.marca(24,'Se detiene')
    r.plano(60, (.84,-2.56,.98),(.81,-.73,.73),38,'Los testigos')
    for i,n in enumerate(('Cabeza · ella','Cabeza · vecino')):
        for t,x in [(0,0),*curva(60.5+i,61.25+i,6),(63,1),(63.375,.35)]:
            r.k(n,t,rotation_euler=(.14+(.48 if not i else .07)*x,(2*i-1)*.15,(2*i-1)*.58*x))
    # Vista desde atrás. El antebrazo corta la abertura entre los dos mantos.
    from exteriores import f
    c = r.sc.collection
    lana = bpy.data.materials['Paño']
    f.manga(c,None,(.463,-.78,.59),(.567,-.88,.445),(.569,-.731,.303),lana)
    manga = f.manga(c,None,(1.137,-.79,.562),(.925,-.905,.407),(.679,-.93,.521),lana)
    mano = f.mano(c,None,(.679,-.93,.521),'vecino',-1,-1.57,.10)
    manga.shape_key_add(name='Contacto')
    soltar = manga.shape_key_add(name='Recoger la manga')
    eje = V((1.137,-.79,.562))
    for v in soltar.data:
        v.co = eje+Matrix.Rotation(-.97,3,'Y')@(v.co-eje)
    for t,x in [(0,0),*curva(61.125,61.875,6),(62.125,1),(62.375,.95),(62.625,1),
                *curva(63,64,8)]:
        if t>=63:
            x=1-x
        r.k(soltar,t,value=1-x)
        final = V((.679,-.93,.521))
        retiro = eje+Matrix.Rotation(-.97,3,'Y')@(final-eje)
        r.k(mano,t,location=retiro.lerp(final,x),rotation_euler=(.10+.78*(1-x),.28,-1.57))
    r.marca(61.875,'Apretón')
    r.completo(64)
    r.marca(66,'Silencio')
    r.marca(74,'El mismo lugar')


def E08(r):
    # Descartar del reloj la acción corta de ensayo. Guardar sus datos en el original.
    for o in r.o:
        if o.animation_data:
            o.animation_data_clear()
    puerta = batiente(r)
    for t,x in [(0,0),*curva(12,13.25,10)]:
        r.k(puerta,t,rotation_euler=(0,0,-1.51*x))
    cura = r.o['Cura']
    andar(r,cura,(9.5,8.61,-.086),(9.5,7.65,-.086),3,13.25,.5)
    r.plano(0,r.base[0],(9.5,80.5,14.7),57,'Respuesta de los cerros')
    r.completo(8)
    r.marca(12,'Puerta')
    r.marca(15.25,'Umbral')
    for t,x in [(0,0),*curva(16.5,17.5,8),(19,.55),(20,.41),(20.5,.48),(26,.52),(32,.44)]:
        r.k('Cabeza · cura',t,rotation_euler=(.05+.12*(t>=20),.034,-.42+.88*x))
    cabeza = r.o['Cabeza · cura']
    carga = r.o['Carga']
    # Animar el bonete desde el cráneo. Las mangas se alargan hasta cada muñeca.
    sombrero = bpy.data.objects.new('Bonete a las manos',None)
    r.sc.collection.objects.link(sombrero)
    sombrero.parent = cabeza
    for o in list(cabeza.children):
        if o.name.startswith(('Bonete','Pliegue del bonete')) and o!=sombrero:
            o.parent=sombrero
    mangas = sorted((o for o in carga.children if o.name.startswith('Manga')),key=lambda o:centro(o).x)
    manos = [r.o['Muñeca'],r.o['Muñeca.001']]
    brazos = []
    for m,mano in zip(mangas,manos):
        m.shape_key_add(name='Reposo')
        claves = []
        for j in range(3):
            forma = m.shape_key_add(name='Alcance '+'XYZ'[j])
            forma.slider_min = -1
            for i,p in enumerate(forma.data):
                p.co[j]+=max(0,min(1,(i//14-.5)/8.5))
            claves.append(forma)
        brazos.append((mano,mano.location.copy(),claves))
    for t,x in [(0,0),*curva(20,21,8),*[(t,1+u) for t,u in curva(21.25,22.75,12)]]:
        levantar = min(1,x)
        bajar = max(0,x-1)
        r.k(sombrero,t,location=(0,-.25*bajar-.12*sin(pi*bajar),-.57*bajar+.19*sin(pi*bajar)),
            rotation_euler=(-.47*bajar,0,0))
        for j,(mano,ps,claves) in enumerate(brazos):
            a = V(((2*j-1)*.136,-.072,.88))
            b = V(((2*j-1)*.127,-.3,.29))
            pt = ps.lerp(a,levantar).lerp(b,bajar)+V((0,-.16*sin(pi*x)**2,.15*sin(pi*bajar)))
            r.k(mano,t,location=pt,rotation_euler=(-.88*levantar,0,(1-2*j)*.49))
            for k,v in zip(claves,pt-ps):
                r.k(k,t,value=v)
    r.plano(16.5,(9.32,3.75,1.43),(9.5,7.65,1.21),48,'El bonete')
    r.marca(21,'Toca el paño')
    r.marca(22.75,'Las manos')
    r.completo(25)
    r.marca(25,'La súplica')
    for i,o in enumerate(ob for ob in r.o if ob.name.startswith('Llama') and ob.type=='MESH'):
        for t in (0,1.25,4.625,8,9,10.25,12,13.25,15.25,25,26,29,32,35,38,42,46,49,50.5,51,53):
            r.k(o,t,scale=(1,1,.94+.21*sin(t*8+i*2)),rotation_euler=(0,.17*sin(t*5+i),0))
    v = r.o['Plaza 06']
    andar(r,v,v.location.copy(),v.location+V((.056,.38,0)),1,50,.5)
    r.marca(50.5,'Paso')


def verter(r):
    """Dejar caer pequeñas porciones con distintas velocidades y tiempos de vuelo."""
    import random
    import planos
    from materia import malla, mate, tubo
    azar = random.Random(325)
    mano = r.o['Muñeca.002']
    mujer = r.o['Mujer']
    # La muñeca se ve en el detalle. El corte excluye la parte alta de la manga.
    inicial = mujer.matrix_world@mano.location
    giro = mano.rotation_euler.copy()
    inv = mujer.matrix_world.inverted()
    # Manga corta de reemplazo para el inserto, solidaria con la muñeca.
    manga = tubo(r.sc.collection,'Puño del inserto',[(0,0,0),(-.009,.019,.01),
            (-.047,.062,.046),(-.119,.115,.115),(-.197,.17,.239),(-.31,.245,.44)],
            [.039,.049,.055,.068,.076,.081],bpy.data.materials['Sarga'],sub=2)
    r.ver(manga,0,False)
    r.ver(manga,11.375,True)
    r.ver(manga,18,False)
    polvo = mate('Harina en el aire',(.91,.798,.604),24,.001)
    o = r.o['Harina en el vano']
    grafo = o.data.materials[0].node_tree
    nodos, unir = grafo.nodes, grafo.links.new
    mezcla = next(n for n in nodos if n.type=='MIX_SHADER')
    factor = mezcla.inputs[0].links[0].from_socket
    def math(op,x,y):
        n = nodos.new('ShaderNodeMath')
        n.operation=op
        for i,a in enumerate((x,y)):
            if isinstance(a,(int,float)):
                n.inputs[i].default_value=a
            else:
                unir(a,n.inputs[i])
        return n.outputs[0]
    xyz = nodos.new('ShaderNodeSeparateXYZ')
    posicion_mundo = nodos.new('ShaderNodeNewGeometry').outputs['Position']
    unir(posicion_mundo,xyz.inputs[0])
    ruido = next(n for n in nodos if n.type=='TEX_NOISE')
    # Zona de impacto elíptica con caída progresiva y tres escalas de dispersión.
    variable = nodos.new('ShaderNodeValue')
    variable.label = 'Frente de caída'
    avance = variable.outputs[0]
    fractal = nodos.new('ShaderNodeTexNoise')
    fractal.inputs['Scale'].default_value = 16
    fractal.inputs['Detail'].default_value = 4
    unir(posicion_mundo,fractal.inputs[0])
    moteado = math('ADD',math('MULTIPLY',ruido.outputs['Fac'],.16),math('MULTIPLY',fractal.outputs['Fac'],.28))
    y = math('ADD',xyz.outputs[1],.974)
    fuga = math('MULTIPLY',math('MULTIPLY',y,y),1.4)
    borde = math('ADD',xyz.outputs[0],math('ADD',moteado,fuga))
    limite = math('MULTIPLY',math('SUBTRACT',math('ADD',avance,.257),borde),7.5)
    limite.node.use_clamp = True
    unir(math('MULTIPLY',factor,limite),mezcla.inputs[0])
    r.k(avance,0,default_value=-.7)
    r.ver(r.o['Grumos dispersos'],0,False)
    r.ver(r.o['Grumos dispersos'],14.25,True)
    r.k(mano,0,location=inv@inicial,rotation_euler=giro)
    r.k(mano,18,location=inv@inicial,rotation_euler=giro)
    def xmano(t):
        return -.295+.59*min(1,max(0,(t-11.75)/2.5))
    for i in range(30):
        t = 11.375+i/8
        x = xmano(t)
        posicion = V((x,-.842,.24+.035*sin(7*t)))
        r.k(manga,t,location=posicion)
        r.k(mano,t,location=inv@posicion,rotation_euler=(.56,-.85+.27*sin(9*t),-.2))
        r.k(avance,t,default_value=min(.7,(t-13.2)*.25+.045))
        if t<11.75 or t>14.5:
            continue
        vs,fs=[],[]
        for j in range(360):
            vuelo = azar.random()*.189
            s = t-vuelo
            if not 11.75<s<14.25:
                continue
            h = .162+.035*sin(7*s)-4.905*vuelo**2
            if h<.004:
                continue
            a = xmano(s)+azar.gauss(-.01,.014+.41*vuelo)
            b = -.969+azar.gauss(0,.012+.44*vuelo)
            k = len(vs)
            radio = azar.uniform(.00075,.0033)
            vs.extend(((a+radio,b,h),(a-radio,b-radio,h),(a,b+radio,h),(a,b,h+radio*1.7)))
            fs.extend(((k,k+1,k+2),(k,k+1,k+3),(k,k+2,k+3),(k+1,k+2,k+3)))
        if vs:
            p = malla(r.sc.collection,'Caída',vs,fs,polvo)
            r.ver(p,0,False)
            r.ver(p,t,True)
            r.ver(p,t+.125,False)
    r.k(avance,15.125,default_value=.8)


def E03(r):
    r.completo(0)
    r.plano(11.375,(.145,-.282,.463),(0,-.974,.129),27,'Caída')
    r.marca(13.25,'Barrido')
    r.completo(18)
    verter(r)
    for t,x in [(0,0),(23,.12),(25,.22),(34,.1),(34.125,-.06),(34.75,-.12),
                (35,-.05),(39,-.12),(44.5,-.02),(45,-.14),(62,.04),(68,.19)]:
        r.k('Cabeza · ella.001',t,rotation_euler=(x,.03,-.13+.5*x))
    tabla = r.grupo('Quicio',(-.353,-1.3,0),[o for o in r.o if o.name.startswith(
        ('Tabla','Tranca','Tirador','Fibra abierta'))])
    # Conservar la mano y el puño del detalle para la acción del tirador.
    m = r.o['Mujer']
    mano = r.o['Muñeca.002']
    manga = r.o['Puño del inserto']
    inv = m.matrix_world.inverted()
    posicion0 = mano.location.copy()
    r.ver(manga,45.75,True)
    r.ver(manga,48,False)
    r.ver(manga,60,True)
    r.ver(manga,61.5,False)
    r.plano(38,(-.38,-.37,.86),(.03,-1.29,.62),30,'Empuje')
    for t,x in [(0,0),(34,.012),(34.125,0),(34.708,.016),(34.833,0),
                (39,.062),(39.25,.018),(39.5,0),*curva(46.5,47.75,10),*curva(60,61,8)]:
        angulo = -1.48*(1-x if t>=60 else x)
        r.k(tabla,t,rotation_euler=(0,0,angulo))
        if t>=46:
            punto = tabla.location+Matrix.Rotation(angulo,3,'Z')@V((.57,.092,.586))
            pos = punto+V((-.055,.086,-.014))
            r.k(manga,t,location=pos)
            r.k(mano,t,location=inv@pos,rotation_euler=(.05,-.72,.29))
    for t in (45.75,61.375):
        pos=V((.09,-.992,.486))
        r.k(manga,t,location=pos)
        r.k(mano,t,location=inv@pos,rotation_euler=(.05,-.72,.29))
    r.k(mano,61.5,location=posicion0,rotation_euler=(.42,0,.12))
    # Vacío del camino. Un único contraplano sostenido, sin animación fuera del vano.
    import planos
    from exteriores import fondo
    from materia import bloque,paño,mate
    from mathutils import noise
    import random
    random.seed(1920)
    c=r.sc.collection
    ruido=random.Random(331)
    noise.seed_set(1920)
    bloque(c,'Pampa',(0,-38,-.115),(90,72,.22),planos.espacios.materiales()[0])
    filas=[]
    for j in range(193):
        u=j*.225
        y=-1.36-u
        x=.006*u*u-.064*u+.143*noise.noise((u*.54,3,1))
        filas.append([(x+a*(.68+.144*noise.noise((y*3,a*8,2))),y,
                       .002-.01*a*a+ruido.uniform(-.003,.003)) for a in (-1,-.71,0,.71,1)])
    paño(c,'Senda vacía',filas,mate('Senda',(.399,.266,.156),5,.019))
    planos.espacios.cascajo(c,0,-5,2.7,3.4,-.002,306,True)
    planos.espacios.ichu(c,[(ruido.choice((-1,1))*ruido.uniform(1.2,12),ruido.uniform(-26,-2.5),0) for _ in range(110)])
    fondo(c,0,True)
    planos.base.luz(c,'Luna de la pampa','SUN',(40,-20,18),.59,mira=(0,0,0),color=(.25,.46,1))
    cielo = r.sc.world.node_tree.nodes['Background']
    cielo.inputs['Color'].default_value=(.025,.065,.132,1)
    cielo.inputs['Strength'].default_value=.16
    r.plano(48,(0,-1.85,1.1),(0,-30,.9),24,'Nadie')
    r.plano(60,(-.38,-.37,.86),(.03,-1.29,.62),30,'Cierre')
    r.completo(62)
    # La llama pivota en la mecha. No se desplaza la repisa.
    mecha=r.grupo('Pie de llama',(-1.46,-.35,1.13),[r.o['Llama']])
    r.plano(68,(-.89,-.092,1.21),(-1.456,-.35,1.143),67,'La mecha')
    for t,x in [(0,0),(68,.1),(68.5,-.09),(69,.18),(69.125,.72),(69.25,1.04),
                (69.5,.87),(69.75,.71),(70,.47),(70.25,.09),(70.5,-.19),(71,.06),(73,-.04),(74,.01)]:
        r.k(mecha,t,rotation_euler=(x,.15*x,0))
    r.luz('Mecha',[(0,1),(11.375,1.25),(18,1),(68,.95),(69.25,.65),(70.25,.89),(71,1)])
    r.marca(69.25,'Se inclina')
    r.completo(75)
