---
codigo: '2026-12-15'
tipo: bitácora
titulo: Informe técnico y bitácora de la reconstrucción tridimensional de «Cuentan» · P-006
fecha: '2026-12-15'
estado: tres inicios renderizados, pendiente la elección sin etiquetas
modelo: gpt-6.3-astra
esfuerzo: xhigh
entorno: Codex Cloud
dificultad: Separar la calidad del cuerpo, la materia y la luz de la calidad del encuadre.
decision: Qué partes del desarrollo 3D conviene ensayar para una versión final independiente.
refutacion: Rigen a, b, c y d del protocolo P-006. Sin los tres inicios la prueba queda sin resultado.
dudas:
- La indumentaria, las formas construidas y la utilería siguen pendientes de contraste.
- Faltan la medición en GPU y la elección del autor con una segunda persona.
---
`2026 · Cortometraje Altiplano · Informe técnico y bitácora · P-006`

# «Cuentan» · Tres inicios con la cámara fija

**Modelo registrado por Codex** `gpt-6.3-astra` · **Esfuerzo** `xhigh` · **Entorno** Codex Cloud, Linux x86-64. Esos son los valores de los campos `model` y `reasoningEffort` del hilo. No se expone una revisión de pesos ni una equivalencia con `Persistent`. Blender **4.5.18 LTS**, compilación `4b433dc91dcc`.

**Recomendación para el autor.** Mantendría el plano general hasta que un cambio físico justifique el corte. Probaría primero la mano sobre la piedra en E02. Se gana una referencia precisa para el sonido y se puede volver al mismo suelo antes de que la luz salte a la pared. En E08 aguantaría el plano abierto durante toda la súplica. Una cara en primer plano decidiría demasiado pronto de qué lado mirar. La elección de cada par de P-006 sigue abierta.

## A · Bitácora de la prueba

Horas de La Paz, 15 de diciembre de 2026. La fecha de cabecera es la de la sesión local. El protocolo lleva la fecha del día siguiente. Este archivo reúne la bitácora de ejecución y el informe que pide H. Usa la ficha de bitácora del laboratorio para conservar el nombre obligatorio `INFORME.md`. El código de prueba y sus criterios siguen en [el protocolo](../protocolo.md).

| Hora | Operación y observación |
|---|---|
| 21:40 | Inicio del encargo. En GitHub, `main` y el preregistro coinciden en `03ddbde31a7003551884dd36801b7f9fef1e1ff7`. Creé `codex/p-006-3d` desde ese punto. |
| 21:44 | Instalé y comprobé la distribución 4.5 LTS fuera del clon. La versión de sistema era 4.3.2. Rigify está disponible. Elegí geometría propia en Python y la armadura básica incluida. |
| 21:49–21:55 | Revisé las primeras imágenes a 640 × 480. Corregí el cruce de piernas y la nuca en E02, el encuentro de la manga con la manta en E01 y la repetición de cuerpos en E08. En la noche, el primer alero dejaba un volumen lateral sin articulación. Añadí el hastial, cabios y contrafuertes. |
| 21:55–21:59 | A pedido del autor, ensayé tres detalles con cámaras independientes. Revisé los dedos, la altura de las muñecas y el lugar de la piedra. Cambié el ángulo del detalle nocturno porque el primer intento ocultaba el pie bajo el ruedo. Ningún inserto entra en los pares de B. |
| 21:59 | Tras `./lab verificar`, fijé el código en `33b2383f8a869c59e07cf4e695f3c2d351721f7c`. Clon limpio, sin PNG de la prueba. Lancé la orden literal de H a las 21:59:42. |
| 22:05–22:06 | Terminó el lote en unos 6 min 10 s, incluida la construcción. Reabrí las tres escenas para un segundo cotejo. Los insertos y el acercamiento se procesan por separado. |

## B · Lo que se mantuvo y lo que se construyó

`storyboard/escenas.py` deja reconstruir el espacio y fija con precisión dónde mira el espectador. Conservaría especialmente la repetición de E01 en E11 y la frontalidad del umbral de E08. `libro/datos/storyboard.json` separa el movimiento de cámara, la acción y la luz. Eso permite preparar los tres inicios sin cambiar el guion ni los tiempos de `storyboard/montaje.json`.

