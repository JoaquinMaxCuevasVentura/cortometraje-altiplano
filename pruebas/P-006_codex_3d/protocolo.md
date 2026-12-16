---
codigo: P-006
tipo: prueba
titulo: ¿Lleva Codex el desarrollo tridimensional del corto más lejos que el pipeline actual?
fecha: '2026-12-16'
estado: preregistrada, sin ejecutar; el autor confirma los criterios antes de pasar el encargo
contraste: viabilidad técnica y fidelidad a las decisiones del corto
fuentes: []
ejecutan: 'Codex, con el modelo que elija el autor (el autor menciona GPT 6.3 Astra), hace el análisis y las tomas de muestra. Una segunda persona le muestra al autor los renders sin etiqueta. El autor decide. Claude hizo el pipeline actual y no evalúa la calidad.'
dificultad: 'El storyboard y el animatic usan maniquíes y decorados simples en Blender. El autor cree que Codex con GPT 6.3 Astra puede llevarlos a una versión tridimensional final, aparte del corto en pastel que pintará a mano. Sin una prueba no se sabe cuánto mejora ni a qué costo, y la comparación quedaría en impresiones.'
decision: 'Si el laboratorio suma a Codex para el desarrollo tridimensional (regla 7 de AGENTS.md; D-003), en qué partes (modelado, personajes, animación, luz, render) y con qué reglas.'
refutacion: 'La hipótesis se refuta si se cumple al menos una de estas condiciones: (a) el script de las tomas de muestra no corre en Blender 4.5 LTS, sin interfaz, desde un clon limpio; (b) en alguna de las tres tomas, la cámara se sale de las tolerancias de B; (c) el informe trae una cita, página, fuente o dato de 1920 que no está donde dice, o presenta como documentado algo que es una hipótesis; (d) en la comparación sin etiquetas, el autor no elige el render de Codex como mejor base en al menos dos de las tres tomas. Sin datos: si Codex no entrega las tres tomas, la prueba queda sin resultado y se dice por qué.'
dudas:
- 'El laboratorio no puede comprobar qué es GPT 6.3 Astra ni qué sabe hacer. Se registra el modelo y la versión que Codex informe.'
- 'Claude hizo el pipeline actual y es parte interesada. Por eso no juzga la calidad. Los criterios a, b y c son mecánicos y dejan registro; el d lo decide el autor.'
- 'El entorno de Codex puede no tener Blender. Instalarlo es parte del encargo; si no puede, lo dice.'
- 'Tres tomas son pocas. El resultado orienta la decisión; no prueba que una herramienta sea mejor en general.'
---
`2026 · Cortometraje Altiplano · Prueba · P-006`

# ¿Lleva Codex el desarrollo tridimensional del corto más lejos que el pipeline actual?

## A · Hipótesis

Codex, con el modelo que elija el autor, puede rehacer tres tomas del storyboard en Blender 4.5 LTS mejor que el pipeline actual: personajes con cuerpo, decorados con materia y luz trabajada. Lo hace con la misma cámara de cada toma, sin inventar fuentes y de forma reproducible. Además, propone mejoras concretas, con su costo, para una versión tridimensional final.

## B · Qué se congela antes de mirar

- **El punto de partida:** el commit que preregistra este protocolo.
- **Las tres tomas:** los inicios de E01 (interior, una figura dormida), E02 (interior, dos personas y la piedra) y E08 (exterior de noche, la comunidad con antorchas y el cura en la puerta). Cubren una figura, un diálogo sin palabras y una multitud. Su cámara está en `storyboard/escenas.py` y su ficha, en `libro/datos/storyboard.json`.
- **El encargo:** el de la sección H, tal como se le pasa a Codex. Después no se le agregan instrucciones. Si hace falta aclarar algo, la aclaración se copia en `resultado.md`.
- **Las tolerancias de cámara:**
  - la misma lente;
  - la posición, a menos de 5 cm;
  - la dirección de mira, a menos de 1°;
  - el formato, 1600 × 1200 (1.33:1).
