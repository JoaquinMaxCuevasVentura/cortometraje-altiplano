---
codigo: P-000
tipo: prueba
titulo: Calibración. ¿Encuentra la herramienta una entrada conocida del Bertonio de 1612?
fecha: '2026-12-08'
estado: cerrada
contraste: viabilidad técnica
fuentes: [F-001]
ejecuta: Claude; el autor confirma la lectura de la página impresa
dificultad: No sabemos si el OCR de un impreso de 1612 sirve para buscar. Si no sirve, cualquier «no aparece» en una fuente colonial sería un fallo de la herramienta y no un dato.
decision: Si en los impresos coloniales se busca en el OCR o se navega a ojo por los encabezados; y si la página impresa puede tomarse de archive.org o se lee siempre en la imagen.
refutacion: La herramienta no sirve para impresos coloniales si, con las tres consultas congeladas, la entrada apachita no aparece entre los diez primeros resultados de alguna de ellas, o si el recorte no se reproduce idéntico desde la URL de su ficha. La página automática no sirve si falta o no coincide con la leída en la imagen.
dudas:
- La respuesta conocida viene de la transcripción de 2011 que cita el artículo, no del impreso de 1612. La grafía y la página serán otras.
- El ítem se titula «Primera parte» (castellano-aymara) pero tiene 906 hojas. La entrada apachita estaría en la segunda parte (aymara-castellano). Hay que comprobar si el ítem trae las dos.
---
`2026 · Cortometraje Altiplano · Prueba · P-000`

# Calibración. ¿Encuentra la herramienta una entrada conocida del Bertonio de 1612?

## A · Por qué esta prueba va primero

Antes de preguntarles a las fuentes hay que saber si la herramienta responde. Para eso se usa una respuesta conocida. El artículo «Cosecha de piedras» cita la entrada *apachita* de Bertonio por la transcripción de 2011: «montón de piedras, que por superstición van haciendo los caminantes y los adoran» (Bertonio, 2011 [1612]: 317). Si la herramienta la encuentra en el impreso de 1612, sabemos que funciona y cuánto cuesta. Si no, sabemos qué no hacer.

La apacheta tampoco es un ejemplo cualquiera: es el montón que crece en los caminos con cada viajero. Pero no es la entrada del proyecto. Es un ensayo de la herramienta sobre un material vecino, que no toca las fuentes de la primera prueba (P-001).

## B · Qué se congela antes de mirar

- **Fuente.** F-001, `vocabulariodelal00bert`, con su OCR `vocabulariodelal00bert_djvu.xml` tal como estaba el 8 de diciembre de 2026.
- **Consultas,** en este orden y sin añadir otras:
  1. `./lab buscar F-001 apachita --difuso 1 --parcial --antiguo`
  2. `./lab buscar F-001 caminantes --difuso 2 --parcial --antiguo`
  3. `./lab buscar F-001 supersticion --difuso 2 --parcial --antiguo`
- **Alcance.** Antes de buscar se mira si el ítem trae la segunda parte (aymara-castellano). Si no la trae, el resultado es «no aplicable» y la prueba se repite con otra copia, registrada como fuente nueva.
- **Ya observado al probar la herramienta con «piedra»:** el OCR lee la ſ larga como f («cofa» por «cosa»). Por eso las consultas usan `--difuso`.

## C · Procedimiento

1. Mirar la hoja donde empieza la segunda parte y anotar su número de hoja.
2. Correr las tres consultas y guardar cada resultado en `busquedas/`.
3. Abrir como imagen la hoja del primer resultado que parezca la entrada. Se lee la imagen, no el OCR.
4. Recortar la entrada con `./lab recortar` y leer en la imagen la página impresa.
5. Volver a descargar la URL de la ficha del recorte y comparar las huellas sha256.
6. Armar la lámina L-001 con el recorte y su procedencia.

## D · Qué se mide

| Medida | Cómo |
|---|---|
| ¿Aparece entre los diez primeros? | Por consulta: sí o no, y en qué puesto |
| Falsos positivos | Resultados que no son la entrada, antes de dar con ella |
| Página impresa | Leída en la imagen; automática de archive.org; si coinciden |
| Reproducción | Misma huella sha256 al volver a descargar el recorte |
| Coste | Segundos de cada consulta; consultas necesarias |

## E · Qué se hará según el resultado

- **Si pasa:** en impresos coloniales se busca en el OCR con `--difuso` y `--antiguo`, y toda coincidencia se lee en la imagen antes de citarla.
- **Si falla:** en impresos coloniales se navega a ojo por los encabezados de columna del diccionario, con una tabla de encabezados por hoja. El OCR queda solo como pista y un «no aparece» no prueba nada.
- **Página impresa:** si archive.org no la da o no coincide, se lee siempre en la imagen y se anota con `--pagina`. Ninguna cita lleva una página que nadie leyó.

---

**Cierre, 8 de diciembre de 2026.** Ejecutada tal como se preregistró. Resultado en `resultado.md`. Este protocolo no se reescribe: solo cambió su estado.
