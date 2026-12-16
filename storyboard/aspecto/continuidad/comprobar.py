"""Verifica los archivos PCM entregados, no las matrices anteriores a exportar."""
import argparse
import json
import sys
import wave
from pathlib import Path

import numpy as np
sys.dont_write_bytecode=True
from mezcla import INICIO, m, n, SR, T, PLAN, segundo, sin_texto
from fuera_de_campo import ROTULOS


def comprobar(raiz):
    def archivo(k):
        return raiz/(k+".wav")

    def formato(k):
        with wave.open(str(archivo(k))) as w:
            assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(2,SR,3)
            return w.getnframes()

    def tramo(k,a,b):
        with wave.open(str(archivo(k))) as w:
            w.setpos(n(a))
            z=w.readframes(n(b)-n(a))
        assert len(z)==6*(n(b)-n(a))
        return z

    def silencio(k,a,b):
        z=tramo(k,a,b)
        assert not np.any(np.frombuffer(z,np.uint8)),(k,a,b)
        print(k,a,b,"· 0 en ambos canales ·",len(z)//6,"muestras por canal")

    assert m.FPS==24 and SR%m.FPS==0
    canales=["Musica","Ambientes","Efectos"]
    largo=n(m.TOTAL)
    for k in canales+["Cuentan"]:
        assert formato(k)==largo
    # Solo en las ventanas de montaje puede haber señal musical.
    ultimo=0
    for p in PLAN["pasajes"]:
        a,b=segundo(p["desde"]),segundo(p["hasta"])
        assert ultimo<=a<b
        if a>ultimo:
            silencio("Musica",ultimo,a)
        assert np.any(np.frombuffer(tramo("Musica",a,b),np.uint8))
        ultimo=b
    silencio("Musica",ultimo,m.TOTAL)
    for k in ["E04","E05","E10","E13","E13b","FIN"]:
        silencio("Musica",INICIO[k],INICIO[k]+T[k]["duracion"])
    for k,marca in [("E01","gallo"),("E02","chirrido"),("E10","agua_y_pasos")]:
        clave=next(txt for txt,v in ROTULOS.items() if v==marca)
        e=next(s for s in T[k]["sdh"] if clave in s["texto"])
        a=INICIO[k]+e["t"]
        assert any(tramo("Efectos",a,a+e["d"]))
        if k=="E10":
            assert any(tramo("Efectos",a+4,a+6))
        print(k,marca,a,a+e["d"])
    assert len(list(sin_texto()))==2
    a=INICIO["E03"]
    golpes=[e["t"] for e in T["E03"]["sonidos"] if e["tipo"]=="golpe"]
    silencio("Musica",a+min(golpes)-1,a+max(golpes)+1)
    for g in golpes:
        assert any(tramo("Efectos",a+g,a+g+.2))
    a=INICIO["E07"]
    assert T["E07"]["imagen"][1]["t"]==74
    silencio("Cuentan",a+66,a+74)
    a,b=INICIO["E08"],INICIO["E09"]
    paso=next(e["t"] for e in T["E08"]["sonidos"] if e["tipo"]=="paso")
    for k in canales[:2]:
        silencio(k,a+14,b)
    silencio("Cuentan",a+14,a+paso)
    assert any(tramo("Cuentan",a+paso,a+paso+.8))
    silencio("Cuentan",a+paso+.8,b)
    silencio("Musica",b+42,INICIO["E10"])
    silencio("Cuentan",b+42,b+50)
    assert any(tramo("Cuentan",b+50,b+59))
    silencio("Cuentan",b+59,INICIO["E10"])
    elegida="Creditos-"+PLAN["creditos"]["elegida"]
    total=formato("Cuentan-con-creditos")
    assert total==largo+formato(elegida)
    for k in ("1","2"):
        assert tramo("FIN-"+k,0,T["FIN"]["duracion"])==tramo("Cuentan",INICIO["FIN"],m.TOTAL)
        assert formato("FIN-"+k)==formato("Creditos-"+k)+n(T["FIN"]["duracion"])
    for i in range(0,m.TOTAL,15):
        j=min(m.TOTAL,i+15)
        assert tramo("Cuentan-con-creditos",i,j)==tramo("Cuentan",i,j)
    assert tramo("Cuentan-con-creditos",m.TOTAL,total/SR)==tramo(elegida,0,formato(elegida)/SR)
    medidas=json.loads((raiz/"medidas.json").read_text())
    print(medidas["mediciones"])
    for k,v in medidas["mediciones"].items():
        assert v["Peak"]<=-2 and abs(v["I"]-(-26 if k.startswith("Creditos") else -23))<1
    print("Conforme ·",largo,"muestras por canal · con créditos",total)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("directorio",type=Path)
    comprobar(ap.parse_args().directorio)
