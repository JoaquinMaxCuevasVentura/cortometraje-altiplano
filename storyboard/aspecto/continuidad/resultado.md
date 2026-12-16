---
codigo: CONTINUIDAD-R
tipo: storyboard
titulo: El umbral y la vuelta al mismo rincón
fecha: '2026-12-16'
estado: mezcla de trabajo, sin voces grabadas, para decisión del autor
---
`2026 · Cortometraje Altiplano · Storyboard · Continuidad`

# Cuentan · Cámara, luz y escucha de montaje

**Propongo el cierre 1.** Después del viento queda una nota que vacila. Puede parecer una prolongación de la última campanilla. La opción 2 empieza con más aire, pero cerca de su segundo 46 la melodía se separa del paisaje. Elegiría esa si el autor quiere que los créditos interrumpan el relato. Se pueden alternar a igual sonoridad en el visor.

El montaje sigue en **12:44 a 24 cuadros por segundo**. Las cámaras y luces de esta continuación no cambian el orden ni la duración. La referencia de 12:25 queda 19 segundos corta. Leí los tiempos de [montaje.json](../../montaje.json), los movimientos y cortes de [animatic.py](../../animatic.py), las posiciones de [escenas.py](../../escenas.py) y las fichas de [storyboard.json](../../../libro/datos/storyboard.json). La primera nota del cierre queda después de FIN. Como el libro no fija una duración de créditos, dejé los 118 segundos completos sobre negro en la copia larga. Dura **14:42**. El WAV corto termina al acabar FIN.

El autor pidió conservar la súplica y el paso. Por ahora las 22 entradas con texto se ven subtituladas y se escucha el paso. La hoja de grabación reserva además dos entradas sin texto en E09. La carpeta del autor contiene exclusivamente música. Los efectos son provisionales. El visor y la copia de escucha usan cuadros fijos. Los cambios de postura y los movimientos de cámara entre cuadros siguen pendientes.

## A · Música y fuera de campo

Llegaron nueve WAV estéreo a 44,1 kHz. El quinto está separado en 5A y 5B. Los dos séptimos se identifican como 71 y 72 en [medidas.json](medidas.json), que incluye los SHA-256 de entrada. Todos los límites de [musica.json](musica.json) parten de la toma correspondiente. En la columna de origen cuento desde cero en cada WAV.

| Pista y duración | Origen en s | En el corto | Dificultad y decisión | Revisar si… |
|---|---:|---|---|---|
| 1 · 85 s | 0–62 | 00:13–01:15 | La voz arranca en negro. Dejo antes el viento y retiro la nota antes del gallo indicado. | La música anticipa el dolor o tapa «Cuentan». |
| 2 · 45 s | 0–45 | 01:42–02:27 | El roce de la piedra comparte graves con la música. Abro espacio al tokoro y dejo que la cola cruce el cambio de luz. | Cuesta ubicar la piedra, o la cola delata el salto. |
| 3 · 93 s | 0–29 y 62–93 | 02:41–03:10 y 03:25–03:56 | Reservo 15 s sin música. Los golpes de 03:11 y 03:11,7 y la ráfaga quedan solos con el fondo. La música vuelve al mirar el camino vacío. | Se oye una tercera llamada, se pierde el perro o el corte hace clic. |
| 4 · 106 s | 0–88 | 06:00–07:28 | Entro cuando giran las cabezas. La misma frase cruza al camino. Hago sitio a la última frase del yatiri y a cada campanilla. | La percusión se confunde con la campana o la música explica la aparición. |
| 5A · 30 s | 0–14 | 07:52–08:06 | Dejo sitio a los dos cuernos y corto al llegar el cura al umbral. | La respuesta del segundo cerro se pierde o queda un resto al salir el cura. |
| 5B · 55 s | 0–36 | 08:58–09:34 | Primero se oye el rincón. Bajo el grave durante los golpes, los azotes y la voz lejana. Quito la cola sugerida para 09:42. | La respiración parece la continuación de un instrumento. |
| 6 · 50 s | 12–50 | 10:49–11:27 | El jadeo abre E11 por sí solo. La última frase del sueño une los dos interiores. En la segunda campana ya no hay música. | No se reconoce cuál campana está más cerca. |
| 7 · 118 s cada una | 0–118 | 12:44–14:42 | Pruebo ambas opciones tras los mismos 12 segundos de FIN. | Al cambiar a la 2 con volumen igualado se prolonga mejor la duda. |

