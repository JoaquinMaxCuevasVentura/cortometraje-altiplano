---
codigo: D-003
tipo: decisión
titulo: Qué herramientas externas entran, y cuándo
fecha: '2026-12-08'
estado: propuesta; decide el autor
contraste: viabilidad técnica
dudas:
- La existencia, las estrellas y la fecha de actividad de cada repositorio se comprobaron el 8 de diciembre de 2026 con la búsqueda de GitHub (bitacora/2026-12-08_repositorios_verificados.json). No se leyó su código ni se instaló ninguno.
- Las capacidades descritas salen de la descripción de cada repositorio o de la lista que trajo el autor. Ninguna se probó aquí.
---
`2026 · Cortometraje Altiplano · Decisión · D-003`

# Qué herramientas externas entran, y cuándo

## A · Regla

Una herramienta entra cuando una prueba la pide: tiene que resolver una dificultad que ya apareció, permitir una decisión concreta y poder fallar a la vista. Mientras tanto, se anota con la condición que la haría entrar. La regla vale para la herramienta propia (`herramientas/LEEME.md`) y para las ajenas.

## B · Veredicto para la primera entrada

**Para P-001 no hace falta ninguna pieza externa.** La entrada necesita buscar en el OCR de un libro abierto, ver hojas, recortar con procedencia y armar una hoja de contactos. Eso ya lo hace `./lab` con lo que trae el entorno, y P-000 lo comprobó. De la lista del autor se adoptan tres **convenciones,** que no son programas, y se aplazan las piezas que una prueba concreta podría pedir.

| Se adopta | Qué es | Cuándo se usa |
|---|---|---|
| AGENTS.md corto | Reglas mínimas para Codex y otros agentes; los procedimientos van en `METODO.md` y `herramientas/LEEME.md` | Ya |
| Congelar el corpus antes de mirar | Es el preregistro de cada prueba (patrón de Imbad0202/academic-research-skills-codex) | Ya |
| Fountain para el guion | Texto plano versionable, con diferencias legibles entre versiones; se maqueta en Courier Prime | Cuando haya un fragmento de guion que probar |
| JSON Canvas para tableros de relaciones | Formato abierto (.canvas) que Obsidian abre y Git versiona | Cuando una operación pida un tablero, no antes |

## C · Lo que se aplaza, con su condición

| Pieza | Comprobación (8 dic. 2026) | Qué resolvería | Entra si… |
|---|---|---|---|
| PyMuPDF | Existe; 11.262 ★; AGPL-3.0 | Rapidez y extracción de imágenes incrustadas en PDF | un PDF local necesita sacar figuras incrustadas o `pdftoppm` y `pdfplumber` no alcanzan |
| jjjake/internetarchive (librería oficial) | Existe; 1.940 ★; AGPL-3.0 | Descargas masivas con comprobación de sumas | una prueba necesita bajar ítems enteros; hoy solo bajamos OCR y recortes |
| tesseract (no estaba en la lista) | No instalado | OCR de capturas propias, por ejemplo de un libro en préstamo | el autor trae capturas sin texto. Es más liviano que surya |
| amietn/vcsi o el ffmpeg instalado | vcsi existe; 648 ★ | Hojas de contactos de video con código de tiempo | se desarme una secuencia de Lynch o de Eggers con una copia legal del autor. Los fotogramas quedan fuera de git |
| kajisho5/ffmpeg-skill | Existe; 15.045 ★ | Disciplina para editar video y audio: medir, ensayar y no sobrescribir | el laboratorio empiece a cortar video o sonido |
| paulnasca/paulstretch_python | Existe; 536 ★; sin licencia declarada | Estirar unos segundos de viento o de un pinquillo hasta volverlos atmósfera | haya una prueba sonora preregistrada. La falta de licencia es una duda |
| mchl-schrdng/antipode-audio | Existe; 5 ★ | Drones y texturas desde recetas versionables | lo mismo, y si paulstretch y ffmpeg no alcanzan. Es muy joven |
| bassimatte/mantice | Existe; 13 ★ | Drones procedurales | igual que antipode-audio |
| obsidianmd/obsidian-skills | Existe; 57.202 ★ | Enseñar a un agente las notas, bases y lienzos de Obsidian | el autor trabaje en Obsidian. Las fichas del laboratorio ya son compatibles: Markdown con propiedades YAML |
| feicaiclub/previz y Dogwind221/DWcinematic-whitebox | Existen; 19 y 5 ★ | Previsualizar encuadres en caja blanca (Three.js, Blender) | se pruebe un encuadre o un recorrido. Blender no está instalado |
| koosoli/OpenShotDesigner e inkadra/inkadra | Existen; 57 y 26 ★ | Planificación de rodaje y tableros | se llegue a la producción |
| ludovicchabant/Jouvence y eprovst/wrap | Existen; Jouvence sin actividad desde 2020 | Maquetar Fountain | haya guion; antes, ver si basta la maqueta propia |

## D · Lo que se descarta ahora

| Pieza | Por qué |
|---|---|
| mhalle/digitized-books | Existe, pero con 0 ★, y repite lo que ya hace `./lab`. Dice resolver el paso de la hoja a la página impresa, y P-000 mostró que en el Bertonio esa respuesta no puede ser automática: archive.org solo da número en el 48 % de las hojas y 97 números se repiten entre las dos partes. La página se lee en la imagen. Solo se probaría si la herramienta propia fallara donde esta promete |
| Servidores MCP de Internet Archive (cyanheads, natemoo93/whatiiif-mcp) | Ya hay acceso directo, documentado y probado. Un MCP añade una capa y consume contexto sin resolver una dificultad nueva |
| ClaudioMartino/IIIF-Downloader y cobanov/contact-sheet | Hacen lo que ya hace `./lab`, pero sin ficha de procedencia ni línea gráfica |
| GoRenku/cinema-analyze y GoRenku/studio-skills | cinema-analyze arma un informe genérico del lenguaje visual a partir de fotogramas de Film Grab. Desarmar las referencias es el trabajo del laboratorio, y delegarlo mete un sesgo ajeno. studio-skills impone su propio flujo y sus carpetas. Tienen 3 y 2 ★ |
| PixPlot | Pesado, con aprendizaje automático. Solo tendría sentido con cientos de imágenes. Las versiones que nombra la lista, YaleDHLab/pix-plot y XLabCU/pix-plot, **no aparecen** en la búsqueda; sí aparece digitalmethodsinitiative/dmi_pix_plot (5 ★) |
| datalab-to/marker, docling, datalab-to/surya | Convierten libros enteros a Markdown u OCR con modelos pesados. El laboratorio no guarda textos completos, y para OCR de capturas basta tesseract |
| Ar9av/obsidian-wiki | Propone su propio sistema de memoria, que choca con la estructura de fichas y pruebas |
| fuzheado/Internet-Archive-AI-Skills | 0 ★; cubre lo que ya cubre la herramienta |
| internetarchive/internet-archive-skills | La lista la presenta como skill oficial de Internet Archive. **No aparece** en la búsqueda de GitHub: no se puede tratar como fuente |
