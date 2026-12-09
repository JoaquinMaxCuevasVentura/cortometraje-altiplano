---
codigo: D-005
tipo: decisión
titulo: Qué repositorios entran, para qué y cuándo
fecha: '2026-12-09'
estado: propuesta; decide el autor
contraste: viabilidad técnica y coherencia documental
dudas:
- Se comprobaron desde este entorno el 9 de diciembre de 2026. Un sitio que hoy bloquea las peticiones automáticas puede abrirse mañana, o al revés.
- De la mayoría solo se comprobó que responden. Los ítems concretos se comprobaron en Memoria Chilena, el IAI, el CREM, Persée, MUSEF, The Met, Wikimedia Commons y Wellcome.
---
`2026 · Cortometraje Altiplano · Decisión · D-005`

# Qué repositorios entran, para qué y cuándo

## A · Regla

Es la misma que para las herramientas (D-003): **un repositorio entra cuando una pregunta abierta lo pide.** Mientras tanto se anota con la condición que lo haría entrar. Tenerlo a mano no es razón.

Y una regla de acceso: **si un sitio bloquea las peticiones automáticas, no se esquiva el bloqueo.** Ningún desafío de Cloudflare, de Anubis o de AWS se intenta saltar. Se usa su API oficial si está abierta. Si no, el autor lo consulta en su navegador y trae capturas, que entran en modo local (`./lab fuente nueva local:`).

## B · Lo que se comprobó

| Cifra | Qué |
|---|---|
| 34 | Direcciones probadas en una primera ronda; después, las API y los ítems concretos. Abajo se cuentan repositorios |
| 18 | Responden: Memoria Chilena, IAI (su API), CREM, Persée, Wellcome y su API, la API de la Biblioteca del Congreso, Wikimedia Commons, la API de objetos de The Met, David Rumsey, PARES, MUSEF, ABNB, BDPI, Fuentes Históricas del Perú, FLACSO (sitio), Cervantes Virtual, repositorio PUCP, UbuWeb |
| 11 | Bloquean las peticiones automáticas: Gallica (también su IIIF y su búsqueda), BHL, Europeana, HathiTrust, AméricaLee, Biblioteca Digital Hispánica, ICAA, repositorio de FLACSO, JCB Luna, British Library EAP, la web del IAI (no su API) |
| 4 | No conectan: BNP, Cinemateca Boliviana, `musef.org.bo` (el museo está en `musef.gob.bo`) y `pares.mcu.es` (PARES se mudó a `pares.cultura.gob.es`) |
| 1 | Pide clave: Freesound (401) |

## C · Entra ya

**Memoria Chilena** (Biblioteca Nacional de Chile). Tiene el Bertonio de 1612 completo, «2 t. en 1 v.», declarado «Patrimonio cultural común», en un PDF de 170 MB (F-004).

Entró por una pregunta abierta, la de D-004 (C 1): ¿el punto de Platzmann es suyo o de otra copia de 1612? P-003 la respondió: las dos copias de 1612 traen dos puntos; el punto es del facsímil. De paso encontró una variante entre las dos copias: un folio impreso «393» en la de Chile y «363» en la de la JCB.

Una reserva: el PDF es de 2005, a 144 ppp. Alcanza para leer un signo comparándolo con otros, pero no sobra.

## D · Listos para entrar, cada uno con su condición

