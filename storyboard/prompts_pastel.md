---
codigo: PROMPTS
tipo: storyboard
titulo: 'Cada toma, en pastel al óleo: los prompts'
fecha: '2026-12-13'
estado: propuesta
---
`2026 · Cortometraje Altiplano · Storyboard · Prompts para el pastel`

# Cada toma, en pastel al óleo: los prompts

El 13 de diciembre de 2026 el autor mandó cuatro de sus pasteles al óleo para mostrar «características y el estilo». Pidió esto: para cada imagen del storyboard, un prompt en inglés, optimizado y en un solo párrafo, para que GPT genere el posible resultado en pastel al óleo. La imagen de entrada es la del storyboard. Después pidió incluir también «las imágenes de entre medio», donde cambian las poses o las formas.

Hay treinta prompts, en el orden del corto:

| Imágenes | Qué son | Dónde están |
|---|---|---|
| 14 inicios | El primer cuadro de cada toma del libro técnico (E01 a E13b) | `storyboard/inicios/` |
| 14 intermedios | Lo que cambia dentro de una toma: una pose, una puerta, la cámara que se acercó | `storyboard/intermedios/`, hechos con `intermedios.py` |
| 2 variantes | Cambios que el maniquí no puede mostrar: una familia diminuta en el horizonte (E04) y las cabezas que giran (E06) | Usan la imagen del inicio; el cambio lo pide el prompt |

**El nombre de un intermedio dice cuándo pasa.** El número que sigue a la «t» es el segundo de la toma, el de `montaje.json`: `E02_t27` es la toma E02 en el segundo 27. Los cuatro cuadros fijos que ya tenía el animatic conservan su nombre (E02b, E03a, E05b, E07b).

Cada párrafo funciona solo: se copia entero y se pega.

## Lo que son y lo que no

- **Son exploración.** Las imágenes que salgan de GPT muestran un resultado posible. No son el pastel del autor ni se publican como tal: quedan como exploración, como en el artículo (D-006, B). La textura la ponen los pasteles del autor (D-008, C).
- **Los cuatro pasteles del autor no se suben al repositorio,** que es público. Aquí se describen con palabras.
- **No inventan lo que falta documentar.**
  - La ropa de 1920 todavía no tiene fuente (D-010, F 3). Por eso los prompts piden figuras sin cara y con ropa sin detalle, como en los pasteles del autor. Hay dos excepciones: la sotana y el bonete del cura, que están en el libro técnico.
  - Tampoco se conoce la forma del tokoro (P-004): el prompt pide un objeto pequeño y oscuro en la mano.
  - Ningún prompt muestra al ente (D-009, C).
- **La técnica de cada toma es la del libro técnico** (campo «pastel» de `libro/datos/storyboard.json`). Los intermedios usan la de su toma. Los cuatro cuadros fijos no tenían técnica: la suya es una propuesta, y así se indica en su ficha.

## Cómo usarlos

1. **La imagen de entrada** es la que nombra cada prompt (`EXX_valores.png`). Las treinta van juntas en un zip, numeradas en el orden de los prompts: `01_E01.png`, `02_E01_t34.png`…
2. **Copia los prompts desde este archivo `.md`,** no desde el PDF: el PDF corta palabras con guiones.
3. **En ChatGPT,** adjunta primero la imagen del storyboard. Después, si quieres, uno o dos de tus pasteles: el prompt pide copiar su técnica y su paleta, no lo que muestran. Pega el párrafo.
4. **El formato es 4:3,** como el corto (1.33:1). Si la herramienta no lo ofrece, pide una imagen horizontal y recorta a 4:3.
5. **Si cambia el encuadre,** vuelve a pedirlo con «keep exactly the same composition as the first image». Otra opción es usar como entrada `EXX_lineas.png`, que da el encuadre sin el aspecto 3D.
6. **Para que los cuadros de una misma toma se parezcan,** genera primero el inicio. Después adjunta ese resultado como referencia de estilo de sus intermedios, en lugar de tus pasteles.
7. **Si sale demasiado limpio o digital,** agrega al final: «more smudged, more paper grain, rougher wax, less detail».

## El estilo, leído en los cuatro pasteles

Es la lectura del laboratorio. El autor la corrige.

- **Fundido.** Las formas se arrastran con el dedo y se deshacen en el fondo. No hay contorno.
- **Las caras se borran.** Las figuras son manchas oscuras sin rasgos, como la figura de capa en el nocturno o la cara blanqueada de la figura con el teléfono.
- **La luz sale de las masas claras.** Las casas blancas del nocturno brillan con un borde naranja contra el azul de la noche.
- **La paleta:**
  - azul ultramar y cobalto para la noche;
  - celeste polvoso y gris azulado para el cielo de día;
  - siena tostada, óxido, sombra natural y ocre para la tierra y el adobe;
  - crema para la luz;
  - algún verde azulado.
