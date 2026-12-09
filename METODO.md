---
codigo: método
tipo: método
titulo: El método del laboratorio
fecha: '2026-12-08'
estado: versión 1
---
`2026 · Cortometraje Altiplano · Método · versión 1`

# El método del laboratorio

## A · Cuatro momentos, sin orden fijo

El trabajo va y vuelve entre cuatro momentos. Cada uno tiene su carpeta.

| Momento | Qué se hace | Dónde queda |
|---|---|---|
| A 1 · Reunir | Fuentes con procedencia explícita y dudas visibles | `fuentes/`, `capturas/` |
| A 2 · Desarmar | De cada referencia: qué se toma, qué se transforma, qué se descarta y qué operación hace | `operaciones/` |
| A 3 · Traducir | Las relaciones se vuelven acciones, reglas y formas. Valen las decisiones poéticas y las funcionales, dichas como tales | `decisiones/` |
| A 4 · Probar | La prueba más pequeña posible: un fragmento, un esquema, una maqueta, una simulación, un prototipo | `pruebas/` |

Se avanza por una **entrada acotada:** una figura, un gesto, una pregunta. Tiene que poder conectarse con problemas mayores, pero se prueba en pequeño. La primera está en `decisiones/D-002_entrada_kharisiri_tiempo_perdido.md`.

## B · Las tres preguntas

Cada herramienta, atlas, cuadro, simulación o extracción visual responde tres preguntas **antes** de hacerse:

1. **Dificultad:** qué problema concreto resuelve.
2. **Decisión:** qué podremos decidir después, que hoy no.
3. **Refutación:** qué resultado nos obligaría a contradecir, modificar o abandonar la hipótesis, sin torcer las fuentes.

Van en las propiedades del documento (`dificultad`, `decision`, `refutacion`). `./lab verificar` rechaza las pruebas, operaciones y láminas que no las tienen. `./lab recortar`, `./lab lamina` y `./lab hoja-contactos` se niegan a trabajar sin `--para`, que apunta al documento que las responde.

## C · Los contrastes

Cada prueba elige el contraste que le corresponde, uno o dos, no todos:

| Contraste | Qué pregunta |
|---|---|
| Coherencia documental | ¿Lo dicen las fuentes, en qué página y con qué palabras? |
| Cuerpo, gesto, duración y lugar | ¿Funciona en un cuerpo, en un tiempo y en un sitio? |
| Viabilidad técnica | ¿Se puede hacer con lo que hay? |
| Potencia poética | ¿Abre algo, o solo ilustra? |
| Interlocución situada | ¿Lo reconoce alguien que habla la lengua y conoce el lugar? Ninguna palabra, creencia o entidad aymara pasa al guion sin este contraste (D-004, B 1) |

Hay dos plantillas de prueba: `pruebas/_plantilla_protocolo.md`, para pruebas con fuentes, y `pruebas/_plantilla_perceptiva.md`, para pruebas con personas (D-004, B 6).

## D · El preregistro

1. Se escribe el protocolo: hipótesis, consultas congeladas, procedimiento, qué se mide y qué se hará según cada resultado.
2. El autor aprueba el criterio.
3. Se commitea el protocolo. Desde ese momento no se reescribe; solo cambia su `estado` y se añade una línea de cierre.
4. Se ejecuta. Lo que se encuentra va en `busquedas/`, en la codificación y en `resultado.md`.
5. Si al ejecutar aparece un error del protocolo o de la herramienta, se declara en el resultado. No se corrige hacia atrás.

El criterio de refutación dice si vale **en cada una** de las consultas o **en al menos una**. P-000 enseñó por qué: «de alguna de ellas» admitía dos lecturas.

## E · Lo que no se pierde

- **Las dudas** tienen un campo propio (`dudas:`) y un color, el amarillo. Si algo es amarillo, alguien tiene que resolverlo.
- **Lo descartado** no se borra: queda en el historial y, en la maqueta, en gris fantasma.
- **La procedencia** de cada recorte queda en su ficha `.json`: identificador, hoja, página leída, región, URL que lo reproduce y huella sha256.

## F · Control de la expansión

El proyecto toca muchas cosas a la vez. Para que no se disperse:

- Una sola entrada abierta por vez. Las demás esperan en la sección de alternativas de su decisión.
- Una fuente entra cuando una prueba la pide, no antes. Las demás quedan en `fuentes/candidatas.md`.
- Lo mismo con las herramientas (D-003).

## G · Los códigos

| Código | Qué es | Ejemplo |
|---|---|---|
| F-001 | Fuente | `fuentes/F-001_bertonio_1612_vocabulario_aymara.md` |
| C-0001 | Captura | `capturas/C-0001_F-001_h0527.jpg` y su `.json` |
| O-001 | Operación | `operaciones/O-001_….md` |
| P-001 | Prueba | `pruebas/P-001_…/protocolo.md` |
| D-001 | Decisión | `decisiones/D-001_arquitectura.md` |
| L-001 | Lámina | `salidas/L-001_….pdf` |

**Hoja** es la posición en el lector de archive.org, desde 1. **Página** es el número impreso, leído en la imagen. `n` es el índice interno, desde 0 (`hoja = n + 1`). Una cita se escribe con la página impresa: «(Bertonio, 1612, II: 23)».
