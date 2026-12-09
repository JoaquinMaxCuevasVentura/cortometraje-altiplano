---
codigo: P-000
tipo: prueba
titulo: '[La pregunta, en una línea: qué tiene que oír o ver alguien, y qué debería decir]'
fecha: 'AAAA-MM-DD'
estado: preregistrada, sin ejecutar
contraste: cuerpo, gesto, duración y lugar
fuentes: [F-000]
ejecutan: '[Quién prepara el estímulo, quién conduce, quién codifica a ciegas]'
dificultad: '[Qué decisión de puesta en escena no se puede tomar sin ver cómo responde alguien que no sabe nada]'
decision: '[Qué se filma, se monta o se descarta según la respuesta]'
refutacion: '[La tabla de decisiones de E, en una frase. Decir si el criterio se cuenta sobre el primer estímulo de cada persona o sobre todos]'
dudas:
- '[Lo que la prueba no puede separar: por ejemplo, el ritmo del material]'
---
`AAAA · Cortometraje Altiplano · Prueba · P-000`

# [La pregunta]

Plantilla para pruebas con personas. Sale de P01, de Codex (`codex:pruebas/P01.md`, `Escucha-P01.html`), con los ajustes de D-004 (C 7).

## A · Hipótesis

[Una sola. Si es un criterio de montaje y no una tesis sobre la fuente, decirlo aquí.]

## B · El estímulo

- **Qué es:** [toma, fragmento de montaje, sonido], con duración y lo que se controla (lugar, micrófono, ganancia, encuadre).
- **De dónde sale:** [la fuente o la operación que lo pide, con su código].
- **Lo que pusimos nosotros:** todo lo que no viene de la fuente (un ritmo, un corte, una duración) se declara. Si puede explicar la respuesta por sí solo, se añade una condición que lo aísle.
- **Los originales** se guardan fuera de git, en `local/` o `fuentes/_cache/`, con su huella sha256.

## C · Las personas y la consigna

- **Cuántas:** al menos seis, la mitad en cada orden si hay dos estímulos.
- **Primer estímulo:** el resultado principal se cuenta sobre el primer estímulo de cada persona. El segundo ya está influido por el primero.
- **Consigna:** neutra y literal, igual para todas. Por ejemplo, «Vas a oír dos fragmentos», no «desde el interior de una habitación». No se nombra el título, los objetos ni la fuente.
- **Preguntas:** abiertas y literales, como «¿Qué pasó?» o «¿Dónde lo imaginaste?». Se anotan las palabras exactas antes de pasar al estímulo siguiente.

## D · La codificación

- **Antes de abrir la clave.**
- **A ciegas:** codifica alguien que no condujo la sesión ni oyó los estímulos, a partir de las respuestas literales sin la clave.
- **Dos codificadores** si el criterio es interpretativo; los desacuerdos se anotan aparte.
- **La regla de cada código,** con ejemplos de lo que cuenta y de lo que no.

## E · Tabla de decisiones, fijada antes de la primera sesión

| Resultado | Decisión |
|---|---|
| [control alto, variante alta] | [se filma; siguiente prueba] |
| [control alto, variante baja] | [se descarta la variante] |
| [control bajo] | [no se juzga la variante: se revisa el estímulo y se cambia una sola condición] |

## F · Qué no hace

[Lo que no se puede concluir con tan pocas personas, en un solo lugar.]

## G · Registro

Cualquier cambio del protocolo se commitea antes de la primera persona. Los datos crudos (respuestas, audio) quedan fuera de git. En el repositorio entran la codificación y el resultado.