- **La materia:**
  - cera visible y grano del papel;
  - raspados que dejan ver la capa de abajo;
  - chorreados verticales;
  - trazos horizontales en el suelo.
- **El encuadre.** Grandes zonas calmas de cielo o de muro. En la imagen del tobogán, bandas oscuras verticales en los bordes, como el vano de una puerta.
- **El tono.** Quieto, melancólico, como un recuerdo que se deshace.

## Los prompts

### E01 · Chujlla de la mujer, amanecer · inicio

Entrada: `inicios/E01_valores.png`. Técnica: fundido con el dedo en el cuerpo dormido y veladura con solvente para el cardenal.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the low corner viewpoint, the wide 22 mm perspective, and the position, size and silhouette of every shape and shadow. It is the inside of a small one-door hut on the Andean altiplano in 1920, at dawn: stone and adobe walls blackened by soot, dark roof beams under a straw roof, a farming tool hanging from a beam, a narrow shelf on the left wall. On a low adobe sleeping platform, barely one brick high, a woman sleeps under a heavy blanket (the long rounded shape, with the sphere as her head); the ring of stones in the foreground is a cold, unlit brazier. Cold blue-grey dawn light comes from a doorway behind the camera and pools on the earthen floor; everything else sinks into brown-black shadow. Blend her sleeping body with the finger until it almost dissolves into the blanket, and let one small violet-and-sienna solvent wash bleed near her right side, like a bruise. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, forms emerging from haze, the face wiped away, visible paper grain, scraped passages and vertical drag marks. Palette: soot umber, ochre clay, cold slate blue. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E01 · segundo 34 · la mano en el vientre, el cardenal

Entrada: `intermedios/E01_t34_valores.png`. «Se lleva la mano al vientre. Aparta la manta. En la piel, un cardenal que ayer no estaba. Lo mira.» La cámara va a mitad del acercamiento.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the low corner viewpoint, the wide 22 mm perspective, slightly closer than the opening frame, and the position, size and silhouette of every shape and shadow. Inside the same soot-blackened one-door hut on the Andean altiplano in 1920, at a cold dawn: the woman lies on the low adobe sleeping platform; she has pushed the heavy blanket down to her legs (the rolled edge across her body) and rests one hand on her belly. On the skin of her right side, just above her hand, there is a bruise that was not there yesterday. Blend her body with the finger, soft and heavy with sleep; make the bruise with a small solvent glaze of violet and burnt sienna that bleeds into the skin tone, the only saturated note in the picture. Cold blue-grey dawn light comes from a doorway behind the camera; the ring of brazier stones in the foreground is cold; the rest sinks into brown-black shadow. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, the face wiped away, visible paper grain, scraped passages. Palette: soot umber, ochre clay, cold slate blue, one violet-sienna bruise. No text, no signature, no wound, no blood, no extra people or objects, no creature, no photographic or 3D-render look.

### E02 · Casa del curandero, día · inicio

Entrada: `inicios/E02_valores.png`. Técnica: frotado para la piedra, empaste en las figuras y reserva para el tiempo perdido.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the grazing viewpoint at the eye level of someone seated on the floor, the wide 22 mm perspective, and the position, size and silhouette of every shape and shadow. Inside a bare adobe house on the Andean altiplano in 1920: in the foreground, a woman seated on the floor seen from behind (the large cone with a sphere head); facing her, further back, an old healer seated on the floor (the smaller figure); between them, a flat stone on the ground. On the right, an open door in the east wall lets in a hard morning sun that cuts the floor in two. Build both figures with thick impasto, faceless and wrapped in dark, undefined cloth; give the flat stone a rubbed, grainy texture; leave the patch of sunlight on the floor as bare, untouched paper, an empty white that reads as lost time. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, faces wiped away, visible paper grain, scraped passages. Palette: blinding cream-white sun, warm ochre and sienna adobe, deep umber shadow. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E02 · segundo 27 · el tokoro contra la piedra

Entrada: `intermedios/E02_t27_valores.png`. «Toma el tokoro y lo frota contra la piedra.»

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the grazing viewpoint at the eye level of someone seated on the floor, the wide 22 mm perspective, and the position, size and silhouette of every shape and shadow. Inside the same bare adobe house on the Andean altiplano in 1920: the old healer has leaned forward over the flat stone and, with one outstretched arm, rubs a small dark object, the tokoro, against its surface; the woman, seated in the foreground with her back to us, watches him. The hard sun from the east door on the right still cuts the floor in two. Build the two faceless figures, wrapped in dark undefined cloth, with thick impasto; give the stone a rubbed, grainy texture, as if the rubbing happened in the pastel itself; leave the patch of sunlight as bare paper. Do not give the tokoro a specific shape. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, faces wiped away, visible paper grain, scraped passages. Palette: cream-white sun, warm ochre and sienna adobe, deep umber shadow. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E02b · Casa del curandero, la luz en la pared