La figura acostada de `figura()` depende de un bulto elipsoidal. Las figuras sentadas comparten un cuerpo cónico y en `intermedios.py` se añade un brazo para el roce. En `animatic.py`, `mover_E08()` traslada medio metro la raíz de una figura entera. Así los pies acompañan al tronco incluso durante el apoyo. `montaje.py` mezcla las imágenes vecinas en `Movimiento.imagen()`. En una mano que cambia de dirección eso puede producir dos bordes. Es un riesgo deducido del código. No hubo clip de entrada con audio para cronometrar caídas de ritmo.

| Inicio | Construcción y lectura del cuadro |
|---|---|
| E01 | En `espacios.py`, un solo vano ilumina el hollín y las piedras con ceniza. Área fría exterior de 260 W. En `figuras.py`, la cabeza cae sobre tres dobleces. El antebrazo asoma bajo el borde. El perfil de la tela sigue hombro, cadera y piernas recogidas. Una forma animada levanta el paño hasta 9 mm y vuelve al reposo. La mano aún descansa. El cardenal queda cubierto. |
| E02 | La puerta este recorta el piso. Sol de intensidad 6, abertura angular de 0,62°, área de 120 W en el vano y 5,5 W de rebote bajo. Ajusté la incidencia solar para dejar una franja dura junto a la piedra. Se conserva la luz de la ficha. El corte posterior a la pared queda reservado para E02b. Dos armaduras humanas básicas de Rigify se ajustan a la postura sentada. Los pesos del tórax y el paño disminuyen hacia el apoyo. La cabeza sigue el hueso superior. Las extremidades se posaron para este instante. |
| E08 | Usé el inicio del storyboard, equivalente al segundo 14 según `storyboard/prompts_pastel.md`. El cura lleva el bonete. La vela de 60 W lo separa del interior. Seis puntuales de 35 W acompañan mechas de geometría emisiva. La luna tiene intensidad 0,12. Distribuí 28 personas en tres arcos irregulares con un corredor de mirada. Seis modelos base comparten datos de malla en las copias sin antorcha. Los portadores tienen brazos propios. Carga lateral, anchura del paño, talla, pelo y retrasos de mirada rompen la repetición. |

`materia.py` da relieve a dos escalas, reparte grava y agrupa fibras en mallas. Los haces del alero proyectan sombra sobre el revoque. El polvo se calcula en un volumen acotado, con menos densidad en la plaza. Los cerros tienen dos planos de profundidad. A esa distancia su silueta importa más que el detalle de cada piedra. Las figuras y las llamas son los únicos focos de acción. Ninguna malla, sombra añadida ni reflejo representa al ente.

**Límite de esta muestra.** Los 97 cuadros abarcan cuatro segundos entre las poses extremas a 24 fps. Se animan respiración, miradas, luz y llama. Quedan pendientes el paso completo, la deformación de dedos al agarrar, la locomoción y la dinámica de tela. En detalle aún se ve la simplificación del rostro y los dedos. Los apoyos fijos permiten medir deslizamiento durante la espera. No prueban una marcha ni una simulación biomecánica.

## C · Qué puede afirmarse

El guion y las fichas se usan como instrucciones de puesta en escena. Las referencias de [O-006, C y F](../../../operaciones/O-006_lo_que_traen_los_cuadernos_de_lectura.md) orientan el cotejo de indumentaria y de la súplica. No trasladé al informe datos de esas obras, palabras en aymara ni páginas sin leer. Rigen D-008 C para la pintura del autor, D-009 C para el fuera de campo, D-010 F 3 para la investigación pendiente y D-011 G–I para el gesto del cura.

