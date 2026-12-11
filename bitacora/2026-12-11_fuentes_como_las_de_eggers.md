---
codigo: '2026-12-11'
tipo: bitácora
titulo: El informe sobre Werwulf y cuatro fuentes como las de Eggers
fecha: '2026-12-11'
estado: cerrada
---
`2026 · Cortometraje Altiplano · Bitácora · 2026-12-11`

# El informe sobre Werwulf y cuatro fuentes como las de Eggers

## A · El encargo

El autor pegó un informe largo sobre *Werwulf*: funciones previas, críticas, hilos de foros y fuentes históricas en archive.org. Pidió usarlo para mejorar la historia y buscar en archive.org libros que hicieran lo mismo para el altiplano.

## B · Lo que se hizo

1. **El informe, contrastado** (O-003, F). Se confirmó el año, 1305. No aparecieron la frase atribuida a David Ehrlich ni el libro *Wulf, My Wulf*; sí un libro complementario con el guion, anunciado para enero. Lo que viene de Reddit y de 4chan no se pudo verificar. Se toman cuatro lógicas, no datos.
2. **La búsqueda en archive.org,** con su API. Se miraron unas quince candidatas: si son de dominio público y qué encuentra su OCR.
3. **Cuatro fuentes entraron** (F-006 a F-009) y se leyeron en la imagen, con cinco recortes (C-0040 a C-0044): el rumor de 1560 sobre el ungüento de los cuerpos (Molina, traducido por Markham), la harina para ver las pisadas del muerto (Arriaga, 1621), el pájaro que quita la grasa del corazón y el perro de la noche (Bandelier, 1910), y la matanza del templo de Mohoza, juzgada por Saavedra en 1901.
4. **O-004** las ordena por tipo de fuente, dice qué le hace cada una a la historia y propone seis cambios a la escaleta, que decide el autor.

## C · Errores y arreglos

- `./lab` no indexaba el OCR de los libros que escaneó Google, porque sus imágenes están en TIFF y no en JPEG 2000. Se corrigió en `herramientas/lab/ia.py`.
- El servidor de imágenes de archive.org da error 400 en una hoja de Saavedra (p. 176). Se leyó en el visor, y queda dicho en la ficha y en O-004.
- Al completar las fichas, unos dos puntos sin comillas rompieron su YAML. `./lab buscar` lo mostró; se corrigió antes del commit.
- Las copias en castellano de Molina y de *Raza de bronce* que hay en archive.org son ediciones modernas subidas por particulares. No se usaron.