Entrada: `intermedios/E02b_valores.png`. Técnica, propuesta: la misma de E02. La reserva pasa del suelo a la pared.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the grazing viewpoint at the eye level of someone seated on the floor, the wide 22 mm perspective, and the position, size and silhouette of every shape and shadow. The same adobe house on the Andean altiplano in 1920, some unknown time later: the woman seated in the foreground seen from behind, the old healer facing her, the flat stone between them, the open door on the right. The sun is no longer on the floor: it has climbed onto the wall, a slanted patch of light left as bare, untouched paper. The room is dimmer and warmer, as if an afternoon passed without anyone noticing. Thick impasto for the two faceless figures in dark, undefined cloth; a rubbed, grainy texture for the stone. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, faces wiped away, visible paper grain, scraped passages. Palette: pale cream light on the wall, sienna and ochre adobe, deepening umber shadows. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E03 · segundo 11 · la harina en el umbral

Entrada: `intermedios/E03_t11_valores.png`. «La mujer esparce harina de quinua en el umbral, pareja, como quien tiende un mantel.» En el modelo, entre el brasero y la harina no cabe una figura: se arrodilla a un lado del vano.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the viewpoint from slightly above, the 24 mm perspective, and the position, size and silhouette of every shape and shadow. Inside a soot-blackened one-door hut on the Andean altiplano in 1920, at night: the woman kneels on the earthen floor beside the closed wooden door and, with one arm stretched out, spreads a handful of pale quinoa flour across the threshold, evenly, like someone laying a tablecloth; half of the threshold is already white, half is still bare earth. A tallow wick burns with a tiny flame on the shelf at the right; in the foreground, the embers of a stone brazier glow red and light her from below. Lay the whole picture in a heavy layer of near-black brown and scrape the light out of it with sgraffito: the wick's small halo, the embers, the pale flour. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, the figure faceless in dark undefined cloth, visible paper grain, vertical drag marks. Palette: soot black and umber, amber wick light, ember red, cream flour. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E03 · Chujlla de la mujer, noche · inicio

Entrada: `inicios/E03_valores.png`. Técnica: esgrafiado para sacar la luz de la mecha de la masa oscura. En el guion, este cuadro va después de la harina: «Se acuesta. Mira la puerta».

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the over-the-shoulder viewpoint from slightly above, the 24 mm perspective, and the position, size and silhouette of every shape and shadow. Inside a soot-blackened one-door hut on the Andean altiplano in 1920, at night: in the left foreground, the dark rounded head and shoulder of a woman on her low bed, seen from behind; she watches the closed wooden door in the back wall, where a pale, even strip of quinoa flour has been spread across the threshold. A tallow wick burns with a tiny flame on a shelf at the upper right; at the bottom, the embers of a stone brazier glow red. Lay the whole picture in a heavy layer of near-black brown and scrape the light out of it with sgraffito: the wick's small halo, the red embers, the faint glow on the flour, all revealed by scratching through the dark. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, the figure faceless, visible paper grain, vertical drag marks. Palette: soot black and umber, amber wick light, ember red, a cream line of flour. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E03 · segundo 45 · abre la puerta

Entrada: `intermedios/E03_t45_valores.png`. «Ella se levanta. Abre.» La puerta abre hacia afuera, para no barrer la harina; hacia dónde abrían las puertas de las chujllas está por documentar.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the viewpoint from slightly above, the 24 mm perspective, and the position, size and silhouette of every shape and shadow. Inside a soot-blackened one-door hut on the Andean altiplano in 1920, at night: the woman has got up and opened the door; she stands beside the doorway, faceless, in dark undefined cloth. The wooden door has swung outward, and through the opening the empty plain glows silver under the moon. A cold blue moonlight slips in across the white strip of quinoa flour on the threshold; inside, the tallow wick on the shelf at the right and the embers of the brazier in the foreground still burn warm. Scrape the warm lights out of the dark with sgraffito; lay the moonlight in the doorway as a thin, cold glaze, so two temperatures of light meet on the flour. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, visible paper grain, vertical drag marks. Palette: soot black and umber, amber and ember red inside, silver-blue moonlight outside. No text, no signature, no one outside, no extra people, no creature, no photographic or 3D-render look.

### E03a · Afuera de la chujlla, nadie

