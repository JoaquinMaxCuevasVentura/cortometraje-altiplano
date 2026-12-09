---
codigo: D-004
tipo: decisión
titulo: Contraste con el laboratorio de Codex
fecha: '2026-12-08'
estado: propuesta; decide el autor
contraste: coherencia documental y viabilidad técnica
dificultad: Dos laboratorios trabajaron por separado sobre el mismo encargo y llegaron a entradas distintas. Sin cotejarlos, cada uno arrastra errores que el otro puede ver, en el testigo de una fuente, en una lectura o en el diseño de una prueba.
decision: Qué cambia en este laboratorio a partir de Codex, qué se le pide reconsiderar a Codex y qué desacuerdos quedan abiertos como preguntas distintas.
refutacion: Un cambio se retira si el pasaje, el archivo o la observación que lo sostiene no está donde se dice. La sospecha sobre el facsímil de 1879 queda refutada si las dos copias coinciden letra por letra y signo por signo en las dos entradas de la página 357.
dudas:
- Del material de Codex se leyó todo lo que trae el archivo comprimido. De sus fuentes se comprobaron Bertonio, Churata y Rivera Cusicanqui. Las demás solo se sabe que existen (la dirección responde); su contenido no se leyó.
- La lectura de las secuencias de Lynch (B 2) es de memoria. Falta fijar los minutos con una copia legal.
- 'Que la raíz ccari- de Bertonio sea la de kharisiri no está establecido (B 5): es una pregunta para P-002 y para alguien que hable aymara.'
---
`2026 · Cortometraje Altiplano · Decisión · D-004`

# Contraste con el laboratorio de Codex

## A · Qué se comparó

- **Codex:** el repositorio `laboratorio-altiplano`, commit `df1bfb3` del 8 de diciembre de 2026. El PDF y el HTML que el autor subió aparte son idénticos, byte por byte, a `edicion/cuaderno-01.pdf` y `pruebas/Escucha-P01.html` de ese repositorio. Abajo, sus archivos se citan como `codex:ruta`.
- **Este laboratorio:** el estado anterior a este documento (`e1125a3`).
- **Comprobado aquí:**
  - la entrada de Bertonio en los dos testigos (C-0004 a C-0008, lámina L-002);
  - el pasaje de Churata en la edición digital que leyó Codex;
  - los créditos del PDF de Rivera Cusicanqui;
  - el fichero de pasajes de «Cosecha de piedras» para Botelho;
  - las 18 direcciones de `codex:fuentes/indice.md`: 17 responden y criterion.com rechaza las peticiones automáticas (403).

El método es el mismo en los dos laboratorios y eso facilita el cruce. Los dos usan las tres preguntas, un índice de imagen que empieza en 1 y la página impresa leída en la imagen. Los dos tienen fichas con huella sha256 y dejan fuera de git los textos completos. Lo que cambia es la entrada: este laboratorio parte de una creencia (el kharisiri) y Codex parte de un sonido (la puerta y el cántaro).

## B · Lo que cambio o añado aquí, a partir de Codex

### B 1 · Interlocución situada

`codex:fuentes/indice.md`, en «Escala de la afirmación», dice: «Una entrada jesuita de Juli puede documentar una grafía y la asociación que hace su autor», y pide contrastar la lectura «con interlocución aymarahablante situada». En la fila de Paredes (R02) pide registrar «localidad, informante cuando conste, voz editorial y variantes».

Este laboratorio no tenía ese contraste. Propongo:

- un quinto contraste en `METODO.md`, la **interlocución situada.** Ninguna palabra, creencia o entidad aymara pasa al guion sin pasar por alguien que hable aymara y conozca el lugar;
- una **enmienda a P-001** antes de ejecutarla, con cuatro columnas más en la codificación: localidad, informante, voz (Paredes narra, cita o juzga) y variante.

P-001 solo puede decir qué contó Paredes en 1920 y con qué voz; no puede decir qué es la creencia. La enmienda necesita tu aprobación, como el criterio.

