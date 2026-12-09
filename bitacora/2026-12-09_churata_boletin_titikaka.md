---
codigo: '2026-12-09'
tipo: bitácora
titulo: La pregunta de Churata en el Boletín Titikaka
fecha: '2026-12-09'
estado: cerrada
---
`2026 · Cortometraje Altiplano · Bitácora · 2026-12-09`

# La pregunta de Churata en el Boletín Titikaka

## A · El encargo

El autor pidió abrir la pregunta de Churata que D-005 dejaba pendiente: la que haría entrar al IAI de Berlín y su *Boletín Titikaka*.

## B · Lo que se hizo

1. **Inventario sin leer.** Con la API abierta del IAI se listaron las 136 secciones de los núms. 25-34, con su plana y su firma. Churata firma dos: «El Kamili» y «Trenos del Chio Kori». La web del IAI tiene una barrera contra robots (Anubis); se usó solo la API, que no la tiene.
2. **La herramienta.** `./lab` aprendió a leer manifiestos IIIF de cualquier repositorio (`iiif.py`) y a indexar el ALTO. Se probó en una página fuera del corpus (commit `69ef251`).
3. **La pregunta.** De las posibles se eligió una que decide algo del corto: ¿glosa Churata las palabras indígenas? P-004 se preregistró antes de leer (commit `8d96eb7`).
4. **La lectura.** Cuatro planas, en recortes a resolución completa. El veredicto: refutada. «El Kamili» glosa 26 de 41 palabras con 23 notas al pie.
5. **De paso:** el karisiri en 1928, el tiempo perdido bajo el yatiri, la escucha que atribuye un sonido a un ser y el doble de los muertos. Se anotaron en D-002 y D-004 como pistas.

## C · Errores

- Dos recortes mal encuadrados se rehicieron.
- Las fichas de los recortes decían, por error, que el número de página se había leído en la imagen. El Boletín no lo imprime. Se corrigió antes del commit (P-004, F).

## D · Lo que queda

- El autor confirma la lengua de cada palabra en `pruebas/P-004_churata_glosa/codificacion.csv`.
- Decidir si la glosa diferida entra como forma del corto (P-004, D 2).
- P-001 y P-002 siguen pendientes. El karisiri de Churata es una pista para las dos.
