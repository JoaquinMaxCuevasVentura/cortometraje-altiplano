---
codigo: '2026-12-08'
tipo: bitácora
titulo: Contraste con Codex y publicación en GitHub
fecha: '2026-12-08'
estado: cerrada
---
`2026 · Cortometraje Altiplano · Bitácora · 2026-12-08`

# Contraste con Codex y publicación en GitHub

## A · El encargo

El autor hizo el mismo ejercicio con Codex y trajo su trabajo: el repositorio `laboratorio-altiplano` en un archivo comprimido, el cuaderno «La puerta y el cántaro» en PDF y la hoja de escucha `Escucha-P01.html`. Pidió decir qué cambiaría este laboratorio a partir de Codex y qué debería reconsiderar Codex, con cada cambio sostenido en un pasaje, un archivo o una observación, y conservar los desacuerdos que abran preguntas distintas. El resultado es D-004.

## B · Lo que se comprobó

- **Bertonio.** La entrada de Codex («Tokh tokhtatha», «Tokh tokhtaatha») está también en el impreso de 1612, hoja 861, p. II: 357. Codex leía el facsímil de 1879. Hay una diferencia de puntuación entre los dos (L-002). En la otra columna de la misma página hay verbos de cortar.
- **Churata.** El pasaje de Thumos está en la p. 255 de la edición digital que leyó Codex. Trae una propuesta de experimento de escucha en dos cuartos.
- **Rivera Cusicanqui.** La editorial ofrece el PDF, pero sin licencia abierta.
- **Botelho.** El fichero de pasajes del artículo del autor ya tiene, con página, lo que Codex dejaba pendiente.
- **Las direcciones de Codex.** De 18, 17 responden; criterion.com rechaza las peticiones automáticas.

Los PDF de Churata y de Rivera Cusicanqui se leyeron en una carpeta temporal y no entran en git.

## C · La publicación

El autor creó el repositorio `cortometraje-altiplano` en GitHub y dio acceso a la app de Claude. Lo creó **público**. En el historial local había tres imágenes de referencia de la línea gráfica: son material ajeno y `diseno/referencias/LEEME.md` dice que no se publican. Codex tampoco las distribuyó.

Antes del primer envío se quitaron del historial con `git filter-branch`. Las imágenes siguen en la copia local, ignoradas por git. Las fechas de los commits se conservan, así que el orden del preregistro de P-000 sigue a la vista. Los commits cambiaron de huella:

| Antes | Después | Commit |
|---|---|---|
| `0be679c` | `6070cf1` | Arma la herramienta del laboratorio y preregistra la calibración P-000 |
| `7f7c00b` | `fb6b79e` | Ejecuta la calibración P-000: apachita en el Bertonio de 1612 |
| `eb62d46` | `c6ada1c` | Pasa la línea gráfica a hoja blanca y documenta el laboratorio |
| `752e684` | `e1125a3` | Propone la entrada del kharisiri y preregistra P-001 sin ejecutarla |

Los punteros de los documentos vivos se pusieron al día (`LINEA_GRAFICA.md`, la bitácora anterior). Las fichas de las capturas C-0001 a C-0003 y las búsquedas de P-000 conservan «commit 0be679c», porque son registro y no se reescriben: esta tabla da la correspondencia. Hay una copia del historial anterior, con las imágenes, fuera del repositorio.
