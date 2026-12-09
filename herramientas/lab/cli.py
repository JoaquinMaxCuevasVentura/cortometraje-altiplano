"""Línea de órdenes del laboratorio. Uso: ./lab <orden> [opciones]

  entorno                         qué herramientas y qué red hay
  fuente nueva ia:ID | iiif:MANIFIESTO | url:URL | local:RUTA   registra una fuente y escribe su ficha
  fuente texto F-001              descarga o construye el índice de texto con coordenadas
  buscar F-001 "consulta"         busca en el OCR; --difuso, --parcial, --antiguo, --guardar
  pagina F-001 --hoja N           trae una hoja completa a la caché (no entra en git)
  recortar F-001 --hoja N ...     recorte con ficha de procedencia en capturas/ (exige --para)
  hoja-contactos ...              hoja de contactos en la línea gráfica (exige --para)
  lamina ...                      lámina comparativa con procedencia completa (exige --para)
  maquetar archivo.md|.fountain   PDF de un documento o de un guion en la línea gráfica
  indice                          rehace fuentes/indice.md y capturas/indice.md
  verificar                       comprueba la integridad antes de un commit
"""

from __future__ import annotations

import argparse
import importlib
import json
import platform
import re
import shutil
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from . import VERSION, fichas, fountain, ia, iiif, imagen, local, maqueta, red, rutas, texto


def _rel(ruta: Path) -> str:
    try:
        return str(Path(ruta).resolve().relative_to(rutas.RAIZ))
    except ValueError:
        return str(ruta)


def _hojas(expresion: str) -> list[int]:
    salida = []
    for parte in expresion.split(","):
        if "-" in parte:
            a, b = parte.split("-")
            salida.extend(range(int(a), int(b) + 1))
        elif parte.strip():
            salida.append(int(parte))
    return salida


# ---------------------------------------------------------------- entorno
def orden_entorno(_):
    print(f"lab {VERSION} · Python {platform.python_version()} · {platform.system()}")
    print("\nLIBRERÍAS")
    for m in ("requests", "PIL", "yaml", "jinja2", "pdfplumber", "pypdf", "lxml", "internetarchive", "fitz"):
        try:
            mod = importlib.import_module(m)
            print(f"  {m:16} {getattr(mod, '__version__', 'ok')}")
        except ImportError:
            print(f"  {m:16} —")
    print("\nPROGRAMAS")
    for b in ("pandoc", "pdftoppm", "pdfimages", "ffmpeg", "tesseract", "git"):
        print(f"  {b:16} {shutil.which(b) or '—'}")
    try:
        print(f"  {'chrome':16} {maqueta.chrome()}")
    except SystemExit:
        print(f"  {'chrome':16} —")
    print("\nRED")
    for url in ("https://archive.org", "https://iiif.archive.org/iiif/3/arteygrammaticam00bert/manifest.json",
                "https://scholar.archive.org", "https://monoskop.org", "https://commons.wikimedia.org",
                "https://digital.iai.spk-berlin.de/viewer/api/v1/"):
        print(f"  {url[:60]:60} {red.hay_red(url)}")


# ---------------------------------------------------------------- fuentes
def _cuerpo_ficha(meta: dict, orden: str) -> str:
    filas = "\n".join(f"| {k} | {v} |" for k, v in [
        ("Autor", meta.get("autor")), ("Título", meta.get("titulo")), ("Fecha impresa", meta.get("fecha_impresa")),
        ("Editorial", meta.get("editorial")), ("Identificador", f"`{meta.get('identificador') or '—'}`"),
        ("URL", meta.get("url")), ("Acceso", meta.get("acceso")), ("Derechos", meta.get("derechos")),
        ("Hojas en el lector", meta.get("hojas_en_lector")), ("OCR", meta.get("ocr")),
    ] if v not in (None, ""))
    dudas = "\n".join(f"> **Duda {i:02d}.** {d}\n" for i, d in enumerate(meta.get("dudas") or [], 1)) or "Ninguna detectada."
    return f"""`{fichas.cabecera(meta)}`

# {meta.get('titulo')}

## A · Qué es

| Campo | Valor |
|---|---|
{filas}

## B · Para qué entra

Por escribir: qué pilar toca, qué pregunta permite hacer y qué prueba la usa.

## C · Dudas

{dudas}

## D · Registro de uso

- {date.today().isoformat()} · registrada con `{orden}`
"""


