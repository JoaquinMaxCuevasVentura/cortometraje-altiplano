---
codigo: P-002
tipo: prueba
titulo: ¿Registra Bertonio (1612) un «el que corta» hecho con la raíz ccari-?
fecha: '2026-12-09'
estado: cerrada
contraste: coherencia documental
fuentes: [F-001, F-004]
ejecuta: Claude busca, lee en la imagen y coteja en la segunda copia de 1612; el autor confirma; la etimología queda para alguien que hable aymara
dificultad: D-002 dice que kharisiri es una palabra aymara hecha con khari- «cortar» y -siri «el que suele». Eso salió de memoria. Paredes glosa «degollador» y Churata «el que mata», pero ninguno lo explica por sus partes. Si el corto usa esa etimología como dato, tiene que saber si un diccionario de 1612 la sostiene.
decision: Si la etimología «el que corta» puede citarse con Bertonio como apoyo léxico o queda como hipótesis moderna, y el corto se atiene a las glosas de Paredes y Churata.
refutacion: Se confirma si al menos una entrada de Bertonio, leída en la imagen de F-001 y cotejada en F-004, registra un nombre de agente hecho con la raíz ccari- o khari- (terminado en -ri, -iri o -siri) y glosado con cortar, degollar o matar. Queda refutada si Bertonio registra la raíz y ningún nombre de agente con ese sentido, o si el agente que registra tiene otro sentido. Si no aparece la raíz, no hay datos.
dudas:
- Ya se vio, de paso, que la página II 357 trae verbos de cortar con ccari- (Ccariratha, Ccarinocatha, en C-0005). La raíz existe; lo que se prueba es el nombre de agente.
- Ya se vio, sin leer en la imagen, que el OCR de la hoja 385 dice «Ccariyri» cerca de «importuno en pedir que le paguen». Se declara antes de buscar.
- Que la cc de Bertonio y la kh de kharisiri sean el mismo sonido no lo decide esta prueba. Es una pregunta para alguien que hable aymara (D-004, B 1).
---
`2026 · Cortometraje Altiplano · Prueba · P-002`

# ¿Registra Bertonio (1612) un «el que corta» hecho con la raíz ccari-?

## A · Hipótesis

**H2.** Bertonio registra, con la raíz de cortar *ccari-* o *khari-*, un nombre de agente («el que corta», «el que degüella», «el que mata»), como el que supone la etimología de *kharisiri*.

## B · Qué se congela antes de mirar

- **Fuente principal:** F-001, el ejemplar de 1612 de la John Carter Brown Library, con las dos partes, y su OCR. **Cotejo:** F-004, el ejemplar de la Biblioteca Nacional de Chile, en la imagen. El facsímil de 1879 no se usa (P-003).
- **Consultas,** en este orden y sin añadir otras. Siguen la regla de P-001: con siete letras o más, `--difuso 1 --parcial --antiguo`; con menos, `--parcial --antiguo` sin difuso.
  1. Raíz, en la segunda parte (aymara-castellano): `ccari` · `khari` · `kkari`.
  2. Agente: `ccariri` · `ccarisiri` · `kharisiri` · `khariri`.
  3. Desde el castellano, en la primera parte (castellano-aymara): `degollador` · `verdugo` · `matador` · `degollar`.
- **Las partes** (P-000): la segunda parte va de la hoja 505 a la 903; la primera, de la 1 a la 504. Las consultas corren sobre todo el libro y los hallazgos se separan por parte.
- **Lectura:** toda coincidencia que pueda ser la raíz o el agente se lee en la imagen, con su lema y su glosa completos. Las del grupo 3 se leen para ver qué palabras aymaras da Bertonio para esos lemas, y si alguna lleva *ccari-* o *khari-*.
- **El OCR no niega** (P-000): si una consulta no da nada, eso no prueba que no esté.

## C · Procedimiento

1. Correr las consultas y guardar cada resultado en `busquedas/`.
2. Leer en la imagen de F-001 cada coincidencia pertinente y anotar el lema y la glosa en `codificacion.csv`.
3. Cotejar en F-004 las entradas que decidan el criterio: misma hoja menos dos, en el PDF (P-003).
4. Recortar con `--para P-002` las entradas que decidan.
5. Aplicar el criterio y escribir `resultado.md`.

## D · Qué se mide

| Medida | Cómo |
|---|---|
| Entradas con la raíz | Número; lema y glosa |
| Nombres de agente con la raíz | Número; lema, glosa y sentido |
| Palabras aymaras para «degollador», «verdugo», «matador», «degollar» | Lista, y si alguna lleva la raíz |
| Cotejo | Si F-004 da la misma lectura |

## E · Qué se hará según el resultado

- **Confirmada:** la etimología puede citarse con Bertonio como apoyo léxico («en 1612, Bertonio registra…»). Que la *cc* de 1612 sea la *kh* de hoy sigue pendiente de interlocución situada.
- **Refutada:** la etimología queda como hipótesis moderna. El corto se atiene a las glosas de Paredes («degollador») y de Churata («el que mata»).
- **Sin datos:** no se usa la etimología.

## F · Qué no hace

No decide la fonología. No usa diccionarios modernos. No traduce *kharisiri*.

## G · Coste

Media hora.

---

Cerrada el 9 de diciembre de 2026. El resultado está en `resultado.md`.
