"""Las manchas: los grises del storyboard, desenfocados.

El autor probó los prompts de prompts_pastel.md: GPT copiaba los conos y las esferas
de los maniquíes. La mancha guarda el encuadre, las masas y la luz, y borra la
geometría del modelo, para que GPT tenga que pintar personas y cosas.

    python3 storyboard/manchas.py

Lee storyboard/inicios/ y storyboard/intermedios/ y escribe <cuadro>_mancha.png en
storyboard/manchas/, fuera de git: se rehacen en segundos.
"""

from pathlib import Path

from PIL import Image, ImageFilter

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "manchas"
RADIO = 0.009   # del ancho: 14 píxeles en 1600. Con más, se pierden el perro y el cura


def main():
    SALIDA.mkdir(exist_ok=True)
    n = 0
    for carpeta in ("inicios", "intermedios"):
        for valores in sorted((AQUI / carpeta).glob("*_valores.png")):
            im = Image.open(valores).convert("L")
            im.filter(ImageFilter.GaussianBlur(RADIO * im.width)).save(
                SALIDA / valores.name.replace("_valores", "_mancha"), optimize=True)
            n += 1
    print(f"{n} manchas en {SALIDA.relative_to(AQUI.parent)}")


if __name__ == "__main__":
    main()
