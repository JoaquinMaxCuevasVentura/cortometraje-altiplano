---
codigo: ASPECTO
tipo: storyboard
titulo: Cómo cambia el plano al pasar de la luz al pastel
fecha: '2026-12-15'
estado: A elegida por el autor en E01, E02 y E08. B y C descartadas.
dificultad: Distinguir lo que resuelve la luz de lo que resuelve la materia.
decision: Mantener las correcciones de cámara y luz. Descartar las de color y el pastel al óleo procedural.
refutacion: Si se nota la máquina junto al pastel del mismo plano, Blender se queda en el storyboard.
---
`2026 · Cortometraje Altiplano · Storyboard · Aspecto / Resultado`

# Cuentan · Cámara y luz

**Decisión del autor.** Se conserva A en E01, E02 y E08. Se descartan la corrección de color y el pastel al óleo procedural. La textura analógica formaba parte de B y queda fuera de la salida elegida. Se mantienen los materiales, el color propio de las fuentes y la exposición de A.

| Toma | A · Elegida | B · Color y textura analógica · Descartada | C · Pastel procedural · Descartada |
|---|---|---|---|
| E01 | [Amanecer](render/E01_A_luz.png) | [Gris azulado y siena](render/E01_B_color.png) | [Fundido y veladura](render/E01_C_pastel.png) |
| E02 | [Sol en la laja](render/E02_A_luz.png) | [Óxido, sombra y crema](render/E02_B_color.png) | [Frotado y empaste](render/E02_C_pastel.png) |
| E08 | [Vela, antorchas y luna](render/E08_A_luz.png) | [Cobalto y ocre](render/E08_B_color.png) | [Esgrafiado](render/E08_C_pastel.png) |

[Visor local](comparar.html) · [Paleta y parámetros](parametros.json) · [Fuentes y localizadores F1–F7](fuentes.md) · [Protocolo previo](protocolo.md)

Son los tres inicios. En E08 corresponde a la aparición del cura con el bonete, segundo 14 de la escena en los [prompts](../prompts_pastel.md). El ente permanece fuera de campo. No hay cortes nuevos. Se lee la geometría de `b550823` con `tomas.construir()` en memoria. Siguen intactos el libro, las escenas, los pares de P-006 y su evaluación. La decisión se aplica a estos tres inicios.

## Generar la versión elegida

Desde la raíz, con Blender 4.5 LTS, estas órdenes guardan los tres editables, verifican la selección y vuelven a renderizar solo A en `privado/camara/`. Los originales de `render/` se conservan. Para obtener únicamente los editables bastan las dos primeras órdenes de Blender.

```bash
D=storyboard/aspecto
blender -b --factory-startup --python-exit-code 1 -P "$D/aspecto.py" -- --fase escena --guardar "$D/privado/camara-luz/blender"
blender -b --factory-startup --python-exit-code 1 -P "$D/verificar.py" -- --editables "$D/privado/camara-luz/blender"
blender -b --factory-startup --python-exit-code 1 -P "$D/aspecto.py"
```

En los editables se comprobó que la composición está desactivada y que no se generan mapas ni pases de pastel. La salida directa de Cycles evita el EXR intermedio de la prueba inicial. Puede haber diferencias de redondeo respecto a los PNG elegidos. Las secciones C a F conservan el historial de la prueba.

## A · Cambios de cámara

Coordenadas en metros, en orden x / y / z. Para cada toma, la primera fila reproduce [el libro](../../libro/datos/storyboard.json). Las cifras **de ensayo** son decisiones propias. Las referencias F1–F4 documentan criterios de encuadre. No aportan alturas de trípode para estos escenarios. Sensor horizontal de 36 mm y píxel cuadrado. Los tres estados de cada toma usan el mismo negativo.

