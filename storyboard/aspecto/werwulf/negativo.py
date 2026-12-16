"""Volver a revelar el RGB lineal de las copias de continuidad, sin escribir en A."""
from pathlib import Path
import argparse
import bpy
import json
import runpy
import sys

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
PRIVADO = AQUI.parent / 'privado'
BASE = PRIVADO / 'continuidad' / 'revision'
DESTINO = PRIVADO / 'werwulf' / 'lineal'
INICIOS = 'E01 E02 E08 E11 E04 E07 E09 E13b E03 E12 E06 E05 E10 E13'.split()
APOYOS = 'E08previa E07b E02b E05b E03a'.split()


def preparar(sc, codigo):
    assert not sc.use_nodes and not sc.render.use_compositing
    assert sc.render.resolution_x * 3 == sc.render.resolution_y * 4
    sc.frame_set(1)
    cam = sc.camera
    vs = sc.view_settings
    datos = dict(ancho=sc.render.resolution_x, alto=sc.render.resolution_y,
                 lente=cam.data.lens, sensor=cam.data.sensor_width,
                 matriz=[list(fila) for fila in cam.matrix_world],
                 vista=vs.view_transform, aspecto=vs.look, exposicion=vs.exposure,
                 gamma=vs.gamma, muestras=sc.cycles.samples,
                 luces=[o.name for o in sc.objects if o.type == 'LIGHT' and not o.hide_render])
    (DESTINO / (codigo+'.json')).write_text(json.dumps(datos, ensure_ascii=False, indent=2))
    fmt = sc.render.image_settings
    fmt.file_format, fmt.color_mode, fmt.color_depth = 'OPEN_EXR', 'RGB', '16'
    fmt.exr_codec = 'ZIP'
    sc.render.filepath = str(DESTINO / (codigo+'.exr'))


def apoyo(codigo):
    # El guion de apoyo carga su propio .blend. Aislar incluso su ruta de salida
    # por defecto. El manejador persistente solo redirige la captura a EXR.
    sys.path.insert(0, str(AQUI.parent / 'continuidad'))
    import planos
    ruta = DESTINO / 'temporal' / 'privado' / 'continuidad' / 'revision'
    ruta.mkdir(parents=True, exist_ok=True)
    if not (ruta / 'blender').exists():
        (ruta / 'blender').symlink_to(BASE / 'blender', target_is_directory=True)
    planos.AQUI = DESTINO / 'temporal' / 'continuidad'
    @bpy.app.handlers.persistent
    def iniciar(sc, *_):
        preparar(sc, codigo)
    bpy.app.handlers.render_init.append(iniciar)
    argv = sys.argv
    try:
        sys.argv = ['apoyos.py', '--', codigo]
        runpy.run_path(str(AQUI.parent / 'continuidad' / 'apoyos.py'))
    finally:
        sys.argv = argv
        bpy.app.handlers.render_init.remove(iniciar)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('tomas', nargs='*')
    parser.add_argument('--repetir', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    DESTINO.mkdir(parents=True, exist_ok=True)
    for codigo in args.tomas or INICIOS+APOYOS:
        if codigo not in INICIOS+APOYOS:
            parser.error(codigo)
        salida = DESTINO / (codigo+'.exr')
        if salida.exists() and not args.repetir:
            continue
        if codigo in INICIOS:
            bpy.ops.wm.open_mainfile(filepath=str(BASE / 'blender' / (codigo+'.blend')))
            preparar(bpy.context.scene, codigo)
            bpy.ops.render.render(write_still=True)
        else:
            apoyo(codigo)
        assert salida.is_file(), salida
        print('LINEAL', codigo, salida.stat().st_size, flush=True)


if __name__ == '__main__':
    main()
