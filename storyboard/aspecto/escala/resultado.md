---
codigo: ASPECTO-ES-R
tipo: storyboard
titulo: Dos puertas bajas en E04
estado: variante aparte para el autor
dificultad: Distinguir una puerta baja del efecto de una casa de juguete.
decision: Comparar la misma familia ante dos puertas y conservar ambos rechazos.
refutacion: Descartar la variante si el sombrero se confunde con el alero, si la figura tapa el cierre o si la casa pierde su perfil bajo.
---
`2026 · Cortometraje Altiplano · Storyboard · ASPECTO-ES-R`

# Dos puertas bajas en E04

[Protocolo](protocolo.md) · [Escena base](../ritmo/actuaciones.py) · [Medición](cotejar.py) · [Montaje](portazos.py)

**Me quedaría con D para los dos portazos.** En el cuadro 217 de A el ala del sombrero se pierde en la paja. En el 361 los dos cuerpos casi tapan la esquina de la casa. En D se ve pared sobre los sombreros y queda espacio para ver la madera cerrar el hueco negro. El segundo cierre llega antes de que la familia se reponga del primero. Conservaría esa diferencia de espera. El montaje del corto sigue en A.

## A · El cotejo

Raúl Botelho Gosálvez, *Altiplano*, 1982 [1945], copia aportada por el autor, hoja y página 30. Al describir tres chujllas junto al patio familiar escribe «Rectangulares y chatas, apenas se alzan dos metros del suelo». Las hojas y páginas 10 y 16 dan el tono de la paja y la silueta baja. Es una novela. El pasaje no separa muro, alero y cumbrera.

Adolph F. Bandelier, [F-009](../../../fuentes/F-009_bandelier_1910_the_islands_of_titicaca_and_koati.md), 1910, [hoja 147, p. 69](https://archive.org/details/islandsoftiticac00banduoft/page/n146/mode/1up), describe habitaciones pequeñas, rectangulares, con techo de paja y una sola puerta. En la [hoja 150, p. 72](https://archive.org/details/islandsoftiticac00banduoft/page/n149/mode/1up) dice «The doors are not only low but even the sill is raised». Distingue las casas de hacienda. Las láminas X, XII y LXXXII (hojas 103, 117 y 667, C-0045 a C-0047) ayudan a leer el perfil de los techos. Las personas aparecen a distintas distancias de las paredes. No usé su estatura para medir.

El cotejo respalda mantener el acceso bajo. No permite fijar medidas para todo el altiplano hacia 1920. Retiro la propuesta de subir a 2,90 m como corrección histórica. **Todas las cotas de diseño son [HIPÓTESIS SIN FUENTE LOCAL].**

## B · Cuánto agranda la perspectiva a la familia

La [casa original](../../escenas.py) tiene un vano de 1,35 m. El terreno sube 8,94 y 8,98 cm desde la base. Quedan 1,26 m libres. Las figuras miden aproximadamente 1,69 y 1,73 m con su ropa. Comparé la altura en pantalla de la segunda figura, del pie al sombrero, con la altura del hueco libre en el centro de cada puerta. Una razón de 1,76 significa que en la imagen la persona se ve un 76 % más alta que el hueco.

| Variante | Muro y cumbrera desde el suelo, sin paja (m) | Ancho × alto libre (m) | Cuadro 217 | Cuadro 361 |
|---|---|---|---:|---:|
| A · Rodaje | 1,41 y 2,11 | 0,70 × 1,26 | 1,76 | 1,79 |
| B · Retroceder la cámara | 1,41 y 2,11 | 0,70 × 1,26 | 1,58 | 1,60 |
| C · Cámara B y casa alta | 2,00 y 2,90 | 0,80 × 1,70 | 1,17 | 1,18 |
| D · Cámara B, puerta baja y familia más cerca del muro | 1,82 y 2,24 | 0,76 × 1,45 | 1,28 | 1,29 |

El libro da 26 mm para el general. Los dos cortes de rechazo del rodaje A ya usan 36 mm. En coordenadas de la casa pasan de (±0,82 / −6,85 / 1,19) a (±1,80 / −10,35 / 1,36) m con 55 mm para recuperar tamaño de fachada. El retroceso reduce el efecto del primer término. B conserva el cruce del sombrero con la paja. En C sobra muro y el acceso permite a casi cualquiera pasar erguido. En D acerqué las figuras 33 y 56 cm al muro y las aparté del eje 13 y 20 cm. Elevé el umbral de tierra 6 cm sobre el piso. El borde del dintel queda a 1,51 m. D combina cambios y no permite atribuir la mejora a uno solo.

## C · Comprobación y reposición

Blender 4.5.18 LTS en CPU, cuatro muestras. Revisé los cuatro momentos de cada variante y el tramo D de 04:06 a 04:17 con su sonido. Se ven los dos cierres y la reacción posterior. Los golpes corresponden a 04:10,5 y 04:14, cuadros locales 325 y 409. FFprobe da 264 cuadros a 24 por segundo y 11 s en ambas pistas. El programa comprueba los giros de las puertas y el apoyo de cada raíz en el terreno. No mide cada suela. Es una copia de trabajo.

Desde la raíz, con los editables y el MP4 privados de la [prueba de ritmo](../ritmo/resultado.md), Blender 4.5, Python 3, FFmpeg y FFprobe disponibles en el entorno.

```sh
L=storyboard/aspecto/escala
P=storyboard/aspecto/privado
D="$P/revision-escala"
mkdir -p "$D"
tar -xJf "$P/ritmo/Escenas-Blender.tar.xz" -C "$D" E04/E04.blend E04/reloj.json
blender -b -t 3 -noaudio --factory-startup --python-exit-code 1 -P "$L/cotejar.py" -- "$D/E04/E04.blend" "$D/fijas" --ancho 400 --muestras 4
blender -b -t 3 -noaudio --factory-startup --python-exit-code 1 -P "$L/cotejar.py" -- "$D/E04/E04.blend" "$D/mov" --ancho 384 --muestras 4 --variantes D --secuencia
python3 "$L/portazos.py" "$D/E04/reloj.json" "$D/mov" "$P/ritmo/Lakani-phaxi.mp4"
```

Añadir `--guardar` a la última llamada a Blender para trabajar sobre otra copia del editable. Las imágenes, el video y los libros quedan fuera de Git.
