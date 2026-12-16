"""Apuntes provisionales del exterior. Entran por los rótulos del montaje."""
import numpy as np
from montaje import SR, _filtro


def n(t):
    return round(t*SR)


def exterior(x,retardo,techo):
    """Dos reflexiones después del sonido directo. El exterior se oye desde lejos."""
    z=np.zeros_like(x)
    for d,g in [(0,1),(retardo,.32),(2.17*retardo,.19),(3.66*retardo,.11)]:
        i=n(d)
        z[i:]+=x[:len(x)-i]*g
    return _filtro(z,bajo=techo,alto=190)


def friccion(x,rng,inicio,duracion,alturas,nivel,aspereza):
    t=np.arange(n(duracion))/SR
    u=t/duracion
    f=np.interp(u,np.linspace(0,1,len(alturas)),alturas)
    aire=rng.standard_normal(len(t))
    f*=1+.012*np.sin(t*37)+.1*_filtro(aire,bajo=64)+aspereza*aire
    fase=np.cumsum(f)*(2*np.pi/SR)
    y=sum(a*np.sin(k*fase) for k,a in enumerate([0,.48,1,.67,.24,.18,.07]))
    if aspereza>.28:
        y=.27*y+.45*np.sin(1.02*fase)+.16*np.sin(2.87*fase)
    else:
        y*=.79+.21*np.sin(2*np.pi*(19*t+4*t*t))
    y+=aspereza*3*_filtro(aire,alto=410,bajo=3900)
    y*=.84+.16*np.sin(fase*.49)+1.6*_filtro(aire,bajo=115)
    y*=np.minimum(1,t/.035)*np.minimum(1,(duracion-t)/.08)*np.exp(-u*.83)
    x[n(inicio):n(inicio)+len(t)]+=nivel*y


def gallo(d):
    x=np.zeros(n(d))
    rng=np.random.default_rng(101)
    for nota in [(.12,.25,[345,485,447],.54),(.348,.17,[415,497,519],.73),
                 (.53,.34,[459,617,590,551],1),(.866,1.22,[482,544,518,505,474,442,335],.87)]:
        friccion(x,rng,*nota,.25)
    return exterior(x,.079,1490)


def chirrido(d):
    # La primera fricción se parte. La segunda se arrastra sin llegar a una voz.
    rng=np.random.default_rng(102)
    x=np.zeros(n(d))
    friccion(x,rng,.04,.52,[763,942,872,1081,675],.6,.48)
    friccion(x,rng,.63,.15,[867,699,584],.28,.44)
    friccion(x,rng,1.57,1.27,[418,707,779,694,688,583,631,471],.79,.33)
    friccion(x,rng,3.14,.34,[482,634,407],.28,.38)
    return exterior(x,.057,1440)


def agua_y_pasos(d):
    rng=np.random.default_rng(110)
    x=np.zeros(n(d))
    # El balde corta el agua. El chorro se afina hasta quedar en gotas.
    t=np.arange(len(x))/SR
    nivel=np.interp(t,[0,.09,.31,.52,.75,1.41,2.36,3.45,d],[0,1,.2,.16,.75,.52,.16,0,0])
    x+=nivel*_filtro(rng.standard_normal(len(t)),alto=275,bajo=3800)
    g=np.arange(n(.048))/SR
    for i in rng.integers(0,n(3.36),840):
        f=rng.uniform(280,2430)
        x[i:i+len(g)]+=nivel[i]*rng.uniform(.12,.72)*np.sin(2*np.pi*f*g*(1+7*g))*np.exp(-135*g)
    for inicio in [1.98,2.15,2.23,2.52,2.92]:
        f=rng.uniform(550,1140)
        x[n(inicio):n(inicio)+len(g)]+=.29*np.sin(2*np.pi*f*g*(1+14*g))*np.exp(-89*g)
    # Pisadas sobre tierra. Dos andares más livianos y un pie más lento.
    for inicio,periodo,vol in [(2.08,.481,.4),(2.49,.438,.31),(2.95,.594,.86)]:
        paso=inicio
        while paso<d-.49:
            t=np.arange(n(.22))/SR
            tierra=_filtro(rng.standard_normal(len(t)),bajo=660)
            grano=_filtro(rng.standard_normal(len(t)),alto=590,bajo=2970)
            y=tierra*np.exp(-32*t)*4+grano*np.exp(-((t-.057)/.042)**2)*.5
            y*=.8*vol*rng.uniform(.63,1.28)*np.minimum(t/.006,1)
            x[n(paso):n(paso)+len(t)]+=y
            paso+=periodo+rng.uniform(-.068,.059)
    return exterior(x,.049,1780)


ROTULOS={"un gallo":"gallo","un chirrido":"chirrido","Agua. Dos llamas":"agua_y_pasos"}
SONIDOS={"gallo":gallo,"chirrido":chirrido,"agua_y_pasos":agua_y_pasos}