Entrada: `intermedios/E03a_valores.png`. Técnica, propuesta: veladura para la luna sobre la pampa; las jambas, como bandas oscuras.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the viewpoint from just inside a doorway, the wide 20 mm perspective, and the position, size and silhouette of every shape and shadow. Looking out through the open door of a hut on the Andean altiplano in 1920, at night: the two dark jambs and the lintel frame the view as heavy vertical bands; beyond them, the open plain, silvered by the moon, and an empty path. Nobody is there. Glaze the moonlight thinly over the plain, almost transparent, so the paper glows through; keep the door frame thick, dark and close. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, dark vertical bands at the edges of the frame, horizontal strokes across the ground, visible paper grain, vertical drag marks. Palette: ultramarine and cobalt night, silver-blue plain, black-brown door frame. No text, no signature, no people, no animals, no creature, no photographic or 3D-render look.

### E03 · segundo 69 · de espaldas a la puerta; la mecha se inclina

Entrada: `intermedios/E03_t69_valores.png`. «Ella cierra. Se queda de espaldas a la puerta.» y «La mecha de sebo se inclina, como si alguien hubiera pasado cerca.»

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the viewpoint from slightly above, the 24 mm perspective, and the position, size and silhouette of every shape and shadow. Inside a soot-blackened one-door hut on the Andean altiplano in 1920, at night: the woman has closed the door and stands beside it with her back to it, facing into the room, faceless, in dark undefined cloth; the flour lies untouched on the threshold. On the shelf at the right, the small flame of the tallow wick leans sideways, as if someone had just passed close to it, though nobody is there. In the foreground, the embers of the brazier glow red. Lay the picture in heavy near-black brown and scrape the light out with sgraffito: the bent flame and its tilted halo, the embers, the pale flour. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, visible paper grain, vertical drag marks. Palette: soot black and umber, amber wick light, ember red, cream flour. No text, no signature, no extra people, no ghost, no creature, no motion lines, no photographic or 3D-render look.

### E04 · Las sementeras del pueblo, día · inicio

Entrada: `inicios/E04_valores.png`. Técnica: reserva para el cielo e incisión con punzón para las grietas.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the viewpoint almost at ground level, the slight upward angle with the horizon in the lower third, the 26 mm perspective, and the position and size of every shape. Dry farm fields on the Andean altiplano at 3,800 m in 1920, in a drought: the earth is cracked into plates that run to the horizon; on the horizon, a small village of low huts and a church tower; above, an enormous, empty sky under a high mid-morning sun. Leave most of the sky as bare, untouched paper, only touched at the edges with a pale chalky blue; draw every crack in the ground as a fine line incised with a stylus into the wax, so the cracks read as cuts. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, horizontal strokes across the ground, visible paper grain. Palette: pale ochre and dust, sienna in the cracks, chalky cerulean at the top of the sky. No text, no signature, no people, no animals, no creature, no photographic or 3D-render look.

### E04 · segundo 9 · la familia y las puertas (variante)

Entrada: `inicios/E04_valores.png`, la misma del inicio: a esa distancia, el maniquí sería un punto. «Por el camino, una familia con un atado a la espalda. Llega a una puerta. Se cierra.»

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the viewpoint almost at ground level, the slight upward angle with the horizon in the lower third, the 26 mm perspective, and the position and size of every shape. Dry, cracked farm fields on the Andean altiplano at 3,800 m in 1920, in a drought, with a small village of low huts and a church tower on the horizon and an enormous empty sky. Add only this: at the edge of the village, on the horizon line, a few tiny figures walking together, one of them with a bundle on their back, small as specks, stopped in front of the closed door of a hut. Leave most of the sky as bare paper; incise every crack in the ground with a stylus; make the tiny family with a few dark touches of wax, no detail. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, horizontal strokes across the ground, visible paper grain. Palette: pale ochre and dust, sienna cracks, chalky cerulean sky. No text, no signature, no large figures, no animals, no creature, no photographic or 3D-render look.

### E05 · segundo 5 · el cura cruza la plaza

Entrada: `intermedios/E05_t5_valores.png`. Es el principio del paneo: «El cura, recién llegado, cruza la plaza hacia su casa. Un comunario se cruza con él».

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the eye-level viewpoint, the 35 mm perspective, and the position, size and silhouette of every shape and shadow. A village plaza on the Andean altiplano in 1920, mid-morning: the newly arrived priest, in a black cassock, with a pale face, crosses the plaza toward his adobe house and passes right behind a villager who stands in the foreground, faceless, in dark undefined cloth; the two figures almost overlap. Behind them, the priest's house beside the church wall, with a small cross on the roof ridge, its door dark; a bundle of firewood on the threshold; low hills and a pale sky. Side sun, short sharp shadows. Thick impasto for the adobe walls; the cassock as one flat, dense black stain with no folds; the priest's face a chalk-white smear. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, faces wiped away, visible paper grain, horizontal strokes across the ground. Palette: cream and ochre adobe, sienna shadows, dusty cerulean sky, the black of the cassock. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E05 · Casa cural, día · inicio

