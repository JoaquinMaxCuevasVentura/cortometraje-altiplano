---
codigo: P-006
tipo: resultado
titulo: Resultado de P-006. Codex pasa a, b y c; falta la comparación sin etiquetas
fecha: '2026-12-16'
estado: en curso; falta el criterio d, que decide el autor
veredicto: pendiente; los tres criterios mecánicos se cumplen
dudas:
- Claude hizo el pipeline con el que se compara. Por eso aquí solo constan comprobaciones que dejan registro. La calidad no se juzga.
- El modelo y el esfuerzo son los que Codex informó (gpt-6.3-astra, xhigh). Aquí no se pueden comprobar.
- La entrevista de Filmmaker y los créditos de Criterion que cita la rama de aspecto no se pudieron abrir desde aquí, porque los sitios bloquean las consultas automáticas. Quedan sin comprobar, no refutados.
---
`2026 · Cortometraje Altiplano · Resultado · P-006`

# Resultado de P-006. Codex pasa a, b y c; falta la comparación sin etiquetas

## A · Estado

Codex entregó en la rama `codex/p-006-3d` (commit `b550823`):
- el informe (`codex/INFORME.md`);
- seis scripts;
- los renders de E01, E02 y E08.

El 16 de diciembre, el autor le pidió a Claude revisar la entrega. Claude comprobó los tres criterios mecánicos del protocolo (C 4). **Los tres se cumplen.** El criterio d, la comparación sin etiquetas, es del autor y sigue abierto.

## B · Lo que se comprobó, y cómo

| Criterio | Cómo | Resultado |
|---|---|---|
| **a · Corre** | Clon limpio de `codex/aspecto` (`492df52`), que conserva intactos los archivos de P-006. Blender 4.5.17 LTS sin interfaz (Codex usó 4.5.18). La orden literal de la sección H | Corre. 147, 148 y 130 s por toma, con los dos hilos que fija el perfil de prueba de Codex |
| **a · Se reproduce** | Comparar píxel a píxel los PNG rehechos con los entregados | Diferencia media de 0,03, 0,06 y 0,01 sobre 255; máximo de 22. Ningún píxel difiere en más de 8. Es redondeo del quitarruido |
| **b · Cámara** | `tomas.py --verificar`, que compara matriz, lente, sensor, posición, mira y formato con `escenas.py` | Diferencia 0 en las tres tomas. 1600 × 1200, 4:3 exacto |
| **c · Fuentes del informe** | Leer el informe y buscar citas, páginas y datos de 1920 | Cero citas nuevas, cero páginas, cero datos de época presentados como comprobados. Las cuatro familias de hipótesis (vestuario, interior, exterior, objetos) van marcadas `[HIPÓTESIS SIN FUENTE LOCAL]` |
| **Respeto del repositorio** | `git diff` de cada rama fuera de su carpeta | Cero archivos. No agregó dependencias. Blender y Rigify vienen con la distribución |
| **Propuestas** | Contar las de D en el informe | 10 de 10 traen las tres preguntas, horas de persona y de máquina, herramientas y archivo |

**Las fuentes de la rama de aspecto** se comprobaron aparte, porque no son parte de P-006 (`storyboard/aspecto/fuentes.md`):
- **Comprobados en su página:** los nueve pasajes de *American Cinematographer* que cita con fragmento de texto.
  - F1, *The Witch*: «85 percent of the movie» y «Series II Cooke Speed Panchros».
  - F2, *The Lighthouse*: «Eastman Double-X», Baltar, 1.19 y orthochromatic.
  - F3, *The Northman*: «islands of full color».
  - F4, *Nosferatu*: la dirección de la vela, 1.66, 5219, 81EF y scotopic.
  - F5, *Blue Velvet*: la saturación.
  - F6, *Lost Highway*: «browns, yellows and reds», Chocolate, 5293, 5298 y Fogal.
  - F7, *Mulholland Dr.*: «Filtration and nets» y Primo.
- **Sin abrir, por bloqueo:** la entrevista de *Filmmaker* y las tres fichas de Criterion.

## C · Lo que falta

**El criterio d.** Una segunda persona sortea el orden y muestra cada par sin etiqueta: `storyboard/inicios/EXX_valores.png` junto a `codex/render/EXX.png`.

Codex lo advierte (informe, E, d): el color de sus cuadros delata de dónde viene cada uno. El protocolo no dice nada del color. Si el autor quiere esconderlo, puede comparar los dos en gris. Lo decide antes de mirar, y se anota aquí.

| Elección del autor | E01 | E02 | E08 |
|---|---|---|---|
| Actual / Codex / ninguna | Pendiente | Pendiente | Pendiente |

## D · Lo que ya hizo el autor, fuera de P-006

En la rama `codex/aspecto`, el autor eligió para E01, E02 y E08 la versión A de Codex: cámara y luz ajustadas con fuentes de Eggers y Blaschke. Descartó el color de Lynch, la textura analógica y el pastel procedural (`storyboard/aspecto/resultado.md`). Esa elección no reemplaza el criterio d, que compara otra cosa: el render de P-006 contra el gris del storyboard.
