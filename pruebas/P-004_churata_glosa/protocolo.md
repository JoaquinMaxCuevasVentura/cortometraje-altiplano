---
codigo: P-004
tipo: prueba
titulo: ¿Glosa Churata las palabras indígenas? Dos textos del Boletín Titikaka (1928-1929)
fecha: '2026-12-09'
estado: cerrada
contraste: coherencia documental
fuentes: [F-005]
ejecutan: Claude localiza, lee en la imagen y propone la codificación; el autor confirma la lengua de cada palabra y la codificación
dificultad: El corto va a tener palabras en aymara y no sabemos si dejarlas sin traducir es una operación que se toma de Churata o una que ponemos nosotros. El pilar de Churata es la «lengua híbrida», pero hasta ahora solo se leyó un pasaje suyo, el de Thumos (1957), y un pasaje no hace una práctica.
decision: Si el corto deja el aymara sin subtítulos como operación tomada de Churata o como transformación nuestra y declarada; o si glosa solo ciertas clases de palabras.
refutacion: La unidad es cada palabra quechua o aymara distinta en el cuerpo de los dos textos que Churata firma en los núms. 25-34, sin nombres propios de personas ni de lugares. Una palabra está glosada si en el mismo texto lleva una explicación en castellano (aposición, paréntesis, «es decir» o equivalente, nota) o si la explica un glosario en el mismo número. La hipótesis queda refutada si al menos la mitad de las palabras distintas está glosada, y confirmada si lo está menos de una cuarta parte. Entre una cuarta parte y la mitad, el resultado es mixto. Con menos de cinco palabras indígenas distintas no hay datos.
dudas:
- La hipótesis sale de un pasaje ya leído, el de Thumos (D-004, B 4), donde cuatro palabras indígenas van sin glosa. La prueba usa otro corpus, todavía sin leer.
- Las secciones sin firma pueden ser de Churata, pero no se cuentan. La atribución del IAI manda.
- Claude no habla quechua ni aymara. La lengua de cada palabra la confirma el autor y, en los casos dudosos, alguien que hable la lengua (D-004, B 1).
---
`2026 · Cortometraje Altiplano · Prueba · P-004`

# ¿Glosa Churata las palabras indígenas? Dos textos del Boletín Titikaka (1928-1929)

## A · Hipótesis

**H.** En 1928 y 1929, Churata deja las palabras quechuas y aymaras sin glosa dentro del castellano, como en el pasaje de Thumos de *El pez de oro* (1957).

Se elige esta pregunta porque decide algo del corto: si el aymara va con subtítulos o sin ellos, y si eso se toma de Churata o lo ponemos nosotros. También atiende a la advertencia de Codex (`codex:operaciones/referencias.md`): no fabricar un habla híbrida con «vocablos aislados». Para no hacerlo, primero hay que ver cómo la hacía Churata.

## B · Qué se congela antes de mirar

- **Fuente:** F-005, el *Boletín Titikaka*, núms. 25-34, en el IAI de Berlín (colección `898746841`, 50 hojas).
- **Inventario:** `inventario.csv`, con las 136 secciones de los diez números, su página y su firma según el IAI. Se armó con los metadatos, sin leer los textos.
- **Corpus:** las dos secciones que el IAI atribuye a «Churata, Gamaliel»:

  | Texto | Número | Página según el IAI | Hojas de F-005 |
  |---|---|---|---|
  | «El Kamili» | 25 (diciembre de 1928) | 2, en 3 páginas | 2 a 4 |
  | «Trenos del Chio Kori» | 27 (febrero de 1929) | 3 | 13 |

  Las palabras del título solo cuentan si aparecen también en el cuerpo del texto.
- **Lectura:** en la imagen. El ALTO del IAI sirve solo para ubicar.
- **Codificación:** las columnas de `codificacion.csv`.

## C · Procedimiento

1. Construir el índice de F-005 (`./lab fuente texto F-005`) para ubicar los textos.
2. Ver las hojas 2, 3, 4 y 13, y delimitar cada texto por su título y su firma en la imagen. Si el IAI asignó mal las páginas, se sigue el texto en la imagen y se anota.
3. Leer el cuerpo completo de los dos textos en recortes y anotar cada palabra que pueda ser quechua o aymara, con su contexto.
4. Codificar cada palabra distinta: lengua probable, clase, si lleva glosa y de qué tipo, marca tipográfica y ortografía. Las palabras aymaras se buscan en Bertonio (F-001) cuando se pueda; un parecido con una entrada de 1612 es una pista, no una prueba.
5. Marcar como «dudosa» la palabra cuya lengua no esté clara. El criterio se calcula con y sin las dudosas. Si el veredicto cambia, se informa así: «depende de N palabras dudosas».
6. Recortar con `--para P-004` solo los pasajes que hagan falta como evidencia, breves: los textos tienen derechos (F-005).
7. Aplicar el criterio y armar la lámina L-004.

## D · Qué se mide

| Medida | Cómo |
|---|---|
| Palabras indígenas distintas | Número, por texto y en total |
| Glosadas | Número y proporción; tipo de glosa |
| Marca tipográfica | Cursiva, comillas o ninguna |
| Ortografía | Si sigue o no la «ortografía indoameriqana» que el núm. 25 publica en otra sección; solo se describe |
| Dudosas | Número, y si cambian el veredicto |

## E · Qué se hará según el resultado

- **Confirmada** (glosadas menos de una cuarta parte): dejar el aymara sin subtítulos puede entrar en D-002 como operación tomada de Churata. Las palabras mismas siguen pasando por la interlocución situada (D-004, B 1).
- **Refutada** (glosadas al menos la mitad): dejarlo sin subtítulos sería una transformación nuestra, declarada como tal. En 1928 y 1929 Churata glosa.
- **Mixta:** se mira qué clases de palabras glosa y cuáles no. Esa división puede ser la regla del corto.
- **Sin datos:** se pasa a los textos sin firma de los mismos números, con la atribución como duda, o a *El pez de oro* completo.

## F · Qué no hace

No lee las secciones sin firma. No dice nada de *El pez de oro* ni de toda la obra de Churata: habla de dos textos de 1928 y 1929. No traduce ni decide qué palabras entran en el corto. No evalúa la «ortografía indoameriqana»: solo la describe en estos dos textos.

## G · Coste

Cuatro hojas y una hora de lectura. Después, la confirmación del autor.

---

Cerrada el 9 de diciembre de 2026. El resultado está en `resultado.md`.
