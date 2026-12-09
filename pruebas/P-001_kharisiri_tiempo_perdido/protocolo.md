---
codigo: P-001
tipo: prueba
titulo: ¿Pierde el tiempo la víctima del extractor de grasa? Paredes, 1920
fecha: '2026-12-08'
estado: cerrada
contraste: coherencia documental
fuentes: [F-002]
ejecutan: Claude busca y arma la hoja de contactos; el autor lee las imágenes y codifica; los dos aplican el criterio
dificultad: No sabemos si el puente entre la literalidad documental (Eggers) y la fuga (Lynch) está en la creencia o lo ponemos nosotros. Sin saberlo, cualquier decisión sobre la elipsis mezclaría lo que dicen las fuentes con lo que inventamos.
decision: Si la elipsis como extracción entra como operación documental o como transformación declarada; y si la entrada sigue con fuentes de 1920 o sube a otras.
refutacion: La hipótesis queda refutada para 1920 si Paredes describe al extractor de grasa y en ninguno de sus pasajes la víctima duerme, pierde el sentido u olvida; o si dice que la víctima está despierta y lo recuerda. Si Paredes no trata la figura, la prueba no refuta ni confirma; se declara sin datos.
dudas:
- La hipótesis sale de memoria, no de una fuente leída en esta sesión.
- El OCR de Paredes no está calibrado; P-000 calibró un impreso de 1612. Esta prueba lleva su propio control de OCR.
- Que una búsqueda no encuentre algo no prueba que no esté. Por eso, si no hay coincidencias, se leen los capítulos que señale el índice del libro.
---
`2026 · Cortometraje Altiplano · Prueba · P-001`

# ¿Pierde el tiempo la víctima del extractor de grasa? Paredes, 1920

## A · Hipótesis

**H1.** En el registro documental boliviano disponible hacia 1920, el ataque del extractor de grasa incluye un sueño, un desmayo o un olvido de la víctima. Si es así, la fuga no se le impone a la creencia: sale de ella.

Se elige un solo libro, *Mitos, supersticiones y supervivencias populares de Bolivia* de M. Rigoberto Paredes (La Paz, Arnó Hermanos, 1920; F-002), por tres razones. Es un folklorista boliviano. Su fecha queda cerca de *Altiplano* (1945), un horizonte posible para la película. Y está en Internet Archive, abierto y con OCR. Es la prueba más pequeña posible: un libro, una pregunta.

## B · Qué se congela antes de mirar

### B 1 · Control del OCR

Antes de buscar se sortea una hoja con semilla fija: `python3 -c "import random; random.seed(2026); print(random.randint(20, 300))"`. Se leen tres líneas de esa hoja en la imagen y se comparan con su OCR, palabra por palabra. Se anota cuántas de unas treinta salen mal.

### B 2 · Consultas, en este orden y sin añadir otras

**Grupo 1, nombres.** Son palabras de búsqueda, no formas atestiguadas. Con siete letras o más, `--difuso 1 --parcial --antiguo`; con menos, búsqueda exacta.

`kharisiri` · `karisiri` · `carisiri` · `likichiri` · `pishtaco` · `pistaco` · `degollador` · `sacamantecas` · `nakaq` (exacta; la ñ se pliega en n) · `nacac` (exacta)

**Grupo 2, materia.** `grasa`, `gordura`, `manteca`, `enjundia` y `untura` con `--difuso 1 --parcial`; `sebo` y `unto`, exactas.

**Grupo 3, estado de la víctima.** No se busca en todo el libro. Solo se mira en las hojas con coincidencias de los grupos 1 y 2, y en sus vecinas: dormir, sueño, adormecer, desmayo, sentido, olvido, recordar, acordarse, polvos. Se lee en la imagen.

### B 3 · El índice del libro

Antes de leer las coincidencias se leen las hojas del índice. El autor anota los capítulos cuyos títulos hablen de brujos, hechiceros, enfermedades, sacrificios, grasa o alguno de los nombres del grupo 1. Si los grupos 1 y 2 no dan ningún pasaje sobre un extractor de grasa, esos capítulos se leen enteros, en la imagen, antes de declarar el desenlace C.

