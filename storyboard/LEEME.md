`2026 · Cortometraje Altiplano · Storyboard · LEEME`

# El inicio de cada escena, en Blender

El autor pidió modelar en Blender todas las escenas de la escaleta, «para tener el inicio de cada escena o toma», y dibujarlas después con su estilo y sus materiales. Esto es eso: un plano por escena de `guion/escaleta.fountain`, en gris y en formato 1.33:1 (D-010, B). Desde el 12 de diciembre sigue la versión 2 de la escaleta (D-011): trece escenas y un inserto. Los planos de la versión 1 quedan en el historial de git. Es el esqueleto del storyboard (D-008, C 4); el dibujo es del autor.

## Qué hay

| Archivo | Qué es |
|---|---|
| `escenas.py` | El código que arma todo en Blender: los cuatro decorados (la chujlla, la casa del curandero, el pueblo con su casa cural y el camino entre piedras), las figuras, las cámaras y las luces |
| `escenas.blend` | El resultado, para abrirlo en Blender: una escena de Blender por escena de la escaleta (E01 a E13, más E13b), cada una con su cámara |
| `inicios/E01_valores.png` … | El render en grises: dónde cae la luz y qué queda en sombra |
| `inicios/E01_lineas.png` … | Solo las líneas, en negro sobre blanco: para calcar o imprimir en tenue y pintar encima |

Cada imagen mide 1600 × 1200 píxeles. Impresa a 20 × 15 cm, sale a unos 200 ppp.

## Cómo se rehace

Con Blender 4.5 LTS, sin abrir la interfaz:

```bash
blender -b -P storyboard/escenas.py -- --guardar
```

Opciones: `--escenas 1,3` (solo esas), `--muestras 32` (calidad del render), `--ancho 1600` y `--sin-render` (solo arma y guarda el `.blend`). Con un procesador de cuatro núcleos, las catorce imágenes tardan una media hora.

Para cambiar un encuadre a mano: abrir `escenas.blend`, elegir la escena (E01…) en el selector de escenas, mover su cámara (`cam_E01`…) y renderizar con F12.

## Los planos (versión 2)

| Escena | Plano | Luz |
|---|---|---|
| E01 · Chujlla, amanecer | Desde el rincón, a media altura: ella acostada en el camastro, el brasero delante | El amanecer entra por la puerta |
| E02 · Casa del curandero, día | Rasante: ella en primer término, el curandero frente a ella, la piedra entre los dos | El sol entra por la puerta del este |
| E03 · Chujlla, noche | Por encima del hombro de ella, hacia la puerta cerrada; la harina en el umbral | La mecha de sebo y las brasas |
| E04 · Las sementeras, día | Casi a ras del suelo agrietado; el pueblo en el horizonte; cielo enorme | Sol de media mañana |
| E05 · Casa cural, día | Un comunario en primer término; el cura pasa frente a su puerta; el atado de leña en el umbral | Sol de media mañana, de costado |
| E06 · La plaza, tarde | Detrás de la turba: el yatiri con el brazo en alto | Sol bajo, sombras largas |
| E07 · Camino entre piedras, noche | Desde atrás de las piedras, a la altura de los escondidos: el perro en el camino | La luna, a contraluz |
| E08 · Casa cural, noche | Detrás de la comunidad, de frente a la puerta: el cura en el umbral, con el bonete; hogueras en los cerros | Antorchas, una vela adentro y la luna |
| E09 · Chujlla, noche | Desde el rincón opuesto: ella acurrucada en la esquina; la puerta cerrada | Solo las brasas |
| E10 · El cerro, amanecer | Teleobjetivo hacia la ladera: el poste y la figura colgada, pequeños pero visibles | Sol rasante del amanecer |
| E11 · Chujlla, amanecer | **La misma cámara que E01:** alguien sentado en el camastro | El mismo amanecer |
| E12 · Chujlla, noche | La puerta cerrada, de frente; la harina en el umbral | La luna, solo por las rendijas |
| E13 · Casa cural, mañana | De frente a la puerta, simétrico: solo el perro, en el umbral | Sol bajo, de costado |
| E13b · Chujlla, mañana | Inserto: la harina del umbral, con pisadas de perro | La mañana entra por la puerta |