| Repositorio | Lo comprobado | Entra si… |
|---|---|---|
| **IAI, Berlín** (entró el 9 de diciembre con P-004: F-005 y el origen `iiif:` de `./lab`) | El *Boletín Titikaka* está en acceso abierto con IIIF (Presentation 2 e Image 2). **Hay 10 números, del 25 al 34** (diciembre de 1928 a 1930), de 5 páginas cada uno; no los 34 que decía la lista. La web bloquea a los robots (Anubis), pero la API abierta responde (`/viewer/api/v1/index/query/`, `/records/{PI}/manifest/`). El periódico es el PI `898746841`; hay también una «Editorial Titikaka» (`898744288`) | se abre una pregunta de Churata que pida textos fechados de 1928-1930. Hace falta una pequeña ampliación de `./lab`: leer manifiestos IIIF genéricos, no solo los de archive.org. Los derechos de cada texto, por verificar: Churata murió en 1969 |
| **CREM-CNRS, París** | «Musique Aymara de Bolivie», de Louis Girault: grabado entre 1953 y 1957, publicado en 1959 (BAM, LD-355), 10 piezas, 15 min 31 s. **Solo metadatos:** derechos «Restreint (enregistrement édité)», no se puede escuchar desde el archivo. Hay cinco colecciones de Bolivia, entre ellas las misiones de Girault de 1959-1964 | hay una prueba sonora. Para escuchar, el disco o un permiso |
| **Persée** | El estudio de Raoul y Marguerite d'Harcourt, «La musique des Aymara sur les hauts plateaux boliviens», *Journal de la Société des Américanistes*, 48 (1959): 5-133, abierto (`doi:10.3406/jsa.1959.1189`). El CREM lo enlaza a la colección de Girault | lo mismo: es la fuente escrita para leer antes de escuchar |
| **Wellcome Collection** | Su API de catálogo y su IIIF responden. Para «unto humano» devuelve ruido en inglés: una búsqueda útil tiene que estar bien formulada | P-001 encuentra el destino de la grasa (columna `destino_grasa`) y hace falta su contexto médico o farmacéutico |
| **Biblioteca del Congreso (EE. UU.)** | La API JSON responde, lenta (unos 40 s) | llega la etapa de lugar: mapas y fotografías |
| **Wikimedia Commons** | La API responde. Hay figuras de Posnansky, *Guía general ilustrada para la investigación de los monumentos prehistóricos de Tihuanacu* | una prueba pide Tiwanaku o las chullpas en imagen |
| **The Met** | La API de objetos responde y marca el dominio público (`isPublicDomain`). **Su búsqueda devuelve 410:** fue retirada | lo mismo; hay que llegar con el número del objeto |
| **PARES** (Archivo General de Indias) | Responde en su dominio nuevo. Sin API | se abre una pregunta histórica sobre extirpación de idolatrías en Charcas. Consulta a mano, con sus condiciones de uso |
| **MUSEF** | Responde en `musef.gob.bo`; Territorios Sonoros existe. Los catálogos que nombra la lista (*Muñecas*, *Almas de la piedra*, las *wak'as*, *Mama yakux kawsan*) **no aparecen** en la página de publicaciones, que puede cargarlos con JavaScript: sin comprobar | llega la dirección de arte. Los catálogos, para consultar; sus fotografías tienen derechos |
| ABNB, BDPI, Fuentes Históricas del Perú, Cervantes Virtual, repositorio PUCP, David Rumsey | Responden. No se comprobó ningún ítem | una pregunta los pida |

## E · Solo a mano, por el autor

Gallica, BHL, Europeana, HathiTrust, AméricaLee, la Biblioteca Digital Hispánica, ICAA, el repositorio de FLACSO, JCB Luna y el Endangered Archives Programme bloquean las peticiones automáticas desde aquí. En Gallica el bloqueo alcanza también su IIIF y su búsqueda. Si una pregunta los pide, el autor los consulta en su navegador y trae capturas o PDF, que entran en modo local con su URL.

Lo que la lista dice de ellos queda **sin comprobar:**

- los 461 legajos de EAP160;
- las fotografías de Créqui-Montfort;
- la colección *Subterranean Worlds* de la JCB;
- el *Boletín Titikaka* en AméricaLee.

## F · Con reservas

- **UbuWeb.** Aloja obras sin un permiso claro de sus autores. Sirve para ver y escuchar, nunca como material del corto.
- **Freesound.** Necesita clave, y sus licencias Creative Commons varían, algunas no comerciales. Si una prueba sonora lo pide, la clave se pide con el formulario seguro del entorno y cada sonido entra con su licencia anotada. Las grabaciones propias, como las de P01 de Codex, van primero.
- **Biblioteca del Bicentenario de Bolivia.** Cerruto, Sáenz, Bascopé y Zamudio en ediciones críticas. Salvo Zamudio, son obras con derechos vigentes: se leen y se citan, no se reproducen.
- **HathiTrust.** Además del bloqueo, muchos volúmenes escaneados por Google solo se abren completos desde EE. UU.

## G · Lo que la lista decía y no se sostiene

1. **«Los 34 números originales del Boletín Titikaka» en el IAI:** hay 10, del 25 al 34.
2. **«musef.org.bo»:** no conecta; el museo está en `musef.gob.bo`.
3. **«pares.mcu.es»:** responde 503; PARES está en `pares.cultura.gob.es`.
4. **The Met:** la API de búsqueda fue retirada; queda la de objetos.
5. **«Tus scripts de recorte funcionan directo»:** no del todo. `./lab` lee los manifiestos IIIF 3 de archive.org. El IAI sirve IIIF 2, y Gallica no responde desde aquí. Hace falta un lector IIIF genérico, que se escribe cuando una prueba lo pida.
6. **Girault en el CREM:** las fechas son correctas (1953-1957), pero el archivo solo da los metadatos; la grabación no se puede escuchar desde ahí.
7. **«sources/raw/» y PyMuPDF:** es la convención de Codex. Aquí el equivalente es `fuentes/_cache/` con `url:` o `local:`. P-003 manejó un PDF de 901 páginas y 170 MB con pdfimages y pdftoppm, sin PyMuPDF (D-003 se mantiene).

## H · Qué decide el autor

1. Si abre una pregunta de Churata que use el *Boletín Titikaka*. Es la que haría entrar al IAI y el lector IIIF genérico.
2. Si consulta a mano alguno de los sitios bloqueados para una pregunta concreta.
3. Si, llegado el momento, guarda una clave de Freesound para una prueba sonora.
