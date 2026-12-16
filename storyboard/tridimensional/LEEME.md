`2026 · Cortometraje Altiplano · Storyboard · La versión tridimensional`

# La versión tridimensional

Codex hizo en P-006 tres tomas con cuerpos, ropa, materia y luz: E01, E02 y E08. Después ajustó su cámara y su luz con fuentes de Eggers y Blaschke, y el autor eligió esa versión, la A (`storyboard/aspecto/resultado.md`). El 16 de diciembre el autor se quedó sin créditos de Codex. Le pidió a Claude revisar lo hecho y seguir. Esta carpeta lleva la versión tridimensional a todo el storyboard. No reemplaza al pastel, que es del autor (D-008, C).

## Qué hay

| Archivo | Qué es | De quién |
|---|---|---|
| `espacios.py`, `figuras.py`, `materia.py` | Las piezas de P-006: la chujlla y la casa del curandero, la plaza, los cuerpos, las manos, la ropa, las antorchas, los materiales | Codex (`b550823`). Claude agregó a `en_pie()` el brazo alzado, otro objeto en la mano y el cura sin bonete |
| `luz_aspecto.py` | La cámara y la luz A que eligió el autor | Codex (`492df52`); solo cambia una importación |
| `piezas.py` | Lo que las tres tomas de Codex no necesitaban (ver la lista de abajo) | Claude |
| `tomas3d.py` | Arma y renderiza las otras once tomas y cuatro cuadros fijos | Claude |
| `render/` | Los 18 cuadros, en 1600 × 1200 | — |

**Lo que agrega `piezas.py`:**
- la puerta de tablas, la harina con pisadas, las brasas vivas y la mecha de sebo;
- el perro, el frasco del yatiri y el atado de leña;
- la torre de la iglesia y la plaza de día;
- las sementeras partidas, el camino entre piedras y el pueblo de `escenas.py` con materia.

Las carpetas de P-006 y de aspecto **no se tocan**: son la entrega de Codex y esperan la comparación del autor (P-006, criterio d).

## Las tomas

| Toma | De dónde sale |
|---|---|
| E01, E02, E08 | La versión A de Codex: `storyboard/aspecto/aspecto.py --fase camara --ancho 1600 --muestras 16` |
| E02b | La A de E02, con el sol más bajo, ya sobre la pared |
| E03, E03a, E09, E11, E12, E13b | La chujlla de Codex: puerta, harina, brasas, mecha; la mujer, sentada con la figura de Codex |
| E04, E10 | El pueblo de `escenas.py` con materiales de Codex; las sementeras partidas en 3D cerca de la cámara; el cerro con el poste |
| E05, E05b, E06, E13 | La plaza de Codex, de día; el cura, el comunario, el yatiri, la comunidad, la torre, el perro |
| E07, E07b | El camino entre piedras de noche; los dos escondidos; el perro o el cura |

**Las cámaras son las del libro técnico** (`escenas.py`), salvo dos cambios:
- E01, E02 y E08 usan la A;
- E11 usa la A de E01, para conservar la rima del despertar (Codex lo había anotado en `aspecto/resultado.md`).

En la plaza, la altura de cámara se mide desde el piso de Codex.

## Lo que se corrigió de paso

**El terreno de `escenas.py` tapaba el cielo.** `altura()` hace crecer el cerro del norte sin límite: a 4 km mide unos 7 km de alto. La «cordillera» llega a casi 5 km de alto a 9 km de distancia. En el storyboard gris no se notaba, porque el cielo y la pared eran del mismo gris. En color, ese muro ocupaba la mitad del cuadro. `piezas.altura_suave()` deja el cerro en unos 190 m y la cordillera por debajo de 2,3° sobre el horizonte. El cerro del poste (E10) no cambia. `escenas.py` no se tocó: el storyboard gris sigue igual.

## Hipótesis, como en P-006

Todo lo que no lleva fuente al margen es hipótesis de puesta:
- la ropa, las trenzas y los sombreros (D-010, F 3);
- la forma de la puerta, del perro, de la torre y de las piedras;
- hacia dónde abre la puerta;
- la cantidad de gente.

El ente no aparece (D-009, C). El tokoro sigue siendo «un objeto oscuro», porque su forma no se conoce (P-004).

## Cómo se rehace

Desde la raíz, con Blender 4.5 LTS:

```bash
blender -b --factory-startup -P storyboard/tridimensional/tomas3d.py -- --muestras 16 --ancho 1600
blender -b --factory-startup -P storyboard/aspecto/aspecto.py -- --fase camara --ancho 1600 --muestras 16 --salida /tmp/aspectoA
cp /tmp/aspectoA/E01_A_luz.png storyboard/tridimensional/render/E01.png   # y lo mismo con E02 y E08
python3 storyboard/montaje.py --3d
```

Con `--tomas E03,E12` se rehacen solo esas. Las once tomas y los cuatro cuadros tardaron 17 minutos con cuatro núcleos, de 27 s (E07) a 2 min (E03, E09). Las tres de Codex tardaron 9 minutos, porque su perfil de prueba usa dos hilos. El montaje en color sale en `storyboard/animatic/cuentan_animatic_v2_3d.mp4`, fuera de git.

## Lo que falta

- **Las tomas que se mueven** (E01, E05 y E08) van en el animatic como recortes que se acercan o se deslizan sobre el cuadro fijo. Codex probó un acercamiento renderizado de verdad en `acercamiento.py`. Hacerlo en las tres es su propuesta 08: necesita GPU.
- **Los cuerpos no actúan entre un cuadro y otro.** Las poses de los intermedios (`storyboard/intermedios.py`) siguen en gris. Pasarlas a esta versión es el paso siguiente.
- **La ropa, la arquitectura y los objetos** se documentan con fuentes de 1920 (O-006, C) o los decide el autor.
- **E10 es el cuadro más pobre.** El cerro es liso y el poste se ve muy chico. Cerca hace falta piedra e ichu que se vean, y un mejor modelo del poste y de la figura colgada, sin mostrar más de lo que dice el relato.
- **El pueblo de `escenas.py` deja una mancha oscura y ovalada** detrás de la iglesia en E04 y en E10. Es un objeto del pueblo gris que no se identificó.
- **Los cerros no son iguales en todas las tomas.** En E08 son picos de cordillera (Codex); en E07, lomas; en E05, E06, E10 y E13, el cerro de `escenas.py`. Hay que elegir uno con el autor y con fuentes del lugar.