| Grupo contado en D | Estatuto |
|---|---|
| H1 · Vestuario y aspecto | **[HIPÓTESIS SIN FUENTE LOCAL]** Corte y bandas de las mantas, faldones, ponchos, sombreros, calzado, peinados, silueta del bonete y de la sotana. La indicación de guion de vestir al cura no documenta su confección. |
| H2 · Interior | **[HIPÓTESIS SIN FUENTE LOCAL]** Planta, medidas, posición de las vigas, aparejo del zócalo, herramienta, dobleces del camastro, composición y desgaste de superficies. |
| H3 · Exterior | **[HIPÓTESIS SIN FUENTE LOCAL]** Casa, nave, contrafuertes, cubiertas, cruz, parcela, relieve, distribución del ichu y trazado de la plaza. Se eligieron para encuadrar. |
| H4 · Objetos y reparto | **[HIPÓTESIS SIN FUENTE LOCAL]** Forma y tamaño de la piedra y del pequeño objeto oscuro que marca el tokoro, aspecto de las antorchas, número de personas y disposición del grupo. |

**Recuento documental.** Cero citas bibliográficas nuevas, cero páginas atribuidas, cero datos históricos presentados como comprobados y cero por cotejar de esas tres clases. Cuatro grupos de hipótesis marcados de cuatro. El año de ambientación lo fija el encargo. La prueba deja abierta la investigación de época.

## D · Diez decisiones de producción que se pueden probar

Cada fila es una propuesta independiente. Los costes son estimaciones por piloto, sin sumar dos veces construcción compartida. Las horas de persona cubren preparación y revisión. Las de máquina son horas de reloj en la CPU de prueba, excepto donde se indica GPU. Los importes de licencia adicionales son cero con las herramientas ya previstas. Se presupone acceso a una GPU para medirla. No se ha contratado cómputo. Las rutas indican dónde integraría cada cambio **si el autor lo aprueba**.