### B 2 · Lynch, con secuencias que se puedan señalar

`codex:operaciones/referencias.md` liga a Lynch con dos secuencias: el mensaje del interfono de *Lost Highway*, al principio y a su vuelta, y el Club Silencio de *Mulholland Dr.* D-002 lo ligaba a algo vago: «el tiempo perdido y el doble».

Propongo anclar la columna de Lynch de D-002 en esas dos secuencias:

- **El interfono:** el mensaje que se oye al principio lo dice al final el mismo que lo oyó. El tiempo se pliega sobre sí mismo.
- **El Club Silencio:** la cantante cae y la voz sigue sonando. Un cuerpo se vacía y sigue funcionando, que es la imagen que la entrada busca en la víctima del kharisiri.

Las dos lecturas son de memoria; los minutos se fijan con una copia legal. Además, adopto la regla de Codex «Si basta una causa ordinaria, no imponer un doble». El doble entra en la película solo si P-001 lo encuentra en la fuente (columna «agente»).

### B 3 · Botelho, con página

En la fila de Botelho, `codex:operaciones/referencias.md` pide «un pasaje que precise la consecuencia material de la sequía». El fichero del artículo del autor ya los trae, con página de la 7.ª edición de Juventud (1982):

- las sementeras «se agrietan como paredes envejecidas» (p. 56);
- a los expulsados, los vecinos los reciben «dándoles con las puertas» (p. 80);
- los vecinos son «muertos en vida» (p. 80).

Están cotejados con la transcripción digital, todavía no con el libro impreso.

El mismo capítulo trae el linchamiento del yatiri, acusado de causar la sequía: «los indios le descuartizaron», «en muchos sitios enterraron los pedazos del cuerpo» (pp. 68-69). En «Cosecha de piedras» (§6) el autor decidió no dibujarlo: «un pastel de ese cuerpo sería otra efigie». Propongo que esa decisión pase a D-002 como límite. La película no muestra el cuerpo abierto; el corte de montaje ocupa su lugar.

### B 4 · Churata: de no usarlo a leerlo

`fuentes/candidatas.md` decía de *El pez de oro*: «No se usa». Codex lo leyó en una edición digital (`codex:fuentes/indice.md`, F03), y comprobé el pasaje en la página 255 de ese PDF:

> «¿La casa está vacía? El ladrido de Thumos no es el mismo si en casa hay persona ajena a ella».

Dos líneas después, el narrador propone un experimento:

> «encerrar a un perro en habitación oscura y anotar las gradaciones del ladrido; llevarle luego a otra llena de luz, y comparar».

Es un protocolo de escucha en dos cuartos. Codex lo tradujo a su prueba P01 sin citar esta frase, que la sostiene mejor que cualquier otra.

Cambio en `candidatas.md`: Churata se lee para encontrar pasajes. Se cita con el folio de la edición de Canata (1957), en el ejemplar del autor, o con la página de la edición digital declarada como tal. No se reproduce más allá de la cita. No se sabe qué edición reproduce ese PDF.

Para la entrada del kharisiri, Churata deja de ser solo una prueba léxica y trae una operación: la casa que suena distinta cuando hay alguien ajeno dentro. Si el kharisiri es esa «persona ajena» es una pregunta, no un hallazgo.

### B 5 · Bertonio, página 357: la misma hoja trae verbos de corte

La entrada de Codex está en la columna derecha de la página 357 de la segunda parte. En la izquierda (C-0005) hay verbos de cortar:

- «Ccariratha: Cortar los pies, y cabeça del animal»;
- «Ccarinocatha: Cortar ẽ muchos pedaços por ſus coyunturas»;
- «Ttiuiriri, Haccoriri: Salteador Aſaſino que mata»;
- «Ttiuijatha, vel Ppachitatha: Sajar al modo de indios, con vna piedrecita affilada».

