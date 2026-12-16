# Cortometraje Altiplano · laboratorio

Laboratorio para desarrollar un cortometraje de terror ambientado en el altiplano andino. Aquí se reúnen fuentes, se desarman referencias y se prueban, en pequeño, las decisiones del guion y de la puesta en escena. Cada paso deja rastro: de dónde sale, para qué se hizo y qué lo habría desmentido.

## Cuatro pilares

| Pilar | Qué aporta | Qué se le pide |
|---|---|---|
| Raúl Botelho Gosálvez, *Altiplano* (1945) | La desolación material y telúrica | El lugar: piedra, viento, despojo |
| Gamaliel Churata, *El pez de oro* (1957) | La cosmogonía abisal y la lengua híbrida | La voz y el tiempo |
| Robert Eggers | La literalidad histórica, etnográfica y ritual | Kharisiri, anchanchu, condenados, chullpas, aymara antiguo: lo que dicen las fuentes, tal como lo dicen |
| David Lynch, *Lost Highway* y *Mulholland Drive* | Identidades fracturadas, fuga, dobles, lo siniestro doméstico, carreteras solitarias, bucles, sonido hipnótico | La forma: el corte, la elipsis, el sonido |

## Dónde está cada cosa

| Ruta | Qué es |
|---|---|
| `AGENTS.md` | Diez reglas para cualquier asistente que trabaje aquí |
| `METODO.md` | Los cuatro momentos, las tres preguntas, el preregistro y los códigos |
| `fuentes/` | Una ficha por fuente (F-001…). `candidatas.md`, las que esperan. Los originales y el OCR, en `_cache/`, fuera de git |
| `capturas/` | Recortes sin retoque, cada uno con su ficha `.json` de procedencia (C-0001…) |
| `operaciones/` | El desarme de cada referencia (O-001…) |
| `pruebas/` | Una carpeta por prueba: protocolo preregistrado, búsquedas, codificación y resultado (P-000…) |
| `decisiones/` | Qué se decidió y por qué (D-001…) |
| `guion/` | La escaleta y el guion de trabajo, en Fountain |
| `storyboard/` | El inicio de cada escena, modelado en Blender, para dibujar encima; los cuadros de entre medio, donde cambian las poses; el animatic: el corto entero con esos modelos, sus tiempos, sus movimientos de cámara y un sonido provisional; y los prompts para explorar cada cuadro en pastel con GPT |
| `libro/` | El libro del proyecto: guion, storyboard técnico, ensayos, antología y dossier, en un PDF de diseño editorial |
| `bitacora/` | Lo que pasó cada día |
| `salidas/` | PDF y láminas generados (L-001…) |
| `diseno/` | La línea gráfica, sus plantillas y sus tipos (OFL) |
| `herramientas/` | La herramienta `./lab` |

## Cómo empezar

Hace falta Python 3.11 o más reciente, pandoc, poppler (`pdftoppm`) y Chrome o Chromium.

```bash
pip install -r requirements.txt
```

```bash
./lab entorno
```

```bash
./lab verificar
```

`./lab entorno` dice qué librerías, programas y accesos de red hay. `./lab verificar` comprueba que cada documento tenga sus propiedades y sus tres preguntas, que cada captura tenga su procedencia y que no entre en git nada que no deba. Las órdenes están en `herramientas/LEEME.md`.

Sin red, `LAB_SIN_RED=1 ./lab …` trabaja solo con lo que ya está en `fuentes/_cache/` y con las fuentes locales.

## Estado al 9 de diciembre de 2026

| Cifra | Qué |
|---|---|
| 9 | Fuentes registradas: Bertonio, 1612, en la copia de la JCB (F-001) y en la de la BN de Chile (F-004); Paredes, 1920 (F-002); el facsímil de Bertonio de 1879 que usó Codex (F-003); el *Boletín Titikaka*, núms. 25-34 (F-005); Molina, hacia 1575, en la traducción de Markham (F-006); Arriaga, 1621 (F-007); Saavedra, 1903 (F-008), y Bandelier, 1910 (F-009) |
| 40 | Capturas: la entrada *apachita* (C-0001 a C-0003), la página 357 de Bertonio en tres testigos (C-0004 a C-0012), «El Kamili» de Churata (C-0013 a C-0022), el kharisiri en Paredes (C-0023 a C-0029), ccari- en Bertonio (C-0031 a C-0037), la portada del ejemplar de la JCB (C-0038) «Kari kari» en Bertonio (C-0039) y las cuatro fuentes de O-004 (C-0040 a C-0044) |
| 5 | Pruebas cerradas: P-000, calibración, pasa con una reserva; P-001, el kharisiri en Paredes, documentado; P-002, ccari- en Bertonio, refutada; P-003, tercer testigo de Bertonio; P-004, Churata sí glosa |
| 11 | Decisiones: arquitectura, entrada, instrumentos, contraste con Codex, repositorios, producción en pastel, caminos de guion, storyboard en Blender, tono, el camino del autor y «Cuentan» |
| 13 | Escenas en la escaleta, versión 2 (D-011), cada una con su inicio modelado en Blender, más un inserto |
| 6 | Operaciones: las lógicas de Eggers (O-001) y de Lynch (O-002), lo anunciado de *Werwulf* (O-003, provisional hasta el estreno), sus fuentes traducidas al altiplano (O-004), la etnografía del kharisiri frente al camino del autor (O-005) y los cuadernos de lectura (O-006) |
| 10 | Láminas: L-001 a L-010 |

