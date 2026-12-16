---
codigo: D-008
tipo: decisión
titulo: El storyboard en Blender, con la textura de los pasteles del autor
fecha: '2026-12-09'
estado: adoptada por el autor para el inicio de cada escena (actualización al final)
contraste: viabilidad técnica
dificultad: Decidir encuadres, recorridos de cámara, luces y duraciones antes de pintar, sin gastar pasteles en planos que después no se usan.
decision: Qué planos se pintan, cuántos y con qué cámara; y si los fondos o las capas de luz pueden salir de Blender.
refutacion: Blender no compensa si armar la escena cuesta más que dibujar las miniaturas de 5 × 7 cm que ya pide la guía del autor, o si el aspecto del render engaña sobre lo que el pastel puede hacer.
dudas:
- Del video que mandó el autor solo se leyeron el título y el autor, «Watercolor-like compositing in Blender» de Paul-guilhem Repaux. No se vio. Es acuarela, no óleo.
- Blender no está instalado en este entorno (D-003). Lo que se dice de sus nodos hay que comprobarlo en la versión que se instale. *Actualización del 9 de diciembre de 2026: se instaló Blender 4.5.17 LTS, fuera del repositorio, con su suma de verificación. El nodo Kuwahara sigue sin probar.*
---
`2026 · Cortometraje Altiplano · Decisión · D-008`

# El storyboard en Blender, con la textura de los pasteles del autor

## A · Lo que propone el autor

Armar el storyboard en Blender con un shader procedural que imite su pastel al óleo. Toma como ejemplo el video «Watercolor-like compositing in Blender» (Paul-guilhem Repaux, `youtu.be/chfGe0aTDjs`). Por el título, imita la acuarela con composición, es decir, con un tratamiento de la imagen después del render. No el óleo.

## B · Para qué sirve, y para qué no

| Sirve para | No sirve para |
|---|---|
| Mirar la chujlla desde muchos lados con un espacio coherente: dónde está la puerta, el camastro, el brasero | Reemplazar las operaciones de la mano: la incisión, el raspado y la veladura (D-006, C) |
| Probar recorridos de cámara y luces (el brasero, el amanecer) antes de pintarlos | Decidir el aspecto final: eso se decide con pasteles |
| Medir duraciones: un animatic de bloques grises (en inglés, *grey-box*) ya dice si un corte respira | Ahorrar el guion: sin escaleta no hay qué dibujar |

## C · Cómo, sin imitar a la mano

La guía de los seis pasteles del autor dice, del frotado: «la textura la pone la piedra, no la mano que imita». La misma idea vale para Blender: **la textura la ponen los pasteles del autor, no un shader que imita.**

1. **La escena como código.** La chujlla, el camastro, la puerta y las cámaras se escriben en Python para Blender (`bpy`) y se guardan en el repositorio. Así se pueden reproducir y versionar como el resto del laboratorio.
2. **Volúmenes simples** en gris y luces: el storyboard.
3. **La textura,** cuando haga falta: escaneos de trazos reales del autor (empaste, fundido, raspado) como texturas y capas encima del render, y un filtro de pintura en la composición (Blender trae un nodo Kuwahara; por comprobar en la versión instalada).
4. **El pastel encima,** si el autor quiere: imprimir el cuadro de Blender en tenue y pintar sobre él. El render queda como esqueleto, nunca a la vista.

## D · El orden

1. **Escaleta** (D-007). Sin ella no hay qué dibujar.
2. **Miniaturas a mano,** de 5 × 7 cm, como en la guía: es lo más barato.
3. **Blender,** solo para los planos con cámara que se mueve, luz que cambia o un espacio que hay que mirar desde varios lados.
4. **Prueba de aspecto** (P-006, cuando toque): un cuadro de Blender con texturas del autor junto a un pastel suyo del mismo plano. ¿Confunde, o se nota la máquina? Si se nota, Blender se queda en el storyboard.

## E · Dónde

Blender es gratuito y corre en el computador del autor. En este entorno se puede instalar para generar escenas y renders desde código cuando haya escaleta: es una descarga de unos cientos de megas, y sin tarjeta gráfica se renderiza con Cycles en CPU, más lento.

## F · Actualización, 9 de diciembre de 2026

El autor pidió «modelar todas las escenas de la escaleta en Blender, para tener el inicio de cada escena o toma», y dibujarlas después con su estilo y sus materiales. Cambia el orden de D: Blender va antes que las miniaturas a mano, y para todas las escenas, no solo para las de cámara móvil. Es el punto C 4: el render como esqueleto, el pastel encima.

Está en `storyboard/`:

- `escenas.py` arma tres decorados (la chujlla, la casa del curandero y el pueblo) y una cámara por escena;
- `inicios/` guarda, por escena, un render en grises y otro solo de líneas, en 1.33:1;
- `escenas.blend` permite mover las cámaras a mano.

Lo que tiene fuente y lo que no está en `storyboard/LEEME.md`. La refutación de esta decisión sigue en pie: si armar una escena cuesta más que dibujar su miniatura, o si el render engaña sobre lo que el pastel puede hacer, Blender se queda en el esqueleto.

## G · Nota, 16 de diciembre de 2026: el código de la prueba de aspecto

D 4 anotaba la prueba de aspecto como «P-006, cuando toque». Ese código se usó para el encargo a Codex sobre el desarrollo tridimensional, así que la prueba de aspecto será **P-007**. El autor pidió el aspecto el mismo día: cámara y luz de Eggers, color de Lynch, textura analógica y el pastel en nodos procedurales (`storyboard/aspecto/ENCARGO.md`). Eso cambia el punto C 3, que dejaba la textura solo a escaneos de los trazos del autor: ahora también se prueban nodos. La regla de C sigue para el corto: lo que se ve es el pastel del autor, y P-007 dirá si el render se distingue de él.