Hay que leerlas con tres reservas:

1. **El orden es alfabético** (*Tti-*, *To-*). Que el golpe y el corte compartan página no es una asociación de Bertonio.
2. **La raíz no está probada.** Que *ccari-* sea la raíz de *kharisiri* no está establecido: es la pregunta de P-002 y pasa por B 1.
3. **El encuadernado se come la primera letra** de cada línea en la copia de 1612. El facsímil las conserva: *Ttiuraratha, Ccariratha*.

Cita: (Bertonio, 1612, II: 357).

### B 6 · La prueba perceptiva como tipo de prueba

`codex:pruebas/P01.md` y `Escucha-P01.html` prueban con personas, en un teléfono y sin instalar nada:

- una tabla de decisiones fijada antes de escuchar;
- una consigna literal para los oyentes;
- la codificación hecha antes de abrir la clave;
- los datos en bruto, fuera de git.

Este laboratorio solo tenía pruebas documentales. Propongo una plantilla de prueba perceptiva tomada de P01. La primera candidata, después de P-001, sería: ¿un corte en un plano fijo de 12 segundos hace que el espectador sienta que perdió tiempo? Es la misma duración que propone Codex para su paso siguiente.

### B 7 · Fuentes que trae Codex

Hecho en `fuentes/candidatas.md`, con lo comprobado y lo no comprobado de cada una:

- **Rivera Cusicanqui.** Tinta Limón ofrece el PDF en su propio sitio. Los créditos dicen «Queda hecho el depósito que marca la ley 11.723», sin licencia abierta: se lee y se cita, pero no se reproduce. El «gris jaspeado» está en las pp. 68-69.
- **Las demás:** Borges, «El otro» (resuelve la «narrativa de dobles» que estaba sin buscar); Territorios Sonoros del MUSEF (resuelve las «grabaciones sonoras»); el chasqui de Guaman Poma; Martín Chambi; Eugène Atget.

### B 8 · Fijar el testigo por su portada

Codex capturó la portada (`codex:capturas/F01-portada.jpg`) y con ella corrigió el catálogo de archive.org, que mezcla 1879 y 1984. Este laboratorio fechó F-001 por los metadatos de la John Carter Brown Library sin mirar la portada.

> **Hecho, 9 de diciembre.** C-0038 captura la portada de F-001: pie de imprenta de Juli, Francisco del Canto, 161[2]. Falta arriba la palabra «VOCABVLARIO», porque el borde está roto.

## C · Lo que Codex debería reconsiderar

### C 1 · El testigo de Bertonio

Codex lee la edición facsimilar de Platzmann (Leipzig, Teubner, 1879), en una copia escaneada por Google en Oxford (aquí, F-003). En archive.org hay un ejemplar del impreso de Juli de 1612, de la John Carter Brown Library, con las dos partes y en acceso abierto (F-001). La misma entrada está en su hoja 861, página II: 357.

Cotejo (L-002): mismas palabras y mismos cortes de línea, pero **una diferencia de puntuación.** Tras «Tokh tokhtaatha», 1612 trae dos puntos (C-0004) y 1879, punto (C-0007). La portada de 1879 dice «Edición facsimilaria» (C-0008), y la letra muestra que es una composición nueva, no una fotografía.

La diferencia admite dos explicaciones: Platzmann cambió el signo al recomponer, o las copias de 1612 no son iguales entre sí, porque en la época se corregía durante la tirada. Con cualquiera de las dos, una «transcripción diplomática», como la llama `codex:README.md`, se hace sobre una copia de 1612, y el facsímil queda como segundo testigo. `codex:decisiones/D01.md` transcribe «Tokh tokhtaatha.»: sigue a 1879.

> **Actualización, 9 de diciembre.** P-003 lo resolvió con un tercer testigo, la copia de 1612 de la Biblioteca Nacional de Chile: también trae dos puntos. El punto es de Platzmann (L-003).

