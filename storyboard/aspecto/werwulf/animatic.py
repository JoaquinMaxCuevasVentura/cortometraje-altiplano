"""Copia de escucha de las imágenes seleccionadas con la mezcla privada de continuidad."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent/'continuidad'))
import copia

PRIVADO = AQUI.parent/'privado'
MEZCLA = PRIVADO/'continuidad'/'revision'
TIERRA = PRIVADO/'werwulf'/'Seleccion'


def montar():
    with TemporaryDirectory(dir=TIERRA) as tmp:
        trabajo = Path(tmp)
        for wav in ('Cuentan-con-creditos.wav', 'Creditos-'+copia.PLAN['creditos']['elegida']+'.wav'):
            (trabajo/wav).symlink_to(MEZCLA/wav)
        for f in (TIERRA/'render').glob('E*.png'):
            (trabajo/(f.stem+'_A_luz.png')).symlink_to(f)
        copia.generar(trabajo, trabajo, trabajo)
        (trabajo/'Cuentan.mp4').rename(TIERRA/'Cuentan-seleccion.mp4')


if __name__ == '__main__':
    montar()
