"""Abre los editables entregados y compara las dos cámaras de la rima en Blender."""
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector,noise

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from planos import PLAN,ELEGIDAS,AQUI,base,firma


def puesta(sc):
    def matriz(o):
        return [v for fila in o.matrix_world for v in fila]
    sc.frame_set(1)
    cam=sc.camera
    valores={"cámara":matriz(cam)+[cam.data.lens,cam.data.sensor_width,cam.data.shift_x,
             cam.data.shift_y,sc.view_settings.exposure,sc.render.resolution_x,
             sc.render.resolution_y,sc.render.pixel_aspect_x,sc.render.pixel_aspect_y]}
    for o in sc.objects:
        if o.type=="LIGHT" and not o.hide_render:
            datos=o.data
            valores[o.name]=matriz(o)+[datos.energy,*datos.color,
                getattr(datos,"size",0),getattr(datos,"size_y",0),
                getattr(datos,"angle",0),getattr(datos,"shadow_soft_size",0)]
    return valores


def muestras(sc):
    m=sc.objects["Harina en el vano"].data
    v=np.empty((len(m.vertices),5),dtype="f")
    xyz=np.empty(len(v)*3,dtype="f")
    m.vertices.foreach_get("co",xyz)
    v[:,:3]=xyz.reshape((-1,3))
    for i,k in enumerate(("Depósito","Compresión")):
        x=np.empty(len(v),dtype="f")
        m.attributes[k].data.foreach_get("value",x)
        v[:,i+3]=x
    return v


def auditar():
    privado=AQUI.parent/"privado"
    firmas,harina={},{}
    diferencias=[]
    for cod in sorted(set(PLAN)|{"E01","E02","E08"}):
        carpeta="continuidad" if cod in PLAN else "camara-luz"
        anterior=privado/carpeta/"blender"/(cod+".blend")
        if anterior.is_file():
            bpy.ops.wm.open_mainfile(filepath=str(anterior))
            antes=puesta(bpy.context.scene)
        archivo=privado/"continuidad"/"revision"/"blender"/(cod+".blend")
        bpy.ops.wm.open_mainfile(filepath=str(archivo))
        sc=bpy.context.scene
        sc.frame_set(1)
        cam=sc.camera
        if anterior.is_file():
            despues=puesta(sc)
            assert set(antes)==set(despues),(cod,antes.keys(),despues.keys())
            delta=max(abs(a-b) for k in antes for a,b in zip(antes[k],despues[k]))
            print("COTEJO",cod,delta,flush=True)
            assert delta<1e-4,(cod,delta)
            diferencias.append(delta)
        if cod in ("E03","E12","E13b"):
            harina[cod]=muestras(sc)
        p=ELEGIDAS["E01"] if cod=="E11" else PLAN[cod] if cod in PLAN else ELEGIDAS[cod]
        origen,mira=Vector(p["camara"]),Vector(p["mira"])
        noise.seed_set(1920)
        for v in (origen,mira):
            if cod in ("E04","E08","E10"):
                v.z+=base.altura(v.x,v.y)
            if cod in ("E05","E06","E13"):
                v.z+=base.altura(9.5,7.85)
        assert not sc.use_nodes and not sc.render.use_compositing and not sc.view_layers[0].aovs
        assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(1280,960,100)
        assert sc.render.pixel_aspect_x==sc.render.pixel_aspect_y
        assert abs(cam.data.lens-p["mm"])<1e-4 and abs(cam.data.sensor_width-36)<1e-4
        assert (cam.matrix_world.translation-origen).length<1e-4
        assert (cam.matrix_world.to_quaternion() @ Vector((0,0,-1))-(mira-origen).normalized()).length<1e-4
        assert abs(sc.view_settings.exposure-p.get("ev",p.get("exposicion")))<1e-4
        if cod in ("E01","E11"):
            firmas[cod]=firma(sc)
        nombres=[o.name for o in sc.objects if o.type=="LIGHT" and not o.hide_render]
        assert nombres
        print("CONFORME",cod,cam.data.lens,"mm",nombres,flush=True)
    if diferencias:
        print("Puesta frente a los originales",len(diferencias),"máximo",max(diferencias))
    from harina import PASOS
    assert np.array_equal(harina["E03"],harina["E12"])
    a,b=harina["E03"],harina["E13b"]
    x,y,z,carga,apoyo=b.T
    lejos=np.ones(len(b),dtype=bool)
    for u,v,_,tam in PASOS:
        r=np.hypot(x-u,y-v)
        assert (apoyo[r<.018*tam]>.5).any()
        lejos &= r>.107
    assert np.max(np.abs(a[lejos]-b[lejos]))<1e-5
    assert 0<z.max()<.004 and np.all((carga>=0)&(carga<=1))
    print("UMBRAL",len(b),"vértices. E03 y E12 idénticas. Espesor máximo en mm",float(z.max()*1000))
    error=max(abs(a-b) for a,b in zip(firmas["E01"],firmas["E11"]))
    assert error<1e-4
    print("E01 y E11 guardadas · desviación máxima",error,flush=True)


if __name__=="__main__":
    auditar()
