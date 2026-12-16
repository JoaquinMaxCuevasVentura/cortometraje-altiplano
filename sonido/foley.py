"""Partitura de montaje. Todo el sonido directo procede del banco de grabaciones."""
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy import signal

from base import D,T,INICIO,n,SR,db,eq,fundir,estereo


@lru_cache(None)
def toma(nombre):
    x,sr=sf.read(D/'foley_y_ambientes'/(nombre+'.wav'),dtype='float32')
    if sr!=SR or x.ndim!=1:
        raise ValueError(nombre+' debe estar en mono a 48 kHz')
    x.setflags(write=False)
    return x


def montar(pista):
    marcas=[]
    def poner(esc,t,nombre,pico,desde=0,dur=None,paso=1,pan=0,lp=9500,hp=65,
              entrada=.004,salida=.026,sala=0):
        x=toma(nombre)
        fin=n(desde+dur*paso) if dur else len(x)
        y=x[n(desde):fin]
        if not len(y):
            raise ValueError((nombre,desde))
        if paso!=1:
            y=signal.resample_poly(y,100,round(paso*100))
        y=eq(y,hp,lp)
        if sala:
            # Primeras reflexiones cortas. La puerta y la pared las devuelven de lado.
            z=np.pad(y,(0,n(.23)))
            for tiempo,amp in [(.027,.62),(.061,.39),(.114,.24),(.195,.17)]:
                k=n(tiempo)
                z[k:k+len(y)]+=sala*amp*y
            y=z
        if dur:
            y=y[:n(dur)]
        y=y[:n(T[esc]['duracion']-t)]
        if len(y)==0 or not np.max(abs(y)):
            raise ValueError((esc,t,nombre))
        y=fundir(y,entrada,salida)
        y*=db(pico)/np.max(abs(y))
        a=n(INICIO[esc]+t)
        pista[a:a+len(y)]+=estereo(y,pan)
        marcas.append([esc,round(t,4),nombre,round(len(y)/SR,4),pico])
    # Campos largos, con tomas distintas a cada lado. Ningún grano vuelve a empezar por pose.
    for i,(esc,toma_esc) in enumerate(T.items()):
        d={'E07':66,'E08':12,'E09':42}.get(esc,toma_esc['duracion'])
        interior='int' in toma_esc['ambiente']
        noche='noche' in toma_esc['ambiente']
        techo=-28 if interior else -25
        if noche:
            techo-=5
        inicio=0 if esc in ('VOZ','E05') else 2+(i*11)%28
        ataque=.008 if esc in ('VOZ','E05') else .44
        fin=.008 if esc in ('TITULO','E04','E07','E08','E09') else .65
        if esc=='TITULO':
            inicio=0
        if esc=='VOZ':
            inicio=7
        if esc=='E04':
            inicio=12
        if esc=='E05':
            inicio=52
        poner(esc,0,'campo',techo, inicio,d,pan=-.3,lp=690 if interior else 2400,
              hp=60,entrada=ataque,salida=fin)
        poner(esc,0,'brisa',techo-8, (3*i)%14,d,paso=.59,pan=.61,
              lp=1000 if interior else 4200,entrada=.72,salida=min(.65,fin))
        if esc in ('E04','E06','E07','E10','E13','FIN'):
            poner(esc,0,'paja',techo-8,1,min(d,31),paso=.91,pan=-.5,
                  lp=4500,hp=240,entrada=1.12,salida=1.5)
    poner('VOZ',3,'ladrido',-29,paso=.86,pan=.33,lp=1130,sala=1)
    poner('VOZ',4.61,'perro',-32,7.58,1.53,.88,.35,950,sala=1)
    poner('E01',0,'mujer',-29,9,45,pan=.12,hp=215,lp=5100,entrada=1,salida=2)
    poner('E01',22.22,'tela',-26,paso=.78,pan=.14)
    poner('E01',24.14,'tela',-29,paso=.67,pan=.24)
    poner('E01',39,'gallo',-24,pan=-.34,lp=2260,sala=.85)
    poner('E02',16,'grillo',-29,.96,1.82,.94,-.2,7600)
    poner('E02',18.15,'llanto',-33,1.17,2.92,.89,-.24,1500,hp=380,sala=.9,salida=.56)
    # Inversiones que produjo gesto/actuar.py, en cuadros de la toma de mano a 24 fps.
    fases=[0,8,26,45,62,85,99,115,135,148,163,183,198,221,240,253,270,285,299,311]
    for i,(a,b) in enumerate(zip(fases,fases[1:])):
        t=27+a/24
        d=(b-a)/24
        peso=(-24,-21,-20,-23,-22)[i%5]
        poner('E02',t,'roca',peso,(i*.39)%5.8,d,.69 if i%2 else .77,
              .08,1250,80,d*.24,d*.31)
        poner('E02',t,'laja',peso-4,1.18+1.28*i,d,.83+(i%3)*.08,
              .05,4000,215,d*.15,d*.23)
    for esc,j in [('E03',0),('E09',7)]:
        d=42 if esc=='E09' else 80
        poner(esc,0,'brasas',-29,j,d,.71,.41,7800,200,.2,.008)
    for i,t in enumerate((11.5,13.24,15.49,18.11,20.49)):
        poner('E03',t,'polvo',-29+(i%3),.48+2.6*i,1.4,.82+i*.05,.16,6800,350,.12,.4)
    poner('E03',24.91,'tela',-30,paso=.76)
    for j,t in enumerate((34,34.7)):
        poner('E03',t,'aldaba',-15-j,.277,.6,.82+.06*j,.13,4800,70,.002,.025,.86)
        poner('E03',t,'tabla',-22-j,0,.36,.92,.16,1100)
    poner('E03',39,'racha',-16,25.85,4.5,1,.13,2700,50,.36,.61)
    poner('E03',40.23,'bisagra',-26,.4,.72,.78,.17,2450)
    poner('E03',46.3,'bisagra',-21,0,1.68,1.12,.23,4800)
    poner('E03',48,'paja',-16,11,12,.96,.21,9700,90,.14,.18)
    poner('E03',52.5,'perro',-16,1.5,5.95,.76,.29,3200,sala=.62)
    poner('E03',61.13,'puerta',-21,2.03,1.7,.89,.23,3900)
    poner('E03',69.25,'llama',-31,12.12,1.57,.8,.39,4300,160,.14,.34)
    for t in (13.5,17):
        poner('E04',t,'puerta',-23,2.35,1.58,1 if t==17 else .89,-.26,1090,sala=1)
    for i,t in enumerate([.43,8.93,17.76]):
        poner('E05',t,'tierra',-21-i*2,.23,8.4 if i<2 else 3.2,.9+i*.05,-.4+i*.26,5200)
    poner('E05',32.28,'paso',-20,pan=.28)
    poner('E05',33.41,'paso',-24,paso=.87,pan=.31)
    poner('E05',35.6,'puerta',-16,2.37,1.44,.89,.29,4800,sala=.6)
    poner('E06',20.2,'tela',-29,pan=.15)
    poner('E07',8,'contener',-27,6.3,4.74,pan=-.35,entrada=.15,salida=.43)
    poner('E07',24.4,'mujer',-28,14,3.43,pan=.21,entrada=.24,salida=.35)
    poner('E07',61.6,'tela',-29,.12,.67,.77,-.32)
    poner('E07',74,'brisa',-32,7,16,.68,-.11,3700,95,.68,1.1)
    # La misma campanilla. Solo cambia su distancia a la casa y al camino.
    for esc,t,pico,lp in [('E07',35,-22,6900),('E07',47,-24,5100),('E07',56.5,-21,7800),
                          ('E12',10,-31,2040),('E12',20,-23,6100),('FIN',2,-39,1620)]:
        for i,dt in enumerate((0,.722,1.511,2.197,3.025)[:3 if esc=='FIN' else 5]):
            poner(esc,t+dt,'campana',pico-(0,2,1,3,1)[i],0,1.86,
                  (.85,.84,.86,.85,.84)[i],-.19,lp,110,sala=.88)
    poner('E08',0,'llama',-24,6.7,12,.91,.37,8500,140,.16,.009)
    for t,pico,rate,pan in [(1.2,-17,.71,-.41),(4.6,-21,.62,.42)]:
        poner('E08',t,'cuerno',pico,1.29,3.35,rate,pan,3200 if t<3 else 1650,75,.08,.48,.95)
    poner('E08',10.95,'bisagra',-24,.13,1.05,1.25,.04,3100,salida=.014)
    poner('E08',50.5,'paso',-22,.031,.84,.88,-.12,5700,sala=.27)
    for i,t in enumerate([10,10.74,12.91,13.19,15.02,16.35,20.76,24.35,29.34,31.21]):
        poner('E09',t,'tabla',-22-i%4,0,.46,.61+.07*(i%4),-.24,860,90,sala=1.3)
    for i,t in enumerate((18,19.67,21.27,22.14,24.74,26.06,28.86,31.07,33.12)):
        pos=[.76,2.58,4.2,5.94,7.54,9.4,11.18,12.82,14.78][i]
        poner('E09',t,'piel',-20-i%3,pos-.09,.84,.83+.04*(i%3),-.22,2390,145,sala=1)
    poner('E09',50,'aliento',-23,0,9,1,.09,6900,155,.085,.38)
    poner('E10',10,'agua',-24,2.2,6.9,1,-.17,4600,salida=.32)
    poner('E10',10.4,'tierra',-26,1.04,6.6,.9,.27,3600)
    for t,rate in [(11.72,.88),(14.03,1.04)]:
        poner('E10',t,'camelido',-31,paso=rate,pan=.23,lp=2600,sala=.7)
    poner('E11',.5,'tela',-23,paso=1.14)
    poner('E11',.5,'jadeo',-21,8.01,9,.9,.07,6400,145,.04,.43)
    return marcas