| Toma | Lente | Altura | Posición | Mira |
|---|---:|---:|---|---|
| E01 · libro | 22 mm | 0,55 | 1,30 / −1,00 / 0,55 | −0,60 / 0,80 / 0,25 |
| E01 · ensayo | 28 mm | 0,49 | 1,31 / −1,01 / 0,49 | −0,62 / 0,80 / 0,24 |
| E02 · libro | 22 mm | 0,65 | −1,55 / −1,25 / 0,65 | 0,10 / 0,35 / 0,55 |
| E02 · ensayo | 28 mm | 0,64 | −1,62 / −1,27 / 0,64 | 0,08 / 0,31 / 0,58 |
| E08 · libro | 30 mm | 2,00 | 9,50 / −4,50 / 2,00 | 9,50 / 8,00 / 2,00 |
| E08 · ensayo | 32 mm | 1,86 | 9,50 / −4,95 / 1,86 | 9,50 / 8,00 / 1,89 |

En E08 la altura se mide sobre el terreno en cada extremo. En la escena nueva las cotas mundiales son 1,7042 m y 1,8045 m, respectivamente. La cámara de E01 tiene una rima prevista en E11. Si se elige el nuevo rincón habrá que trasladarlo a E11. Aquí no se tocó esa toma.

| Dificultad | Cambio y decisión que permite | Qué lo refutaría |
|---|---|---|
| E01 · El primer término abre mucho suelo. | Bajo 6 cm y cierro el ángulo de campo. Los pequeños desplazamientos de origen y mira permiten probar si se pasa del brasero al pómulo sin recorrer el techo. F1. | Si una piedra tapa la mano o se confunden ceniza y cama, volver al rincón del libro. |
| E02 · Dos cuerpos separados dejan escapar la mirada por la puerta. | Repito los 28 mm, retrocedo un poco hacia la esquina, bajo 1 cm y levanto la mira 3 cm. Permite decidir si la espalda forma el borde del plano y el segundo rostro permanece dentro del cuarto. F1 y F2. | Si se pierde la trenza contra el marco o resulta imposible ver el objeto contra la laja, abrir el plano. |
| E08 · Mirar demasiado por encima de la gente resta peso al umbral. | Bajo 14 cm, atraso 45 cm y paso a 32 mm sin perder el eje. La mira baja 11 cm. Se puede juzgar si el espectador queda detrás de los hombros y aún ve ambas laderas. F1 y F4. | Si un sombrero corta el bonete, se pierde el suelo del umbral o desaparecen las hogueras, subir o abrir. |

## B · De dónde viene la luz

Cada valor es una **impresión de iluminación** ajustada a Blender. Expreso la temperatura aparente con el color lineal de la fuente, en orden rojo / verde / azul. Un color de lámpara en Cycles no da una medida fiable en kelvin de una película. El cielo solo lo ven los rayos de cámara. Los perfiles lejanos y las estrellas son fondo y quedan excluidos de los rebotes. El volumen de polvo dispersa la luz recibida.

| Dificultad | Fuente y decisión | Qué la refutaría |
|---|---|---|
| E01 · El suelo competía con la mujer. | El libro indica 260 W. Pruebo 220 W desde un rectángulo exterior de 1,18 × 1,76 m orientado hacia la cama. Azul frío 0,32 / 0,58 / 1,00. Exposición +1,22 pasos. Permite probar la caída de la única puerta sobre la mejilla. El brasero está apagado como en el guion. F1. | Si la ceniza parece arder o la sombra de la herramienta apunta hacia la puerta, revisar el origen. |
| E02 · El rebote artificial separaba el suelo del sol. | Conservo el sol del este a 6 W/m², 0,62° y color 1 / 0,81 / 0,59. Giro el rayo hacia la mitad de la laja. El cielo del mismo vano se calcula con un área exterior de 192 W, 0,54 / 0,76 / 1. Eliminé en memoria la luz interior de 5,5 W. El suelo devuelve luz por rebote. Exposición +1,69. Permite reservar el salto de luz a la pared para más tarde. F1 y F4. | Si hay dos sombras duras, la puerta borra el rostro del fondo o se adelanta el salto de tiempo, corregir la incidencia. |
| E08 · Con relleno frontal el grupo pierde profundidad. | Seis antorchas de 35 W al inicio, 1 / 0,32 / 0,071, y una vela de 54 W, 1 / 0,54 / 0,22, con mecha y soporte detrás del cura. Las hogueras distantes son emisivas. La luna direccional da 0,26 W/m², 0,42° y 0,34 / 0,51 / 1. Exposición +2,27. Permite distinguir luz sobre las espaldas y contraluz de la puerta. F2–F4. | Si el cura parece iluminado desde la cámara o el fuego de una tea se lee como una lámpara independiente, revisar esa fuente. |

