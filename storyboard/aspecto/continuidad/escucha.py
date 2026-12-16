"""Empaqueta una escucha local con los inicios de A, el texto y los dos cierres."""
import argparse
import base64
import csv
import io
import json
import subprocess
import sys
import wave
from pathlib import Path
from PIL import Image

sys.dont_write_bytecode=True
from mezcla import AQUI, T, m, INICIO, PLAN, segundo, sin_texto


def reloj(s):
    t=round(s*m.FPS)
    return f"{t//(3600*m.FPS):02}:{t//(60*m.FPS)%60:02}:{t//m.FPS%60:02}:{t%m.FPS:02}"


def b64(x):
    return base64.b64encode(x).decode("ascii")


def foto(c,inicio,cuadros):
    ruta=cuadros/(c+"_A_luz.png")
    im=Image.open(ruta)
    assert im.size==((1280,960) if inicio else (832,624)) and ruta.stat().st_size<3000000
    jpg=io.BytesIO()
    im.save(jpg,format="JPEG",quality=89,subsampling=0)
    return "data:image/jpeg;base64,"+b64(jpg.getvalue())


def generar(raiz,cuadros=AQUI/"render"):
    tomas=[]
    voz=[]
    for c,t in T.items():
        inicio=INICIO[c]
        toma=dict(t,inicio=inicio)
        if c.startswith("E"):
            toma["fotos"]={c:foto(c,True,cuadros)}
            toma["cortes"]=[]
            for e in t["imagen"]:
                nombre=e["fuente"].split(":")[-1]
                if nombre!=c:
                    toma["fotos"][nombre]=foto(nombre,False,cuadros)
                toma["cortes"].append([e["t"],nombre])
            if c=="E08":
                toma["fotos"]["E08previa"]=foto("E08previa",False,cuadros)
                toma["cortes"]=[[0,"E08previa"],[14,"E08"]]
        tomas.append(toma)
        for s in t.get("subs",[]):
            a=inicio+s["t"]
            voz.append([c,reloj(a),reloj(a+s["d"]),s["quien"],s.get("original",""),s["texto"]])
    lineas=len(voz)
    for c,a,b,nombre in sin_texto():
        voz.append([c,reloj(a),reloj(b),nombre,"",""])
    voz.sort(key=lambda fila:fila[1])
    with (raiz/"Voces.csv").open("w",encoding="utf-8-sig",newline="") as archivo:
        escritor=csv.writer(archivo)
        escritor.writerow(["Toma","Entrada 24 fps","Salida 24 fps","Voz","Original","Texto"])
        escritor.writerows(voz)
    m.SALIDA=raiz
    m.srt()
    pasajes=[dict(p,a=segundo(p["desde"]),b=segundo(p["hasta"])) for p in PLAN["pasajes"]]
    with wave.open(str(raiz/"Creditos-1.wav")) as f:
        duracion=f.getnframes()/f.getframerate()
    tomas.append({"codigo":"Créditos","inicio":m.TOTAL,"duracion":duracion})
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(raiz/"FIN-2.wav"),"-b:a","192k",
                   str(raiz/"FIN-2.mp3")],check=True)
    datos={"tomas":tomas,"musica":pasajes,"fin":INICIO["FIN"],"creditos":m.TOTAL}
    html=(AQUI/"escucha.html").read_text(encoding="utf-8")
    html=html.replace("/*DATOS*/null",json.dumps(datos,ensure_ascii=False).replace("</","<\\/"))
    for clave,ruta in (("AUDIO1","Escucha.mp3"),("AUDIO2","FIN-2.mp3")):
        html=html.replace(clave,b64((raiz/ruta).read_bytes()))
    (raiz/"Cuentan.html").write_text(html,encoding="utf-8")
    print(sum(len(t.get("fotos",{})) for t in tomas),"cuadros ·",lineas,"entradas con texto ·",len(voz)-lineas,"sin texto ·",len(pasajes),"pasajes")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("directorio",type=Path)
    ap.add_argument("--cuadros",type=Path,default=AQUI/"render")
    args=ap.parse_args()
    generar(args.directorio,args.cuadros)