| N.º y dificultad | Decisión que permite | Qué la refutaría en el piloto | Horas de persona y máquina · herramientas · archivo |
|---|---|---|---|
| 01 · Los encuentros rectos del decorado delatan el volumen simple a contraluz. | Construir una crujía con zócalo, dintel y alero intercambiables y decidir cuánto repetir en los dos interiores. | Si al ocultar el relieve de juntas y haces no cambia la lectura del vano en el plano y en el inserto, dejar ese detalle solo en el inserto. | 6–9 h de persona, 0,4–0,8 h de CPU en doce pruebas. Blender, `bmesh` · `storyboard/escenas.py`, `chujlla()`. |
| 02 · La silueta sentada oculta en qué pierna recae el peso. | Probar una malla continua por personaje con pelvis, clavículas y dos cadenas de pierna con cinemática inversa. Fijar el pie a un objetivo mientras recibe carga. | En 48 cuadros, un apoyo con más de 2 mm de deriva o un cambio brusco de rodilla obliga a rehacer los controles. | 12–18 h de persona, 0,5–1 h de CPU con vistas pequeñas. Blender y Rigify · `storyboard/escenas.py`, `figura()`. |
| 03 · Una prenda rígida atraviesa los dedos al apartarla. | Elegir entre tres formas de tela modeladas y simulación limitada al borde que agarra la mano. Mantener provisional el vestuario de H1. | Si el paño corta el pulgar, cambia el contorno de la muñeca al invertir el gesto o vibra tras soltarlo, descartar esa variante. | 5–8 h de persona, 1–2 h de CPU para dos ensayos de 48 cuadros. Formas de malla y Cloth · `storyboard/intermedios.py`, `E01_t34()`. |
| 04 · Mover la raíz adelante lleva las dos suelas a la vez. | Animar el paso de E08 en 48 cuadros reales. Transferir el peso antes de levantar el talón y asentar la otra planta antes de soltar la anterior. | Si ambas suelas se desplazan durante el doble apoyo o el primer contacto adelanta el sonido en más de un cuadro, revisar la acción. | 5–7 h de persona, 0,4–1 h de CPU en previo. Rigify y curvas de Blender · `storyboard/animatic.py`, `mover_E08()`. |
| 05 · El grupo parece marchar al unísono y consume memoria al duplicar geometría. | Comparar seis mallas compartidas con copias únicas, escalonando los giros y conservando las plantas. | Si dos siluetas contiguas repiten gesto y tiempo o desaparece la abertura hacia el cura, redistribuir. Si no baja la memoria, revisar qué modificadores se recalculan. | 4–6 h de persona, 0,3–0,6 h de CPU. Datos enlazados en `bpy` · `storyboard/escenas.py`, `armar()` en E08. |
| 06 · El polvo puede lavar el contraluz y confundir el salto de hora. | Elegir una densidad tras comparar tres pares de E02 y E02b con el sol en el piso y luego en el muro, sin mover cámara ni exposición. | Si se necesita el rótulo para notar el salto o deja de verse el borde de la piedra, bajar la dispersión. | 2–3 h de persona, 0,2–0,5 h de CPU. Cycles y volumen acotado · `storyboard/animatic.py`, `cuadro_E02b()`. |
| 07 · Con una toma general larga se puede perder un gesto de pocos centímetros. | Ensayar los tres cortes de D 1 por separado y elegir si alguno sustituye tiempo existente. Mantener los ejes originales y el retorno al plano general. | Si el espectador anticipa el paso antes del silencio, confunde la mano o pierde la orientación espacial, eliminar ese corte. | 3–5 h de persona, 0,2–0,5 h de CPU. Cámaras de Blender y ffmpeg · `storyboard/intermedios.py` y `storyboard/montaje.json`. |
| 08 · El fundido de cuadros a 4 u 8 fps puede duplicar el contorno del bonete. | Comparar dos segundos nativos a 24 fps con la mezcla actual. Medir 48 cuadros, incluida la carga de escena, en GPU y CPU. | Rechazar la configuración si no entra en memoria, parpadea el paño al quitar ruido o el tiempo mediano por cuadro no se reduce al menos a la mitad a igual muestreo. | 3–4 h de persona, reserva de 0,5–2 h de GPU y 1,5–3 h de CPU. Cycles y ffmpeg · `storyboard/animatic.py`, `preparar()`, y `storyboard/montaje.py`, `Movimiento.imagen()`. |
| 09 · En el montaje provisional algunas presencias dependen de rótulos. | Separar ambiente, roce y respiración. En E02 probar un roce directo y otro filtrado que persista tras volver al rostro. En E08 dejar solo antorchas bajo el silencio antes del paso. | En escucha sin rótulos, si se entiende una voz añadida, si el roce parece venir de la puerta o si el paso se pierde, descartar esa mezcla. | 4–7 h de persona, 0,1–0,25 h de CPU. NumPy, WAV a 48 kHz y ffmpeg · `storyboard/montaje.py`, `sonido()`, y `storyboard/montaje.json`. |
| 10 · Un cambio en los datos puede desplazar una cámara compartida sin aviso. | Guardar con cada lote la revisión de Git, la matriz, lente, sensor, tamaño, semilla y tiempos. Rechazar desvíos antes de calcular los cuadros. | Si una variación deliberada de 1 mm en una copia de E01 pasa el control, o dos reconstrucciones limpias discrepan de cámara, revisar la prueba. | 2–3 h de persona, 0,1–0,3 h de CPU. Python y Blender · `storyboard/escenas.py`, `camara()`, y `storyboard/animatic.py`, `main()`. |

### D 1 · Montaje de los detalles

Son **estudios aparte**. A resolución de prueba el pulgar de E01 queda levantado del lecho, en E02 los dedos se apoyan sobre el objeto y en E08 el par de pies deja visible al cura desenfocado. Sus renders tardaron respectivamente 18,81, 18,89 y 20,11 s en CPU mientras se calculaba el movimiento. Los tiempos son locales a cada escena y proceden de la hoja de montaje como puntos de partida. Los intervalos de corte y lentes son decisiones propuestas. El instante de salida queda fuera del intervalo. En cada caso se sustituye tiempo del plano, sin alargar la escena.

| Estudio | Intervalo y duración a 24 fps | Imagen y sonido |
|---|---|---|
| E01 · 86 mm | 00:20,00–00:21,00 · 24 cuadros | Separar por un instante los dedos del rostro. Que la respiración continúe sobre el corte. Volver al general al iniciar la mano su recorrido. Dejar el costado bajo la manta. |
| E02 · 60 mm | 00:26,75–00:28,25 · 36 cuadros | Entrar seis cuadros antes del sonido. Los dedos llegan al pequeño objeto contra la laja. Dejar que el roce sobreviva al regreso al rostro. Reservar el cambio de luz para 00:52. |
| E08 · 44 mm | 00:49,75–00:50,50 · 18 cuadros | Ver el pie quieto y la puerta al fondo. Cortar al conjunto en el ataque sonoro de 00:50,50. Si delata quién va a avanzar, conservar todo el silencio en el conjunto. |