## C · Procedimiento

1. **Claude:** `./lab fuente texto F-002` (descarga el OCR) y el control de B 1.
2. **Claude:** corre las consultas de B 2 y guarda cada resultado en `busquedas/`.
3. **Claude:** arma con `./lab hoja-contactos --para P-001` una hoja de contactos con las hojas del índice y todas las hojas con coincidencias.
4. **El autor, con Claude:** lee cada hoja en la imagen, no en el OCR, y llena `codificacion.csv`: una fila por pasaje que hable de un extractor de grasa.
5. **Los dos:** aplican el criterio y escriben `resultado.md`, con fecha. Los pasajes clave se recortan con `./lab recortar --para P-001 --pagina …`.

## D · Cómo se codifica cada pasaje

| Columna | Qué va |
|---|---|
| `nombre_usado` | El nombre tal como aparece |
| `agente` | Quién extrae: cura, fraile, extranjero, vecino… o «no consta» |
| `procedimiento` | Cómo lo hace, con las palabras del texto |
| `estado_victima` | Dormida, desmayada, despierta o «no consta» |
| `memoria` | No recuerda, recuerda o «no consta» |
| `destino_grasa` | Para qué sirve la grasa, literal, o «no consta» |
| `cita_literal` | Dos líneas como máximo, leídas en la imagen |
| `leido_por` | Quién leyó la imagen |

## E · Criterio y desenlaces

- **A · Documentado.** Al menos un pasaje en el que la víctima duerme, pierde el sentido u olvida durante la extracción. H1 se sostiene para 1920, aunque otro pasaje diga lo contrario: la variación también se anota. *Decisión:* la elipsis como extracción entra como operación documental. La próxima prueba es un fragmento mínimo de montaje, o el doble (quién es el extractor).
- **B · Refutado.** Paredes describe al extractor, pero en ningún pasaje la víctima duerme, pierde el sentido u olvida, o dice que está despierta y lo recuerda. H1 es falsa para 1920. *Decisión:* la fuga es nuestra y se declara como transformación. La capa documental muestra solo lo que dice Paredes. Se pregunta si el tiempo perdido está en otra figura documentada (otra prueba).
- **C · Sin datos.** Paredes no trata al extractor de grasa, después de las consultas y de leer los capítulos del índice. *Decisión:* Paredes no sostiene la figura. Se sube, en este orden, a Bandelier (1910) y Forbes (1870), que están abiertos, y luego a las etnografías en préstamo, en modo local y con notas propias (`fuentes/candidatas.md`).

## F · Lo que esta prueba no hace

- No decide la época de la película.
- No usa fuentes secundarias para llenar un hueco.
- No corrige una cita para que encaje.
- No busca en Paredes otras palabras fuera de la lista. Si aparece algo inesperado, se anota como pista en el resultado.

## G · Coste previsto

Una sesión. Las consultas tardan un minuto; la lectura depende de cuántas hojas salgan.

---

## Enmienda 1 · 9 de diciembre de 2026, antes de ejecutar

El autor pidió seguir con las tareas pendientes, y eso se toma como aprobación del criterio, que no cambia. Lo que cambia, antes de abrir el OCR de Paredes:

1. **Cuatro columnas más en la codificación,** como propuso D-004 (B 1):
   - `localidad`: dónde sitúa Paredes la creencia, o «no consta»;
   - `informante`: de quién la recoge, o «no consta»;
   - `voz`: si Paredes narra, cita a alguien o juzga;
   - `variante`: si el pasaje dice que hay otras versiones.

   Lo que dice Paredes es su voz de 1920, no la creencia.
2. **Quién lee.** Claude lee las imágenes, codifica y anota «falta la confirmación del autor» en `leido_por`, como en P-003 y P-004. Las hojas del índice (B 3) también las elige Claude y las confirma el autor.
3. **Lo que ya se sabe de otra fuente.** P-004 encontró en Churata (1928) la glosa «Karisiri, lo que mata al hombre, el que mata». No entra en P-001: es otra fuente. Las consultas de B 2 siguen congeladas como están.

---

Cerrada el 9 de diciembre de 2026. El resultado está en `resultado.md`.