Entrada: `inicios/E05_valores.png`. Técnica: empaste para el adobe; la sotana como mancha plana. En el animatic, es el final del paneo: el cura llega a su puerta.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the eye-level viewpoint, the 35 mm perspective, and the position, size and silhouette of every shape and shadow. A village plaza on the Andean altiplano in 1920, mid-morning: in the foreground, a villager standing with his back three-quarters to us, faceless, in dark undefined cloth; behind him, the priest's adobe house beside the church wall, with a small cross on the roof ridge; the priest, in a black cassock, stands at his dark open door; a bundle of firewood lies on the threshold. Low hills and a pale sky behind. The sun comes from the side and throws short, sharp shadows. Build the adobe walls with thick impasto in many layers; paint the priest's cassock as one flat, dense black stain with no folds. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, faces wiped away, visible paper grain, horizontal strokes across the ground. Palette: cream and ochre adobe, sienna shadows, dusty cerulean sky, the black of the cassock. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E05b · Casa cural, la leña sola

Entrada: `intermedios/E05b_valores.png`. Técnica, propuesta: la misma de E05, sin el cura.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the eye-level viewpoint, the 35 mm perspective, and the position, size and silhouette of every shape and shadow. The same village plaza on the Andean altiplano in 1920, a moment later: the villager still stands in the foreground with his back to us, faceless; the priest has gone inside; the door of his adobe house is a dark hole, and the bundle of firewood lies alone on the threshold, untouched. A small cross on the roof ridge, low hills and a pale sky behind; side sun, short sharp shadows. Thick impasto for the adobe walls; the doorway as a flat, dense dark stain; the firewood as a few rough sienna strokes. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, faces wiped away, visible paper grain, horizontal strokes across the ground. Palette: cream and ochre adobe, sienna, dusty cerulean sky, near-black doorway. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E06 · La plaza del pueblo, tarde · inicio

Entrada: `inicios/E06_valores.png`. Técnica: empaste para la multitud quieta y esgrafiado para el brillo del frasco.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the viewpoint from just above the heads, the slight downward angle, the 30 mm perspective, and the position, size and silhouette of every shape. A village plaza on the Andean altiplano in 1920, late afternoon: we stand behind a still crowd, seen from behind, faceless, in dark undefined cloth; in the gap of their circle, a ritual specialist raises one arm, holding up a small glass flask; behind him, the church with its bell tower and the plaza. A low sun from the side stretches long shadows across the ground. Build the motionless crowd with thick, heavy impasto, as one mass; scrape a single sharp glint of light out of the flask with sgraffito, the brightest point in the picture. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, faces wiped away, visible paper grain, horizontal strokes across the ground. Palette: low orange-gold light on the walls, long violet-blue shadows, ochre earth, a cold white glint. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E06 · segundo 38 · las cabezas giran (variante)

Entrada: `inicios/E06_valores.png`, la misma del inicio: una cabeza de maniquí que gira no se ve. «Nadie dice nada. Las cabezas giran, despacio, hacia la casa cural.» La casa cural queda a la derecha, fuera de cuadro.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the viewpoint from just above the heads, the slight downward angle, the 30 mm perspective, and the position, size and silhouette of every body. A village plaza on the Andean altiplano in 1920, late afternoon, in silence: the same still crowd seen from behind, faceless, in dark undefined cloth, and the ritual specialist in the gap of their circle with the small glass flask raised; the church with its bell tower behind. Now every head has turned slowly to the right, toward something outside the frame, all at once, like one body; show it only through the tilt of the dark heads and shoulders, never through faces. A low sun from the side stretches long shadows. Thick, heavy impasto for the crowd as one mass; a single sgraffito glint in the flask. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, faces wiped away, visible paper grain. Palette: low orange-gold light, long violet-blue shadows, ochre earth. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E07 · Camino entre piedras, noche · inicio

Entrada: `inicios/E07_valores.png`. Técnica: veladura para la luz de la luna y frotado para las piedras.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the low viewpoint from behind the rocks, the slight downward angle onto the path, the 40 mm perspective, and the position, size and silhouette of every shape and shadow. A path between boulders on the Andean altiplano in 1920, at night: at the bottom of the frame, the dark rounded heads and shoulders of two people hiding behind the rocks, seen from behind; ahead, a pale path between dark boulders; on the path, where it opens, a dog stands still; beyond, a black ridge of hills. A low moon behind the scene backlights everything and throws long shadows toward us. Glaze the moonlight in thin, transparent layers over the path; give the boulders a rubbed, grainy texture. Match the technique of the artist's own oil pastels (the other attached images, if any), especially the blue nocturne: smudged, finger-blended wax with soft dissolving edges and no outlines, figures as faceless silhouettes, visible paper grain. Palette: deep ultramarine and cobalt night, silver-blue path, black boulders. No text, no signature, no extra people or animals, no creature, no photographic or 3D-render look.