- **La comparación:** para cada toma, el inicio actual (`storyboard/inicios/EXX_valores.png`) y el render de Codex, al mismo tamaño. Una segunda persona los muestra al autor sin etiqueta y en un orden que sortea antes. El autor responde una pregunta por par: «¿Cuál es mejor base para la versión final de esta toma?».

## C · Procedimiento

1. **El autor confirma o cambia los criterios** (la refutación, B y D) antes de pasar el encargo. Si los cambia, el cambio se commitea antes.
2. **El autor pasa el encargo a Codex.** El repositorio es público en GitHub; Codex lee `AGENTS.md`, que lo manda a la sección H.
3. **Codex trabaja en una rama propia,** `codex/p-006-3d`, y entrega el informe, el script y los renders en `pruebas/P-006_codex_3d/codex/`.
4. **Comprobación de los criterios a, b y c.** Los hace quien el autor elija (Claude puede hacerla, porque deja registro):
   - correr el script en un clon limpio, con Blender 4.5 LTS;
   - leer la cámara de cada toma en el `.blend` o en el script y compararla con `escenas.py`;
   - cotejar cada cita, página o dato del informe con su fuente.
5. **La comparación sin etiquetas (criterio d),** como dice B.
6. **El resultado** va en `resultado.md`, con las cifras de D.

## D · Qué se mide

| Medida | Cómo |
|---|---|
| Corre | Sí o no, desde un clon limpio. Versión de Blender, minutos por toma, núcleos y si usó GPU |
| Cámara | Diferencia de lente, de posición (cm) y de mira (grados) en cada toma, contra `escenas.py` |
| Fuentes | Cuántas citas, páginas o datos de 1920 trae el informe; cuántos se comprueban; cuántas hipótesis marca como hipótesis |
| Elección del autor | Por toma: actual, Codex o ninguna |
| Propuestas | Cuántas trae, y cuántas tienen las tres preguntas, un costo y el archivo que tocarían |
| Respeto del repositorio | Archivos cambiados fuera de `pruebas/P-006_codex_3d/codex/`; dependencias o recursos nuevos, con su licencia |
| Modelo | El que Codex informe, con su versión |

## E · Qué se hará según el resultado

- **Si se confirma:** una decisión nueva propone sumar a Codex al desarrollo tridimensional en las partes donde ganó, con sus reglas (rama propia, `AGENTS.md`, las tres preguntas). El autor decide.
- **Si se refuta:** se registra en qué criterio falló. Las propuestas útiles del informe pueden entrar igual, una por una, si el autor las aprueba.
- **Si no hay datos:** se dice por qué, y la prueba queda abierta o se marca abandonada.

## F · Qué no hace esta prueba

- **No toca el corto en pastel.** Ese lo pinta el autor a mano (D-008, C). La versión tridimensional es otra línea de trabajo, y la decide el autor.
- **No compara modelos en general.** Mide tres tomas de este corto, con estas reglas.
- **No evalúa la investigación histórica.** Solo comprueba que el informe no invente fuentes.
- **No documenta la ropa de 1920.** Eso sigue pendiente (D-010, F 3).

## G · Coste

- **Codex:** lo que tarde. El encargo le pide registrar el tiempo.
- **El autor:** pasar el encargo y mirar tres pares, unos 30 minutos.
- **La comprobación de a, b y c:** cerca de una hora.

## H · El encargo para Codex

Se le pasa tal cual. Empieza en la línea siguiente.

