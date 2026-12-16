"""Segunda comprobación opcional, sobre archivos guardados. No escribe en los .blend."""
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tomas


def abrir(ruta):
    bpy.ops.wm.open_mainfile(filepath=str(ruta.resolve()), load_ui=False)


def cotejar(carpeta):
    abrir(tomas.RAIZ / "storyboard" / "escenas.blend")
    referencia = {}
    for codigo in tomas.CODIGOS:
        escena = bpy.data.scenes[codigo]
        bpy.context.window.scene = escena
        referencia[codigo] = tomas.medir(escena)

    for codigo in tomas.CODIGOS:
        abrir(carpeta / f"{codigo}.blend")
        escena = bpy.context.scene
        if escena.name != codigo:
            raise ValueError(f"Escena inesperada en {codigo}.blend")
        tomas.comparar(escena, referencia[codigo])
        compartidas = sum(m.users > 1 for m in bpy.data.meshes)
        print(f"{codigo} objetos={len(escena.objects)} mallas_compartidas={compartidas}")

        if codigo == "E01":
            # Solo en memoria, tras cotejar la escena. La siguiente apertura la descarta.
            print("Control negativo con 1 mm de desvío en una copia en memoria", flush=True)
            escena.camera.location.x += .001
            try:
                tomas.comparar(escena, referencia[codigo])
            except ValueError:
                print("Desvío detectado", flush=True)
            else:
                raise AssertionError("No se detectó el cambio de posición en E01")


if __name__ == "__main__":
    cotejar(Path(sys.argv[sys.argv.index("--") + 1]))
