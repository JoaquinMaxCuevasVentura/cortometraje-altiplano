---
codigo: SON-04-R
tipo: storyboard
titulo: La voz, el umbral y cinco cartelas
estado: copia de escucha para el autor
dificultad: Oír el corte antes del cura y dejar cambiar cada intervención sin perder la distancia ni los silencios.
decision: Escuchar la mezcla, dirigir con la pista sin diálogos y ver los créditos del autor después del viento.
refutacion: Reabrir si una guía y su reemplazo coinciden, si se pierde una palabra, si una cola invade un silencio o si no se lee una línea después de comprimir.
---
# Lakani phaxi (La boca de agosto)

Esta ficha documenta la copia de escucha de cinco cartelas. La [prueba de animación](../storyboard/aspecto/ritmo/resultado.md) añade el título antes de la firma y conserva la banda. El generador actual produce ese cierre en ambas modalidades.

Copia de escucha a 24 cuadros por segundo, 4:3. El relato conserva los 12 min 44 s de [la hoja de montaje](../storyboard/montaje.json). Los créditos llevan la duración total a **14 min 42 s**. El nombre queda en los metadatos. La primera imagen entra a los 37 s. Se mantienen en negro los 12 s de viento que siguen a E13b. No se imprime «FIN».

La copia usa los cuadros de la selección de color y los 70 s de la prueba de parpadeo de E02. El resto son imágenes fijas con los cortes del animatic. La banda va a 48 000 muestras por segundo incluso al repetir poses. El SRT es opcional y va aparte. El libro orienta la escucha en [IV, El sonido](../libro/textos/07_fondo_y_forma.md#el-sonido).

## Cambiar una voz

1. Buscar el identificador en [voces_guion.json](voces_guion.json). Cada fila da la entrada y salida absolutas en segundos, la toma, la entrada local, el tiempo máximo, el texto, la distancia, los filtros, el panorama y la sala.
2. Colocar el WAV seco con ese nombre en `sonido/voces_finales/`. Por ejemplo, `E08_cura_suplica_aym.wav` puede durar hasta 7 s. La frase entra en 08:18. Evitar la claqueta y la espera al principio del archivo.
3. Ejecutar `python3 storyboard/montaje.py` desde la raíz. El programa busca primero la toma final. Si está, esa guía deja de oírse. Conservar ambas carpetas permite volver atrás. Una toma muda, con nombre desconocido o demasiado larga detiene la mezcla. En vez de recortar al actor, se revisa la toma.

Se admiten mono y estéreo. La mezcla reduce a mono y remuestrea cuando hace falta. La voz recibe ecualización, distancia y reverberación dentro de [mezcla.py](mezcla.py). Las guías contienen las pausas interpretadas. Los espacios entre palabras dejan recuperar la música. Cada 10 ms se mide actividad, con anticipación y salida suavizadas. La música cede hasta 8,5 dB y se atenúa la banda de 1,1 a 3,85 kHz. El ambiente y los efectos ceden hasta 3,4 dB. La piedra, las llamadas de campanilla, los cuernos y los azotes tienen sus propias bajadas musicales.

La prueba de reemplazo usó una toma estéreo de E02 a 22,05 kHz. Solo cambió la pista del curandero. El original conservó su huella. El exceso de una muestra fue rechazado. Al grabar conviene vigilar también el final de las palabras, pues la cola de sala debe caber en la misma reserva.

## Qué escuchar

| Tiempo de la copia | Dificultad y decisión | Motivo para revisar |
|---|---|---|
| 00:13–01:15 | Cue 1 entra antes del primer «Cuentan» y se retira antes del gallo. | Se pierde la distancia del perro o el gallo se confunde con el tono. |
| 01:42–02:27 | Cue 2 deja sitio al llanto y a 19 recorridos de la mano en la piedra. El roce cambia en cada inversión de E02. | El ataque se adelanta a los dedos o sigue cuando la mano para. |
| 02:41–03:10 y 03:25–03:56 | Dos partes del Cue 3. La segunda arranca en el segundo 62 del WAV. Quedan descubiertos los dos golpes de 03:11 y 03:11,7. | El segundo golpe suena como la cola del primero. |
| E04, E05, E10, E13 y E13b | La música calla. Siguen las voces y el sonido del lugar. | El campo queda mudo o tapa la voz. |
| 06:00–07:28 | Cue 4 enlaza el giro y el camino. Silencio absoluto de 07:28 a 07:36 antes del cura. | Una sola muestra audible en el vacío. |
| 07:52–08:04 | Cue 5A cesa cuando abre la puerta, a los 12 s de E08. Se adelantó el corte 2 s frente a la prueba de continuidad. | Desde 08:04 hasta 08:52 debe quedar únicamente la súplica de 08:18 y el paso de 08:42,5. |
| 08:58–09:34 | Cue 5B acompaña los golpes fuera de campo. Tras el corte, ocho segundos sin señal, nueve de aire muy cerca y uno más de silencio. | Algo prolonga la confesión o acompaña la respiración. |
| 10:49–11:27 | Cue 6 empieza en el segundo 12 del WAV. La segunda campanilla queda sola con el viento. | La guitarra oculta el regreso del sonido. |
| 12:32–12:44 y 12:44–14:42 | Viento, campanilla lejana y después Cue 7, opción 1. La nota vacilante recoge la campanilla. En la opción 2, hacia el segundo 46, la melodía toma más protagonismo. | Elegir la 2 si se busca marcar una ruptura al salir del relato. |

Se midieron los nueve archivos originales. Su posición procede de las acciones de [musica.json](../storyboard/aspecto/continuidad/musica.json) y del corte del umbral. Las dos versiones de cierre son excluyentes. La [sesión de referencia](sesion_referencia.json) identifica originales, huellas y fragmentos. Cada tramo guarda entrada, salida, desplazamiento en el WAV y LUFS antes del ajuste.

## Material y límites

- El banco contiene 34 grabaciones. [fuentes.json](fuentes.json) guarda el autor, la ficha, la consulta, la licencia CC0, la URL y la huella SHA-256. Se comprobó «Creative Commons 0» en los resultados de Freesound y se usaron sus copias MP3 de alta calidad. La conversión a WAV no restituye el detalle perdido en la compresión. Se accedió directamente a Freesound.
- [foley.py](foley.py) monta 177 entradas de 30 grabaciones. Otras dos forman los gritos de E09 en la pista de voces. Quedaron dos alternativas, piedra y chasquido. El tokoro combina dos roces de piedra, uno sobre plato. La harina se oye mediante arena, los cuernos mediante un shofar a dos distancias y los azotes mediante cuero. Son equivalencias para escuchar el plano. El banco no documenta el sonido histórico de Bolivia. El viento en E04 y E13 roza un ruido de agua. Conviene contrastarlo con una grabación del pajonal.
- Hay 22 parlamentos, una voz rota y un grupo de gritos. Se usaron tres modelos de Piper, con [archivos y huellas](modelos.json). Las fichas de sus conjuntos de entrenamiento indican [Daniela, CC BY-SA 4.0](https://www.openslr.org/61/), [Davefx, CC0](https://github.com/OHF-Voice/voice-datasets) y [Sharvard, CC BY 3.0](https://datashare.ed.ac.uk/handle/10283/574). Son guías de duración. Se oyen acentos distintos y el curandero, el comunario y el yatiri comparten timbre. E11 tiene su propia guía de «Alguien». El reparto visible conserva las cinco filas del autor.
- **La súplica de E08 está aproximada con fonemas castellanos.** Los nombres y expresiones aymaras necesitan el cotejo con hablantes de P-002 y tomas de actores. [voces.py](voces.py) separa las aproximaciones fonéticas del texto de guion. La síntesis nueva puede variar. El paquete de trabajo conserva las tomas secas exactas.
- Los WAV de música fueron proporcionados por el autor. «STABLE AUDIO», «SÍNTESIS HÍBRIDA», la atribución a Iommi, la lista de lecturas, los derechos y la fecha se reproducen como textos de su diseño. La prueba no valida la bibliografía, las licencias de la música ni la fecha de estreno.

## Las cartelas

La indicación posterior del autor recogida en [SON-C2](protocolo_creditos.md) deja fuera los ensayos de título de [SON-C](rotulos.md). Las cinco superficies de imprenta son nuevas. Las capturas del autor no forman parte del montaje. El archivo [cartelas.json](cartelas.json) controla textos, tiempos relativos al comienzo del Cue 7, duración del fundido, halación y fuerza del grano.

| Cartela | Entrada | Salida |
|---|---|---|
| Una cosa hecha por | 12:47 | 13:02 |
| Voces | 13:04 | 13:24 |
| Diseño de sonido | 13:26 | 13:46 |
| Lecturas | 13:48 | 14:22 |
| Hecho en Bolivia | 14:24 | 14:39 |

Usé [IM Fell DW Pica de Igino Marini](https://github.com/google/fonts/tree/main/ofl/imfelldwpica) para la línea de autor y «Voces». EB Garamond compone los nombres, los papeles en cursiva y el texto menudo. Cambié las cifras de las fechas y de R128 a EB Garamond después de verlas pequeñas. Las fuentes y licencias OFL están en `diseno/tipos/`. Se reservan 34 s para leer la tarjeta más larga. Hay un segundo de fundido en cada extremo de las tarjetas y tres segundos de negro al final.

[creditos.py](creditos.py) dibuja la llave, mantiene la separación de los puntos y simula un fondo ortocromático de poca sensibilidad al rojo, con viñeta y doble difusión de la letra marfil. [copia.py](copia.py) añade grano de luminancia variable en cada fotograma de las tarjetas. Es una aproximación al 35 mm. La primera prueba con grano a 5 ocupó unos 143 MB solo en créditos y agotó el espacio temporal. A 2 casi se congelaba la textura. A 3 se conserva la variación y se leen los puntos. Se revisaron las cinco cartelas ya comprimidas.

## Entrega y comprobación

La carpeta `sonido/exportacion/` contiene seis WAV estéreo PCM de 16 bits a 48 kHz. Todos parten de cero y duran **42 336 000 muestras por canal**. Los cuatro originales de mezcla son `STEM_MUSICA.wav`, `STEM_FOLEY.wav`, `STEM_VOCES_PROVISIONALES.wav` y `STEM_VOCES_FINALES.wav`. La última pista queda en silencio mientras no se haya entregado ninguna toma real.

`STEM_M_AND_E.wav` suma música y efectos con las bajadas ya hechas. Conserva las respiraciones del guion y el llanto de ambiente. Excluye los parlamentos, la voz rota y los gritos. Para dirigir, reproducirla sola desde el inicio. Para remezclar, sumar los cuatro originales a ganancia unitaria. Evitar sumar M&E dos veces.

Escuché el máster entero en 42 fragmentos consecutivos de 21 s, en una reducción mono a 16 kHz. La medición se hizo sobre los archivos estéreo originales. La escucha de sala y la pronunciación quedan pendientes. `ffmpeg-normalize` hizo dos pasadas EBU R128. La segunda aplicó una ganancia lineal común. El [control](control_referencia.json) arrojó **−23,0 LUFS integrados, 17,0 LU de rango y −4,3 dBTP**. El error máximo de la suma fue una unidad PCM para M&E y dos para el máster. Las reservas de silencio de la tabla se comprobaron a muestra exacta en los WAV. Para el montaje fino usar PCM, ya que AAC puede extender un ataque al bloque vecino.

`Lakani-phaxi.mp4` tiene 21 168 cuadros a 960 × 720. Se comprobaron por decodificación los 888 cuadros de la apertura y los 288 del último viento, todos en negro neutro. `Creditos.mp4` dura 118 s y tiene 2 832 cuadros. Se comprobaron fundidos, intervalos sin texto y duración de ambas pistas. Hay cinco planchas PNG a 1440 × 1080 en `cartelas/` antes de aplicar el grano temporal.

## Cómo rehacerlo

Preparar Python 3.12 con soporte de fuentes variables, FFmpeg con libx264, ffprobe y curl. En esta prueba se usó FFmpeg 7.1.5 en Linux. Reservar unos 8 GB de RAM y 3 GB libres para las descargas y la exportación. Los WAV, modelos y vídeos quedan fuera de git. En Windows se puede usar el entorno de Python que ya tenga FFmpeg en PATH, invocando `python` en lugar de `python3`.

Desde la raíz, colocar los nueve WAV originales en `sonido/cues/` conservando el nombre de cada Cue, las letras A y B y las dos opciones. Con el paquete de trabajo ya están los efectos y las guías. Los dos primeros programas conservan los WAV existentes y completan los ausentes.

```sh
python3 -m pip install -r sonido/requirements.txt
python3 sonido/banco.py
python3 sonido/voces.py
python3 storyboard/montaje.py
```

Para repetir solo la imagen y los créditos usar `python3 storyboard/montaje.py --solo-video`. Para volver a mezclar sin vídeo usar `--solo-sonido`. Para cambiar el cierre usar `--cierre 2`. La maqueta antigua se puede comparar con `--maqueta-anterior`. Los controles independientes son `python3 sonido/comprobar.py` y `python3 sonido/negro.py`.

La copia utiliza `storyboard/aspecto/privado/werwulf/Seleccion/render/` y `storyboard/aspecto/privado/tiempo/E02-parpadeo.mp4`. Si faltan en una descarga de git, se recurre a los cuadros A de `storyboard/aspecto/continuidad/render/`, con E02 y E02b fijos. El reloj y la banda se conservan. El paquete editable incluye las imágenes usadas y la prueba de movimiento. No se necesita Blender para montar la copia.
