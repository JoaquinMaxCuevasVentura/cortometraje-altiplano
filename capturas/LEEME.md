`2026 · Cortometraje Altiplano · Capturas · LEEME`

# Capturas

Recortes de fuentes, sin retoque. Cada uno es un `.jpg` con una ficha `.json` del mismo nombre: `C-0001_F-001_h0527.jpg` es la captura 1, de la fuente F-001, hoja 527.

## A · Qué guarda la ficha

| Campo | Qué es |
|---|---|
| `para` | El documento que pidió la captura y responde las tres preguntas |
| `fuente`, `identificador` | De dónde sale |
| `hoja`, `n` | La posición en el lector (desde 1) y el índice interno (desde 0) |
| `pagina_impresa`, `pagina_estado` | El número impreso, leído en la imagen, o «sin leer» |
| `region` | x, y, ancho y alto en píxeles de la hoja completa |
| `url_recorte` | La URL IIIF que devuelve el mismo recorte |
| `url_lector` | La hoja en el lector de archive.org |
| `sha256` | La huella del archivo: si cambia un píxel, cambia |
| `nota`, `dudas` | Lo que hay que saber al mirarla |

## B · Reglas

- Las capturas se hacen con `./lab recortar`, que exige `--para`. No se recorta a mano.
- No se retocan: ni contraste, ni enderezado, ni limpieza. Si hace falta una versión tratada, es otra captura con su nota.
- Una captura con la página «sin leer» no se cita. `./lab verificar` avisa.
- Una captura mal hecha no se sobrescribe: se borra y se rehace, y se dice en el resultado de la prueba (ver P-000, D 6).
- Las capturas de libros con derechos o de películas no entran en git.

`indice.md` es la tabla de capturas, generada con `./lab indice`.
