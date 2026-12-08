`2026 · Cortometraje Altiplano · Fuentes · LEEME`

# Fuentes

Una ficha por fuente: `F-001_autor_año_titulo.md`. La ficha guarda la procedencia, los derechos, el pilar y las dudas. **El libro no se guarda aquí.**

## A · Cómo se registra

```bash
./lab fuente nueva ia:vocabulariodelal00bert --pilar "aymara colonial (léxico)"
```

```bash
./lab fuente nueva local:/ruta/al/libro.pdf --titulo "…" --autor "…" --derechos "ejemplar del autor; no se publica"
```

```bash
./lab fuente texto F-001
```

- `ia:` lee los metadatos y el manifiesto IIIF de archive.org y anota solas las dudas que encuentra: derechos no declarados, hojas que no cuadran, páginas impresas poco fiables, préstamo.
- `local:` sirve para los libros del autor y las capturas propias, en PDF o en una carpeta de imágenes. Pide `--derechos`.
- `url:` sirve para un PDF abierto en otra web. También pide `--derechos`.
- `fuente texto` construye el índice de palabras del OCR, con su caja en la página.

Si archive.org dice que el ítem está en préstamo, la herramienta se detiene. No se intenta sortear.

## B · Qué hay en `_cache/`

Una carpeta por fuente con los metadatos, el manifiesto, el OCR, el índice de palabras y las hojas descargadas. Está fuera de git: se reconstruye con `./lab fuente texto` y `./lab pagina`.

## C · Archivos de esta carpeta

| Archivo | Qué es |
|---|---|
| `F-*.md` | Las fichas |
| `indice.md` | Tabla de fuentes, generada con `./lab indice` |
| `candidatas.md` | Las que esperan a que una prueba las pida |