## Lo siguiente

P-001 documentó la pieza central de la entrada: en Paredes (1920), la víctima del kharisiri duerme y no sabe qué pasó (D-002, H). P-002 dejó la etimología «el que corta» como hipótesis (D-002, I). El corto será, probablemente, animado en pasteles al óleo: D-006 hace de cada técnica del pastel una operación del kharisiri, y el autor retiró la restricción de elementos, porque en pintura lo que cuesta son las imágenes y el movimiento, no los personajes. El autor dio el tono: terror con estética de wéstern en el altiplano, con un ente que no se explica (D-009). El autor descartó «El forastero de julio», la propuesta de D-009, y escribió su camino (D-010): en 1920, en la sequía, una mujer atormentada por el Kari Kari; un yatiri que manipula a la comunidad para que culpe al cura recién llegado; el linchamiento que se oye y no se ve; y un despertar que deja la duda. El formato es 1.33:1, en pastel. La escaleta, con cada fuente al margen, está en `guion/escaleta.fountain`, y el inicio de cada escena, modelado en Blender para que el autor dibuje encima, en `storyboard/` (D-008, F). O-003 reúne lo que Eggers ha dicho de *Werwulf* antes del estreno, y O-004 busca para el altiplano fuentes como las suyas: el rumor de 1560 sobre el ungüento de los cuerpos (Molina), la harina para ver las pisadas del muerto (Arriaga), el pájaro que quita la grasa del corazón (Bandelier) y la matanza del templo de Mohoza, contada por un letrado (Saavedra). O-005 contrasta el camino del autor con la etnografía: «Kari Kari» es un nombre aymara documentado, el cura y los santos óleos aparecen en dos etnografías, y en 1983, en Oruro, una comunidad golpeada por la sequía linchó y quemó a un hombre acusado de ser lik'ichiri. Los cuadernos de lectura (O-006) traen dos relatos de curas castigados como kharisiri y un cura perdonado en Jesús de Machaca en 1921, y proponen un segundo camino, «La puerta del cura». El autor pidió juntar los dos caminos con el relato de Ácora en el centro: D-011, «Cuentan», y la versión 2 de la escaleta. Después fijó lo que faltaba: cuenta una mujer, en castellano con palabras aymaras; la figura del cerro se ve; la súplica entra, y a la mañana solo aparece el perro (D-011, G). El autor pidió después un documento editorial completo: está en `libro/`, con el guion de trabajo (`guion/guion.fountain`), seis ensayos, una antología de 26 pasajes, el storyboard técnico de las catorce tomas, lo que sostiene la forma de cada escenario y el dossier de las decisiones. Se arma con `python3 libro/construir.py`. Con esos mismos modelos de Blender, el corto entero ya existe como animatic (`storyboard/LEEME.md`): 12 min 25 s con sus tiempos, sus movimientos de cámara, los diálogos subtitulados y un sonido provisional. El cura habla aymara con palabras castellanas, como en el testimonio de Machaca (D-011, I). Para explorar el pastel, `storyboard/prompts_pastel.md` trae un prompt por cuadro, con el estilo de los pasteles del autor; lo que salga de GPT es exploración (D-006, B). Para ver qué aporta Codex a una versión tridimensional final, P-006 preregistra un encargo con tres tomas de muestra y una comparación sin etiquetas; el encargo está en la sección H de su protocolo. Warisata y Machaca ya están cotejados en las páginas que mandó el autor; el testimonio de Machaca está en aymara (O-006, F). Lo siguiente: pasar por hablantes las palabras aymaras y la traducción de Machaca; leer a Rivière, Branca y Canessa y documentar la parroquia rural de 1920; revisar el guion de trabajo. P-005 se rehace sobre la escena 1 de la escaleta. El autor confirma las lecturas de P-001, P-003 y P-004 y decide sobre las propuestas de D-002 a D-005.
