"""Monta los nueve WAV con los tiempos del libro. No escribe sobre el animatic."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(AQUI.parents[1]))
import montaje as m
from fuera_de_campo import ROTULOS, SONIDOS

SR = m.SR
T = {t["codigo"]:t for t in m.TOMAS}
INICIO = dict(zip(T,m.INICIO))
PLAN = json.loads((AQUI/"musica.json").read_text(encoding="utf-8"))
EQ = {
    "voz": (2150, .71, -4), "tokoro": (315, .95, -6), "perro": (540, .85, -5),
    "cuerno": (185, 1.3, -6), "campanilla": (1320, 2, -7), "azotes": (915, .8, -5),
    "viento_afuera": (390, .71, -3), "golpes_lejanos": (88, 1.3, -5)
}


def n(t):
    return round(t*SR)


def segundo(par):
    codigo,t=par
    if not 0<=t<=T[codigo]["duracion"]:
        raise ValueError(par)
    return INICIO[codigo]+t


def leer(raiz):
    archivos={}
    for p in raiz.rglob("*"):
        if p.suffix.lower()!=".wav":
            continue
        k=re.match(r"cue\s*([1-7][AB]?)\b",p.stem,re.I)
        if not k:
            continue
        cue=k[1].upper()
        if cue=="7":
            cue+=re.search(r"opci.n\s*([12])",p.stem,re.I)[1]
        if cue in archivos:
            raise ValueError("Cue duplicado "+cue)
        archivos[cue]=p
    if set(archivos)!=set("12346")|{"5A","5B","71","72"}:
        raise ValueError(f"Se esperaban nueve archivos. Se encontraron {sorted(archivos)}")
    return archivos


def ff(args,x=None):
    return subprocess.run(["ffmpeg","-hide_banner","-nostdin","-y",*args],
                          input=x,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)


PCM=["-f","f32le","-ar",str(SR),"-ac","2","-i","-"]


def procesar(x,filtro):
    datos=ff([*PCM,"-af",filtro,"-f","f32le","-"],x.astype("<f4",copy=False).tobytes()).stdout
    return np.frombuffer(datos,"<f4").reshape(-1,2).copy()


def medir(x):
    args,datos=(["-i",str(x)],None) if isinstance(x,Path) else (PCM,x.astype("<f4",copy=False).tobytes())
    salida=ff([*args,"-af","ebur128=peak=true:framelog=verbose","-f","null","-"],datos)
    s=salida.stderr.decode().split("Summary:")[-1]
    return {k:float(re.search(k+r":\s*([-\d.]+)",s)[1]) for k in ("I","LRA","Peak")}


def borde(x,a,b):
    for dur,z in ((a,x),(b,x[::-1])):
        if dur:
            z[:n(dur)] *= np.sin(np.linspace(0,np.pi/2,n(dur)))[:,None]**2
    return x


def db(valor):
    return 10**(valor/20)


def envolvente(longitud,t0,a,b,antes=.36,despues=.84):
    r=np.zeros(longitud,dtype="f")
    i,j=n(a-t0),n(b-t0)
    a0,b0=max(i-n(antes),0),min(j+n(despues),longitud)
    if b0>a0:
        r[a0:b0]=np.interp(np.arange(a0,b0),[i-n(antes),i,j,j+n(despues)],[0,1,1,0])
    return r


def sin_texto():
    """Indicaciones para grabar E09. Nunca se sintetizan voces."""
    c="E09"
    for campo,clave,nombre in [("sdh","Gritos","Gritos lejanos"),("acciones","No se entiende","Voz de hombre ininteligible")]:
        ev=next(e for e in T[c][campo] if clave in e["texto"])
        a=INICIO[c]+ev["t"]
        yield c,a,a+ev["d"],nombre


def reservas():
    for codigo,t in T.items():
        for ev in t.get("subs",[]):
            a=INICIO[codigo]+ev["t"]
            yield "voz",a,a+ev["d"],9
        for ev in t.get("sdh",[]):
            a=INICIO[codigo]+ev["t"]
            if "perro" in ev["texto"]:
                yield "perro",a,a+ev["d"],7
            if "chirrido" in ev["texto"]:
                yield "voz",a,a+ev["d"],5
        for ev in t.get("sonidos",[]):
            k=ev["tipo"]
            if k in EQ:
                a=INICIO[codigo]+ev["t"]
                yield k,a,a+ev.get("d",3.8 if k=="cuerno" else 4.6),{
                    "tokoro":8,"cuerno":8,"campanilla":7,"viento_afuera":3,
                    "golpes_lejanos":3,"azotes":6}[k]
    for _,a,b,nombre in sin_texto():
        yield "voz",a,b,6 if "Gritos" in nombre else 7


def apartar(x,t0,ambiente=False):
    bajar=np.zeros(len(x),dtype="f")
    bandas={}
    for k,a,b,d in reservas():
        if a>t0+len(x)/SR+1 or b<t0-1:
            continue
        env=envolvente(len(x),t0,a,b)
        bajar=np.maximum(bajar,env*d)
        bandas[k]=np.maximum(bandas.get(k,0),env)
    for k,env in bandas.items():
        f,q,g=EQ[k]
        filtrada=procesar(x,f"equalizer=f={f}:width_type=q:w={q}:g={g}")
        x+=(filtrada-x)*env[:,None]
    x*=db(-bajar[:,None]*(.48 if ambiente else 1))
    return x


def pasaje(archivo,p,t0,duracion=None):
    datos=ff(["-i",str(archivo),"-af","highpass=f=30:p=2,acompressor=threshold=0.28:ratio=1.65:attack=32:release=270",
              "-ar",str(SR),"-ac","2","-f","f32le","-"]).stdout
    i=n(p.get("origen",0))
    x=np.frombuffer(datos,"<f4").reshape(-1,2)[i:].copy()
    if duracion is not None:
        if len(x)<n(duracion):
            raise ValueError(f"Falta audio en {archivo.name}")
        x=x[:n(duracion)]
    borde(x,p["entrada"],p["salida"])
    x*=db(p["lufs"]-medir(x)["I"])
    return apartar(x,t0)


def ladridos(d,lejos):
    """Maqueta de dos o tres ladridos graves. Sin muestras de otros perros."""
    x=np.zeros(n(d))
    for inicio,dur,tono in [(0,.38,189),(1.06,.56,166),(3.57,.82,151)]:
        if inicio+dur>d:
            continue
        t=np.arange(n(dur))/SR
        f=tono*(.79+.46*np.exp(-((t-.073)/.056)**2)-.23*t/dur)
        fase=2*np.pi*np.cumsum(f*(1+.069*m.rng.standard_normal(len(t))))/SR
        y=sum(np.sin(i*fase)/i**.75 for i in range(1,10))
        y*=.71+.29*np.sin(fase*.5)
        y+=.45*m.rng.standard_normal(len(t))
        y*=np.minimum(1,t/.016)*np.exp(-t*3.9/dur)
        x[n(inicio):n(inicio)+len(t)]+=y
    return m._filtro(m._sala(x,1.8,.61),bajo=650 if lejos else 1100,alto=135)[:len(x)]


def paso():
    # Talón en tierra, peso y roce de la suela en un solo apoyo.
    t=np.arange(n(.46))/SR
    rng=np.random.default_rng(808)
    y=.56*np.sin(2*np.pi*(94-49*t)*t)*np.exp(-24*t)
    y+=m._filtro(rng.normal(size=len(t)),bajo=720)*np.exp(-27*t)*3
    roce=m._filtro(rng.normal(size=len(t)),alto=370,bajo=2500)
    y+=roce*(.28*np.exp(-((t-.069)/.043)**2)+.16*np.exp(-((t-.21)/.036)**2))
    return m._sala(y,.33,.21)


def aire(d,apuro=False):
    # Inspiración y salida de aire de distinta duración. La pausa se alarga.
    x=np.zeros(n(d))
    rng=np.random.default_rng(117)
    t=.03
    i=0
    while t<d:
        ciclo=([.92,1.07,1.32,1.04,1.42,1.65,1.88,2.1][min(i,7)] if apuro
               else [3.22,3.61,3.09][i%3])
        for offset,fraccion,corte,g in [(0,.33,2170,.64),(.395,.47,1100,1)]:
            j=n(t+offset*ciclo)
            if j>=len(x):
                continue
            k=min(n(ciclo*fraccion),len(x)-j)
            fase=np.arange(k)/k
            y=m._filtro(rng.normal(size=k),bajo=corte,alto=300)
            y+=.22*m._filtro(rng.normal(size=k),bajo=530,alto=240)*np.sin(fase*23)
            x[j:j+k]+=g*y*np.sin(fase*np.pi)**1.38*np.exp(-fase*.67)*rng.uniform(.72,1.1)
        t+=ciclo
        i+=1
    return x


def piedra(d):
    y=m.tokoro(d)
    t=np.arange(len(y))/SR
    u=t+.092*np.sin(t*3.1)+.053*np.sin(t*1.72)+.11*np.sin(t*1.11)
    return np.interp(u,t,y)*(1-.23*np.cos(t*2.3))


def efecto(ev):
    k,d,l=ev["tipo"],ev.get("d"),ev.get("lejos",False)
    fabricas={
        "campanilla": lambda:m.campanilla(ev.get("golpes",5),l),
        "golpe":m.golpe,"portazo":lambda:m.portazo(l),"rafaga":m.rafaga,
        "tokoro":lambda:piedra(d),"cuerno":lambda:m.cuerno(ev["tono"],l),
        "paso":paso,"golpes_lejanos":lambda:m.golpes_lejanos(d),
        "azotes":lambda:m.azotes(d),"respiracion":lambda:aire(d),
        "jadeo":lambda:aire(d,True),"perro":lambda:ladridos(d,l),
        "brasas":lambda:m.chisporroteo(d,5,.035),
        "antorchas":lambda:m.chisporroteo(d,14,.05,llama=1.0),
        "viento_afuera":lambda:m.ambiente("viento_ext",d,1.3)[:,0]}
    picos={"golpe":-11,"azotes":-17,"perro":-25 if l else -15,"cuerno":-20 if l else -15,
           "paso":-17.5,"portazo":-24 if l else -13,"golpes_lejanos":-20,"rafaga":-12,
           "campanilla":-30 if l else -23,"tokoro":-18,"respiracion":-20,"jadeo":-21,
           "viento_afuera":-19,"brasas":-31,"antorchas":-28}
    picos.update(gallo=-34,chirrido=-34.5,agua_y_pasos=-25)
    y=SONIDOS[k](d) if k in SONIDOS else fabricas[k]()
    y*=db(picos[k])/np.max(np.abs(y))
    if k=="viento_afuera":
        y*=db(-6*envolvente(len(y),0,4.5,10.5,.76,.87))
        y*=np.interp(np.arange(len(y))/SR,[0,.24,d-.48,d],[0,1,1,0])
    pan={"cuerno":.38 if l else -.35,"perro":.25,"paso":-.1,"azotes":-.21,
         "gallo":.22,"chirrido":-.29,"agua_y_pasos":.17}.get(k,0)
    return borde(np.column_stack([y*(1-pan),y*(1+pan)]).astype("f"),.0005,.005)


def ambiente(cod,t):
    t0=INICIO[cod]
    x=m.ambiente(t.get("ambiente","nada"),t["duracion"],t.get("nivel",1)).astype("f")
    x=procesar(x,"highpass=f=45:p=2")*db(-3.5 if t.get("ambiente")=="viento_ext" else -1.5)
    y=np.zeros_like(x)
    eventos=list(t.get("sonidos",[]))
    for e in t.get("sdh",[]):
        if "perro" in e["texto"]:
            eventos.append(dict(e,tipo="perro",lejos=cod=="VOZ"))
        for marca,tipo in ROTULOS.items():
            if marca in e["texto"]:
                eventos.append(dict(e,tipo=tipo))
    for e in eventos:
        if e["tipo"]!="silencio":
            cama=e["tipo"] in ("brasas","antorchas")
            m._pegar(x if cama else y,efecto(e),e["t"])
    apartar(x,t0,True)
    borde(x,.12,.25 if cod!="FIN" else 1.1)
    for e in eventos:
        if e["tipo"]=="silencio":
            i,j=n(e["t"]),n(e["t"]+e["d"])
            borde(x[:i],0,.008)
            x[i:j]=0
            if j<len(x):
                borde(x[j:],.05,0)
            if cod=="E07":
                y[i:j]=0
    if cod=="E08":
        i=n(14)
        borde(x[:i],0,.012)
        x[i:]=0
    return x,y


def wav(path,x):
    with subprocess.Popen(["ffmpeg","-v","error","-y",*PCM,"-c:a","pcm_s24le",str(path)],stdin=subprocess.PIPE) as proc:
        for i in range(0,len(x),n(8)):
            proc.stdin.write(x[i:i+n(8)].astype("<f4",copy=False).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(path)


def render(raiz,out,en_memoria=False):
    out.mkdir(exist_ok=True,parents=True)
    f=leer(raiz)
    m.rng=np.random.default_rng(1920)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        def canal(nombre):
            if en_memoria:
                return np.zeros((n(m.TOTAL),2),dtype="<f4")
            return np.memmap(Path(tmp)/nombre,dtype="<f4",mode="w+",shape=(n(m.TOTAL),2))
        musica,fondo,fx,programa=map(canal,["musica","fondo","fx","mezcla"])
        for p in PLAN["pasajes"]:
            a,b=segundo(p["desde"]),segundo(p["hasta"])
            print("Cue",p["cue"],a,b,flush=True)
            musica[n(a):n(b)]+=pasaje(f[p["cue"]],p,a,b-a)
        for cod,t in T.items():
            print(cod,flush=True)
            i,j=n(INICIO[cod]),n(INICIO[cod]+t["duracion"])
            fondo[i:j],fx[i:j]=ambiente(cod,t)
        # Estos dos cortes mantienen el mismo viento. Cruzar por potencia constante.
        for cod in ("VOZ","E05"):
            i=n(INICIO[cod])
            ancho=n(.42)
            a,b=fondo[i-2*ancho:i-ancho].copy(),fondo[i+ancho:i+2*ancho].copy()
            # Espejos en los bordes exteriores para conservar continuidad de muestra.
            a=np.concatenate([a[::-1],a])
            b=np.concatenate([b,b[::-1]])
            ang=np.linspace(0,np.pi/2,2*ancho)[:,None]
            fondo[i-ancho:i+ancho]=a*np.cos(ang)+b*np.sin(ang)
        for i in range(0,len(programa),n(10)):
            j=i+n(10)
            programa[i:j]=musica[i:j]+fx[i:j]+fondo[i:j]
        wav(Path(tmp)/"base.wav",programa)
        medidas=medir(Path(tmp)/"base.wav")
        ajuste=min(-23-medidas["I"],-2.2-medidas["Peak"])
        print(medidas,"ganancia",ajuste,flush=True)
        for nombre,x in [("Musica",musica),("Ambientes",fondo),("Efectos",fx),("Cuentan",programa)]:
            x*=db(ajuste)
            wav(out/(nombre+".wav"),x)
        cierre=PLAN["creditos"]
        for op in ("1","2"):
            x=pasaje(f["7"+op],cierre,m.TOTAL)
            wav(out/("Creditos-"+op+".wav"),x)
            wav(out/("FIN-"+op+".wav"),np.concatenate([programa[n(INICIO["FIN"]):],x]))
        lista=out/"orden.txt"
        lista.write_text("file 'Cuentan.wav'\nfile 'Creditos-"+cierre["elegida"]+".wav'\n")
        final=out/"Cuentan-con-creditos.wav"
        ff(["-f","concat","-i",str(lista),"-c","copy",str(final)])
        ff(["-i",str(final),"-c:a","libmp3lame","-b:a","192k",str(out/"Escucha.mp3")])
        informe={"originales":{k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in f.items()},
                 "inicio":INICIO,"duracion":m.TOTAL,"ajuste_dB":ajuste,
                 "mediciones":{k:medir(out/(k+".wav")) for k in
                      ("Cuentan","Creditos-1","Creditos-2","Cuentan-con-creditos")}}
        (out/"medidas.json").write_text(json.dumps(informe,indent=2)+"\n")
        print(informe["mediciones"],flush=True)
        # En Windows hay que soltar los archivos mapeados antes de cerrar el directorio temporal.
        del x, musica, fondo, fx, programa


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("wav",type=Path)
    ap.add_argument("--salida",type=Path,default=AQUI.parent/"privado"/"continuidad"/"mezcla")
    ap.add_argument("--en-memoria",action="store_true",help="Usar RAM para las cuatro pistas temporales")
    args=ap.parse_args()
    if args.wav.resolve()==args.salida.resolve():
        ap.error("Separar originales de salidas.")
    render(args.wav,args.salida,args.en_memoria)