### E07 · segundo 60 · uno se duerme, el otro le aprieta el brazo

Entrada: `intermedios/E07_t60_valores.png`. «Una de las personas cierra los ojos. La otra le aprieta el brazo para que no se duerma.»

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the low viewpoint from behind the rocks, the 40 mm perspective, and the position, size and silhouette of every shape and shadow. The same moonlit path between boulders on the Andean altiplano in 1920: at the bottom of the frame, the two people hiding behind the rocks, seen from behind; the one on the left lets their head sink forward, drowsy, eyes closing; the one on the right reaches across and grips the other's arm, hard, to keep them awake; the arm crosses the frame as one dark bar. Further on, on the pale path, the dog still stands. A low moon backlights the scene and throws long shadows toward us. Glaze the moonlight thinly over the path; rub the boulders into a grainy texture; blend the two hiding bodies into one dark mass with the finger, the gripping hand the only sharp shape. Match the technique of the artist's own oil pastels (the other attached images, if any), especially the blue nocturne: smudged, finger-blended wax with soft dissolving edges and no outlines, figures as faceless silhouettes, visible paper grain. Palette: ultramarine and cobalt night, silver-blue path, black boulders. No text, no signature, no extra people or animals, no creature, no photographic or 3D-render look.

### E07b · Camino entre piedras, el cura donde estaba el perro

Entrada: `intermedios/E07b_valores.png`. Técnica, propuesta: la misma de E07.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the low viewpoint from behind the rocks, the 40 mm perspective, and the position, size and silhouette of every shape and shadow. The same moonlit path between boulders on the Andean altiplano in 1920: at the bottom of the frame, the dark heads and shoulders of the two people hiding behind the rocks; on the path, where the dog stood a moment ago, there is now a priest, standing upright in a black cassock, looking toward the rocks; his face is only a pale smear. The dog is gone. A low moon backlights the scene and stretches his long shadow toward us. Glaze the moonlight thinly over the path; rub the boulders into a grainy texture; paint the priest as one flat, dense black stain, with no folds. Match the technique of the artist's own oil pastels (the other attached images, if any), especially the blue nocturne: smudged, finger-blended wax with soft dissolving edges and no outlines, visible paper grain. Palette: ultramarine and cobalt night, silver-blue path, black cassock, a chalk-white face. No text, no signature, no dog, no extra people, no creature, no photographic or 3D-render look.

### E08 · segundo 8 · el cura, adentro

Entrada: `intermedios/E08_t8_valores.png`. «La comunidad llena la plaza, con antorchas. La puerta se abre. Adentro, una vela.» El cura todavía no salió.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the frontal, symmetrical viewpoint from behind the crowd, the 30 mm perspective, and the position, size and silhouette of every shape and shadow. A village plaza on the Andean altiplano in 1920, at night: the whole community stands in a semicircle with their backs to us, faceless, in dark undefined cloth, some holding torches; nobody shouts. In front of them, the priest's adobe house; its door is open, and deep inside, beyond the threshold, the small dark figure of the priest stands behind a single candle, still indoors. On the dark hills behind, bonfires burn. A faint moon. Lay the picture in a heavy black layer and scrape every flame out of it with sgraffito: the torch flames, the bonfires, the candlelit doorway far inside; let the crowd catch only warm rims of that light. Match the technique of the artist's own oil pastels (the other attached images, if any), especially the blue nocturne, where pale walls glow with orange edges: smudged, finger-blended wax with soft dissolving edges and no outlines, visible paper grain. Palette: black and deep ultramarine, orange torchlight, a warm cream doorway. No text, no signature, no extra objects, no creature, no photographic or 3D-render look.

### E08 · Casa cural, noche · inicio

Entrada: `inicios/E08_valores.png`. Técnica: esgrafiado para las llamas sobre fondo negro. En el animatic, es el segundo 14: el cura ya está en el umbral, con el bonete.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the frontal, symmetrical viewpoint from behind the crowd, the 30 mm perspective, and the position, size and silhouette of every shape and shadow. A village plaza on the Andean altiplano in 1920, at night: the whole community stands in a semicircle with their backs to us, faceless, in dark undefined cloth, some holding torches; in front of them, the priest's adobe house, its door open; in the doorway stands the priest in a black cassock and a square priest's cap, a small dark figure cut out against the warm light of a single candle inside. On the dark hills behind, bonfires burn. A faint moon. Lay the picture in a heavy black layer and scrape every flame out of it with sgraffito: the torch flames, the bonfires on the hills, the candlelit doorway; let the crowd catch only warm rims of that light. Match the technique of the artist's own oil pastels (the other attached images, if any), especially the blue nocturne, where pale walls glow with orange edges: smudged, finger-blended wax with soft dissolving edges and no outlines, visible paper grain. Palette: black and deep ultramarine, orange torchlight, a warm cream doorway. No text, no signature, no extra objects, no creature, no photographic or 3D-render look.