No propongo un filtro de pastel. El fundido a mano, el frotado y el esgrafiado del libro pertenecen a la versión pintada. Aquí se trabaja con luz, masa y materia. No se utilizaron ni subieron imágenes del autor.

## E · Mediciones y refutación

**a · Ejecución.** Blender 4.5.18 LTS sin interfaz desde el clon limpio indicado en A. Linux expone tres procesadores lógicos al proceso y una cuota de 200.000 µs por 100.000 µs, equivalente a dos CPU. Usé dos hilos de render. El número de núcleos físicos del anfitrión se desconoce. Límite de memoria de 8 GiB. No hay GPU expuesta. El cronómetro de render incluye la escritura del PNG. El total por toma empieza antes de construirla y excluye el arranque común y la construcción de referencias.

| Toma | Render en CPU | Minutos | Total de la toma | Bytes PNG |
|---|---:|---:|---:|---:|
| E01 | 120,96 s | 2,02 | 123,52 s | 2.378.704 |
| E02 | 127,20 s | 2,12 | 130,25 s | 2.572.517 |
| E08 | 110,45 s | 1,84 | 115,88 s | 1.828.376 |

**b · Cámara.** `tomas.py` arma en memoria las referencias con `escenas.armar()`. Construye por separado las cámaras con la ficha del libro y la función de altura del original. En E08 los 2 m sobre el suelo dan una Z mundial de 1,8465593 m en cámara. Para medir, activa cada escena, evalúa el cuadro 1 y compara los 16 elementos de `matrix_world`, la lente y `sensor_width`. Calcula distancia entre orígenes y ángulo entre ejes ópticos con producto vectorial y escalar. También compara desplazamiento del sensor, proyección, encaje del sensor, tamaño y píxel. El umbral de diferencia es estricto, menor que 0,0001. Un desplazamiento de control de 1 mm en una copia de E01 en memoria produjo Δmáx de 0,0010000467 y el verificador lo rechazó.

| Toma | Lente / sensor (mm) | Δlente / Δsensor (mm) | Máx. Δmatriz | Δposición (cm) | Δmira (°) | Formato |
|---|---:|---:|---:|---:|---:|---|
| E01 | 22 / 36 | 0 / 0 | 0 | 0 | 0 | 1.600 × 1.200 |
| E02 | 22 / 36 | 0 / 0 | 0 | 0 | 0 | 1.600 × 1.200 |
| E08 | 30 / 36 | 0 / 0 | 0 | 0 | 0 | 1.600 × 1.200 |

La etiqueta «1.33:1» de B corresponde al **4:3 exacto** del original, 1,333333… con píxel cuadrado y escala del 100 %. El error de relación frente a cada original es cero. Al reabrir los tres archivos con `cotejo.py` obtuve las mismas diferencias nulas respecto a las cámaras guardadas en `storyboard/escenas.blend`. La plaza contiene 900 objetos y 124 mallas usadas por más de un objeto.

**Apoyos.** En `--verificar` se sigue un vértice bajo de cada malla de contacto en coordenadas mundiales en los 97 cuadros. Se miden la distancia a la cota y la deriva. Una prueba completa de colisiones queda pendiente. Deriva máxima de 0 m en las tres tomas. En E01 la distancia vertical absoluta a la cara superior de la almohada es de 4,19 mm, dentro de los 12 mm de compresión admitidos en esta comprobación interna. En E02 las dos pelvis y en E08 las 58 suelas coinciden con la cota del suelo, con error de 0 m. Esta comprobación adicional no altera el protocolo.

Para comprobar que la quietud del apoyo coexiste con movimiento, comparé los vértices evaluados con el cuadro 1. La frazada de E01 se desplazó hasta 8,97 mm en el cuadro 43. En el 54, el tórax del curandero se desplazó hasta 5,85 mm. En el 72, el rostro del cura llegó a 22,21 mm. Son máximos espaciales de esas mallas en los cuadros indicados. En las copias editables de entrega cambié la ruta de salida a `//render/` junto a cada archivo y repetí el control de cámaras.

