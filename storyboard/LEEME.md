`2026 · Cortometraje Altiplano · Storyboard · LEEME`

# El inicio de cada escena, en Blender

El autor pidió modelar en Blender todas las escenas de la escaleta, «para tener el inicio de cada escena o toma», y dibujarlas después con su estilo y sus materiales. Esto es eso: un plano por escena de `guion/escaleta.fountain`, en gris y en formato 1.33:1 (D-010, B). Es el esqueleto del storyboard (D-008, C 4); el dibujo es del autor.

## Qué hay

| Archivo | Qué es |
|---|---|
| `escenas.py` | El código que arma todo en Blender: los tres decorados, las figuras, las cámaras y las luces |
| `escenas.blend` | El resultado, para abrirlo en Blender: una escena de Blender por escena de la escaleta (E01 a E10), cada una con su cámara |
| `inicios/E01_valores.png` … | El render en grises: dónde cae la luz y qué queda en sombra |
| `inicios/E01_lineas.png` … | Solo las líneas, en negro sobre blanco: para calcar o imprimir en tenue y pintar encima |

Cada imagen mide 1600 × 1200 píxeles. Impresa a 20 × 15 cm, sale a unos 200 ppp.

## Cómo se rehace

Con Blender 4.5 LTS, sin abrir la interfaz:

```bash
blender -b -P storyboard/escenas.py -- --guardar
```

Opciones: `--escenas 1,3` (solo esas), `--muestras 32` (calidad del render), `--ancho 1600` y `--sin-render` (solo arma y guarda el `.blend`). Con un procesador de cuatro núcleos, las diez escenas tardan unos veinte minutos.

Para cambiar un encuadre a mano: abrir `escenas.blend`, elegir la escena (E01…) en el selector de escenas, mover su cámara (`cam_E01`…) y renderizar con F12.

## Los planos

| Escena | Plano | Luz |
|---|---|---|
| E01 · Chujlla, amanecer | Desde el rincón, a media altura: ella acostada en el camastro, el brasero delante | El amanecer entra por la puerta |
| E02 · Casa del curandero, día | Rasante: ella en primer término, el curandero frente a ella, la piedra entre los dos | El sol entra por la puerta del este |
| E03 · Chujlla, noche | Por encima del hombro de ella, hacia la puerta cerrada | La mecha de sebo y las brasas |
| E04 · Las sementeras, día | Casi a ras del suelo agrietado; el pueblo en el horizonte; cielo enorme | Sol de media mañana |
| E05 · La iglesia, día | Detrás de la comunidad: el cura, chico, en la puerta | Sol alto |
| E06 · La plaza, tarde | Detrás de la turba: el yatiri con el brazo en alto; al fondo, el cura en la puerta | Sol bajo, sombras largas |
| E07 · Chujlla, noche | Desde el rincón opuesto: ella acurrucada en la esquina; la puerta cerrada | Solo las brasas |
| E08 · Chujlla, amanecer | **La misma cámara que E01:** alguien sentado en el camastro | El mismo amanecer |
| E09 · Chujlla, noche | La puerta cerrada, de frente | La luna, solo por las rendijas |
| E10 · El pueblo, mañana | De frente a la iglesia, simétrico; el cura en la puerta; la plaza vacía | Sol bajo, de costado |

E01 y E08 comparten cámara a propósito: el despertar se repite, y la repetición dice «otra vez» (D-010, paso 8). Es una propuesta.

## De dónde sale cada forma

| Forma | Fuente |
|---|---|
| Los muros de piedra de las chujllas | Botelho, 1982 [1945]: 8, según la guía de los seis pasteles del autor (Figura 1) |
| Chujllas «de adobe y paja brava» | Botelho, 1982 [1945]: 30, según el fichero del autor |
| El techo de paja, «plomiza por el humo» | Botelho, 1982 [1945]: 10, según la guía |
| Una sola puerta | La guía del autor, Figura 1: «Vano: la puerta, el único» |
| Paredes «renegridas por el hollín» (por eso el muro interior es oscuro) | Botelho, 1982 [1945]: 29-32, según la guía |
| El brasero en el centro | Ídem |
| El camastro «de apenas la altura de un adobe» | Botelho, 1982 [1945]: 31, según el fichero del autor |
| Las herramientas colgadas de las vigas | Botelho, 1982 [1945]: 29-32, según la guía |
| La mecha de sebo en la repisa, y el fogón: dos fuentes de luz | Botelho, 1982 [1945]: 31-32, según el fichero |
| La cruz y la pequeña huaca en el techo de las casas | Botelho, 1982 [1945]: 10, según la guía |
| Tres chujllas «que rodean al patio» | Botelho, 1982 [1945]: 30, según el fichero |
| El campanario, «aquella atalaya» | Botelho, 1982 [1945]: 79, según la guía |
| Las sementeras agrietadas | Botelho, 1982 [1945]: 56, según el fichero |
| La piedra y el tokoro del curandero | Churata, 1928, «El Kamili» (P-004) |
| La campanilla, la puerta, el cardenal | Están en la escaleta, con su fuente; no se modelan |

**Lo que no tiene fuente, y está solo para encuadrar:**

- la planta, las medidas y el techo a dos aguas de la chujlla y de la casa del curandero;
- la iglesia entera: la nave, la torre, la cúpula y la cruz;
- el trazado del pueblo y el cerro;
- las figuras: son maniquíes, sin ropa de época;
- la prueba que levanta el yatiri: un frasco, como propone la escaleta.

Todo eso se documenta antes del guion, con fuentes de 1920 (D-010, F 3), o lo decide el autor al dibujar.

## Lo que no hace

- **No imita el pastel.** La textura la ponen los pasteles del autor (D-008, C).
- **No dice cómo era 1920.** Dice dónde está cada cosa y de dónde viene la luz.
- **No muestra al ente.** La regla de D-009, C vale también aquí.