**Prueba de los cortes.** [comprobar.py](comprobar.py) lee PCM de 24 bits en los dos canales. Encontró cero en la pista musical durante E04, E05, E10, E13, E13b y FIN, y en todos los huecos de la tabla. Los silencios digitales se comprueban en el WAV. MP3 y AAC son copias de escucha con pérdidas.

- **E07, 07:28–07:36.** Hay 384 000 muestras a cero por canal. En el corte a E07b vuelve el fondo, sin música.
- **E08, 08:06–08:52.** Música y ambiente quedan a cero durante 2 208 000 muestras por canal. El guion de movimiento fija la llegada al segundo local 14. Queda libre 08:18–08:25 para la súplica del cura en aymara. El paso entra a 08:42,5. El negro empieza a 08:47. No introduje otra voz.
- **E09, 09:34–09:42.** Ocho segundos a cero. De 09:42 a 09:51 queda solo la respiración. El último segundo vuelve a cero.

**Mezcla.** [mezcla.py](mezcla.py) reutiliza el generador de [montaje.py](../../montaje.py) y su semilla 1920. Añade ladridos de prueba, apoyo y roce para el paso, pausas desiguales al respirar y fricción irregular. El viento cruza por potencia constante entre título y voz y entre E04 y E05. El filtro de 30 Hz reduce el exceso de energía que medí cerca de 19 Hz en 5B. En música uso compresión suave de 1,65 a 1, ataque de 32 ms y recuperación de 270 ms. Cada corte seco llega a cero en los últimos 8 o 12 ms antes del límite.

Las bajadas siguen las marcas del texto y de los efectos. Empiezan 360 ms antes y se recuperan en 840 ms. Si coinciden dos, manda la más profunda. La ecualización cambia solo mientras actúa la reserva. En el fondo se aplica el 48 % de la bajada de nivel. Al grabar las voces habrá que ajustar las envolventes a las respiraciones y consonantes reales. Hasta entonces no se puede juzgar su inteligibilidad.

| Lo que debe oírse | Bajada de música | Recorte local |
|---|---:|---|
| Voz | 9 dB | 4 dB en 2150 Hz |
| Tokoro | 8 dB | 6 dB en 315 Hz |
| Viento exterior de E03 | 3 dB | 3 dB en 390 Hz |
| Perro | 7 dB | 5 dB en 540 Hz |
| Cuernos | 8 dB | 6 dB en 185 Hz |
| Golpes lejanos y azotes | 3 y 6 dB | 5 dB en 88 y 915 Hz |
| Campanilla | 7 dB | 7 dB en 1320 Hz |

**Escucha.** Revisé por fragmentos los cambios de pista, los cortes, la entrada, parte central y cola de ambos cierres. En la primera pasada el viento cubría al perro, el paso era un chasquido y la respiración seguía un metrónomo. En la segunda reduje otros 6 dB el viento bajo los ladridos, añadí el peso del talón y separé los ciclos de aire. Se siguen notando la síntesis de los ladridos, la campana y el aire. Faltan las grabaciones reales y una escucha con las voces.

[Fuera de campo](fuera_de_campo.py) toma sus entradas de los rótulos de sonido. Al escuchar la primera prueba, el gallo y el chirrido tenían un timbre demasiado parecido. Bajé el gallo y quebré la segunda fricción. La versión de trabajo conserva estos tres efectos.

| Entrada | Para qué sirve | Revisar si… |
|---|---|---|
| E01 · 01:16 | Un gallo distante llega después de la mirada al cardenal y de la retirada de la música. | Parece que el gallo anuncia el descubrimiento. |
| E02 · 01:44 | Un chirrido se corta y vuelve alargado. Bajo la música 5 dB en esa ventana. Antes de «Es el kirki» dejo que cese. | Se reconoce una voz o se confunde con el gallo. |
| E10 · 10:02 | El agua y los pasos desiguales al pie del cerro hacen oír que el pueblo sigue su rutina. Terminan antes de la voz. | Suenan al lado de la cámara o dominan al viento. |

Para los gritos de 09:02–09:07 y la voz rota de 09:19–09:26 reservé 6 y 7 dB en la música y el mismo recorte de frecuencias de la voz. Los dejé sin locución. Las dos líneas de `Voces.csv` carecen de parlamento a propósito.

