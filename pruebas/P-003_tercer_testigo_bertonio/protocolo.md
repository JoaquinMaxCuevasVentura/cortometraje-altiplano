---
codigo: P-003
tipo: prueba
titulo: ¿Los dos puntos tras «tokhtaatha» son del impreso de 1612? Un tercer testigo de Bertonio
fecha: '2026-12-09'
estado: cerrada
contraste: coherencia documental
fuentes: [F-001, F-003, F-004]
ejecuta: Claude busca la hoja, recorta y lee el signo; el autor confirma la lectura en la imagen
dificultad: L-002 mostró una diferencia de puntuación entre el ejemplar de 1612 de la John Carter Brown Library y el facsímil de 1879. Con dos testigos no se sabe si el signo lo cambió Platzmann o si las copias de 1612 difieren entre sí. Sin saberlo, no se puede decir cuál es la lectura de 1612 ni cuánto vale el facsímil como testigo.
decision: Si el facsímil de 1879 sirve como segundo testigo o si toda cita de Bertonio se coteja en dos copias de 1612. Y si Memoria Chilena entra como repositorio del laboratorio (D-005).
refutacion: Si la copia de la Biblioteca Nacional de Chile trae dos puntos tras «tokhtaatha», como la de la JCB, el punto es de Platzmann y la sospecha sobre el facsímil se confirma en este signo. Si trae punto, como 1879, las copias de 1612 difieren entre sí y la sospecha queda refutada en este signo. Si la imagen no deja distinguir el signo, o si el PDF no reproduce el impreso de 1612, la prueba no decide y se declara sin datos.
dudas:
- Tres copias no bastan para reconstruir la historia de la imprenta. La prueba decide sobre un signo en tres testigos, no sobre la edición.
- El PDF de Memoria Chilena pesa 170 MB y es de 2005. Su resolución puede no alcanzar para un signo pequeño.
---
`2026 · Cortometraje Altiplano · Prueba · P-003`

# ¿Los dos puntos tras «tokhtaatha» son del impreso de 1612? Un tercer testigo de Bertonio

## A · Por qué esta prueba

D-004 (C 1) encontró una diferencia entre dos testigos de la misma página de Bertonio (1612, II: 357):

| Testigo | Tras «Tokh tokhtaatha» |
|---|---|
| Impreso de Juli, 1612, ejemplar de la John Carter Brown Library (F-001, C-0004) | dos puntos |
| Facsímil de Platzmann, Leipzig, 1879 (F-003, C-0007), el que usó Codex | punto |

Hay dos explicaciones y las dos son posibles: Platzmann cambió el signo al recomponer, o las copias de 1612 no son iguales entre sí, porque en la época se corregía durante la tirada. Un tercer testigo de 1612 decide entre ellas para este signo.

Memoria Chilena tiene un ejemplar de 1612 de la Biblioteca Nacional de Chile, «2 t. en 1 v.», declarado «Patrimonio cultural común», en un PDF de 170 MB (`MC0014761.pdf`). Es también la prueba de entrada de ese repositorio (D-005): se usa para responder una pregunta abierta, no para tenerlo.

P-002 queda reservada para la prueba léxica de *ccari-* que citan D-002 y D-004.

## B · Qué se congela antes de mirar

- **Fuente nueva,** F-004:

  ```bash
  ./lab fuente nueva url:http://www.memoriachilena.gob.cl/archivos2/pdfs/MC0014761.pdf --titulo "Vocabulario de la lengua aymara" --autor "Bertonio, Ludovico" --fecha 1612 --derechos "Patrimonio cultural común según Memoria Chilena (Biblioteca Nacional de Chile)" --pilar "aymara colonial (léxico); tercer testigo" --slug bertonio_1612_bn_chile
  ```

- **El signo:** el que sigue a «tokhtaatha» en la entrada «Tokh tokhtaatha … Golpear a la puerta». Se lee en la imagen, nunca en un OCR.
- **La lectura:** dos puntos, punto, otro signo o ilegible. Si hay duda entre dos, se anota «ilegible».

## C · Procedimiento

1. Registrar F-004 con la orden de B.
2. Confirmar en la portada que el PDF reproduce el impreso de Juli de 1612 y no un facsímil. Si es un facsímil, la prueba termina: no aplica.
3. Buscar a ojo la hoja con el folio 357 de la segunda parte y anotar su número.
4. Recortar con `./lab recortar … --para P-003` las dos entradas «Tokh tokhtatha» y «Tokh tokhtaatha», a la mayor resolución que dé el PDF.
5. Leer el signo y aplicar el criterio.
6. Además, comparar letra por letra el resto de las dos entradas en los tres testigos y anotar cada diferencia.
7. Armar la lámina L-003 con los tres testigos.

## D · Qué se mide

| Medida | Cómo |
|---|---|
| El signo en la copia de Chile | Dos puntos, punto, otro o ilegible |
| Hoja del PDF | Número de página del PDF; folio y parte leídos en la imagen |
| Otras diferencias | Lista de diferencias entre los tres testigos en las dos entradas |
| Resolución | Píxeles de alto de una línea de texto en el recorte |
| Coste | Minutos y megabytes |

## E · Qué se hará según el resultado

- **Dos puntos en Chile:** el facsímil de 1879 queda como testigo de apoyo, nunca como base de una transcripción diplomática. Se avisa a Codex con L-003.
- **Punto en Chile:** el facsímil queda absuelto en este signo. Toda transcripción diplomática de Bertonio se coteja en al menos dos copias de 1612, porque las copias difieren.
- **Sin datos:** se anota por qué y se busca otra copia de 1612.
- **Memoria Chilena** entra en D-005 como repositorio de consulta si su PDF es legible a la escala de un signo, en cualquiera de los tres casos.

## F · Qué no hace

No reconstruye la historia de la edición ni dice cuál copia es anterior. No toca la interpretación de la entrada.

## G · Coste

Una descarga de 170 MB y media hora.

---

Cerrada el 9 de diciembre de 2026. El resultado está en `resultado.md`.