### E08 · segundo 24 · el bonete en las manos

Entrada: `intermedios/E08_t24_valores.png`. «Se quita el bonete y lo sostiene con las dos manos.» Ahí empieza a hablar en aymara (D-011, I).

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the frontal, symmetrical viewpoint from behind the crowd, slightly closer than before, the 30 mm perspective, and the position, size and silhouette of every shape and shadow. A village plaza on the Andean altiplano in 1920, at night: the community stands in a semicircle with their backs to us, faceless, in dark undefined cloth, some holding torches; in the open doorway of his adobe house, backlit by a single candle, the priest in a black cassock has taken off his square cap and holds it against his chest with both hands, bareheaded, pleading. On the dark hills behind, bonfires burn. Lay the picture in a heavy black layer and scrape every flame out of it with sgraffito: torches, bonfires, the candlelit doorway around the priest; let the crowd catch only warm rims of light; keep the priest a flat black stain with a pale smear of a face. Match the technique of the artist's own oil pastels (the other attached images, if any), especially the blue nocturne: smudged, finger-blended wax with soft dissolving edges and no outlines, visible paper grain. Palette: black and deep ultramarine, orange torchlight, a warm cream doorway. No text, no signature, no extra objects, no creature, no photographic or 3D-render look.

### E08 · segundo 52 · alguien da un paso

Entrada: `intermedios/E08_t52_valores.png`. «Un silencio largo. Alguien da un paso.» La cámara terminó de acercarse.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the frontal viewpoint, now close behind the crowd, the 30 mm perspective, and the position, size and silhouette of every shape and shadow. A village plaza on the Andean altiplano in 1920, at night, after a long silence: the nearest heads and shoulders of the community fill the bottom of the frame, large and dark, faceless, with torches raised; one person in the middle has just taken a step forward, toward the door. In the open doorway of the adobe house, small and black against the candlelight, the priest stands bareheaded. Bonfires on the dark hills behind. Lay the picture in a heavy black layer and scrape every flame out with sgraffito; blend the near bodies with the finger into one looming mass, lit only on their rims. Match the technique of the artist's own oil pastels (the other attached images, if any), especially the blue nocturne: smudged, finger-blended wax with soft dissolving edges and no outlines, visible paper grain. Palette: black and deep ultramarine, orange torchlight, a warm cream doorway. No text, no signature, no weapons, no violence shown, no extra objects, no creature, no photographic or 3D-render look.

### E09 · Chujlla de la mujer, noche · inicio

Entrada: `inicios/E09_valores.png`. Técnica: fundido para el cuerpo encogido y reserva para el silencio final. «Junto a ella, algo respira» no tiene imagen: no se muestra (D-009, C).

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the high viewpoint from the opposite corner, just under the roof beams, the very wide 20 mm perspective, and the position, size and silhouette of every shape and shadow. Inside a soot-blackened one-door hut on the Andean altiplano in 1920, deep in the night: the closed door on the left, the roof beams above, and in the far corner a woman crouched on the floor hugging her knees (the rounded teardrop shape). The only light comes from the red embers in the stone brazier at the centre; everything else is darkness. Blend her hunched body with the finger until it nearly merges with the wall; leave one small area of the floor around the embers as bare paper, an untouched silence. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, the face wiped away, visible paper grain, vertical drag marks. Palette: near-black brown, deep ember red, faint warm ochre on the floor. No text, no signature, no extra people, no creature or presence beside her, no photographic or 3D-render look.

### E10 · El pueblo, amanecer · inicio

Entrada: `inicios/E10_valores.png`. Técnica: empaste para el cerro; la figura, con una sola marca de incisión.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the nearly horizontal telephoto view, the flattened 85 mm perspective, and the position and size of every shape. A bare hillside on the Andean altiplano in 1920, at dawn: the hill fills almost the whole frame; halfway up the slope, a lone wooden post, and from it hangs a small dark figure, tiny but visible, ambiguous. A grazing, cold dawn light skims across the slope. Build the hill with thick, layered impasto, heavy and calm; make the post and the hanging figure with a single thin line incised with a stylus into the wax, nothing more. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, large calm areas, horizontal strokes, visible paper grain. Palette: cold pink-grey light, umber and raw sienna hill, a pale strip of sky. No text, no signature, no extra figures, no detail on the hanging figure, no creature, no photographic or 3D-render look.

