---
codigo: D-001
tipo: decisión
titulo: La arquitectura del laboratorio
fecha: '2026-12-08'
estado: propuesta; decide el autor
contraste: viabilidad técnica
dudas:
- El repositorio está en GitHub desde el 8 de diciembre de 2026, y es público. Lo creó el autor, porque la integración de esta sesión no podía (HTTP 403). Las imágenes de referencia quedaron fuera del historial.
---
`2026 · Cortometraje Altiplano · Decisión · D-001`

# La arquitectura del laboratorio

## A · Seis carpetas, una por momento del método

| Carpeta | Qué guarda | Código |
|---|---|---|
| `fuentes/` | Una ficha por fuente, con procedencia, derechos y dudas. Los originales y el OCR van en `fuentes/_cache/`, fuera de git | F-001 |
| `capturas/` | Recortes sin retoque, cada uno con su ficha `.json`: fuente, hoja, página leída, región, URL que lo reproduce y huella sha256 | C-0001 |
| `operaciones/` | El desarme de cada referencia: qué se toma, qué se transforma, qué se descarta y qué operación hace en el proyecto | O-001 |
| `pruebas/` | Una carpeta por prueba: protocolo preregistrado, búsquedas, codificación y resultado | P-001 |
| `decisiones/` | Lo que se decide y por qué, con su estado: propuesta, adoptada o descartada | D-001 |
| `bitacora/` | Lo que pasó cada día, con fecha | fecha |

Además: `salidas/` (PDF y láminas, L-001), `diseno/` (línea gráfica), `herramientas/` (la herramienta `./lab`).

## B · Por qué así

Cada elección responde a una dificultad:

- **Las fuentes pesan y algunas tienen derechos:** el repositorio guarda fichas y recortes justos, nunca libros. La caché se reconstruye con una orden.
- **Hay que poder volver al lugar exacto de cada cosa:** todo lleva identificador, hoja, página leída y URL. La hoja es la posición en el lector (desde 1) y la página es el número impreso, como en el informe 32 del repositorio Altiplano.
- **El sesgo de confirmación:** el protocolo se commitea antes de ejecutar la prueba y no se reescribe. El resultado va en otro archivo. Git fecha el orden.
- **La dispersión:** ninguna extracción se hace sin `--para`. Tiene que colgar de un documento que ya respondió qué dificultad resuelve, qué decisión permite y qué la refutaría. La herramienta se niega si falta.
- **Las dudas se pierden:** tienen un lugar fijo (`dudas:` en cada ficha) y un color (amarillo).
- **Lo descartado se olvida:** no se borra. Queda en el historial y, en la maqueta, en gris fantasma.

## C · Lo que no se hace

- No se guardan en git libros, OCR completos, fotogramas de películas ni grabaciones con derechos.
- No se esquivan las restricciones de préstamo: si un libro está en préstamo, se trabaja con notas o capturas propias en modo local.
- No se añaden dependencias ni servicios sin una prueba que los pida (D-003).