**Inspección visual de los PNG a resolución nativa.**

- **E01.** Desde el rincón quedan separados el círculo de piedras y el camastro. La mejilla se hunde levemente en el doblez. Los dedos tocan el jergón. En la pared se distingue la sombra del útil colgado. El pelo aún se lee como una masa compacta. No aparece otra figura.
- **E02.** La falda ocupa el primer término, sin ocultar el área de contacto de la piedra. El curandero tiene ambas manos en las rodillas. El vano soleado recorta su perfil. A esta escala, la cenefa del pecho se interrumpe en algunos pliegues. Nadie asoma en el exterior.
- **E08.** El cura se recorta de cuerpo entero entre dos grupos. Hay separación entre el bonete y el dintel. Las plantas visibles tocan el suelo. Una antorcha se alinea con el sombrero del extremo izquierdo. Se distinguen dos focos lejanos sobre las laderas. No se ve al ente en ninguna de las tres imágenes.

**c · Fuentes.** Véase C. La revisión independiente puede contrastar las cuatro familias de hipótesis sin atribuir valor documental a estas imágenes. **Propuestas de D** · 10 de 10 con las tres preguntas, horas de persona y máquina, herramientas y rutas.

**d · Sin dictamen.** Otra persona sortea el orden antes de mostrar por separado cada par del mismo tamaño y sin etiquetas. Se usan los originales `E01_valores.png`, `E02_valores.png` y `E08_valores.png` de `storyboard/inicios/` y los correspondientes PNG de `codex/render/`. El color de los nuevos cuadros frente al gris de los originales puede dar una pista de procedencia. No se retocó ninguna imagen para ocultarla. Conviene guardar los detalles, este texto y la película para después de la elección.

| Elección del autor | E01 | E02 | E08 |
|---|---|---|---|
| Actual / Codex / ninguna | Pendiente | Pendiente | Pendiente |

Basta fallar uno de los criterios a, b o c para refutar la hipótesis. Si el autor elige esta versión en menos de dos pares, también se refuta. Sin las tres tomas quedaría sin resultado. Solo el autor y quien haga la comparación pueden completar d. No se ha cerrado la prueba ni escrito un resultado por ellos.

## F · Reproducción

