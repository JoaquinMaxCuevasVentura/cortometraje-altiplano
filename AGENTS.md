# Instrucciones para agentes

Para Claude, Codex o cualquier asistente que trabaje aquí. Son pocas reglas. Los procedimientos están en `METODO.md` y `herramientas/LEEME.md`.

1. **En español llano.** Frases cortas, comillas «», coma decimal. Los commits también van en español y dicen qué cambia.
2. **No inventes citas, páginas, fuentes ni hallazgos.** Para citar hacen falta la fuente, la hoja y la página impresa leída en la imagen. El OCR sirve para encontrar, no para negar ni para citar.
3. **Antes de cada extracción, las tres preguntas:** qué dificultad resuelve, qué decisión permite y qué resultado la refutaría. `./lab` no recorta ni arma láminas sin `--para`.
4. **Las pruebas se preregistran.** El protocolo se commitea antes de ejecutarlas y después no se reescribe. El resultado va en `resultado.md`.
5. **Fuera de git:** libros, OCR completos, fotogramas, grabaciones y todo lo que tenga derechos. Va en `fuentes/_cache/`. No se esquivan las restricciones de préstamo.
6. **No borres:** ni originales, ni resultados, ni lo descartado. Lo descartado se marca.
7. **No añadas dependencias, servicios ni skills** sin una prueba que los pida (`decisiones/D-003_instrumentos.md`).
8. **El autor decide** las interpretaciones, la entrada, los criterios de las pruebas y lo que entra en el guion. Propón, explica y espera su respuesta.
9. **Usa `./lab`** y corre `./lab verificar` antes de cada commit.
10. **El formato sigue la línea gráfica** (`diseno/LINEA_GRAFICA.md`). Las imágenes de referencia de `diseno/referencias/` son de uso interno y no se publican.

## Encargos abiertos

- **P-006, para Codex.** Si el autor te pidió analizar el desarrollo tridimensional del corto, el encargo está en `pruebas/P-006_codex_3d/protocolo.md`, sección H. Cúmplelo tal como está: el protocolo dice cómo se va a evaluar.
- **El aspecto, para Codex.** Si el autor te pidió la cámara y la luz de Eggers, el color de Lynch y el pastel en nodos, el encargo está en `storyboard/aspecto/ENCARGO.md`.