| WAV estéreo, 48 kHz y 24 bits | LUFS integrados | Rango en LU | Pico real en dBTP |
|---|---:|---:|---:|
| Cuentan | −23,0 | 11,6 | −2,2 |
| Con créditos 1 | −23,3 | 11,2 | −2,2 |
| Solo créditos 1 | −26,0 | 4,8 | −19,5 |
| Solo créditos 2 | −26,0 | 8,2 | −16,4 |

Medición completa con FFmpeg y EBU R128. La suma de música, ambientes y efectos recibe la misma ganancia, +8,6 dB. Los tres WAV separados empiezan en cero de tiempo. Para remezclar, alinearlos a ganancia unitaria y añadir las voces según `Voces.csv`. Dejar fuera la mezcla estéreo al sumar los tres. Los dos cierres empiezan en 12:44. Los archivos `FIN-1` y `FIN-2` ya incluyen el viento previo.

## B · Cámara y luz

![Alguien en el mismo rincón](render/E11_A_luz.png)

Comparar [E01](render/E01_A_luz.png) y [E11](render/E11_A_luz.png). En Blender, [cotejar.py](cotejar.py) abrió las 14 escenas antes y después de revisar el modelado. La desviación máxima fue **0,0** en las 14 parejas. Se compararon las matrices de cámara y luz, focal, sensor, desplazamiento, exposición, resolución, proporción de píxel, tamaño, color y potencia de las fuentes. Al comparar E01 con E11, la desviación de la cámara y de la luz también fue **0,0**. Los 14 tienen sensor de 36 mm, relación 4:3 y salida 1280 × 960. La nuca sustituye al perfil de la primera prueba. La identidad queda abierta.

