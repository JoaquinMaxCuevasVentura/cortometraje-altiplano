---
codigo: '2026-12-13'
tipo: bitácora
titulo: Los prompts para el pastel y los cuadros de entre medio
fecha: '2026-12-13'
estado: cerrada
---
`2026 · Cortometraje Altiplano · Bitácora · 2026-12-13`

# Los prompts para el pastel y los cuadros de entre medio

## A · El encargo

El autor mandó cuatro de sus pasteles al óleo «para que veas características y el estilo». Pidió esto: para cada imagen del storyboard, generar con GPT el posible resultado en pastel. La imagen del storyboard es la entrada, y cada prompt va en inglés, optimizado y en un solo párrafo. Después agregó: «incluye las imagen de entre medio dónde se cambian poses o formas».

## B · Lo que se hizo

1. **`storyboard/prompts_pastel.md`** reúne treinta prompts, en el orden del corto:
   - los catorce inicios;
   - catorce intermedios;
   - dos variantes que usan la imagen del inicio, porque el maniquí no puede mostrar el cambio: la familia diminuta en el horizonte de E04 y las cabezas que giran en E06.

   Cada prompt empieza por lo que no debe cambiar, el encuadre, la altura, la lente y las masas. Después dice qué es cada forma gris, la luz, la técnica de la toma (campo «pastel» del libro técnico), el estilo de los pasteles del autor y lo que no debe aparecer.
2. **`storyboard/intermedios.py`** renderiza en Blender los cuadros de entre medio. Usa los decorados de `escenas.py` y los movimientos de `animatic.py`, y solo agrega lo que pide el guion. Cada cuadro se llama como su toma y el segundo en que pasa, según `montaje.json`:
   - E01_t34, la manta apartada y la mano en el vientre;
   - E02_t27, el tokoro contra la piedra;
   - E03_t11, la harina; E03_t45, la puerta abierta; E03_t69, de espaldas a la puerta, con la mecha que se inclina;
   - E05_t5, el cura que cruza la plaza;
   - E07_t60, el brazo que aprieta al que se duerme;
   - E08_t8, el cura adentro; E08_t24, el bonete en las manos; E08_t52, el paso.

   También rehace los cuatro cuadros fijos del animatic (E02b, E03a, E05b y E07b), ahora con líneas y dentro de git. Salen en `storyboard/intermedios/`, en valores y en líneas, como los inicios.
3. **`animatic.py`** ya no renderiza cuando se lo importa.

## C · Lo que se encontró y se decidió

- **En la chujlla, entre el brasero y la harina no cabe una figura.** En la primera prueba, la mujer de E03 quedaba parada sobre el brasero. Ahora se arrodilla y se para junto al vano, sin pisar la harina. Si pisara la harina, sus huellas competirían con las del perro (E13b).
- **La puerta de E03_t45 abre hacia afuera, para no barrer la harina.** Hacia dónde abrían las puertas de las chujllas está por documentar.
- **El cuadro de inicio de E03 ya muestra la harina tendida.** En el guion, la mujer la tiende en el segundo 11, así que el inicio corresponde a «Se acuesta. Mira la puerta». El animatic lo muestra desde el segundo 0: queda anotado para cuando se rehaga el montaje.
- **Lo que falta documentar no se inventa.** La ropa de 1920 sigue sin fuente (D-010, F 3). Los prompts piden figuras sin cara y con ropa sin detalle, salvo la sotana y el bonete del cura. El tokoro es «un objeto pequeño y oscuro», porque su forma no se conoce. Ningún prompt muestra al ente (D-009, C).
- **Lo que GPT genere es exploración, como en el artículo (D-006, B).** No es el pastel del autor ni se publica como tal.

## D · Dudas

- **¿Son los mismos pasteles de D-006, B?** El autor dice que los cuatro son pasteles suyos. Uno trae un teléfono, como una de las tres imágenes del 9 de diciembre. Si son las mismas, se cierra la duda de D-006, B, pero lo confirma el autor. Mientras tanto, no se suben al repositorio, que es público: el estilo se describe con palabras.
- **La lectura del estilo es del laboratorio:** fundido, caras borradas, luz que sale de las masas claras, la paleta, la cera y el papel. La corrige el autor.

## E · Lo que queda

- El autor genera las imágenes y elige cuáles sirven como guía.
- Si quiere, los intermedios entran también en el animatic: es editar `montaje.json` y volver a correr `montaje.py`.
