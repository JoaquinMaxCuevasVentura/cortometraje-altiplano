"""Entrega de los editables y de la línea de tiempo. Las imágenes no entran en Git."""
import argparse
import io
import json
import tarfile
from pathlib import Path

def paquete(raiz,archivo):
    partes = sorted(raiz.glob('E*/reloj.json'))
    assert len(partes)==14
    hoja = json.loads((Path(__file__).resolve().parents[2]/'montaje.json').read_text(encoding='utf8'))
    texto = ['Lakani phaxi (La boca de agosto)','',
             'Corte de cámara · Blender 4.5 LTS · 4:3 · 24 cuadros por segundo.',
             'Abrir el .blend de cada toma y reproducir desde el cuadro 1.',
             'Las pausas entre poses forman parte de la actuación. No activar interpolación.',
             'Los segundos de entrada se cuentan desde el primer negro de la película.',
             'La mezcla continua, los cortes a negro, el blanco y las cartelas van en el MP4.',
             'Para el detalle del costado ir al cuadro 793 de E01. Para la plaza, al 1033 de E06 y al 865 de E08.',
             'Las voces siguen siendo de referencia.','']
    t = 0
    for region in hoja['tomas']:
        e = region['codigo']
        if e.startswith('E'):
            reloj = json.loads((raiz/e/'reloj.json').read_text(encoding='utf8'))
            assert reloj['cuadros']==region['duracion']*24
            texto.append(f"{t//60:02}:{t%60:02}   {e:4}   {reloj['cuadros']:4} cuadros")
        t += region['duracion']
    assert t==764
    with tarfile.open(archivo,'w:xz',preset=4) as tar:
        datos = ('\n'.join(texto)+'\n').encode('utf8')
        i = tarfile.TarInfo('lectura.txt')
        i.size = len(datos)
        tar.addfile(i,io.BytesIO(datos))
        for r in partes:
            for p in (r,r.parent/(r.parent.name+'.blend')):
                tar.add(p,arcname=str(p.relative_to(raiz)))
    with tarfile.open(archivo,'r|xz') as tar:
        n=0
        for item in tar:
            if item.name.endswith(('.json','.blend')):
                assert tar.extractfile(item).read()==(raiz/item.name).read_bytes()
                n+=1
        assert n==28
    print('Catorce archivos Blender y sus relojes comprobados.')


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('escenas',type=Path)
    ap.add_argument('archivo',type=Path)
    op=ap.parse_args()
    paquete(op.escenas,op.archivo)