Las cifras que siguen son decisiones de prueba. Son **impresiones** del trabajo de cámara y luz. No atribuyo a ninguna película estos objetivos, alturas, potencias ni colores. Para el vano uso como referencia [The Witch, AC, § 23](https://theasc.com/article/conjuring-a-coven-for-the-witch/#:~:text=Daytime%20interiors%20on%20the%20main%20floor). Para el marco estrecho, [The Lighthouse, AC, § 9](https://theasc.com/article/stormy-isle-the-lighthouse/#:~:text=Why%20the%201.19). Para el fuego contra la noche, [The Northman, AC, §§ 22–23](https://theasc.com/article/the-northman/#:~:text=islands%20of%20full%20color). Para la dirección de la mecha y la sombra de luna, [Nosferatu, AC, §§ 19–21 y 40–43](https://theasc.com/article/nosferatu-exhumes-a-vampire-classic/#:~:text=Our%20candlelight%20always%20had%20a%20clear%20direction). Localizadores y límites de cada entrevista en [fuentes, A](../fuentes.md). Vestuario, edificación y aspecto del terreno son [HIPÓTESIS SIN FUENTE LOCAL].

Posición y punto de mira se dan en metros, separados por una flecha. En paisaje la tercera coordenada es la altura sobre el terreno. Las tres vistas de plaza usan el mismo suelo horizontal de E08 en la puerta, en lugar del relieve distinto de cada punto del libro. Los valores completos están en [tomas.json](tomas.json). E01, E02 y E08 conservan los [ajustes aprobados](../parametros.json).

| Toma | Libro y cámara de partida | Prueba A | Qué permite y qué la refutaría |
|---|---|---|---|
| E11 | 22 mm (1,30 / −1 / 0,55) → (−0,6 / 0,8 / 0,25) | 28 mm (1,31 / −1,01 / 0,49) → (−0,62 / 0,8 / 0,24) | Hereda E01, incluida la puerta a 220 W. Si cambia la geografía o se reconoce a alguien, falla la rima. |
| E03 | 24 mm (−1,4 / 1,2 / 1,05) → (0 / −1,3 / 0,7) | 24 mm (−1,35 / 1,105 / 1,04) → (0 / −1,3 / 0,57) | Sacar la cámara del muro. Si el hombro tapa la harina o la mecha, retroceder. Mecha 6 W y brasas 5 W. |
| E04 | 26 mm (6 / −130 / 0,70) → (0 / 0 / 28) | Misma posición, mira a 22 m de altura | Entra la grieta cercana con sol a 28° desde 240°. Si el pueblo pierde el horizonte o se lee un patrón de baldosas, rehacer el terreno. |
| E05 | 35 mm (2,6 / −4,2 / 1,6) → (8,4 / 6,8 / 1,3) | Mismos valores sobre la plaza | Separar al comunario, el cura y la leña con sol lateral a 40°. Si la leña se confunde con el zócalo, revisar la distancia. |
| E06 | 30 mm (8,8 / −11,7 / 1,9) → (1,5 / −2 / 1,4) | 36 mm, misma posición → (2 / −3 / 1,09) | Abrir un hueco entre espaldas para el brazo, con sol a 10°. El frasco aún es pequeño. Si hace falta identificar su contenido, probar un detalle aparte. |
| E07 | 40 mm (1,1 / −2,2 / 1,15) → (−0,3 / 6 / 0,4) | 48 mm, mismo eje | La luna recorta al perro entre peñas. Rechazar si la escala anticipa el cambio al cura o las cabezas ocultan el camino. |
| E09 | 20 mm (1,3 / 1 / 1,33) → (−1,1 / −0,85 / 0,3) | 24 mm (1,29 / 1,03 / 1,26) → (−0,86 / −0,85 / 0,28) | Solo brasas de 4 W. Si no se distinguen las rodillas de la pared en penumbra, revisar exposición. |
| E10 | 85 mm (40 / 12 / 1,6) → (11 / 230 / 6) | 100 mm, misma posición → (11 / 230 / 2,4) | El sol rasante a 6° desde 337° deja la figura pequeña. Si el poste desaparece o se vuelve espectáculo, cambiar la distancia. |
| E12 | 32 mm (−0,25 / 0,75 / 0,55) → (0 / −1,3 / 0,65) | 36 mm (−0,04 / 0,36 / 0,59) → (0 / −1,3 / 0,261) | Ver la luna de 40 W cruzar la harina. Si solo se ven rayas verticales, bajar la mirada. |
| E13 | 50 mm (9,5 / −7 / 1,3) → (9,5 / 7,8 / 1,1) | 64 mm, mismo eje | Dejar solo al perro a pleno sol de 16° desde 350°. Si desaparece la plaza vacía, volver a abrir. |
| E13b | 35 mm (0,35 / −0,35 / 0,62) → (0 / −1,08 / 0) | 40 mm (0,29 / −0,35 / 0,59) → (0 / −1,02 / 0) | Luz de mañana por el vano, 260 W. Abrí la prueba de 46 mm. Si se leen pisadas de salida, revisar dirección y relieve. |

Los cinco cuadros de apoyo de 832 × 624 aclaran los cortes. E02b desplaza el sol a la pared. E03a conserva los 20 mm y la posición de `cuadro_E03a`, con luna de 0,78 y exposición de 0,61 para que el camino no parezca de día. E05b muestra la puerta cerrada después del portazo, desde la posición inicial de E05. E07b deja al cura en el sitio del perro. E08previa mantiene la puerta cerrada hasta el cambio a E08. Es una simplificación de los segundos 10 a 14 de la apertura. No se creó una toma nueva en el montaje.

Revisé los encuadres, contactos y siluetas. Corregí las piedras suspendidas del primer cerro, la repetición de la ladera en E04 y el fondo anguloso de E06. En E05 y E05b rebajé la ladera que tapaba el muro de la última casa y dejaba su techo en el aire. En E10 asenté las piedras sobre la pendiente definitiva. Quedan limitaciones de geometría en las caras, las manos, las peñas y la regularidad de las grietas. El ente queda fuera de campo. No se reactivaron las capas de color ni pastel descartadas. La comparación de D-008 queda al autor.

### B 1 · Comparación de las dos puestas

Consulté la [otra rama en el momento de la revisión](https://github.com/JoaquinMaxCuevasVentura/cortometraje-altiplano/tree/2ff240aa978a9a1ab280f5b4e9a4634926c65a45/storyboard/tridimensional) sin incorporarla. Las dos parten de A y la misma hoja de tiempos. En su cuadro de E08 ya se ve al cura cuando empiezan los cuernos. Aquí el quiebre de sonido coincide con la primera imagen del cura a las 08:06. En E07 busqué separar al perro de las piedras y en E10 mantuve las quebradas del cerro. En E11 la nuca deja en duda la identidad que sugeriría un perfil.

## C · Lo que cambia al leer Altiplano

La sequía se puede reconocer por lo que hace la gente. En el campo ya cuesta encontrar una planta en pie. Ante la iglesia se cierran los hombros. Después se cierran las puertas. Al final queda el perro a pleno sol. Propongo sostener ese recorrido aunque el espectador nunca oiga el nombre del lugar.

**Ejemplar leído.** Raúl Botelho Gosálvez, *Altiplano*, séptima edición, Librería Editorial Juventud, La Paz, 1982, según la portada de la versión de la Biblioteca Central de la Universidad Mayor de San Andrés. Archivo del autor `01 - Altiplano - Botelho Gosálvez - 1982.pdf`, 166 hojas, SHA-256 `961a9ea4cd3a8d1ed4864b02d85544681941302278637dde8736dd06d7b5f9a8`. El archivo y las imágenes de lectura quedan en la caché privada.

Leí la imagen de las hojas 1, 8, 10, 29–32, 39, 54, 56–57, 61, 67–69, 73 y 79–80. El número en el pie de cada una coincide con su hoja del PDF. Los pares siguientes indican hoja y página visible en esa transcripción. La paginación del libro en papel sigue por cotejar. Esta distinción importa para [O-005, D](../../../operaciones/O-005_lo_que_la_etnografia_dice_del_camino_del_autor.md). El texto digital permite localizar los pasajes que el laboratorio buscaba. La fuente literaria orienta la puesta. Ni la casa ni el vestuario quedan documentados como reconstrucciones de 1920. Los pormenores de forma son [HIPÓTESIS SIN FUENTE LOCAL].

| Hoja / página del PDF | Lectura | Decisión en el corto y motivo para revisarla |
|---|---|---|
| 8 / 8 y 10 / 10 | El cerro se ve entero desde lejos. De cerca hay lajas, piedras negras y fragmentos pequeños. El humo altera la paja de los techos. | E02, E03a, E05, E06, E07, E10 y E13. Gradué los tamaños de piedra, interrumpí las líneas del suelo y desparejé los haces del alero. Si las lomas parecen pliegues idénticos o los tallos quedan en el aire, falla la escala. |
| 29 / 29 a 32 / 32 | En casa de los Huanca el brasero queda en medio y los camastros bajos tocan las paredes. El hollín sube y queda en el cuarto. La mecha está sobre una repisa. Hay silencios mientras sopla el viento. | E01 y E11. Peso sobre la manta doblada, hilos en el borde, paja en la costura, ceniza entre piedras desiguales y más tizne en alto. En E02 y E02b, el tiempo se reconoce en la franja de sol. Si el cuarto cambia o el relleno sigue pareciendo tres cajas, revisar. |
| 39 / 39 y 54 / 54 | La campana atraviesa una mañana llena de vida. En una fiesta nocturna la luz del fuego alcanza las caras por partes. | E08. Conservar la lectura incompleta de la gente y el hueco hacia la puerta. La campanilla de mano del camino sigue sin fuente visible. No se trasladan la fiesta, los tambores ni la campana del templo. Si se confunden los sonidos, revisar. |
| 56 / 56, 57 / 57 y 61 / 61 | El calor y el frío abren las sementeras, los tallos se doblan y el polvo se pega a las cosas. El cielo sigue limpio. | E04. Dos escalas de fractura, interrupciones, terrones y rastrojos. Mantener el cielo abierto. Si se lee un piso de baldosas o el campo se vuelve vistoso, reducir la regularidad. La novela habla de otros meses. El corto conserva julio. |
| 67 / 67 a 69 / 69 y 73 / 73 | La acusación de la novela recae en el yatiri. En otra reunión, el viento alcanza los ponchos y la gente se encoge. | E06 y E08. Variar cuánto se recoge cada torso y cuánto cede el borde del paño, con los pies quietos. En E09 se oye desde otra habitación. El guion cambia al acusado. No se ilustra la agresión. Revisar si el grupo parece posar o la música describe lo que se omite. |
| 79 / 79 y 80 / 80 | El viento alcanza puertas y rincones. A los que buscan refugio les cierran la puerta. | En E04 se oyen puertas antes de ver el gesto de E05b. E08previa recupera el mismo batiente. En E13 la plaza vacía cambia la lectura del perro. Rechazar si el cierre de E05 deja el vano abierto o si E08 adelanta al cura. |

### C 1 · El polvo del umbral

![E13b después del paso](render/E13b_A_luz.png)

La harina viene del [guion, escenas 3, 12 y 13](../../../guion/guion.fountain). El primer ensayo parecía una placa. La segunda versión se confundía con tierra clara. Al recuperar la diferencia de material aparecieron piedras sobre los dedos. Asenté la grava en la franja de paso. En [harina.py](harina.py) dos barridos dejan un centro cubierto, colas desiguales, grumos dispersos y suelo entre los granos. La presión desplaza un poco de polvo junto a cada dedo. Es una forma calculada del depósito en reposo. No se simuló la caída partícula a partícula.

El cotejo de los editables encontró la misma malla y los mismos valores de depósito y presión en los 250 601 puntos de E03 y E12. En E13b el máximo de espesor es de 3,3 mm. Fuera de los 10,7 cm alrededor de cada apoyo, la diferencia máxima admitida es 0,00001. Esa distancia delimita la prueba. No describe el tamaño de una pata real. Si las marcas parecen sellos, si se ve un corte rectangular o si parece que el animal sale, revisar. Ver el [criterio previo](umbral.md).

### C 2 · Cómo se hizo la revisión

[Uso](uso.py) modifica las copias de los interiores. [Intemperie](intemperie.py) modifica los exteriores. [Interiores](interiores.py), [exteriores](exteriores.py) y [apoyos](apoyos.py) reúnen la geometría por toma. Se conservaron las pruebas anteriores en privado y las tres A aprobadas en su carpeta de origen. El visor y el MP4 utilizan los 19 cuadros revisados de `continuidad/render/`. Las tres copias nuevas de E01, E02 y E08 se valoran por separado de los originales. No se cambió el libro ni el guion. Ver los criterios de [materia](materia.md) y [lectura](altiplano.md).

## D · Rehacer y comprobar

Usé Codex Cloud, Blender 4.5.18 LTS sin interfaz, Cycles en CPU, Python 3.12.14, NumPy 2.3.5, Pillow 13.0.0 y FFmpeg 7.1.5 con ffprobe. Se reutilizó la instalación de [la primera prueba](../resultado.md). No hubo GPU física. Para producción se puede sustituir el perfil de prueba por `--perfil produccion --backend OPTIX` con una GPU compatible y aumentar las muestras. No medí ese perfil.

Desde la raíz, con los nueve WAV originales en una carpeta aparte y espacio libre para los temporales, estos comandos reconstruyen la mezcla y las copias con los PNG ya incluidos. La opción `--en-memoria` reserva unos 1,2 GB de RAM para las cuatro pistas de trabajo. Al omitirla se usan archivos temporales. El visor incluye el audio y las imágenes. El navegador lo puede abrir sin red. Los controles de reproducción son para escucha. Usar el PCM para cortar a muestra exacta.

```sh
D=storyboard/aspecto
C="$D/continuidad"
S="$D/privado/continuidad/revision"
python3 "$C/mezcla.py" "/ruta/a/Sonido" --salida "$S" --en-memoria
python3 "$C/comprobar.py" "$S"
python3 "$C/escucha.py" "$S"
python3 "$C/copia.py" "$S"
```

Para reconstruir los editables y los cuadros, ejecutar estas órdenes antes de generar el visor. Blender 4.5 LTS debe estar en el PATH. Las copias de esta revisión se guardan aparte. El cotejo compara con los parámetros y, si se conservan los editables anteriores, abre ambas versiones. En la primera ejecución se usó el mismo perfil de prueba para todas las tomas. Los archivos con sonido, las referencias, las comparaciones y los editables quedan fuera de git.

```sh
D=storyboard/aspecto
C="$D/continuidad"
S="$D/privado/continuidad/revision"
B="$S/blender"
R="$S/render"
blender -b --factory-startup --python-exit-code 1 -P "$C/planos.py" -- --perfil prueba --tomas E13b --muestras 8 --guardar "$B" --salida "$R"
blender -b --factory-startup --python-exit-code 1 -P "$C/planos.py" -- --perfil prueba --tomas E12,E03,E01,E11,E09,E02 --muestras 6 --guardar "$B" --salida "$R"
blender -b --factory-startup --python-exit-code 1 -P "$C/planos.py" -- --perfil prueba --tomas E04,E10,E13,E05,E06,E07,E08 --muestras 5 --guardar "$B" --salida "$R"
blender -b --factory-startup --python-exit-code 1 -P "$C/apoyos.py"
blender -b --factory-startup --python-exit-code 1 -P "$C/cotejar.py"
python3 "$C/escucha.py" "$S" --cuadros "$R"
python3 "$C/copia.py" "$S" --cuadros "$R"
./lab verificar
```
