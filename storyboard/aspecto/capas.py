"""Compositor de Blender. Cada grupo en la cadena principal tiene paso directo con M."""
from pathlib import Path
import bpy
from papel import soporte


def lineal(codigo):
    def canal(x):
        v = int(x,16)/255
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(canal(codigo[i:i+2]) for i in (0,2,4))+(1,)


class Red:
    def __init__(self, tree):
        self.t = tree

    def conectar(self, dato, entrada):
        if isinstance(dato,bpy.types.NodeSocket):
            self.t.links.new(dato,entrada)
        else:
            entrada.default_value = dato

    def nodo(self, tipo, nombre, *ins):
        n = self.t.nodes.new("CompositorNode"+tipo)
        n.name = n.label = nombre
        for i, valor in enumerate(ins):
            self.conectar(valor,n.inputs[i])
        return n

    def orden(self):
        # Profundidad de cada operación y filas por columna, también dentro de los grupos.
        niveles, filas = {}, {}
        def colocar(n):
            if n not in niveles:
                col = 1+max((colocar(l.from_node) for i in n.inputs for l in i.links),default=-1)
                fila = filas.get(col,0)
                n.location = (col*260,-fila*465)
                n.width = 213
                filas[col],niveles[n] = fila+1,col
            return niveles[n]
        for n in self.t.nodes:
            colocar(n)

    def mezclar(self, base, capa, cantidad, modo="MIX", nombre="Mezcla"):
        n = self.nodo("MixRGB",nombre,cantidad,base,capa)
        n.blend_type = modo
        return n.outputs[0]

    def math(self, a, op, b, c=None, limitar=False):
        n = self.nodo("Math",op)
        n.operation,n.use_clamp = op,limitar
        for i, x in enumerate((a,b,c)):
            if x is not None:
                self.conectar(x,n.inputs[i])
        return n.outputs[0]

    def escalar(self, x, m, b=0., limitar=False):
        return self.math(x,"MULTIPLY_ADD",m,b,limitar)

    def separar(self, x):
        return self.nodo("SeparateColor","Separar canales",x).outputs[:3]

    def papel(self, im):
        n = self.nodo("Image",im.name)
        n.image = im
        return self.separar(n.outputs[0])

    def borrar(self,x,dx,dy,nombre="Fundido"):
        n = self.nodo("Blur",nombre,x)
        n.filter_type="GAUSS"
        n.inputs["Size"].default_value=(dx,dy)
        return n.outputs[0]

    def rampa(self,x,tabla,nombre):
        n = self.nodo("ValToRGB",nombre,x)
        col = n.color_ramp
        col.interpolation="EASE"
        col.elements.remove(col.elements[-1])
        for i,(pos,color) in enumerate(tabla):
            punto = col.elements.new(pos) if i else col.elements[0]
            punto.position,punto.color = pos,color
        return n.outputs[0]

    def grupo(self,nombre,fuentes,funcion,apagar=False):
        t = bpy.data.node_groups.new(nombre, "CompositorNodeTree")
        for entrada in fuentes:
            t.interface.new_socket(name=entrada,in_out="INPUT",socket_type="NodeSocketColor")
        t.interface.new_socket(name="Imagen",in_out="OUTPUT",socket_type="NodeSocketColor")
        ini,fin = t.nodes.new("NodeGroupInput"),t.nodes.new("NodeGroupOutput")
        red = Red(t)
        img = funcion(red,*(ini.outputs[k] for k in fuentes))
        t.links.new(img,fin.inputs[0])
        red.orden()
        n = self.nodo("Group",nombre)
        n.node_tree = t
        n.mute = apagar
        for k,v in fuentes.items():
            self.conectar(v,n.inputs[k])
        return n.outputs[0]


