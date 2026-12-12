---
codigo: '2026-12-12'
tipo: bitácora
titulo: El libro del proyecto
fecha: '2026-12-12'
estado: cerrada
---
`2026 · Cortometraje Altiplano · Bitácora · 2026-12-12`

# El libro del proyecto

## A · El encargo

El autor pidió un documento editorial completo:

- el guion entero;
- ensayos sobre el contexto histórico, estético, teológico, sociológico y filosófico;
- una antología académica;
- la documentación que respalda cada decisión, y la que sostiene la forma de los escenarios;
- imágenes de referencia;
- un storyboard técnico con cámara, lentes y luces.

Todo con un diseño a la altura de los estudios editoriales, con tipografías de Google Fonts. Mandó tres referencias de diseño: una ficha suiza de producto, un catálogo con serif y rótulos pequeños, y un mapa de puntos y líneas finas. Son material ajeno y no se publican.

## B · Lo que se hizo

1. **El guion de trabajo,** `guion/guion.fountain`: trece escenas, tres insertos y una voz, sobre la escaleta 2, con la fuente de cada frase al margen. `./lab maquetar` acepta ahora números de escena forzados (`#3A#`).
2. **Seis ensayos y una presentación,** en `libro/textos/`, con unas 4.600 palabras en total, y un capítulo de fondo y forma, con lo que no tiene fuente.
3. **La antología,** `libro/datos/antologia.json`: 25 pasajes de 1575 a 2026. Lleva facsímil solo cuando la obra es de dominio público.
4. **Cuatro láminas de Bandelier** (C-0045 a C-0048): las autoridades de Challa, el curandero Manuel Mamani, el pueblo de Copacabana, y su iglesia y santuario. Las leyendas se leyeron en la hoja de papel de seda que antecede a cada lámina.
5. **El storyboard técnico,** `libro/datos/storyboard.json`: catorce tomas con plano, lente, altura, ángulo, movimiento, luz, sonido, técnica de pastel, transición, fuentes y duración. La altura y la inclinación salen de las cámaras del modelo de Blender. Las duraciones suman 12 min 25 s con la voz inicial, y son una propuesta.
6. **La maqueta:** `libro/construir.py` y `libro/libro.css`.
   - Formato de 225 × 300 mm.
   - Tipografías Inter Tight, EB Garamond y Courier Prime, con licencia OFL, en `diseno/tipos/`.
   - El PDF sale con 75 páginas y unos 5,6 MB, y queda fuera de git, en `libro/salida/`.

## C · Ajustes

- La primera impresión dejó una página en blanco detrás del resumen del storyboard, y la constelación en una página aparte de su título. Se acortaron la línea de tiempo y el gráfico.
- El facsímil de Molina llevaba el margen y el lomo. Para el libro se recorta a la franja con tinta; la captura del repositorio no cambia.
- Las decisiones D-001 a D-011, salvo D-004 y D-008, no tienen las tres preguntas en su ficha. El dossier muestra, en su lugar, el contraste y los apartados de cada documento, y no inventa las preguntas.
- Se quitó de la bibliografía el título del artículo de Forbes: no se pudo volver a ver en la copia de Branca. Queda «por cotejar».

## D · Lo que queda

- Cotejar lo que viene de los cuadernos: Warisata, Machaca, Rivera Cusicanqui, Wachtel, Arguedas y la edición de Molina de 2010.
- Cotejar las páginas de Botelho con el impreso.
- Pasar las palabras aymaras de la voz por hablantes.
- Documentar la vivienda y la iglesia de pueblo de 1920, y la ropa de esos años: la arqueología es la rama más débil del libro.
- El autor revisa el guion de trabajo, los ensayos y los títulos de cada ensayo, que son propuestas.
