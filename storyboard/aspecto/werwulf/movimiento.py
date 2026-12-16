"""Muestra de la variación del grano. Seis segundos, sin sonido ni movimiento de cámara."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import bpy
import sys
from zipfile import ZipFile

AQUI = Path(__file__).resolve().parent
P = json.loads((AQUI/'revelado.json').read_text())
D = AQUI.parent/'privado'/'werwulf'/P['version']


variante = 'Tierra-mas' if '--mas' in sys.argv else 'T'


def abrir(codigo, temporal, tierra):
    if tierra:
        with ZipFile(D.parent/variante/'Cuentan-Tierra.zip') as z:
            ruta = z.extract('Blender/'+codigo+'.blend', temporal)
    else:
        ruta = D/'blender'/(codigo+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(ruta))
    assert all(n.image.packed_file for n in bpy.context.scene.node_tree.nodes if n.type=='IMAGE')


def muestra(tierra):
    destino = (D.parent/variante if tierra else D)/'Grano-24p.mp4'
    with TemporaryDirectory() as tmp:
        ruta = Path(tmp)/'paso.png'
        cmd = ['ffmpeg','-nostdin','-loglevel','error','-y','-f','image2pipe',
               '-vcodec','png','-framerate','24','-i','pipe:0','-an','-c:v','libx264',
               '-threads','2','-preset','veryfast','-crf','15','-tune','grain',
               '-pix_fmt','yuv420p','-movflags','+faststart',str(destino)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            for codigo in ('E01','E02','E08'):
                abrir(codigo, tmp, tierra)
                sc = bpy.context.scene
                sc.render.filepath = str(ruta)
                sc.render.image_settings.compression = 0
                for f in range(1,49):
                    sc.frame_set(f)
                    bpy.ops.render.render(write_still=True)
                    proc.stdin.write(ruta.read_bytes())
        assert proc.returncode == 0
    print(destino)


if __name__ == '__main__':
    muestra('--tierra' in sys.argv or '--mas' in sys.argv)
