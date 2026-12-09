---
codigo: '2026-12-09'
tipo: bitácora
titulo: Repositorios y tercer testigo de Bertonio
fecha: '2026-12-09'
estado: cerrada
---
`2026 · Cortometraje Altiplano · Bitácora · 2026-12-09`

# Repositorios y tercer testigo de Bertonio

## A · El encargo

El autor trajo una lista de repositorios y API reunida con otra IA: el IAI de Berlín, Gallica, Wellcome, BHL, el Endangered Archives Programme de la British Library, la Biblioteca del Congreso de EE. UU., la JCB, la Biblioteca Digital Hispánica, PARES, Europeana, HathiTrust, MUSEF, ABNB, Memoria Chilena, la BNP, FLACSO, Cervantes Virtual, AméricaLee, ICAA, David Rumsey, The Met, Commons, el CREM, el repositorio de la PUCP, UbuWeb y Freesound.

## B · Lo que se hizo

1. Se probaron 34 direcciones y luego las API y los ítems concretos (D-005, B). Once sitios bloquean las peticiones automáticas y no se intentó esquivarlos.
2. Se buscaron los ítems que la lista nombra: el *Boletín Titikaka* en el IAI (hay 10 números, no 34), Girault en el CREM (solo metadatos), los catálogos del MUSEF (sin encontrar) y el Bertonio de 1612 en Memoria Chilena (completo).
3. Memoria Chilena podía resolver una duda abierta de D-004. Se preregistró P-003 (commit `959ed03`) antes de abrir el PDF, y luego se ejecutó: las dos copias de 1612 traen dos puntos tras «tokhtaatha»; el punto es del facsímil.
4. De paso apareció una variante entre las dos copias de 1612: un folio impreso «393» en la de Chile y «363» en la de la JCB.

## C · Lo que queda

- El autor confirma las lecturas de C-0009 y C-0011.
- Se le pasa a Codex L-003.
- Si el autor abre una pregunta de Churata, entran el IAI y un lector IIIF genérico para `./lab`.
- La ficha de una captura de PDF debería anotar la resolución con que se dibujó la página (P-003, D 5).