**Herramientas.** El servidor principal `download.blender.org` respondió HTTP 403. Se obtuvo la [distribución de Blender](https://www.blender.org/download/lts/4-5/) del espejo FreeDif y se cotejó con la suma de la réplica de RWTH Aachen. Se interrumpió una descarga completa lenta de esta última. Las órdenes efectivas para la instalación temporal fueron las siguientes, con el directorio de trabajo de la consola fuera del repositorio.

```bash
cd /tmp
url=https://ftp.halifax.rwth-aachen.de/blender/release/Blender4.5
curl -fsSLO "$url/blender-4.5.18.sha256"
set -e
mkdir -p /tmp/lts && cd /tmp/lts
f=blender-4.5.18-linux-x64.tar.xz
export f
seq 0 37 | xargs -P 6 -n 1 bash -ec '
  desde=$((10000000*$0))
  hasta=$((desde+9999999))
  if ((hasta>377791067)); then hasta=377791067; fi
  trozo=$(printf "%02d.part" "$0")
  curl -fsSL --retry 4 -r "$desde-$hasta" "https://mirror.freedif.org/blender/release/Blender4.5/$f" -o "$trozo"
  test "$(stat -c %s "$trozo")" = "$((hasta-desde+1))"'
cat *.part > "$f"
grep "$f" /tmp/blender-4.5.18.sha256 | sha256sum -c -
tar -xf "$f"
/tmp/lts/blender-4.5.18-linux-x64/blender --version
export PATH=/tmp/lts/blender-4.5.18-linux-x64:$PATH
```

SHA-256 de Linux x64 · `1109ac2261edee8d1074283ddefc6f150a7590e1d6c73ac00144ce64cc81ffad`. Resultado de `sha256sum` · `blender-4.5.18-linux-x64.tar.xz: OK`.

El primer intento de ejecutar el laboratorio encontró que faltaba Jinja2. Se instalaron exclusivamente los requisitos existentes en un entorno temporal. Desde la raíz del clon se puede repetir así.

```bash
python3 -m venv /tmp/lab006
/tmp/lab006/bin/python -m pip install -r requirements.txt
PATH=/tmp/lab006/bin:$PATH ./lab verificar
```

**Prueba en CPU.** La siguiente es la orden de H. Reconstruye los tres PNG, sin interfaz, con Cycles, 12 muestras fijas, semilla 6006, cuatro rebotes máximos, reducción de ruido Open Image Denoise y AgX. Escribe solo en `codex/render/` de esta prueba. La reproducibilidad se refiere a la escena y los parámetros. El filtrado y los redondeos pueden variar entre procesadores.

```bash
blender -b --factory-startup -P pruebas/P-006_codex_3d/codex/tomas.py -- --tomas E01,E02,E08
```

**Auditoría y vistas externas.** La opción `--verificar` arma y verifica sin renderizar. Guarda escenas editables si se incluye `--guardar`. La última orden produce los insertos a 640 × 480 y cuatro muestras cada uno. Son estudios aparte de los inicios de B. Para las pruebas de automatización se indica a Blender que devuelva un código de error si el script falla.

```bash
D=pruebas/P-006_codex_3d/codex
blender -b --factory-startup --python-exit-code 1 -P "$D/tomas.py" -- --verificar --guardar /tmp/p006-escenas
blender -b --factory-startup --python-exit-code 1 -P "$D/cotejo.py" -- /tmp/p006-escenas
blender -b --factory-startup --python-exit-code 1 -P "$D/tomas.py" -- --detalle --previa --salida /tmp/p006-detalles
```

**Producción GPU propuesta.** Cycles con un máximo de 256 muestras, mínimo 32, umbral adaptativo 0,012 y ocho rebotes. Requiere un dispositivo del tipo elegido. Se admiten los identificadores `OPTIX`, `CUDA`, `HIP`, `ONEAPI` o `METAL` según la plataforma. En esta máquina la prueba negativa de E01 terminó con estado 1 y `Se necesita una GPU OPTIX. Perfil de producción cancelado.`. No hay mediciones de aceleración ni imágenes producidas con GPU. Blender también avisó de que la caché de extensiones en el directorio personal era de solo lectura. Rigify y Cycles funcionaron.

```bash
blender -b --factory-startup --python-exit-code 1 -P "$D/tomas.py" -- --perfil produccion --backend OPTIX --salida /tmp/p006-gpu
```

**Acercamiento aparte.** `acercamiento.py` usa el archivo editable guardado arriba. La cámara duplicada recorre los primeros cuatro segundos del avance hacia el umbral. El recorrido completo de referencia sería del 30 % en 36 s. En este tramo lento, entre los segundos 14 y 18 de E08, el cambio visible se concentra en la inclinación del cura y las llamas. Se renderizan 96 cuadros distintos a 24 fps y 384 × 288, dos muestras por cuadro. Es una prueba de ritmo. Puede haber fluctuaciones del grano y del filtro de ruido. Se monta con las funciones de ambiente nocturno y fuego de `storyboard/montaje.py`, en dos canales, sin voz, mediante Python con NumPy, Pillow y ffmpeg, ya usados por el animatic. Es una mezcla provisional nueva. No se recibió un clip audiovisual que auditar.

```bash
blender -b --factory-startup /tmp/p006-escenas/E08.blend --python-exit-code 1 -P "$D/acercamiento.py" -- /tmp/p006-mov
python3 "$D/acercamiento.py" /tmp/p006-mov
```

La segunda orden protege un MP4 existente. Para otra ejecución se elige un directorio vacío. Las escenas y este video quedan fuera del repositorio.

**Alcance.** Cero archivos cambiados fuera de `pruebas/P-006_codex_3d/codex/`. No se añadieron mallas base de terceros, imágenes de referencia, HDRI, grabaciones ni dependencias al proyecto. Blender y su complemento Rigify se usan desde la distribución [bajo GPL](https://www.blender.org/about/license/). El código crea geometría y texturas locales. Los archivos de trabajo grandes y el video quedan fuera de Git.