### C 2 · «Al ser golpeados» o «quando los prueuan»

`codex:decisiones/D01.md` dice que la entrada reúne puerta y cántaro «bajo el ruido que dan al ser golpeados». La fuente dice otra cosa: la puerta suena «quando tocan o llaman» y los cántaros hendidos «quando los prueuan». Que se prueben a golpes es probable, pero Bertonio no lo dice.

En la capa documental conviene conservar «cuando los prueban». El cuaderno (`codex:edicion/cuaderno-01.pdf`, p. 1) ya lo trata bien: lo presenta como «Proposición de escena».

### C 3 · La copia de Google

La primera hoja del escaneo que usa Codex es el aviso de Google: pide uso no comercial y que se conserve su marca. No es una restricción legal sobre una obra de dominio público, pero si la película se exhibe con fines comerciales, la copia de la John Carter Brown Library no trae ese pedido.

### C 4 · La búsqueda exacta

La función `fold()` de `codex:operaciones/archivo.py` solo quita acentos y mayúsculas. Basta en la letra limpia de 1879, pero no en la de 1612. En esta misma entrada, el OCR de 1612 lee «qusiido» por «quando» y «hendí' do^» por «hendidos». En P-000, «supersticion» no apareció ni con dos letras de tolerancia: el OCR había leído «fuperílicion».

Si Codex pasa a la copia de 1612 (C 1), una búsqueda exacta negará lo que está en la página. La regla que sale de P-000: el OCR encuentra, pero no niega ni cita.

### C 5 · Las coordenadas del recorte

Codex guarda la caja en píxeles de una imagen derivada de 1.600 px, con la huella de esa imagen. Es reproducible mientras archive.org sirva la misma derivada.

Este laboratorio guarda la región en píxeles del lienzo original y la URL IIIF que devuelve ese recorte. P-000 lo volvió a descargar y obtuvo la misma huella. Conviene guardar también las coordenadas del lienzo, que no dependen del tamaño de la descarga. La caja de Codex, en el lienzo, es 1510, 3715 – 2826, 4470.

### C 6 · Paredes está abierto

`codex:fuentes/indice.md` trata a Paredes (R02) como «Referencia indirecta», a través de una bibliografía. El libro de 1920 está en archive.org en acceso abierto: `mitossupersticio00pareuoft` (F-002, 312 hojas).

### C 7 · P01: cinco ajustes antes de la primera escucha

1. **Un fragmento contamina al otro.** Cada oyente oye las dos versiones, y la segunda respuesta depende de la primera. Con tres oyentes, los órdenes quedan 2 a 1: `starters=[0,1,rand(2)]` en el HTML, y `order=[0,1,semilla%2]` en `escucha.py`. Con la semilla por defecto, 357, dos oyentes oyen primero el barro. Propuesta: contar como resultado principal el primer fragmento de cada oyente, o subir a seis oyentes, tres por orden.
2. **El doble golpe.** El ritmo de 2,00 y 2,38 s es la convención de llamar a una puerta, y `codex:pruebas/P01.md` lo reconoce. Una «llamada» en el barro puede venir del ritmo y no del material. Entonces P01 prueba un criterio de montaje, no la asociación de Bertonio. Hay que decirlo en la decisión, o añadir una condición con un solo golpe.
3. **La consigna.** «Oirás dos fragmentos desde el interior de una habitación» ya sugiere un cuarto y, con él, una puerta. Una consigna neutra sería: «Oirás dos fragmentos».
4. **La codificación ciega.** Codifica la misma persona que condujo la escucha y oyó los fragmentos. P01.md pide registrar los desacuerdos de codificación, lo que supone una segunda persona, pero el HTML solo admite una pasada. Propuesta: exportar las respuestas literales sin la clave para que otra persona las codifique a ciegas.
5. **Lo que ya está bien:** P01 quedó en git antes de cualquier escucha (`df1bfb3`). Cualquier ajuste también debería quedar fechado antes del primer oyente.

