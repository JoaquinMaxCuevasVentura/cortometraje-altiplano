---
codigo: ASPECTO-CO-R
tipo: storyboard
titulo: El pueblo ante la puerta
estado: corte de trabajo integrado para el autor
dificultad: Pasar de las pruebas aisladas a una película con el mismo tiempo de escucha.
decision: Comprobar el peso del cardenal, el acercamiento del pueblo y el lugar de la respiración en la copia completa.
refutacion: Volver al general de E07 si el perro se lee como explicación. Recuperar el fijo de E09 si se espera ver una figura en el camastro.
---
`2026 · Cortometraje Altiplano · Storyboard · ASPECTO-CO-R`

# El pueblo ante la puerta

[Protocolo](protocolo.md) · [Copia anterior](../ritmo/resultado.md) · [Cotejo de las casas](../escala/resultado.md) · [Cámaras y referencias](../encuadres/resultado.md)

El cambio central ocurre entre dos planos fijos. Desde la puerta de la casa cural se ve primero un círculo abierto. Al regresar de noche, la gente ya ha cubierto el suelo que la separaba de la puerta. El trayecto queda fuera de campo. Los dos planos conservan el mismo horizonte.

## A · Decisiones del corte

Tiempos absolutos. El segundo de salida ya pertenece al plano siguiente. Las medidas y el aspecto de las prendas son decisiones de puesta [HIPÓTESIS SIN FUENTE LOCAL]. Los antecedentes del cardenal están en las notas de [E01 del guion](../../../guion/guion.fountain). El tono y la extensión de la marca son interpretaciones.

| Momento | Cambio respecto de la copia de ritmo | Qué mirar en la proyección |
|---|---|---|
| E01 · 01:10–01:14 | Del 28 al 68 mm, altura de 0,45 a 0,48 m. Añadí el costado y una mancha de borde irregular en la piel. La manga sigue la muñeca en trece posiciones. El pliegue deja al descubierto el borde del cardenal. | La mano llega al dolor y el gallo entra después de volver al cuarto. Si el detalle parece una demostración médica, acortarlo. |
| E04 · 04:06–04:17 | Variante D. Las dos puertas pasan de 36 a 55 mm y la cámara retrocede. Quedan 1,45 m libres sobre el umbral de 6 cm. La familia se acerca al muro. | Se ven ambos cierres. Conservar la silueta baja y el espacio de pared sobre los sombreros. |
| E06 · 06:05–06:10 | Contraplano de 36 mm a 1,32 m sobre el suelo. Se deja el eje de la ronda a 1,90 m después del giro de cabezas. | Volver al yatiri antes de que vuelva a hablar. |
| E07 · 07:08–07:13 | De 48 a 76 mm y de 1,15 a 1,02 m. Mantener a un testigo en el borde durante la segunda llamada. El apretón posterior flexiona los dedos y hunde la lana. Se conserva el plano de los dos testigos a 38 mm. | El brazo cierra el hueco entre cuerpos. La presión fina se pierde en la sombra. El perro sigue visible antes del silencio y el cura lo sustituye por corte. |
| E08 · 08:28–08:35 | Del general de 32 mm a 1,79 m al mismo 36 mm de E06. En el contraplano se recuperan los cerros de la plaza de tarde bajo la luz nocturna. | La súplica termina antes de ver la multitud. Después de volver al general quedan 7,5 s hasta el paso. |
| E09 · 09:22–09:28 | Desplazamiento de 22 cm con giro, 24 mm a 1,26 m. Doce posiciones por segundo durante el recorrido. | El último movimiento de cámara precede al aliento en 14 s. La mujer y sus rodillas siguen dentro del cuadro. |
| E13b · 12:12–12:30 | Se conserva el 40 mm. Reemplacé el recorrido de foco de 1,12 a 0,73 m por un foco fijo a 0,925 m. | La continuidad de las marcas se descubre mirando el suelo. El umbral conserva una leve pérdida de foco. |

E02, E03, E05, E10, E11, E12 y E13 conservan sus editables de partida. Se mantiene la hora perdida entre dos luces, la espera en el camino vacío, el giro con el cura y el detalle de la leña. La figura del cerro permanece lejos. En E11 falta deliberadamente el detalle que se espera después del primer despertar. La línea de luna de E12 y el perro de E13 siguen precediendo a las pisadas. El ente nunca aparece.

## B · Qué se comprobó

