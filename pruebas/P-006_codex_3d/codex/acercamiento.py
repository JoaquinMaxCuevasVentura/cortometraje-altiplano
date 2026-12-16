"""P-006 opcional · E08, segundos 14 a 18. Dos pasadas fuera de git (INFORME, F)."""
import sys
import subprocess
import wave
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True


def cuadros(carpeta):
    import bpy
    from mathutils import Vector

    sc = bpy.context.scene
    if sc.name != "E08" or sc.camera.name != "Inicio E08":
        raise ValueError("Abre primero E08.blend, generado por tomas.py --guardar")
    # La copia avanza sobre el eje de la cámara. El original se queda en el sitio.
    cam = sc.camera.copy()
    sc.collection.objects.link(cam)
    sc.camera = cam
    p = cam.location.copy()
    direccion = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    for f in range(1, 97):
        # Arranque del recorrido del 30 % en 36 s de animatic.mover_E08.
        u = (f-1) / (36*24)
        avance = .30 * (12.5/direccion.y) * u*u*(3-2*u)
        cam.location = p + avance * direccion
        cam.keyframe_insert(data_path="location", frame=f)
    sc.frame_start, sc.frame_end = 1, 96
    sc.render.fps = 24
    sc.render.use_persistent_data = True
    sc.render.resolution_percentage = 24
    sc.cycles.samples = 2
    sc.render.filepath = str(carpeta / "E08_####")
    bpy.ops.render.render(animation=True)


def montar(carpeta):
    sys.path.insert(0, str(RAIZ/"storyboard"))
    import montaje as m
    import numpy as np

    # Dos distancias de fuego y un fondo continuo. Ninguna voz añadida.
    sonido = m.ambiente("noche_ext", 4, .7)
    for canal in (0, 1):
        fuego = m.chisporroteo(4, 7, .052, llama=1)
        sonido[:, canal] += fuego
        sonido[:, 1-canal] += .36*fuego
    borde = np.linspace(0, 1, m.SR//16)[:, None]
    sonido[:len(borde)] *= borde
    sonido[-len(borde):] *= borde[::-1]
    wav = carpeta/"E08.wav"
    with wave.open(str(wav), "wb") as f:
        f.setparams((2, 2, m.SR, 0, "NONE", ""))
        f.writeframes((np.clip(sonido*4, -1, 1)*32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-n", "-loglevel", "error", "-framerate", "24",
                    "-start_number", "1", "-i", str(carpeta/"E08_%04d.png"),
                    "-i", str(wav), "-frames:v", "96", "-c:v", "libx264", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart",
                    str(carpeta/"E08.mp4")], check=True)


if __name__ == "__main__":
    destino = Path(sys.argv[-1]).resolve()
    if destino.is_relative_to(RAIZ):
        raise ValueError("Indica un directorio de trabajo fuera del repositorio")
    destino.mkdir(exist_ok=True, parents=True)
    if "bpy" in sys.modules:
        cuadros(destino)
    else:
        montar(destino)