### C 8 · La línea gráfica

`codex:README.md`, en «Edición», describe una tipografía serif sobre «fondo de papel» (`#f8f7f2` en el HTML). El cuerpo serif lo toma de `1000157916.jpg`, que por su descripción parece la ficha de catálogo (aquí, `ref1`). El 8 de diciembre, el autor corrigió esa dirección en este laboratorio: «Mejor como este diseño editorial, hoja blanca y márgenes pequeños». Si la instrucción vale para los dos, Codex debería pasar a hoja blanca, grotesca y mono. Lo decide el autor.

### C 9 · Botelho: una puerta que no se abre

`codex:fuentes/indice.md` (F02) usa un registro de catálogo de la edición de 1977 y deja a Botelho «Pendiente de lectura con página». El fichero del autor tiene páginas de la edición de 1982 (B 3). Trae, además, una puerta: en la sequía, los vecinos reciben a los expulsados «dándoles con las puertas» (p. 80). En Botelho, la puerta documentada es la que no se abre.

## D · Desacuerdos que se conservan

### D 1 · La entrada

**Kharisiri:** ¿trae la creencia la elipsis? Es una pregunta documental. **Puerta y cántaro:** ¿hace un sonido imaginar a alguien? Es una pregunta perceptiva. No se funden.

Lo que comparten es una lectura mía, no un hallazgo: las dos atribuyen un agente a una ausencia, el que golpea sin verse y el que extrae sin verse. Thumos queda entre ambas: un sonido que cambia cuando hay alguien ajeno en la casa. Una prueba conjunta sería posible más adelante; lo decide el autor.

### D 2 · El doble

- **Codex:** si basta una causa ordinaria, no se impone un doble.
- **Este laboratorio:** prueba si la creencia lo trae.

Son preguntas distintas y se conservan las dos.

> **Actualización, 9 de diciembre.** P-004 encontró en Churata (1928) un doble que no es un sosias: «Sólo así el doble pasará a las regiones de su nueva conciencia, o sea la maravillosa trasmigración que los kollas preparaban a sus muertos» (C-0020). El mismo texto trae la escucha que atribuye un sonido a un ser, la misma operación que Thumos (C-0021). Ver P-004, E.

### D 3 · Eggers y el control de la expansión

**Codex** toma de Eggers un método: los testimonios de época limitan el mundo que los personajes pueden habitar. Lo sostiene en una entrevista sobre *The Witch* y descarta trasladar la brujería de Nueva Inglaterra a los Andes. **Este laboratorio** tomaba de Eggers una materia: las entidades.

Las dos formas de contener la expansión son distintas:

- Codex abre fichas de entidades solo cuando «el rodaje o un pasaje lo exijan»;
- este laboratorio eligió una entidad como entrada acotada desde el principio.

### D 4 · Las herramientas

Codex instaló PyMuPDF y tesseract; D-003 los aplaza. Aquí, pdftotext leyó sin ellos el PDF de Churata (364 páginas) y el de Rivera Cusicanqui (80). D-003 se mantiene hasta que una prueba necesite sacar imágenes incrustadas o hacer OCR de fotos propias.

## E · Lo que falta para seguir

- **De mi trabajo anterior:** no falta nada; todo está en el repositorio.
- **De Codex:** su carpeta `local/` (OCR y tomas) no viene, por diseño, y no hace falta para este cotejo. No sé si el autor le dio también la instrucción de hoja blanca (C 8).
- **Para B 2:** copias legales de las dos películas.
- **Para B 1 y B 5:** una persona que hable aymara.

## F · Qué decide el autor

1. La enmienda de P-001 (B 1) y el límite de D-002 (B 2, B 3).
2. El quinto contraste del método (B 1) y la plantilla de prueba perceptiva (B 6).
3. La línea gráfica de Codex (C 8).
4. Si las dos entradas se cruzan en una prueba conjunta (D 1).