- Blender 4.5.18 LTS sin interfaz, Cycles en CPU. Abrí los catorce archivos guardados y comprobé sus tiempos y cámaras. Diferencia máxima de matriz, focal y ancho de sensor de 0 tanto en E01–E11 como en los contraplanos de E06–E08.
- En las trece posiciones de E01 el centro del puño queda a menos de 13 mm de la raíz de la mano. Es un control de unión. No se simuló toda la interacción entre tela y piel. En E05, E08 y E10 el mayor desplazamiento entre dos poses del pie que menos se mueve es de 0,082 mm. El paso del cura deja libre la leña.
- Revisé cuadros de todas las escenas, los dos lados de los cortes nuevos y los extremos del movimiento. Volví a fotografiar E04, E06, E08 y E09 desde los editables para cotejar las vistas reutilizadas. Escuché pasajes del gallo, la segunda llamada, el paso y la respiración. No hice una nueva escucha completa.
- La copia de 960 × 720 conserva 21.168 cuadros consecutivos a 24 por segundo, 12 min 44 s de relato y 14 min 42 s con créditos. La pista AAC estéreo de 48 kHz coincide bit a bit con la de partida. Su SHA-256 es `f3780e2523e542ae9474d7a3fd0ae3545ffc61748ee86924edff3e9ffb51e106`. El resumen de 2 min 22 s reúne extractos y lleva su propia recodificación.
- Se verificaron seis intervalos de silencio del máster PCM, incluidos 07:28–07:36 y 09:34–09:42. En E08 permanecen la súplica y el paso. Se cotejaron las seis cartelas y la textura en 31 instantes. El título sigue al viento y precede a la firma. No hay «FIN».
- Cada archivo del paquete de Blender se comparó con su editable o reloj de origen. Las voces, la pronunciación del aymara y la resolución son de trabajo. No se evaluó un render de producción.

## C · Reposición

Los medios se guardan en `storyboard/aspecto/privado/corte/`, fuera de Git. Para ver la película basta con `Lakani-phaxi.mp4`. El SRT homónimo lleva los subtítulos opcionales. El paquete `Escenas-Blender.tar.xz` contiene los catorce editables y sus relojes. Cada escena empieza en el cuadro 1. La mezcla y las cartelas pertenecen al montaje.

Para rehacer la integración desde los archivos privados de la prueba de ritmo, usar el MP4 de 63504bc y el archivo de escenas de esa misma carpeta. El montador comprueba las divisiones del vídeo y falla si se le pasa otra estructura de cuadros clave. Usa Pillow, FFmpeg y FFprobe. El control de grano emplea las dependencias de sonido del proyecto.

```sh
L=storyboard/aspecto/corte
P=storyboard/aspecto/privado
D="$P/reposicion-corte"
mkdir -p "$D/base"
tar -xJf "$P/ritmo/Escenas-Blender.tar.xz" -C "$D/base"
blender -b -t 3 -noaudio --factory-startup --python-exit-code 1 -P "$L/integrar.py" -- "$D/base" "$D/edicion" --completas --muestras 4
blender -b -t 3 -noaudio --factory-startup --python-exit-code 1 -P "$L/verificar.py" -- "$D/edicion"
python3 "$L/montar.py" "$D/edicion" "$P/ritmo/Lakani-phaxi.mp4" "$D/Lakani-phaxi.mp4" --resumen "$D/Cambios.mp4"
python3 "$L/empacar.py" "$D/edicion" "$D/Escenas-Blender.tar.xz"
cp -r "$P/ritmo/cartelas" "$P/ritmo/Lakani-phaxi.srt" "$D/"
python3 storyboard/aspecto/ritmo/comprobar.py "$P/ritmo/Lakani-phaxi.mp4" "$D/Lakani-phaxi.mp4"
./lab verificar
```

La opción `--completas` calcula todas las poses de las siete escenas intervenidas. Sin ella se calculan solo los cambios, para una carpeta que ya tenga las poses originales. `--solo-escenas` genera los editables sin fotografiarlos. Para la entrega reutilicé los cuadros de ritmo sin cambios, D de E04, los contraplanos y la trayectoria de E09 ya calculados. Fotografié de nuevo E01, el tramo modificado de E07 y E13b a 320 × 240 con tres muestras. El detalle de E01 se calculó a 512 × 384 con doce muestras. Las distintas resoluciones y muestras de los ensayos hacen que una reposición completa pueda variar en ruido fino. La película anterior queda intacta.
