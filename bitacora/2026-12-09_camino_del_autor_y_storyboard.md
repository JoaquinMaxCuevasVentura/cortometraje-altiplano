---
codigo: '2026-12-09'
tipo: bitácora
titulo: Werwulf, el camino del autor, la escaleta y el storyboard en Blender
fecha: '2026-12-09'
estado: cerrada
---
`2026 · Cortometraje Altiplano · Bitácora · 2026-12-09`

# Werwulf, el camino del autor, la escaleta y el storyboard en Blender

## A · El encargo

El autor pidió, en este orden:

1. buscar información sobre *Werwulf* en Reddit o en foros especializados;
2. dijo que el camino del guion era otro que «El forastero de julio», que la época podría ser 1920 y que la víctima podría ser la comunidad;
3. aprobó el formato casi cuadrado, en pastel, y escribió su camino;
4. pidió modelar en Blender todas las escenas de la escaleta, para dibujar encima.

## B · Lo que se hizo

1. **O-003.** Reddit no deja que la herramienta de búsqueda lea sus páginas, y no se intentó saltar el bloqueo. Con entrevistas y la ficha de la película, O-003 separa lo que Eggers dijo de lo que comentan otros. Es provisional hasta el estreno.
2. **D-009, F** registra las respuestas del autor y descarta, sin borrarlo, «El forastero de julio».
3. **D-010** registra el camino del autor tal como lo escribió, paso por paso con su fuente, y seis preguntas para antes del guion.
4. **La escaleta,** `guion/escaleta.fountain`: diez escenas. Al margen, lo que escribió el autor, las fuentes, las propuestas de Claude y las dudas. `./lab maquetar` ahora acepta Fountain (`herramientas/lab/fountain.py`).
5. **El storyboard.** Se instaló Blender 4.5.17 LTS fuera del repositorio, con su suma de verificación. `storyboard/escenas.py` arma la chujlla, la casa del curandero y el pueblo, y una cámara por escena. Deja dos imágenes por escena: los valores en grises y las líneas solas. L-009 las junta en una hoja.

## C · Errores

- En la escaleta, las citas del autor salieron al principio corregidas («curandero», «yatiri», «soñó»). Se volvieron a su letra exacta y se anotó cómo se leen (D-010, duda 1).
- La primera maqueta de O-003 mostró una duda como diccionario: los dos puntos dentro del texto confundieron al lector de YAML. Se puso entre comillas.
- En Blender, el techo salió invertido, la iglesia sin su fachada hacia la plaza y las casas de espaldas al patio. Se corrigió antes del render final.