E01 y E11 comparten cámara a propósito: el despertar se repite. E13 rima con el final de la versión 1, donde en esa puerta estaba el cura. Las dos son propuestas.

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
| La harina en el umbral | Arriaga, 1621: 34 (C-0042) |
| El atado de leña que nadie entra | Molina, ed. 2010: 95 (O-006) |
| El camino, las piedras, el perro y la campanilla | Branca, 2018: 289 (D-011). El relato no dice el color del perro |
| Las antorchas y las hogueras en los cerros | Arguedas, *Raza de bronce*, ed. Ayacucho: 274-278, según los cuadernos de lectura (O-006) |
| La figura colgada a media ladera | Branca, 2018: 289 |
| La campanilla, la puerta, el cardenal | Están en la escaleta, con su fuente; no se modelan |

**Lo que no tiene fuente, y está solo para encuadrar:**

- la planta, las medidas y el techo a dos aguas de la chujlla y de la casa del curandero;
- la iglesia entera: la nave, la torre, la cúpula y la cruz;
- el trazado del pueblo y el cerro;
- las figuras: son maniquíes, sin ropa de época;
- la prueba que levanta el yatiri: un frasco, como propone la escaleta;
- la casa cural, su lugar junto a la iglesia y el bonete del cura;
- el poste del que cuelga la figura: el relato dice «en un cerro», sin decir de qué;
- la forma del perro y de las piedras.

Todo eso se documenta antes del guion, con fuentes de 1920 (D-010, F 3), o lo decide el autor al dibujar.

## Lo que no hace

- **No imita el pastel.** La textura la ponen los pasteles del autor (D-008, C).
- **No dice cómo era 1920.** Dice dónde está cada cosa y de dónde viene la luz.
- **No muestra al ente.** La regla de D-009, C vale también aquí.

## El animatic (12 de diciembre de 2026)

El autor pidió el corto entero con el modelado básico de Blender, los movimientos de cámara y lo que dice el libro técnico. Eso es un **animatic**: los cuadros del storyboard, cada uno con su duración, sus movimientos, sus transiciones, los diálogos y un sonido provisional. No es el corto: no hay pastel, los maniquíes no actúan y las voces no están grabadas.

| Archivo | Qué es |
|---|---|
| `animatic.py` | Renderiza en Blender las tres tomas que se mueven y cuatro cuadros que faltaban. Usa los decorados de `escenas.py` sin cambiarlos |
| `montaje.json` | La hoja de montaje. Por toma, en segundos: los cuadros, las acciones del guion, los diálogos, los rótulos de sonido, los efectos y la transición |
| `montaje.py` | Arma el video: compone los cuadros a 24 por segundo, sintetiza el sonido y codifica con ffmpeg |
| `animatic/` | Los cuadros renderizados y el video. **Fuera de git:** pesan y se rehacen |

**Lo que se mueve**, según las láminas del libro técnico:

- **E01:** un acercamiento muy lento al costado de la mujer, en los últimos 20 segundos. El cuadro termina en el 72 % del inicial.
- **E05:** el cura cruza la plaza hasta su puerta y la cámara lo sigue con un paneo.
- **E08:** el cura sale al umbral y se quita el bonete. La cámara se acerca durante la súplica, y al final alguien da un paso.

**Los cuadros nuevos**, que pide el guion y no estaban en el storyboard:

- **E02b:** la luz ya está en la pared, porque pasó el tiempo.
- **E03a:** afuera de la puerta, no hay nadie.
- **E05b:** la leña en el umbral, cuando el cura ya entró.
- **E07b:** el cura, donde estaba el perro.