def orden_fuente_nueva(a):
    origen, _, valor = a.origen.partition(":")
    codigo = fichas.siguiente_codigo("F")
    cache = rutas.cache_de(codigo)
    hoy = date.today().isoformat()
    if origen == "ia":
        datos, dudas = ia.ficha_desde_metadatos(valor, cache)
        derechos = a.derechos or (
            "dominio público según archive.org (NOT_IN_COPYRIGHT); comprobar por autor y fecha"
            if "NOT_IN_COPYRIGHT" in datos["derechos_ia"] else "por verificar")
        completo = datos.pop("titulo")
        corto = re.split(r"\s+:\s+|\s*:\s|\s+/\s+", completo)[0].strip(" ,.;")
        meta = {"codigo": codigo, "tipo": "fuente", "titulo": a.titulo or corto, "fecha": hoy,
                "estado": "registrada", "origen": "ia", **datos, "derechos": derechos,
                "pilar": a.pilar or "por decidir", "dudas": dudas}
        if meta["titulo"] != completo:
            meta["titulo_catalogo"] = completo
    elif origen == "iiif":
        datos, dudas = iiif.ficha_desde_manifiesto(valor, cache)
        completo = datos.pop("titulo")
        meta = {"codigo": codigo, "tipo": "fuente", "titulo": a.titulo or completo, "fecha": hoy,
                "estado": "registrada", "origen": "iiif", "autor": a.autor or "", "fecha_impresa": a.fecha or "",
                **datos, "acceso": "abierto (IIIF)", "derechos": a.derechos or "por verificar",
                "pilar": a.pilar or "por decidir", "dudas": dudas}
        if a.titulo and a.titulo != completo:
            meta["titulo_catalogo"] = completo
    elif origen in ("url", "local"):
        if not (a.derechos and a.titulo and a.autor):
            raise SystemExit("Para url: y local: indica --titulo, --autor y --derechos "
                             "(dominio público, acceso abierto con su licencia, copia privada o por verificar).")
        if origen == "url":
            ruta = red.a_archivo(valor, cache / ("original" + (Path(valor).suffix.lower() or ".pdf")))
        else:
            ruta = local.copiar_original(Path(valor), cache)
        meta = {"codigo": codigo, "tipo": "fuente", "titulo": a.titulo, "fecha": hoy, "estado": "registrada",
                "origen": origen, "autor": a.autor, "fecha_impresa": a.fecha or "", "url": valor if origen == "url" else "",
                "ruta_original": _rel(ruta), "original_sha256": local.sha256(ruta) if ruta.is_file() else "carpeta",
                "acceso": "copia local fuera de git", "derechos": a.derechos, "pilar": a.pilar or "por decidir",
                "dudas": ["Copia local: el repositorio guarda la ficha y los recortes justos, nunca el original."]}
    else:
        raise SystemExit("Origen desconocido. Usa ia:IDENTIFICADOR, iiif:URL_DEL_MANIFIESTO, url:https://... o local:/ruta")
    nombre = f"{codigo}_{a.slug or fichas.slug(str(meta.get('autor', '')).split(',')[0] + ' ' + str(meta.get('fecha_impresa', ''))[:4] + ' ' + meta['titulo'], 48)}.md"
    ruta = rutas.FUENTES / nombre
    fichas.escribir(ruta, meta, _cuerpo_ficha(meta, "./lab fuente nueva " + a.origen))
    print(f"{codigo} registrada: {_rel(ruta)}")
    for d in meta.get("dudas", []):
        print(f"  duda · {d}")


def _indice_de(codigo: str, forzar: bool = False) -> Path:
    _, meta, _ = fichas.ficha_de_fuente(codigo)
    cache = rutas.cache_de(codigo)
    if meta.get("origen") == "ia":
        return ia.construir_indice(meta["identificador"], cache, forzar=forzar)
    if meta.get("origen") == "iiif":
        return iiif.construir_indice(meta["manifiesto"], cache, forzar=forzar)
    return local.construir_indice(cache, forzar=forzar)


