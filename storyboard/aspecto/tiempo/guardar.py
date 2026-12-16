"""Dos proyectos completos. Los marcadores, el sonido y las curvas viven en cada copia."""
from pathlib import Path
import sys
import subprocess
import bpy

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reloj import BASE, SALIDA, N, FPS, INICIO, OJO
from consulta import preparar


def guardar():
    sc=preparar(960)
    bpy.context.preferences.filepaths.save_version=0
    audio=SALIDA/'Consulta.flac'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(INICIO),'-i',str(BASE/'Cuentan.wav'),
                    '-t',str(N//FPS),'-c:a','flac',str(audio)],check=True)
    secuencias=sc.sequence_editor_create().strips
    secuencias.new_sound('01:27–02:37 · voces pendientes',str(audio),1,1)
    sc.render.use_sequencer=False
    sc.cycles.samples=12
    sc['voz']='Es el kirki · 541 a 612. ¿Pasa una hora? No lo sé · 1081 a 1200. Sin grabar.'
    sc['materia']='[HIPÓTESIS SIN FUENTE LOCAL] Forma del tokoro, agarre, ropa y actuación.'
    sc['origen']='Cuentan · E02 · 01:27 a 02:37 · 24 cuadros/s'
    bpy.ops.file.pack_all()
    for variante in ('parpadeo','consulta'):
        if variante=='consulta':
            for marca in list(sc.timeline_markers):
                if marca.frame in OJO:
                    sc.timeline_markers.remove(marca)
            for f in OJO:
                sc.view_settings.keyframe_delete(data_path='exposure',frame=f)
        sc.frame_set(1)
        sc.render.filepath='//fotogramas/'+variante+'-'
        bpy.ops.wm.save_as_mainfile(filepath=str(SALIDA/f'E02-{variante}.blend'),compress=True)


if __name__=='__main__':
    guardar()