def componer(sc, args, params, archivo=None):
    sc.use_nodes = sc.render.use_compositing = True
    t = sc.node_tree
    t.nodes.clear()
    red = Red(t)
    cod = sc.name
    ajuste,analog,pastel = params[cod],params["analogico"],params["pastel"]
    ancho = sc.render.resolution_x
    s = ancho/1280
    optica,gesto,cortes,margen = soporte(ancho)
    colores = {k:lineal(v) for k,v in params["paleta_sRGB"].items()}
    if archivo:
        plate = red.nodo("Image","Negativo y pases")
        plate.image = bpy.data.images.load(str(archivo))
    else:
        plate = red.nodo("RLayers","Negativo y pases")
    a = plate.outputs[0]
    zonas, cera = plate.outputs["Zonas"],plate.outputs["Cera"]

    def color(r, img, mascara):
        # Tintas en luz lineal. La rampa modula el color conservando el relieve.
        y = r.nodo("RGBToBW","Luminancia de la escena",img).outputs[0]
        clave = r.math(y,"DIVIDE",r.math(y,"ADD",.055 if cod!="E08" else .035))
        def tono(n):
            rgb = colores[n][:3]
            lum = sum(a*b for a,b in zip(rgb,(.2126,.7152,.0722)))
            return tuple(v/lum for v in rgb)+(1,)
        bajo,medio,alto = ajuste["tintas"]
        tintas = r.rampa(clave,[(0,tono(bajo)),(.42,tono(medio)),(.77,tono(alto)),
                                 (1,tono("crema"))],"Sombra · medios · luz")
        fuerza = ajuste["mezcla"]
        if cod=="E08":
            # Proteger las islas de fuego. Una sombra rojiza no es una sombra de luna.
            rojo,_,azul = r.separar(img)
            calido = r.escalar(r.math(rojo,"SUBTRACT",azul),86,0,True)
            fuerza = r.escalar(calido,-fuerza*.89,fuerza)
        matiz = r.mezclar(img,tintas,fuerza,"MULTIPLY","Paleta del autor")
        cuerpo,piel,_ = r.separar(mascara)
        if cod=="E02":
            matiz = r.mezclar(matiz,tono("oxido"),r.escalar(r.math(cuerpo,"SUBTRACT",piel),.072),"MULTIPLY","Óxido en la lana")
        if cod=="E01":
            matiz = r.mezclar(matiz,tono("siena"),r.escalar(cuerpo,.12),"MULTIPLY","Siena bajo el frío")
        matiz = r.mezclar(matiz,img,r.escalar(piel,.61),nombre="Piel sin el tinte de la lana")
        matiz = r.mezclar(matiz,tono("crema"),r.escalar(piel,.25),"MULTIPLY","Piel al fondo de la sombra")
        matiz = r.nodo("HueSat","Conservar el color",matiz,.5,ajuste["saturacion"],1.04).outputs[0]
        return matiz

    def halo(r,img):
        n = r.nodo("Glare","Difusión en el vano o la llama",img)
        n.glare_type,n.quality = "FOG_GLOW","HIGH"
        for k,v in {"Threshold":ajuste["umbral_halo"],"Size":.56,"Strength":analog["halo"],
                    "Smoothness":.18,"Tint":colores["celeste" if cod=="E01" else "crema"]}.items():
            n.inputs[k].default_value = v
        return n.outputs[0]

    def vineta(r,img):
        _,caida,_ = r.papel(optica)
        return r.mezclar(img,(0,0,0,1),r.escalar(caida,analog["vineta"]),nombre="Esquinas")

    def inestabilidad(r,img):
        d = s*analog["inestabilidad_px"]
        n = r.nodo("Translate","Arrastre subpíxel",img)
        n.interpolation = "BILINEAR"
        for i,expr in enumerate(("sin(frame*2.37)","cos(frame*1.86)"),1):
            n.inputs[i].driver_add("default_value").driver.expression = f"{d:.6f}*{expr}"
        borde = r.papel(margen)[0]
        return r.mezclar(img,n.outputs[0],borde,nombre="Conservar el área de cámara")

    def grano(r,img):
        plata,_,_ = r.papel(optica)
        k = analog["grano"]*5.4
        return r.mezclar(img,r.escalar(plata,k,1-.5*k),1,"MULTIPLY","Grano de densidad")

    def pintura(r,img,zonas,cera):
        cuerpo,piel,especial = r.separar(zonas)
        veta,relieve,presion = r.separar(cera)
        _,_,fibra = r.papel(optica)
        dx,dy,trazo = r.papel(gesto)
        surco,velo,rayas = r.papel(cortes)
        ancho_dedo = max(2,round(ajuste["kuwahara"]*s))
        k = r.nodo("Kuwahara","Fundido a favor de la forma",img)
        k.variation = "ANISOTROPIC"
        k.inputs["Size"].default_value = ancho_dedo
        k.inputs["Uniformity"].default_value = 4
        k.inputs["Sharpness"].default_value = .55
        k.inputs["Eccentricity"].default_value = .86
        masa = k.outputs[0]
        # Fundido más ancho en la almohada y la cara. La mano no dibuja contornos.
        dedo = r.borrar(masa,23*s,12*s,"Arrastre lateral del dedo")
        mezcla = r.escalar(piel,.51,.11)
        if cod=="E01":
            mezcla = r.math(mezcla,"ADD",r.escalar(cuerpo,.29),limitar=True)
        masa = r.mezclar(masa,dedo,r.borrar(mezcla,9*s,9*s),nombre="Perder los rasgos")
        # La cera se rompe donde cambia la presión sobre el diente.
        local = r.math(veta,"ADD",presion)
        # En cielo abierto no hay instante de intersección ni pase de material.
        vacio = r.escalar(local,-3,1,True)
        local = r.math(local,"ADD",vacio)
        accion = r.escalar(local,1.25,-.75)
        accion = r.math(r.escalar(trazo,1.4,-.7),"ADD",accion)
        opacidad = r.escalar(accion,pastel["cera"],1-.5*pastel["cera"])
        opacidad = r.math(opacidad,"MAXIMUM",.24)
        masa = r.mezclar(masa,opacidad,1,"MULTIPLY","Densidad de la cera")
        # Capa de fondo. El raspado sustrae la película superior en vez de perfilar los objetos.
        bajo = r.mezclar(dedo,colores["ocre" if cod=="E08" else "verde_azulado"],.5,
                         "MULTIPLY","Color bajo la cera")
        bajo = r.mezclar(bajo,(2.55,2.55,2.55,1),1,"MULTIPLY","Luz que asoma")
        masa = r.mezclar(masa,bajo,r.escalar(surco,.52),nombre="Raspado seco")
        if cod=="E01":
            lavar = r.math(cuerpo,"MULTIPLY",velo)
            masa = r.mezclar(masa,colores["violeta"],r.escalar(lavar,pastel["veladura"]),
                             nombre="Veladura de violeta sobre siena")
        if cod=="E02":
            # El desnivel de la capa se lee por la diferencia entre dos flancos.
            lado = r.nodo("Translate","Labio del empaste",veta,1.6*s,-2.4*s).outputs[0]
            desnivel = r.math(veta,"SUBTRACT",lado)
            carga = r.math(desnivel,"MULTIPLY",r.math(cuerpo,"SUBTRACT",piel))
            patron = r.escalar(carga,7*pastel["empaste"],1)
            masa = r.mezclar(masa,patron,1,"MULTIPLY","Empaste de la ropa")
            carbon = r.escalar(relieve,4,-1)
            masa = r.mezclar(masa,img,r.escalar(r.borrar(especial,8*s,8*s),.37),nombre="Conservar el plano de la laja")
            masa = r.mezclar(masa,carbon,especial,"MULTIPLY","Frotado de la laja")
            reserva = r.escalar(r.borrar(especial,40*s,15*s),pastel["reserva"])
            masa = r.mezclar(masa,colores["papel"],reserva,nombre="Reserva futura")
        if cod=="E08":
            raspa = r.escalar(r.borrar(especial,8*s,16*s),3,0,True)
            tapar = r.mezclar(masa,(.0009,.0006,.0017,1),raspa,nombre="Capa de negro")
            hendidura = r.math(rayas,"MULTIPLY",raspa)
            fondo = r.mezclar(img,colores["ocre"],.47,nombre="Fuego bajo el negro")
            abrir = r.escalar(hendidura,pastel["esgrafiado"])
            masa = r.mezclar(tapar,fondo,abrir,nombre="Incisión vertical sobre el fuego")
        v = r.nodo("CombineXYZ","Dirección del dedo",r.escalar(dx,2,-1),r.escalar(dy,2,-1))
        ancho = pastel["arrastre_px"]*s
        roto = r.nodo("Displace","Deshacer el borde",masa,v.outputs[0],ancho,ancho*.84).outputs[0]
        roto = r.mezclar(masa,roto,r.papel(margen)[0],nombre="Hasta el borde")
        d = pastel["diente"]
        rugoso = r.escalar(fibra,3*d,1-1.5*d)
        return r.mezclar(roto,rugoso,1,"MULTIPLY","Poros del papel")

    b = red.grupo("01 · Color",{"Imagen":a,"Zonas":zonas},color)
    for j,(efecto,funcion) in enumerate((("halo",halo),("vineta",vineta),
                                      ("inestabilidad",inestabilidad),("grano",grano)),2):
        b = red.grupo(f"0{j} · {efecto}",{"Imagen":b},funcion,efecto in args.apagar)
    c = red.grupo("06 · Pastel "+cod,{"Imagen":b,"Zonas":zonas,"Cera":cera},pintura)
    red.nodo("Composite","Cuadro",c)
    out = red.nodo("OutputFile","Tres estados")
    out.base_path = str(args.salida)
    out.format.file_format, out.format.color_mode, out.format.color_depth = "PNG","RGB","8"
    out.format.compression = 91
    out.file_slots[0].path = cod+"_A_luz_"
    red.conectar(a,out.inputs[0])
    for sufijo, socket in zip(("B_color","C_pastel"),(b,c)):
        red.conectar(socket,out.file_slots.new(cod+"_"+sufijo+"_"))
    red.orden()
    return out


def ejecutar(sc,args,p,cache):
    if args.guardar:
        out = componer(sc,args,p)
        out.base_path = "//render/"
        sc.render.filepath = "//render/"+sc.name+"_"
        bpy.ops.wm.save_as_mainfile(filepath=str(args.guardar/(sc.name+".blend")),compress=True)
        out.base_path = str(args.salida)
    if not args.guardar or args.fase=="componer":
        componer(sc,args,p,cache if args.fase=="componer" else None)
    sc.frame_set(1)
    bpy.ops.render.render()
    for sufijo in ("A_luz","B_color","C_pastel"):
        nombre = args.salida/(sc.name+"_"+sufijo)
        png = Path(str(nombre)+"_0001.png")
        with png.open('rb') as f:
            f.seek(16)
            w,h = (int.from_bytes(f.read(4),"big") for _ in range(2))
        if (w,h)!=(args.ancho,args.ancho*3//4):
            raise ValueError(f"El compositor cambió el tamaño de {png} a {w} × {h}")
        png.replace(nombre.with_suffix(".png"))