> **Encargo P-006 para Codex**
>
> Este repositorio es el laboratorio de «Cuentan», un cortometraje de terror ambientado en el altiplano aymara en 1920. El autor lo pintará a mano en pastel al óleo. Además quiere ver qué puede aportar una versión tridimensional final, y te pide dos cosas: un análisis con propuestas y tres tomas de muestra. Este encargo es una prueba preregistrada: `pruebas/P-006_codex_3d/protocolo.md` dice cómo se va a evaluar.
>
> **Lee primero, en este orden:**
> 1. `AGENTS.md`, `README.md` y `METODO.md`;
> 2. `storyboard/LEEME.md` y los scripts `storyboard/escenas.py`, `animatic.py` e `intermedios.py`;
> 3. `libro/datos/storyboard.json`, el libro técnico: lente, altura, inclinación, movimiento, luz y técnica de cada toma;
> 4. `guion/guion.fountain`;
> 5. `decisiones/D-008`, `D-009`, `D-010` y `D-011`;
> 6. `storyboard/prompts_pastel.md`.
>
> **Lo que ya se sabe que limita el pipeline actual** (lo escribe Claude, que lo hizo):
> - **Las figuras** son maniquíes de conos y esferas, sin esqueleto, sin ropa, sin manos ni cara. No actúan: las poses de los cuadros de entre medio son arreglos de primitivas.
> - **Los decorados** son cajas, con un gris por material. La paja del techo es un plano. No hay desgaste, ni irregularidad, ni vegetación (el ichu).
> - **El terreno y el cielo** son ruido procedural y un cielo físico simple.
> - **La animación** mueve solo la cámara, en tres tomas, y figuras rígidas que se deslizan.
> - **El render** es Cycles en una CPU de 4 núcleos, sin GPU. Los movimientos van a 4 u 8 cuadros por segundo, fundidos a 24.
> - **No busca el aspecto del pastel, a propósito:** la textura la pone el autor (D-008, C).
> - **No tienen fuente** la escala, la planta de las casas, la iglesia ni el trazado del pueblo: están para encuadrar (`storyboard/LEEME.md`, «De dónde sale cada forma»).
>
> **Lo que se te pide:**
> 1. **Un análisis,** en `pruebas/P-006_codex_3d/codex/INFORME.md`, en español llano. Di qué está bien, qué limita una versión final y qué cambiarías en:
>    - el modelado;
>    - los personajes: cuerpo, ropa, esqueleto y gestos;
>    - la animación, la luz y la cámara;
>    - el render, y si propones un aspecto pictórico, cómo convive con los pasteles del autor;
>    - el sonido y el flujo de producción.
>
>    Para cada propuesta, responde las tres preguntas del laboratorio (qué dificultad resuelve, qué decisión permite, qué resultado la refutaría). Di también cuánto cuesta en horas de máquina y de persona, y qué archivo tocaría.
> 2. **Tres tomas de muestra:** los inicios de E01, E02 y E08. Usa la misma cámara de `storyboard/escenas.py` (lente, posición y punto de mira) y la luz del libro técnico. Hazlas en un script nuevo, `pruebas/P-006_codex_3d/codex/tomas.py`, que corra así:
>
>    `blender -b --factory-startup -P pruebas/P-006_codex_3d/codex/tomas.py -- --tomas E01,E02,E08`
>
>    y escriba `pruebas/P-006_codex_3d/codex/render/E01.png`, `E02.png` y `E08.png`, a 1600 × 1200. Puedes importar `escenas.py` o escribir todo de nuevo. Si usas recursos externos (modelos, texturas, HDRI), que sean de licencia libre comprobada; pon su enlace y su licencia en el informe.
> 3. **Opcional:** un movimiento, el paneo de E05 o el acercamiento de E08, como video corto fuera de git.
>
> **Reglas:**
> - **Trabaja en la rama `codex/p-006-3d`.** No escribas en `main`.
> - **No cambies archivos fuera de `pruebas/P-006_codex_3d/codex/`.** Si propones cambiar otros, explícalo en el informe.
> - **Usa Blender 4.5 LTS, sin interfaz.** Si tu entorno no lo tiene, instálalo desde blender.org y di cómo lo hiciste.
> - **Nada de más de 3 MB va a git.** Los renders grandes y los videos quedan fuera, y el informe dice cómo rehacerlos.
> - **No inventes citas, páginas, fuentes ni datos de 1920.**
>   - La ropa de 1920 no está documentada (D-010, F 3). Si vistes a las figuras, di que es una hipótesis. Las pistas para documentarla están en `operaciones/O-006_lo_que_traen_los_cuadernos_de_lectura.md`, sección C.
>   - El ente no se muestra (D-009, C).
>   - No inventes palabras en aymara.
> - **No subas imágenes de terceros** ni fotos de los pasteles del autor.
> - **Registra** el modelo y la versión que usaste, y lo que tardó cada render.
> - **Commits en español,** que digan qué cambia.
> - **Al terminar,** abre un pull request hacia `main` o deja la rama lista: el autor decide si se une.
