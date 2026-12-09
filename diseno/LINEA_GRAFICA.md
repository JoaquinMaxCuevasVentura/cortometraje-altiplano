---
codigo: v2
tipo: línea gráfica
titulo: Línea gráfica del laboratorio
fecha: '2026-12-08'
estado: versión 2
---
`2026 · Cortometraje Altiplano · Línea gráfica · versión 2`

# Línea gráfica del laboratorio

## A · De dónde sale

De tres referencias que dio el autor el 8 de diciembre de 2026 (`referencias/`). Ese mismo día pidió una corrección: **hoja blanca y márgenes pequeños, como las referencias 2 y 3.** La versión 1 (papel gris, serif y ficha sobreimpresa, de la referencia 1) queda descartada; su rastro está en el commit `fb6b79e`.

| Referencia | Qué se toma | Qué se transforma | Qué se descarta |
|---|---|---|---|
| 1 · Ficha de catálogo (`ref1`) | Las etiquetas de la ficha en una columna; la tira de imágenes alineadas arriba | Las etiquetas pasan a la mono | La serif, el título sobreimpreso, el papel gris y el lomo vertical |
| 2 · Informe con cifras (`ref2`) | La grotesca; los códigos (A, A 1) a la izquierda y los títulos desde la mitad; el cuerpo a dos columnas; las cifras clave con el número delante | Las tablas de dos columnas van a la mitad derecha | Las sangrías francesas del original |
| 3 · Dossier mecanografiado (`ref3`) | La cabecera en mono (año · proyecto · tipo · código); el folio con el tipo al pie; las tarjetas amarillas con número; la hoja blanca y los márgenes pequeños | El amarillo se reserva para las dudas; el texto fantasma, para lo descartado | El cuerpo entero en mono |

## B · Reglas

### B 1 · Dos registros, cada uno con su función

- **Grotesca (Inter):** el análisis. Cuerpo, títulos, cifras, numeración, citas.
- **Mono (Courier Prime):** el dato. Cabecera, códigos, hojas y páginas, URL, órdenes, leyendas de las capturas. Y el guion: el estándar de la industria es una Courier de 12 puntos, así que la mono del laboratorio es también la del guion.

### B 2 · Un solo color

El amarillo (`#F2F27A`) marca **solo dudas y pendientes:** tarjetas al principio del documento, recuadros dentro del texto (`> **Duda 01.** …`) y la marca «página impresa sin leer» en las láminas. Si algo es amarillo, alguien tiene que resolverlo.

El gris fantasma (`#C4C4C0`) marca lo descartado: sigue a la vista, en segundo plano, como el texto que trasluce en la referencia 3.

### B 3 · La página

- A4 blanca; márgenes de 9 mm a los lados, 13 mm arriba y 12 mm abajo. Láminas en A3 apaisado.
- Cabecera en cada página: año y proyecto a la izquierda, tipo al centro y código a la derecha.
- Pie: folio de dos cifras y tipo en mayúsculas (`01 PRUEBA`).
- Dos mitades. A la izquierda, códigos y datos; desde la mitad, títulos y respuestas. El cuerpo va a dos columnas. Títulos y tablas cruzan a todo el ancho.
- Una tabla de dos columnas es una tabla de cifras clave: va en la mitad derecha.

### B 4 · Los documentos en Markdown

Lo que se ve en GitHub sigue las mismas convenciones, aunque sin tipografía:

- Primera línea: la cabecera entre acentos graves (`` `2026 · Cortometraje Altiplano · Prueba · P-001` ``).
- Propiedades YAML al principio: código, tipo, título, fecha, estado y, si corresponde, dificultad, decisión, refutación y dudas. GitHub las muestra como tabla.
- Títulos de sección con letra y número: `## A · …`, `### A 1 · …`.
- Dudas como `> **Duda 01.** …`.
- Comillas latinas «», y “ ” dentro de ellas; coma decimal y punto en los millares.

### B 5 · Las imágenes

- Los recortes no se retocan: ni contraste ni tono. Son documentos.
- Cada imagen lleva en mono, debajo: código, fuente, hoja, página impresa (o la marca amarilla si no se leyó), región y URL.

## C · Cómo se aplica

```
./lab maquetar archivo.md              # cualquier documento → salidas/archivo.pdf
./lab maquetar guion/escaleta.fountain # el guion, en mono, con las notas al margen
./lab lamina --capturas C-0001 ... --para P-000 --titulo "…"
./lab hoja-contactos --fuente F-002 --hojas 1-20 --para P-001 --titulo "…"
```

Archivos: `estilo.css`, `plantillas/` (documento, lámina, hoja de contactos y la cabecera común) y `tipos/` (Inter y Courier Prime, con sus licencias OFL).
