---
codigo: P-000
tipo: resultado
titulo: Resultado de la calibración con apachita
fecha: '2026-12-08'
estado: cerrada
veredicto: pasa con una reserva que cambia una regla
dudas:
- La lectura «23» del número de página es de Claude (C-0002). La confirma el autor.
- Esta prueba calibra el OCR de un impreso de 1612. No dice nada del OCR de Paredes (1920), con otra tipografía; P-001 lleva su propio control.
---
`2026 · Cortometraje Altiplano · Resultado · P-000`

# Resultado de la calibración con apachita

## A · Veredicto

**Pasa con una reserva.** La herramienta encuentra la entrada, la recorta completa y el recorte se reproduce idéntico desde su URL. La página impresa se leyó en la imagen. Pero una de las tres consultas no encontró la entrada, y eso cambia una regla: en un impreso colonial, el OCR sirve para encontrar, no para negar.

La entrada, leída en la imagen (C-0001):

> «Apachita, Monton de piedras, q̃ por ſuperſticion van haziẽdo los caminantes, y los adoran» (Bertonio, 1612, II: 23).

## B · Cifras clave

| Medida | Resultado |
|---|---|
| Consulta 1, «apachita», difuso 1 | Puesto 1. Hoja 527. 4,7 s |
| Consulta 2, «caminantes», difuso 2 | Puesto 4 tal como se registró; puesto 3 sin el duplicado (ver D 5). 5,3 s |
| Consulta 3, «supersticion», difuso 2 | No aparece. El OCR leyó «fuperílicion»: tres cambios, uno más de los permitidos |
| Falsos positivos antes de la entrada | 0 en la consulta 1; 2 en la consulta 2 (hojas 290 y 350) |
| Segunda parte del diccionario | Portadilla en la hoja 505; «Fin de la segunda parte» en la 903 |
| Página impresa | 23 de la segunda parte, leída en el titulillo (C-0002) |
| Página automática de archive.org | También «23», pero solo hay número en 436 de 906 hojas (48 %) y 97 números se repiten entre las dos partes |
| Reproducción de los recortes | 3 de 3 idénticos al volver a descargarlos (sha256) |

## C · Cómo se lee el criterio

El criterio decía que la herramienta no sirve si la entrada «no aparece entre los diez primeros resultados de alguna» de las tres consultas. La frase admite dos lecturas, y no se elige ahora la que conviene:

- **Si bastaba una consulta,** pasa: la 1 y la 2 la encuentran.
- **Si debían acertar las tres,** falla: la 3 no la encuentra.

Se toma la consecuencia de la lectura estricta. Una sola consulta no basta para decir que algo no está. La plantilla de protocolo pide desde ahora escribir «en cada una» o «en al menos una».

## D · Qué cambia

1. **En impresos coloniales, el OCR encuentra pero no niega.** Para escribir «no aparece» hacen falta al menos dos consultas independientes (la voz y una palabra de su definición), un margen difuso de un cambio cada cuatro letras y una mirada a los titulillos de la zona del alfabeto donde debería estar.
2. **La ligadura «ſt» sale como «íl» o «ll».** El plegado `--antiguo` no la arregla. Queda como mejora propuesta de la herramienta; no se hace hasta que otra prueba la necesite.
3. **Cómo citar el Bertonio de 1612:** con la parte y la página, «(Bertonio, 1612, II: 23)». En la ficha del recorte constan además la hoja (527) y el índice de archive.org (n526).
4. **La página impresa se lee siempre en la imagen** y se anota con `--pagina`. La automática puede coincidir, como aquí, pero es ambigua: la mitad de las hojas no la tiene y las dos partes repiten números.
5. **Un defecto de la herramienta:** una misma línea salía dos veces en los resultados, sola y unida a la palabra anterior. Los archivos de `busquedas/` lo conservan tal como salió. Quedó corregido después del registro: «apachita» pasa de 50 coincidencias a 32 y «caminantes» de 10 a 5.
6. **Un error de mano:** el primer recorte del titulillo salió desplazado (coordenadas calculadas a ojo sobre una imagen reducida). Se borró y se rehízo antes de commitearlo.

## E · Hallazgos que no se buscaban

No se interpretan ni se usan todavía. Quedan como pistas:

- **Hoja 612:** «Pegar coca maſcada con las manos en las apachitas» (lectura del OCR, sin leer aún en la imagen). Es la otra cita de Bertonio que usa el artículo: «coca mascada con las manos» (Bertonio, 2011 [1612]: 349).
- **Hoja 350, primera parte:** otra entrada sobre un montón de piedras que «van echando los caminantes» (OCR muy sucio; sin leer en la imagen).
- **Hoja 524:** «Anchachjatha: Afligir a otro» (OCR; sin leer en la imagen). Podría tocar al *anchanchu*. Es una pista para otra prueba, no un dato.

## F · Archivos

- `busquedas/apachita.json`, `busquedas/caminantes.json`, `busquedas/supersticion.json`: las tres consultas, con su fecha y la versión de la herramienta.
- `capturas/C-0001` (la entrada), `C-0002` (el titulillo), `C-0003` (la hoja completa), cada una con su ficha `.json`.
- `salidas/L-001_apachita_en_el_bertonio_de_1612.pdf`: la lámina.
