---
codigo: lab
tipo: herramienta
titulo: La herramienta del laboratorio
fecha: '2026-12-08'
estado: versión 0.1.0
dificultad: Buscar en libros de archive.org, recortar lo encontrado y armar láminas sin perder de dónde sale cada cosa. Hacerlo a mano deja recortes sin hoja ni página, y citas que nadie puede volver a encontrar.
decision: Qué pasajes se leen y qué imágenes entran en una lámina o en el guion, con la procedencia suficiente para citarlas.
refutacion: La herramienta no sirve si no encuentra una respuesta conocida, si un recorte no se reproduce idéntico desde su URL o si atribuye una página impresa que no se leyó. P-000 lo probó en el Bertonio de 1612 y pasó con una reserva.
---
`2026 · Cortometraje Altiplano · Herramienta · lab 0.1.0`

# La herramienta del laboratorio

`./lab` es un programa de Python, sin servicios externos. Habla con archive.org (metadatos, manifiesto IIIF, OCR), con cualquier repositorio que publique manifiestos IIIF 2 o 3 (por ejemplo, el IAI de Berlín) y trabaja igual con PDF e imágenes propias. Usa `requests`, `Pillow`, `PyYAML`, `Jinja2`, `pdfplumber` y `lxml`, más pandoc, poppler y Chrome para maquetar.

El lanzador ejecuta Python sin la carpeta actual en la ruta de módulos (`python3 -E -P`). Así, un archivo descargado nunca puede hacerse pasar por código de la herramienta.

## A · Las órdenes y sus tres preguntas

| Orden | Dificultad | Decisión | La refuta… |
|---|---|---|---|
| `entorno` | No saber qué hay instalado ni a qué red se llega | Qué se puede hacer aquí y qué no | Un acceso marcado como abierto que falla |
| `fuente nueva` | Fuentes sin procedencia ni dudas anotadas | Si la fuente entra, y con qué reservas | Una ficha cuyos datos no coinciden con el ítem |
| `fuente texto` | No poder buscar sin leer el libro entero | Dónde mirar | Palabras cuya caja no cae sobre la palabra en la imagen |
| `buscar` | Las grafías antiguas y los errores del OCR esconden las palabras | Qué hojas se abren y se leen | Una respuesta conocida que no aparece (P-000: «supersticion» no apareció) |
| `pagina` | Leer la hoja como imagen, no como OCR | Qué recortar | — |
| `recortar` | Recortes sin hoja, página ni URL | Qué se puede citar y mostrar | Un recorte que no se reproduce idéntico desde su URL |
| `hoja-contactos` | Ver muchas hojas a la vez para elegir | Qué hojas se leen enteras | — |
| `lamina` | Comparar recortes con su procedencia a la vista | Qué relación entre imágenes se sostiene | Una lámina cuyas leyendas no coinciden con las fichas |
| `maquetar` | Documentos sin forma común; el guion en Fountain, con las fuentes al margen | — | Una nota de la escaleta que no queda a la altura de su escena |
| `indice` | No saber qué hay | — | — |
| `verificar` | Errores que se cuelan en un commit | Si se puede commitear | — |

## B · Ejemplos

```bash
./lab fuente nueva ia:mitossupersticio00pareuoft --pilar "folklore boliviano (1920)"
```

```bash
./lab fuente texto F-002
```

```bash
./lab fuente nueva "iiif:https://digital.iai.spk-berlin.de/viewer/api/v1/records/898746841/manifest/" --titulo "Boletín Titikaka, núms. 25-34" --derechos "…"
```

```bash
./lab buscar F-001 apachita --difuso 1 --parcial --antiguo --guardar pruebas/P-000_calibracion_apachita/busquedas/apachita.json
```

```bash
./lab recortar F-001 --hoja 527 --region 1020,835,940,215 --para P-000 --pagina 23
```

```bash
./lab lamina --capturas C-0001 C-0002 C-0003 --para P-000 --titulo "Apachita en el Bertonio de 1612" --destacar
```

```bash
./lab maquetar pruebas/P-000_calibracion_apachita/resultado.md
```

```bash
./lab maquetar guion/escaleta.fountain
```

## C · La búsqueda

- `--difuso N` admite hasta N letras cambiadas, puestas o quitadas.
- `--parcial` encuentra la consulta dentro de una palabra más larga.
- `--antiguo` iguala grafías de los siglos XVI y XVII: v y u, j e i, y e i, z y c, ss y s. La ſ larga se pliega siempre en s.
- Une palabras vecinas que el OCR partió y no repite un hallazgo que ya cubre otro.
- Cada hallazgo dice la hoja, la distancia, el contexto y la caja en la página.

**El OCR encuentra; no niega ni cita.** Un «no aparece» en un impreso colonial no prueba nada (P-000). Toda coincidencia se lee en la imagen antes de citarla.

## D · Sin red y con libros propios

- `LAB_SIN_RED=1` hace que la herramienta use solo lo que ya está en `fuentes/_cache/` y diga qué le falta.
- `local:` registra un PDF o una carpeta de imágenes. El índice sale del texto del PDF. Para imágenes sin texto haría falta tesseract, que no está instalado (D-003).
- Un ítem en préstamo detiene la herramienta. Se trabaja con capturas propias en modo local.

## E · Módulos

| Módulo | Qué hace |
|---|---|
| `rutas.py` | Carpetas y códigos |
| `fichas.py` | Lee y escribe fichas con propiedades YAML; da el siguiente código; exige las tres preguntas |
| `red.py` | Descargas con caché, reintentos y modo sin red |
| `ia.py` | archive.org: metadatos, manifiesto IIIF, páginas impresas, índice desde el OCR |
| `iiif.py` | Cualquier manifiesto IIIF 2 o 3, también colecciones (los números de una revista en una sola serie de hojas); índice desde ALTO. Lo pidió P-004 (D-005) |
| `local.py` | PDF e imágenes propias |
| `texto.py` | Búsqueda aproximada |
| `imagen.py` | Hojas y recortes con ficha de procedencia. En los PDF, la ficha anota la resolución con que se dibujó la página (`ppp_de_render`) |
| `maqueta.py` | Documentos, láminas y hojas de contactos en la línea gráfica |
| `verificar.py` | Integridad antes de cada commit |
| `cli.py` | Las órdenes |
