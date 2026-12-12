`2026 · Cortometraje Altiplano · Libro · LEEME`

# El libro del proyecto

El autor pidió un documento editorial completo: el guion, ensayos, una antología, la documentación que respalda cada decisión, lo que sostiene la forma de los escenarios, imágenes de referencia y un storyboard técnico con cámara, lentes y luces. Todo con un diseño a la altura del proyecto. Esto es ese libro.

## Qué hay

| Ruta | Qué es |
|---|---|
| `construir.py` | Arma el libro: lee los archivos del repositorio, escribe un HTML y lo imprime en PDF con Chromium |
| `libro.css` | El diseño: 225 × 300 mm, retícula de doce columnas, tres tipografías de Google Fonts |
| `textos/00_presentacion.md` | Qué es el libro, sus cuatro pilares y una regla |
| `textos/01_…` a `textos/06_…` | Seis ensayos: genealogía, historia, teología, sociología, estética y filosofía |
| `textos/07_fondo_y_forma.md` | De dónde sale la forma de cada escenario y de cada objeto, y lo que no tiene fuente |
| `textos/08_bibliografia.md` | Las obras citadas, agrupadas según cómo se leyeron |
| `datos/antologia.json` | Los pasajes de la antología, con su página, su captura y su estado |
| `datos/storyboard.json` | Los datos técnicos de las catorce tomas, con la cámara del modelo de Blender |
| `salida/` | El PDF y sus imágenes. **Fuera de git:** pesa más de 3 MB y se rehace con `construir.py` |

El resto se lee de donde ya está: el guion de `guion/guion.fountain`, los cuadros de `storyboard/inicios/`, los facsímiles de `capturas/` y el dossier de las fichas F, D, O y P. El libro no agrega datos: si algo cambia, se cambia en su archivo y se vuelve a armar.

## Cómo se arma

Con pandoc, pdftotext (poppler) y Chrome o Chromium, como el resto del laboratorio:

```bash
python3 libro/construir.py
```

Sale `libro/salida/cuentan_libro_del_proyecto.pdf`. El índice necesita los números de página, así que el libro se imprime dos veces: la primera con marcas, para encontrar las páginas en el texto del PDF; la segunda, con los números.

## El diseño

- **Formato:** 225 × 300 mm, el 1.33:1 del corto puesto de pie.
- **Retícula:** doce columnas; cuatro para rótulos y notas, ocho para el texto. El rótulo pequeño, en mayúsculas espaciadas, viene de las referencias del autor.
- **Tipografías:** Inter Tight para títulos y rótulos, EB Garamond para el texto y las citas, y Courier Prime para el guion y los datos. Las tres son de Google Fonts, con licencia OFL, y están en `diseno/tipos/`.
- **Color:** papel #F2F1EC, tinta #141414, gris #8C8A84. El amarillo, solo para las dudas. Las aperturas de sección van en negro, a sangre.
- **La constelación** del dossier une cada fuente con las escenas que la citan en el guion o en el storyboard. Se calcula sola desde esas notas.

## Lo que hay que saber antes de leerlo

- Es un **documento de trabajo.** Lo marcado «por cotejar» viene de los cuadernos de lectura y no se leyó en su original: Rivera Cusicanqui, Wachtel, Arguedas, la edición de Molina de 2010 y las otras páginas de Canessa. Warisata (Canessa, 2000: 712) y Jesús de Machaca (Choque y Ticona, 1996: 304) ya se cotejaron en las páginas que mandó el autor (O-006, F). El testimonio de Machaca está en aymara, y su traducción pasa por hablantes.
- Las páginas de Botelho vienen de la guía y del fichero del autor, o de la transcripción de la UMSA: se cotejan con el impreso.
- Los **facsímiles** son de obras de dominio público. Los textos con derechos, como Churata, Rivière o Branca, se citan sin imagen.
- **Los renders no son el corto.** Son el esqueleto para los pasteles del autor (D-008).
- **La arqueología es la rama más débil.** `textos/07_fondo_y_forma.md` dice qué falta.
- **Uso de IA:** el guion de trabajo, los ensayos y la maqueta los redactó Claude (Anthropic) con el autor; el colofón lo declara. El autor revisa y decide.