### E11 · Chujlla, amanecer · inicio

Entrada: `inicios/E11_valores.png`. Técnica: igual que E01, con el cuerpo erguido: lo que cambia es la pose.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the low corner viewpoint, the wide 22 mm perspective, and the position, size and silhouette of every shape and shadow. The same one-door hut on the Andean altiplano in 1920, at the same cold dawn as the opening shot: stone and adobe walls blackened by soot, roof beams, a tool hanging from a beam, a shelf on the left wall, the cold ring of brazier stones in the foreground. Someone has just sat bolt upright on the low adobe sleeping platform (the upright cone with a sphere head), the blanket pushed aside, breathing hard. Blend the upright body with the finger, faceless, as soft as the sleeping body of the first shot: only the pose has changed. Cold blue-grey dawn light comes from a doorway behind the camera and pools on the floor; the rest sinks into brown-black shadow. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, the face wiped away, visible paper grain, scraped passages. Palette: soot umber, ochre clay, cold slate blue. No text, no signature, no extra people or objects, no creature, no photographic or 3D-render look.

### E12 · Chujlla, noche · inicio

Entrada: `inicios/E12_valores.png`. Técnica: esgrafiado para las rendijas de luz.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the frontal viewpoint at the height of a low bed, the 32 mm perspective, and the position, size and silhouette of every shape. Inside a hut on the Andean altiplano in 1920, at night, in total darkness: a closed wooden door seen straight on. Moonlight from outside leaks only through the cracks around the door, drawing a thin bright outline, and falls as a pale line on the strip of quinoa flour spread across the threshold. Cover everything with a heavy layer of black and scrape the cracks of light out of it with sgraffito, as fine, sharp lines; let the flour catch a faint cold glow. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, visible paper grain, vertical drag marks. Palette: black, deep blue-black, cold silver-white light, cream flour. No text, no signature, no people, no animals, no creature, no photographic or 3D-render look.

### E13 · Casa cural, mañana · inicio

Entrada: `inicios/E13_valores.png`. Técnica: empaste para el adobe y reserva alrededor del perro.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the frontal, symmetrical viewpoint, the 50 mm perspective, and the position, size and silhouette of every shape. The priest's adobe house on an empty village plaza on the Andean altiplano in 1920, in the morning: the facade seen straight on, the door open onto darkness, and in the doorway, in the sun, only a dog, sitting, looking out at the plaza. Nobody else. A low morning sun from the side rakes across the wall. Build the adobe facade with thick, layered impasto; leave a thin halo of bare, untouched paper around the dog, so it seems cut out of the picture. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, large calm areas, horizontal strokes across the ground, visible paper grain. Palette: warm cream and ochre adobe, sienna shadows, near-black doorway, a pale dusty sky. No text, no signature, no people, no other animals, no creature, no photographic or 3D-render look.

### E13b · Chujlla de la mujer, mañana (inserto) · inicio

Entrada: `inicios/E13b_valores.png`. Técnica: incisión; las pisadas se marcan con el punzón sobre la capa clara.

Use the first attached image, a grey 3D blocking render, as a strict layout guide and repaint it as a hand-made oil pastel on paper. Keep its 4:3 landscape frame, the high angle looking down at the floor, the 35 mm perspective, and the position, size and silhouette of every shape and shadow. An insert shot inside a hut on the Andean altiplano in 1920, in the morning: the threshold of the door, where a smooth layer of pale quinoa flour has been spread on the earthen floor; across it, a few dog pawprints going in, toward the inside of the hut. The edge of the door jamb at the top; morning light comes in through the open door and lies flat on the flour. Lay the flour as a thick, pale cream layer and press each pawprint into it with a stylus, as incised marks in the wax, not painted shapes. Match the technique of the artist's own oil pastels (the other attached images, if any): smudged, finger-blended wax with soft dissolving edges and no outlines, visible paper grain, scraped passages. Palette: cream and chalk-white flour, cool grey shadow, warm ochre earth. No text, no signature, no people, no dog, no creature, no photographic or 3D-render look.

## Lo que no tiene imagen de entre medio, y por qué

- **E09.** «Junto a ella, algo respira» no se muestra (D-009, C).
- **E10.** El pueblo que empieza el día está en el sonido; el teleobjetivo mira el cerro.
- **E11.** El cuerpo que se incorpora ya está sentado en el inicio; el antes es E01.
- **E12 y E13.** No cambia nada en cuadro: cambia el sonido.
- **La escena 13A.** En el guion, la mujer está de pie junto a la puerta y mira el suelo; el storyboard la cuenta con el inserto E13b. Si el autor quiere verla a ella, es un plano nuevo, no un intermedio.
