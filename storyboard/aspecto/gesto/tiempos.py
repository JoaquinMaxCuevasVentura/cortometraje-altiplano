"""Cadencia en los dos encuadres. Porcentajes y recorte comunes a Cycles y al montaje."""
# Cuadros desde 1. El final de cada intervalo es exclusivo.
ENTRA,SALE=109,181
PARPADO={1:0,337:1,338:2,342:1,344:0}


def cadencia():
    tramos=[(1,37,3),(37,193,2),(193,217,3),(217,289,2),
            (289,337,3),(337,338,1),(338,344,2),(344,407,3),(407,409,2)]
    return [f for a,b,p in tramos for f in range(a,b,p)]


BORDE=(.139,.755,.127,.831)
EV_DETALLE=.48