def orden_fuente_texto(a):
    indice = _indice_de(a.codigo, a.forzar)
    info = indice.parent / "indice_info.json"
    print(f"Índice listo: {_rel(indice)}")
    if info.exists():
        print(info.read_text(encoding="utf-8"))


def orden_fuente_ver(a):
    ruta, meta, _ = fichas.ficha_de_fuente(a.codigo)
    print(_rel(ruta))
    for k, v in meta.items():
        print(f"  {k:18} {v}")


# ---------------------------------------------------------------- búsqueda
def orden_buscar(a):
    _, meta, _ = fichas.ficha_de_fuente(a.codigo)
    indice = _indice_de(a.codigo)
    consulta = " ".join(a.consulta)
    hallazgos = texto.buscar(indice, consulta, difuso=a.difuso, parcial=a.parcial, antiguo=a.antiguo)
    if len([t for t in consulta.split() if len(texto.plegar(t)) <= 4]) and a.difuso:
        print("aviso · con palabras de 4 letras o menos, la búsqueda difusa da mucho ruido.")
    servicios = {}
    if meta.get("origen") == "ia":
        servicios = {l["n"]: l["servicio"] for l in ia.lienzos(meta["identificador"], rutas.cache_de(a.codigo))}
        automaticas, _ = ia.paginas_impresas(meta["identificador"], rutas.cache_de(a.codigo))
    else:
        automaticas = {}
    hojas_iiif = iiif.lienzos(meta["manifiesto"], rutas.cache_de(a.codigo)) if meta.get("origen") == "iiif" else []
    for h in hallazgos:
        h["pagina_automatica"] = automaticas.get(h["n"])
        reg = imagen.region_alrededor(h["caja"], h["ancho_hoja"], h["alto_hoja"], margen=120)
        if meta.get("origen") == "ia":
            h["url_lector"] = ia.url_lector(meta["identificador"], h["n"])
            h["url_region"] = ia.url_imagen(servicios[h["n"]], ",".join(map(str, reg)), 1000)
        elif hojas_iiif:
            h["parte"] = hojas_iiif[h["n"]]["parte"]
            h["url_lector"] = iiif.url_visor(hojas_iiif[h["n"]])
            h["url_region"] = iiif.url_imagen(hojas_iiif[h["n"]], ",".join(map(str, reg)), 1000)
    print(f"{len(hallazgos)} coincidencias de «{consulta}» en {a.codigo} "
          f"(difuso {a.difuso}, parcial {'sí' if a.parcial else 'no'}, grafía antigua {'sí' if a.antiguo else 'no'})")
    for i, h in enumerate(hallazgos[:a.max], 1):
        print(f"{i:>3} hoja {h['hoja']:>4} (n{h['n']}) d{h['distancia']}  {h['texto'][:30]:30}  …{h['contexto'][:90]}…")
    if a.guardar:
        destino = Path(a.guardar)
        destino.parent.mkdir(parents=True, exist_ok=True)
        info = indice.parent / "indice_info.json"
        destino.write_text(json.dumps({
            "fuente": a.codigo, "identificador": meta.get("identificador"), "consulta": consulta,
            "parametros": {"difuso": a.difuso, "parcial": a.parcial, "antiguo": a.antiguo},
            "ocr": json.loads(info.read_text())["ocr"] if info.exists() else "local",
            "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "herramienta": f"lab {VERSION} (commit {imagen._version_repo()})",
            "total": len(hallazgos), "hallazgos": hallazgos,
            "advertencia": "Coincidencias de OCR: se leen en la imagen antes de citarlas.",
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Guardado: {_rel(destino)}")


# ---------------------------------------------------------------- imágenes
def orden_pagina(a):
    print(_rel(imagen.pagina(a.codigo, a.hoja - 1, a.ancho)))


def orden_recortar(a):
    n = a.hoja - 1
    region = None
    if a.region:
        region = [int(float(v)) for v in a.region.split(",")]
    elif a.caja:
        h = imagen.hoja_del_indice(a.codigo, n)
        if not h:
            raise SystemExit("Para --caja hace falta el índice: ./lab fuente texto " + a.codigo)
        region = imagen.region_alrededor([float(v) for v in a.caja.split(",")], h["ancho"], h["alto"],
                                         margen=a.margen, ancho_completo=a.ancho_completo)
    ruta = imagen.capturar(a.codigo, n, region, para=a.para, nota=a.nota or "", dudas=a.duda or [],
                           ancho=a.ancho, pagina_leida=a.pagina)
    print(f"Captura: {_rel(ruta)}  (+ ficha {_rel(ruta.with_suffix('.json'))})")


def orden_hoja(a):
    items = []
    if a.capturas:
        for c in a.capturas:
            d = maqueta._captura(c)
            items.append({"imagen": d["imagen"], "etiqueta": f"{c} · {d['fuente']} · h. {d['hoja']}",
                          "url": d.get("url_lector") or d.get("url_fuente") or "", "duda": bool(d.get("dudas"))})
    else:
        _, meta, _ = fichas.ficha_de_fuente(a.fuente)
        for hoja in _hojas(a.hojas):
            ruta = imagen.pagina(a.fuente, hoja - 1, 360)
            if meta.get("origen") == "ia":
                url = ia.url_lector(meta["identificador"], hoja - 1)
            elif meta.get("origen") == "iiif":
                url = iiif.url_visor(iiif.lienzos(meta["manifiesto"], rutas.cache_de(a.fuente))[hoja - 1])
            else:
                url = meta.get("url", "")
            items.append({"imagen": ruta.resolve().as_uri(), "etiqueta": f"{a.fuente} · h. {hoja} · n{hoja - 1}", "url": url})
    pdf, png = maqueta.hoja_de_contactos(items, titulo=a.titulo, para=a.para, codigo=a.codigo, nota=a.nota or "")
    print(f"Hoja de contactos: {_rel(pdf)} · vista previa {_rel(png)}")


def orden_lamina(a):
    pdf, png = maqueta.lamina(a.capturas, titulo=a.titulo, para=a.para, codigo=a.codigo, nota=a.nota or "",
                              columnas=a.columnas, destacar=a.destacar)
    print(f"Lámina: {_rel(pdf)} · vista previa {_rel(png)}")


def orden_maquetar(a):
    for archivo in a.archivos:
        destino = Path(a.salida) if a.salida and len(a.archivos) == 1 else None
        hacer = fountain.documento if Path(archivo).suffix == ".fountain" else maqueta.documento
        salida = hacer(Path(archivo), destino)
        print(f"{archivo} -> {_rel(salida)}")


# ---------------------------------------------------------------- índices y verificación
def orden_indice(_):
    filas = []
    for md in sorted(rutas.FUENTES.glob("F-*.md")):
        m, _ = fichas.leer(md)
        filas.append(f"| [{m.get('codigo')}]({md.name}) | {m.get('autor', '')} | {m.get('titulo', '')[:70]} | "
                     f"{m.get('fecha_impresa', '')} | {m.get('acceso', '')} | {m.get('pilar', '')} | {len(m.get('dudas') or [])} |")
    cab = {"codigo": "F-000", "tipo": "índice", "fecha": date.today().isoformat()}
    (rutas.FUENTES / "indice.md").write_text(
        f"`{fichas.cabecera(cab).replace('F-000', 'fuentes')}`\n\n# Índice de fuentes\n\n"
        "Generado con `./lab indice`. No se edita a mano.\n\n"
        "| Código | Autor | Título | Fecha | Acceso | Pilar | Dudas |\n|---|---|---|---|---|---|---:|\n"
        + "\n".join(filas) + "\n", encoding="utf-8")
    filas = []
    for lateral in sorted(rutas.CAPTURAS.glob("C-*.json")):
        d = json.loads(lateral.read_text(encoding="utf-8"))
        filas.append(f"| [{d['codigo']}]({lateral.with_suffix('.jpg').name}) | {d['fuente']} | {d['hoja']} | "
                     f"{d.get('pagina_impresa') or 'sin leer'} | {d['para']} | {d.get('nota', '')[:80]} |")
    (rutas.CAPTURAS / "indice.md").write_text(
        "`capturas`\n\n# Índice de capturas\n\nGenerado con `./lab indice`. Cada imagen tiene al lado su ficha .json.\n\n"
        "| Código | Fuente | Hoja | Página impresa | Para | Nota |\n|---|---|---:|---|---|---|\n"
        + "\n".join(filas) + "\n", encoding="utf-8")
    print("fuentes/indice.md y capturas/indice.md al día.")


def orden_verificar(_):
    errores, avisos, cifras = verificar_mod.verificar()
    print("CIFRAS CLAVE")
    for k, v in cifras.items():
        print(f"  {v:>5}  {k}")
    for a in avisos:
        print(f"aviso · {a}")
    for e in errores:
        print(f"ERROR · {e}")
    print("Sin errores." if not errores else f"{len(errores)} errores.")
    sys.exit(1 if errores else 0)


from . import verificar as verificar_mod  # noqa: E402


def principal(argv=None):
    p = argparse.ArgumentParser(prog="lab", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="orden", required=True)

    sub.add_parser("entorno").set_defaults(f=orden_entorno)

    pf = sub.add_parser("fuente").add_subparsers(dest="sub", required=True)
    n = pf.add_parser("nueva")
    n.add_argument("origen")
    for op in ("--titulo", "--autor", "--fecha", "--derechos", "--pilar", "--slug"):
        n.add_argument(op)
    n.set_defaults(f=orden_fuente_nueva)
    t = pf.add_parser("texto")
    t.add_argument("codigo")
    t.add_argument("--forzar", action="store_true")
    t.set_defaults(f=orden_fuente_texto)
    v = pf.add_parser("ver")
    v.add_argument("codigo")
    v.set_defaults(f=orden_fuente_ver)

    b = sub.add_parser("buscar")
    b.add_argument("codigo")
    b.add_argument("consulta", nargs="+")
    b.add_argument("--difuso", type=int, default=0)
    b.add_argument("--parcial", action="store_true")
    b.add_argument("--antiguo", action="store_true")
    b.add_argument("--max", type=int, default=25)
    b.add_argument("--guardar")
    b.set_defaults(f=orden_buscar)

    pg = sub.add_parser("pagina")
    pg.add_argument("codigo")
    pg.add_argument("--hoja", type=int, required=True)
    pg.add_argument("--ancho", type=int, default=1200)
    pg.set_defaults(f=orden_pagina)

    r = sub.add_parser("recortar")
    r.add_argument("codigo")
    r.add_argument("--hoja", type=int, required=True)
    r.add_argument("--region", help="x,y,ancho,alto en píxeles del lienzo")
    r.add_argument("--caja", help="x0,y0,x1,y1 (por ejemplo, la caja de un hallazgo)")
    r.add_argument("--margen", type=int, default=60)
    r.add_argument("--ancho-completo", action="store_true")
    r.add_argument("--ancho", type=int, default=1600)
    r.add_argument("--para", required=True)
    r.add_argument("--nota")
    r.add_argument("--pagina", help="página impresa leída en la imagen")
    r.add_argument("--duda", action="append")
    r.set_defaults(f=orden_recortar)

    h = sub.add_parser("hoja-contactos")
    h.add_argument("--fuente")
    h.add_argument("--hojas")
    h.add_argument("--capturas", nargs="+")
    h.add_argument("--para", required=True)
    h.add_argument("--titulo", required=True)
    h.add_argument("--codigo")
    h.add_argument("--nota")
    h.set_defaults(f=orden_hoja)

    la = sub.add_parser("lamina")
    la.add_argument("--capturas", nargs="+", required=True)
    la.add_argument("--para", required=True)
    la.add_argument("--titulo", required=True)
    la.add_argument("--codigo")
    la.add_argument("--nota")
    la.add_argument("--columnas", type=int, default=2)
    la.add_argument("--destacar", action="store_true", help="la primera captura ocupa toda la altura, a la izquierda")
    la.set_defaults(f=orden_lamina)

    m = sub.add_parser("maquetar")
    m.add_argument("archivos", nargs="+")
    m.add_argument("--salida")
    m.set_defaults(f=orden_maquetar)

    sub.add_parser("indice").set_defaults(f=orden_indice)
    sub.add_parser("verificar").set_defaults(f=orden_verificar)

    args = p.parse_args(argv)
    try:
        args.f(args)
    except (fichas.FaltaPregunta, PermissionError, red.SinRed) as e:
        sys.exit(f"Detenido · {e}")
