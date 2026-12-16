"""Copia de escucha en MP4. Conserva la duración de cada toma y subtitula las voces pendientes."""
import argparse
import json
import subprocess
import sys
import tempfile
import textwrap
import wave
from pathlib import Path

from PIL import Image,ImageDraw

sys.dont_write_bytecode=True
from mezcla import AQUI,T,m,PLAN


def placa(texto):
    im=Image.new("RGB",(960,720))
    if texto:
        ImageDraw.Draw(im).text((480,360),texto,anchor="mm",fill="#e4ddce",
                               font=m.fuente("InterTight-Variable.ttf",48,500))
    return im


def subtitular(im,voz):
    d=ImageDraw.Draw(im)
    y=672
    lineas=textwrap.wrap(voz["texto"],49)
    if voz.get("original"):
        lineas=[voz["original"]]+lineas
    for linea in reversed(lineas):
        original=linea==voz.get("original")
        fuente=m.fuente("EBGaramond-Italic-Variable.ttf" if original else "InterTight-Variable.ttf",29,500)
        d.text((480,y),linea,anchor="ms",font=fuente,fill="white",stroke_width=2,stroke_fill="black")
        y-=38


def generar(raiz,tmp,cuadros=AQUI/"render"):
    fps=m.FPS
    duracion=0
    archivo=[]
    def segmento(im,largo):
        nonlocal duracion
        nombre=f"{duracion:06d}.png"
        im.save(tmp/nombre,compress_level=1)
        duracion+=largo
        archivo.extend([f"file '{nombre}'","option framerate 24",f"duration {largo/fps:.9f}"])
    for cod,t in T.items():
        cortes={e["t"]:e["fuente"].split(":")[-1] for e in t["imagen"]}
        if cod=="E08":
            cortes={0:"E08previa",14:"E08"}
        if t.get("transicion",{}).get("tipo")=="negro":
            cortes[t["duracion"]-t["transicion"]["dur"]]="negro"
        subs=t.get("subs",[])
        limites=sorted({*cortes,t["duracion"]}|{v for s in subs for v in (s["t"],s["t"]+s["d"])})
        for a,b in zip(limites,limites[1:]):
            c=cortes[max(k for k in cortes if k<=a)]
            if c in ("titulo","fin","negro"):
                im=placa({"titulo":"CUENTAN","fin":"FIN","negro":""}[c])
            else:
                im=Image.open(cuadros/(c+"_A_luz.png")).convert("RGB").resize((960,720),Image.Resampling.LANCZOS)
            for s in m._activos(subs,a):
                subtitular(im,s)
            segmento(im,round(b*fps)-round(a*fps))
    assert duracion==m.TOTAL*fps
    with wave.open(str(raiz/("Creditos-"+PLAN["creditos"]["elegida"]+".wav"))) as w:
        frames=round(w.getnframes()*fps/w.getframerate())
    segmento(placa(""),frames-1)
    segmento(placa(""),1)
    (tmp/"lista.txt").write_text("\n".join(archivo)+"\n")
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(tmp/"lista.txt"),
                    "-i",str(raiz/"Cuentan-con-creditos.wav"),"-map","0:v","-map","1:a","-vf","format=yuv420p,fps=24",
                    "-frames:v",str(duracion),"-threads","2","-c:v","libx264","-preset","veryfast","-crf","17",
                    "-tune","stillimage","-pix_fmt","yuv420p","-g","96","-c:a","aac","-b:a","224k",
                    "-movflags","+faststart",str(raiz/"Cuentan.mp4")],check=True)
    prueba=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",
                                                str(raiz/"Cuentan.mp4")]))
    for s in prueba["streams"]:
        print(s["codec_name"],s["duration"],s["nb_frames"])
        assert abs(float(s["duration"])-duracion/fps)<1/fps


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("directorio",type=Path)
    ap.add_argument("--cuadros",type=Path,default=AQUI/"render")
    args=ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        generar(args.directorio,Path(tmp),args.cuadros)
