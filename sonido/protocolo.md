---
codigo: SON-04
tipo: storyboard
titulo: Cuatro pistas para la misma película
estado: prueba de montaje solicitada por el autor
dificultad: Las reservas por subtítulo no siguen la voz y los efectos de maqueta se confunden con la música.
decision: Comparar el máster con la suma de música y efectos y cambiar una voz sin reeditar el resto.
refutacion: Basta una voz duplicada o cortada, una muestra en los vacíos prescritos, un evento fuera de su plano o una grabación sin procedencia comprobable.
---
# Cuatro pistas para la misma película

Tomar los tiempos de storyboard/montaje.json, el guion, la sección IV de libro/textos/07_fondo_y_forma.md y los apoyos de E02. Preparar nueve entradas musicales con dos finales alternativos. Escuchar una vez la película entera con el final elegido. Medir a 48 kHz y a tiempo continuo, aunque la imagen retenga poses.

Buscar en Freesound registros CC0 de viento, tela, respiraciones, puerta, piedra, campana, animales, agua, fuego, golpes, pasos y cuerno. Guardar enlace, licencia, autor y huella. Si una materia falta, construirla por montaje de otras tomas verificadas y explicar la sustitución. Probar voces locales de síntesis para el tiempo y la distancia, sin atribuirles autenticidad lingüística. Usar FFmpeg, ffmpeg-normalize, NumPy y SciPy para montar, automatizar y comprobar.

Comprobar la lectura preferente de un WAV definitivo, incluidos nivel, duración y canal de salida. Revisar los silencios de E07, E08 y E09 y la ausencia de música en E04, E05, E10 y E13. Admitir el corte de silencio total pedido por el autor y el de solo voz y paso especificado antes para el umbral. Verificar los archivos reabiertos, las sumas y el pico real. Conservar las pruebas anteriores.
