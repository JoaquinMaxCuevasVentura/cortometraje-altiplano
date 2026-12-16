---
codigo: ASPECTO-TI-R
tipo: storyboard
titulo: El sol ya está en la pared
estado: dos montajes de trabajo para el autor
dificultad: Que se entienda el peso de la mano y se perciba una pérdida de tiempo sin mostrar el sueño.
decision: Mantener la distancia después del detalle de la piedra o intercalar dos segundos de los ojos.
refutacion: Descartar la ampliación si convierte un parpadeo en una explicación del sueño. Revisar el paso de la luz si solo se percibe el cambio de postura.
---
`Cuentan · Storyboard · E02 · La consulta`

# El sol ya está en la pared

[Protocolo](protocolo.md) · [Gesto de partida](../gesto/resultado.md) · [Guion](../../../guion/guion.fountain#L39-L63) · [Montaje](../../montaje.json#L21-L30) · [Libro técnico](../../../libro/datos/storyboard.json#L37-L60)

La consulta dura 70 s, desde 01:27 hasta 02:37 del corto. Las dos copias llevan el mismo detalle de tres segundos de la mano. En «Consulta» la cámara se queda con los dos después de ese detalle. En «Parpadeo» se acerca una vez más, a los ojos de la mujer. Se conservan aparte el ensayo anterior, el montaje general y la elección del autor.

## Qué mirar

| Tiempo en la copia | Tiempo en el corto | Acción y criterio |
|---|---|---|
| 00:10,25 | 01:37,25 | Él cierra los ojos antes del chirrido. Si el gesto parece responder al sonido, se pierde la anticipación. |
| 00:17 | 01:44 | Se oye algo afuera. La cabeza cambia apenas de dirección. La causa sigue fuera de campo. |
| 00:22,5–00:25,5 | 01:49,5–01:52,5 | Reserva de «Es el kirki». No se fijó la articulación de la boca antes de grabar al actor. |
| 00:27–00:40 | 01:54–02:07 | La mano alcanza la piedra. El roce guía los cambios de sentido. El objeto deja de desplazarse al cesar el roce. |
| 00:31,5–00:34,5 | 01:58,5–02:01,5 | El detalle muestra los dedos, la piedra y el paso de la mano junto al borde de luz. |
| 00:39,5–00:41,5 | 02:06,5–02:08,5 | Única diferencia entre los dos cortes. El párpado permanece cerrado cuatro cuadros. Vuelve a abrirse antes de la voz. |
| 00:45–00:50 | 02:12–02:17 | Reserva de «¿Pasa una hora? No lo sé». Quedan dos segundos de espera. |
| 00:52 | 02:19 | En el cuadro 1249, el sol ya está en la pared y el hombre ya la mira. No se ve el traslado de la mano ni el movimiento del sol. |

## Lectura de las dos copias

Propongo «Parpadeo». En «Consulta» se ve bien cómo él se inclina sobre la piedra. A esta escala, el ojo de ella se pierde en la sombra. El detalle permite ver que vuelve a abrirlo. Después quedan 10,5 s con los dos en cuadro antes de que el sol aparezca en la pared. Esa espera separa el gesto de la hora perdida. Si al incorporar la voz el ojo hace pensar que la mujer se ha dormido, conservaría «Consulta».

Escuché los 70 s de la mezcla de trabajo. Sobre el viento se distingue el chirrido lejano y después se oyen las pasadas graves del roce. Al cambiar la luz, el ambiente continúa sin un golpe que anuncie el corte. Falta escuchar cuánto espacio dejan esos sonidos a las dos voces grabadas.

[Comparación de los vídeos](cotejo.json). Al decodificarlos solo difieren los 48 cuadros del detalle, del 949 al 996 incluidos. Los dos llevan el mismo audio AAC. En los proyectos se usó un FLAC. Sus 3.360.000 muestras por canal coinciden con el tramo de la mezcla original.

## Decisiones de puesta

**Apoyos.** En la primera versión el codo quedaba proyectado hacia el vano incluso en reposo. Al acercar la mano a la rodilla se recoge hacia el cuerpo. El *tokoro* y la mano tienen movimientos independientes antes de entrar en contacto y después del salto. La laja sigue fija. La forma, el uso preciso, el vestuario y la actuación de las figuras se tratan como [HIPÓTESIS SIN FUENTE LOCAL].

**Presión.** Los cuatro dedos tienen formas de compresión independientes. Su carga sigue la energía del roce provisional, desplazada de cero a tres cuadros según el dedo. Otra forma abre el agarre al aproximarse. El pulgar acompaña esa apertura. Los dedos trabajan sobre un volumen esculpido, sin simulación de tejido blando. Si las yemas dejan de apoyarse o la mano parece latir, reducir la deformación. Conservar la pista de sonido definitiva como referencia cuando exista.

**Distancia.** El libro da 22 mm con la cámara a 0,65 m, en (−1,55, −1,25, 0,65). Se respetó el encuadre de [continuidad](../continuidad/resultado.md) elegido anteriormente, a 28 mm y 0,64 m, en (−1,62, −1,27, 0,64). Permite leer la piedra entre los dos sin perder el vano. El detalle de la mano mantiene 60 mm, altura 0,322 m y +0,48 EV. La ampliación opcional emplea 68 mm a 0,47 m del ojo y +0,40 EV para poder distinguir el reemplazo. Es fija. Cada corte recupera la cámara y exposición anteriores. La selección se mantiene en W1.

**Luz.** [El apoyo original](../continuidad/apoyos.py#L42-L45) coloca el sol en (6, −4, 1,6) y lo dirige a (0, 1,5, 1). Al inclinarse ella, su perfil tapaba casi toda la franja. Conservé la posición, la energía y el cielo de la puerta. Dirigí el sol bajo a (1,38, 1,5, 1). El giro de 7,46° deja el rectángulo entre las figuras. Se aplicó de golpe en el segundo 52 que fija la imagen. La descripción escrita se muestra en el montaje de referencia un segundo después.

En dos renders de 768 × 576, antes y después del corte, el promedio de los tres canales pasó de 182 a 119 sobre 255 en el suelo y de 113 a 197 en la pared. Son lecturas del archivo. La luz cambia de superficie mientras la puerta sigue en el mismo lugar. [Regiones medidas](inspeccionar.py).

## Comprobación y límites

Blender 4.5.18 LTS sin interfaz, Cycles en CPU. Los dos editables calculan el cuadro completo a 960 × 720 con doce muestras. Cada uno contiene 1.680 cuadros a 24 por segundo, cámaras vinculadas a marcadores, claves constantes, el sonido provisional empacado en FLAC y las dos reservas de voz. La primera copia activaba el texto por defecto. Las entregas llevan la guía de las dos voces en un archivo E02.srt separado para cargarlo a voluntad. No se han creado voces.

[Control al reabrir los proyectos](geometria.json). La cámara de continuidad no cambió en matriz mundial, focal ni ancho de sensor. Solo hubo un salto solar. Se comprobaron los pies, ambas pelvis y la piedra. La distancia mínima entre las superficies de la mano y el objeto se mantuvo por debajo de 0,012 mm en las poses de contacto comprobadas. La pieza conservó al menos 61 vértices apoyados con tolerancia de 0,1 mm. La primera comparación exacta entre matrices independientes falló por redondeo al reconstruir la rotación. Se midió el error máximo de 1,20 × 10⁻⁷ o menos y se exigió menos de 10⁻⁶. El cotejo no excluye toda intersección entre dedos.

Las copias para visionado son de 480 × 360. La actuación tiene 340 poses. Los movimientos principales avanzan a dos y tres cuadros por pose. Para la escucha y la espera hay retenciones de hasta medio segundo. Los movimientos pequeños de la respiración y el grano se sostienen con la pose. Si resultan demasiado visibles, suavizar esos cambios antes de producir a resolución final.

En el plano conjunto se calculó la zona móvil con dos muestras sobre vistas completas de seis muestras de la misma escena. En los 17 s centrales se reutilizó la caché de ese plano del [ensayo anterior](../gesto/rodar.py). La nueva presión de los dedos se ve en el detalle recalculado y en los editables. Los dos detalles se calcularon completos con cuatro muestras. Hay ruido en la penumbra.

## Rehacer

Desde la raíz del repositorio, con Blender 4.5 LTS, FFmpeg, ffprobe, Python con NumPy y Pillow. Los archivos de trabajo están fuera de Git. Se necesitan `blender/E02.blend`, `Cuentan.wav` y `Efectos.wav` de la [revisión de continuidad](../continuidad/resultado.md#d--rehacer-y-comprobar). Los vídeos de poses y el fondo provienen del ensayo del gesto. Se pueden reconstruir con el primer comando de Blender si faltan.

```sh
L=storyboard/aspecto/tiempo
G=storyboard/aspecto/privado/gesto
if [ ! -s "$G/G-poses.mkv" ] || [ ! -s "$G/casa.png" ]; then
  blender -b --factory-startup --python-exit-code 1 -P storyboard/aspecto/gesto/rodar.py -- --ancho 480 --muestras 2
fi
for paso in guardar comprobar dedos filmar luz; do
  blender -b --factory-startup --python-exit-code 1 -P "$L/$paso.py" || exit 1
done
python3 "$L/cortar.py"
python3 "$L/inspeccionar.py"
./lab verificar
```

Las salidas se escriben en `storyboard/aspecto/privado/tiempo`. Preservar aparte cualquier versión anterior antes de repetir con los mismos nombres.