## C · Corrección de color descartada

Las familias de color vienen de [«El estilo»](../prompts_pastel.md#el-estilo-leído-en-los-cuatro-pasteles). Los códigos sRGB de [parametros.json](parametros.json) son una propuesta mía. No se muestrearon las obras del autor. El compositor convierte los valores a luz lineal y ajusta la tinta según la luminosidad de cada zona. AgX y contraste medio alto son comunes a los tres estados. Las referencias de negativos y filtros se detallan en [fuentes.md](fuentes.md). Ningún ajuste pretende reproducir una emulsión medida.

| Dificultad | Decisión que se prueba en B | Qué la refutaría |
|---|---|---|
| E01 · El frío puede volver gris todo el cuarto. | Sombra natural, gris azulado y celeste polvoso. El cuerpo conserva siena y la piel recibe crema. Permite juzgar si el frío deja algo vivo bajo la manta. F5 y F7. | Si las piedras parecen húmedas o la mejilla toma el mismo azul del muro, reducir la mezcla. |
| E02 · Un solo baño cálido confunde pared, ropa y piel. | Puse siena en los medios, óxido en la lana y crema en las altas luces. La máscara de piel reduce la mezcla. Permite conservar el rojo concentrado en ella. F5–F7. | Si se lee primero una cara roja o el vano parece arder, bajar el óxido o el halo. |
| E08 · El azul general enfría las llamas. | Ultramar y cobalto en la noche, ocre hacia las luces. Cuando domina el rojo, disminuye la tinta fría. Permite juzgar el tamaño del círculo de cada fuego. F3, F5 y F6. | Si las antorchas se funden entre sí o las espaldas parecen uniformes azules, revisar por zonas. |
| Grano · Superficies demasiado lisas. | Microvariación de densidad de 0,055 sobre el cuadro. Decide si se sostiene una sombra grande. F2. | Si tapa la trama de la manta o se confunde con el papel, silenciarlo. |
| Halo · Los blancos se cortan de golpe. | Difusión de 0,30 sobre umbrales distintos por toma. Permite suavizar el vano o la tea sin levantar todo el negro. F2 y F7. | Si vela las caras o une dos mechas, subir el umbral. |
| Viñeta · Los extremos distraen. | Caída suave hasta un 44 % en las esquinas. Decide cuánto sostener el centro. F1. | Si se percibe un círculo o se borran los apoyos laterales, reducirla. |
| Inestabilidad · El registro es perfecto. | Dos movimientos de hasta 0,64 píxeles por eje, con interpolación bilineal y margen fijo. Prueba pedida por el autor, **[IMPRESIÓN]**. | Si se nota como movimiento de cámara o vibra la línea del techo, apagarla. La evaluación de ritmo requiere una secuencia. |

## D · Pastel procedural descartado

De Repaux solo pude tomar la idea de trabajar la imagen después del render, deducida del título. [Queda documentado el límite de acceso](fuentes.md#c--lo-que-no-se-pudo-verificar). Aquí se trabaja con dos lugares distintos para el trazo. El shader pega la presión a cada objeto. El compositor deja el papel quieto delante de todo el cuadro.

| Dificultad | Decisión que se prueba en C | Qué la refutaría |
|---|---|---|
| Una capa uniforme hace que suelo y muro parezcan del mismo material. | En [luz.py](luz.py) los nodos de ruido cambian de escala y de eje según la pieza. El pase de material `Cera` entrega veta, relieve y presión. `Zonas` separa cuerpo, piel y piedra o fuego. Permite decidir qué materia sigue el volumen. | Si un pliegue corta el trazo sin cambiarlo o la textura se desliza sobre la ropa al moverse, revisar las coordenadas. |
| Falta resistencia al roce. | [papel.py](papel.py) genera en Blender el diente a varias escalas, las pasadas horizontales del suelo, los arrastres verticales y el surco. [capas.py](capas.py) combina esas señales con la cera. Permite graduar cuánto llega al fondo del papel. | Si se ve una cuadrícula, una repetición o la misma marca en todas las superficies, reducir la regularidad. |
| Un borde de malla revela el modelo. | Probé Kuwahara anisotrópico con tamaño 7, 6 y 5 respectivamente. Se arrastra más el rostro que la mano. El desplazamiento irregular rompe el borde sin dibujar línea. Permite elegir cuánto detalle se entrega al espectador. | Si parece una serie de manchas recortadas, el brazo pierde peso o la puerta muda de sitio, bajar la extensión del fundido. |
| E01 · Queda demasiado dibujada la unión del hombro y la cabeza. | Segundo fundido lateral sobre el cuerpo. Una veladura fina de violeta sobre siena cae en la manta, cerca del costado. Se puede juzgar si se presiente el dolor con la piel todavía cubierta. | Si ya parece verse el cardenal, quitar la veladura. Su revelación corresponde al segundo 34. |
| E02 · Laja y ropa necesitan una huella distinta. | En la piedra se frota el relieve. En la lana la diferencia entre dos lados de una cresta da el empaste. Las caras se protegen. La reserva queda a cero al inicio, disponible para el tiempo perdido. Permite sostener dos texturas en un mismo plano. | Si la piedra se funde con las rodillas o se pierde el pequeño objeto, reducir el fundido. Si la ropa se vuelve una estría mecánica, bajar el empaste. |
| El raspado parece una raya encima. | Dejo entrever verde azulado bajo las tierras y ocre bajo la noche. En E08 el pase de fuego ubica una capa negra. La incisión abre pasos verticales hasta la luz guardada debajo. Permite evaluar un esgrafiado sobre el foco real. | Si se ven agujeros negros aislados en vez de una incisión o aparecen cortes lejos de la mecha, rehacer esa máscara. |

## E · Observaciones de la prueba original

- **E01.** Se distinguen el hogar frío, la mano apoyada y el peso bajo la manta. El fundido borra buena parte de la cara. El bloque de la almohada sigue siendo muy rectangular.
- **E02.** El haz llega a la laja. La abertura deja ver el exterior. En C la trenza resiste mejor que los dedos. Hay que mirar el objeto pequeño a tamaño de plano antes de aceptar ese fundido.
- **E08.** La puerta conserva su eje y el cura se separa de los hombros. Se ven dos hogueras lejanas. El azul sobrevive a la penumbra. En algunas llamas quedan puntos oscuros muy pequeños. El raspado es más convincente de lejos que en ampliación.
- **Correcciones.** En las primeras vistas el cielo carecía de pase de material y aparecían rayas negras. Ahora recibe una base neutra. Separé la piel del óxido, corregí el sol de E02 y descarté un aumento de tamaño producido por la transformación analógica. El primer desplazamiento redondeaba a cero. Ahora el control de apagado detecta el cambio en cada toma.

**D-008, D 4.** La decisión del autor cierra esta selección. No se realizó la comparación con el pastel físico. El visor conserva esa función en el archivo de la prueba original. El descarte de C se refiere al procedimiento digital.

## F · Archivo de la prueba original

Blender **4.5.18 LTS**, sin interfaz, Cycles en CPU con dos hilos y 16 muestras. En Cloud no se expuso una GPU. Se conservan los controles de dispositivo de P-006. Rigify y NumPy vienen con esta distribución. [Instalación comprobada](../../pruebas/P-006_codex_3d/codex/INFORME.md#f--reproducción). No se añaden dependencias. Las órdenes siguientes parten de la raíz de la rama `codex/aspecto`. Los archivos grandes de trabajo van en `privado/`, excluido de Git.

### F 1 · Repetir la serie histórica A, B y C

```bash
D=storyboard/aspecto
blender -b --factory-startup --python-exit-code 1 -P "$D/aspecto.py" -- --fase luz --cache "$D/privado/negativos"
blender -b --factory-startup --python-exit-code 1 -P "$D/aspecto.py" -- --fase componer --cache "$D/privado/negativos" --guardar "$D/privado/blender"
blender -b --factory-startup --python-exit-code 1 -P "$D/verificar.py" -- --archivo --editables "$D/privado/blender" --cache "$D/privado/negativos"
./lab verificar
```

La primera orden guarda los tres EXR multicapa de 16 bits. La segunda escribe los nueve PNG y arma archivos editables que contienen la escena, los materiales y las texturas generadas. Los `.blend` usan los pases vivos de Cycles y pueden abrirse sin los EXR. Se usó almacenamiento temporal para los negativos de esta ejecución. Si cambia la luz, la cámara o el shader, repetir ambas fases. Si solo se toca el color o la materia de composición, basta la segunda. No mezclar cachés de dos puestas.

### F 2 · Variaciones

Para una pasada directa se puede omitir el negativo intermedio. Puede haber diferencias de redondeo con el EXR. La primera orden de abajo prueba las tres tomas a tamaño pequeño. La segunda apaga dos grupos en E08, conservando la luz calculada en F 1. Usar otra salida para las variaciones.

```bash
D=storyboard/aspecto
blender -b --factory-startup --python-exit-code 1 -P "$D/aspecto.py" -- --fase todo --ancho 320 --muestras 3 --salida "$D/privado/previa"
blender -b --factory-startup --python-exit-code 1 -P "$D/aspecto.py" -- --fase componer --cache "$D/privado/negativos" --tomas E08 --apagar halo,vineta --salida "$D/privado/sin-halo-ni-vineta"
```

Los nombres son `halo`, `vineta`, `inestabilidad` y `grano`. Se pueden combinar sin espacios. Los grupos 02 a 05 del compositor tienen una entrada y una salida. Se silencian individualmente con M. El 01 trata el color y el 06 contiene el pastel de esa toma. Los valores de partida se cambian en [parametros.json](parametros.json) o se pasa otro archivo con `--parametros`. Para ensayar una GPU compatible se puede añadir `--perfil produccion --backend OPTIX --muestras 256` a la fase de luz. No se midió ese perfil.

### F 3 · Comprobaciones

El lote produjo nueve PNG RGB de **1280 × 960**, 4:3, entre 1.269.254 y 2.113.635 bytes. Revisé los nueve. Medí el tiempo de pared por fase, con construcción y escritura. Algunas tomas compartieron CPU. Los tiempos no se deben sumar para predecir una sesión.

| Toma | Luz y EXR | Composición y editable | Diferencia media A/B | Diferencia media B/C |
|---|---:|---:|---:|---:|
| E01 | 224,75 s | 13,35 s | 6,572 | 8,547 |
| E02 | 208,95 s | 13,07 s | 12,048 | 8,390 |
| E08 | 145,84 s | 16,10 s | 13,072 | 5,730 |

[verificar.py](verificar.py) mide la diferencia absoluta media por canal en una escala de 0 a 255. Al reabrir cada editable verificó posición, mira, sensor, lente, número de luces, pases y cuatro mapas empaquetados. Comprobó cinco desplazamientos distintos inferiores a un píxel por eje. Volvió a producir B desde cada negativo, idéntica píxel a píxel, y silenció un grupo cada vez. La tabla cuenta píxeles que cambiaron de 1.228.800. Mide si el mando funciona. El valor artístico queda abierto.

| Toma | Halo | Viñeta | Inestabilidad | Grano |
|---|---:|---:|---:|---:|
| E01 | 113.579 | 1.149.485 | 959.391 | 1.076.280 |
| E02 | 276.878 | 1.142.854 | 951.369 | 1.084.632 |
| E08 | 523.322 | 1.122.805 | 775.455 | 1.036.300 |

También se ejecutó la pasada directa de F 2. El visor se probó en Chromium sin interfaz por HTTP local, con un segundo render propio como sustituto para probar los controles. El navegador administrado de Cloud bloqueó las direcciones `file://`. Si sucede al abrir el visor, desde la raíz ejecutar `python3 -m http.server 4175 --bind 127.0.0.1 --directory storyboard/aspecto` y abrir `http://127.0.0.1:4175/comparar.html`. El navegador no envía la foto al servidor.