**En pantalla:**
- arriba, la toma, la escena, la lente, la altura, la inclinación, el movimiento, la duración y el tiempo, contado desde que empieza el corto, sin el título (el `.srt` cuenta desde el comienzo del video);
- debajo, en Courier, lo que hace cada personaje, porque los maniquíes no se mueven;
- abajo, los diálogos subtitulados. El cura de la escena 8 habla en aymara, con la frase del testimonio de Machaca y su traducción (D-011, I).

**El sonido** es un esbozo hecho con ruido filtrado y osciladores. Lleva:
- viento, de afuera y de adentro;
- la campanilla, los golpes en la puerta y los portazos;
- el tokoro en la piedra;
- las brasas y las antorchas, y los cuernos de los cerros;
- golpes y azotes lejanos, y respiraciones.

Lo que no se sintetiza (el gallo, el perro, el llanto, los gritos) va entre corchetes, como rótulo.

**Cómo se rehace**, con Blender 4.5, ffmpeg y numpy:

```bash
for t in E02b E03a E05b E07b; do blender -b -P storyboard/animatic.py -- --toma $t --muestras 32 --ancho 1600; done
for t in E01 E05 E08; do blender -b -P storyboard/animatic.py -- --toma $t --muestras 8 --ancho 960; done
python3 storyboard/montaje.py
```

Las tomas que se mueven se renderizan a 8 cuadros por segundo (E08, a 4), con 8 muestras y 960 × 720 píxeles, para que las tres entren en algo más de una hora con cuatro núcleos (75 minutos en esta máquina). `montaje.py` funde cada cuadro con el siguiente para llegar a 24. Para cambiar un tiempo, un diálogo o un sonido se edita `montaje.json` y se vuelve a correr `montaje.py`, que tarda unos minutos.

## Los cuadros de entre medio y los prompts para el pastel (13 de diciembre de 2026)

El autor pidió prompts en inglés para que GPT pase cada imagen del storyboard a pastel al óleo, con sus pasteles como referencia de estilo. Después pidió también las imágenes «de entre medio», donde cambian las poses o las formas.

| Archivo | Qué es |
|---|---|
| `intermedios.py` | Renderiza los cuadros de entre medio con los decorados de `escenas.py` y los movimientos de `animatic.py`. Solo agrega lo que pide el guion: la manta apartada, el brazo que frota la piedra, la puerta abierta, la mecha que se inclina |
| `intermedios/` | Catorce cuadros, en valores y en líneas, como los inicios. Diez son nuevos; cuatro son los cuadros fijos del animatic (E02b, E03a, E05b, E07b) |
| `prompts_pastel.md` | Treinta prompts, uno por imagen y en el orden del corto: los catorce inicios, los catorce intermedios y dos variantes (E04 y E06) que usan la imagen del inicio |

**El nombre de un intermedio dice cuándo pasa:** `E02_t27` es la toma E02 en el segundo 27, el mismo segundo de `montaje.json`.

**Lo que GPT genere es exploración** (D-006, B). El pastel es del autor (D-008, C).

**Versión 2.** En la primera prueba del autor, GPT copiaba los conos y las esferas de los maniquíes. Los prompts ahora usan el render solo como boceto, y describen personas y materiales reales. `manchas.py` desenfoca los grises para que GPT tome el encuadre y la luz, pero no la geometría: `python3 storyboard/manchas.py` escribe `storyboard/manchas/`, fuera de git.

Se rehacen con:

```bash
blender -b -P storyboard/intermedios.py -- --muestras 32 --ancho 1600
```

Con `--cuadros E03_t11,E08_t24` se rehacen solo esos. Los catorce tardan una media hora con cuatro núcleos.

## La versión tridimensional (16 de diciembre de 2026)

Codex rehízo E01, E02 y E08 con cuerpos, ropa y materia (P-006), y el autor eligió su cámara y su luz (versión A de `aspecto/`). Claude llevó esa versión a todo el storyboard, con las piezas de Codex: está en `tridimensional/`, con su LEEME. `python3 storyboard/montaje.py --3d` arma el animatic en color con esos cuadros.
