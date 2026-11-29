---
name: analizar-reel
description: Desmonta reels virales (de la competencia o de referencia) que el usuario adjunta en el chat y guarda su ESTRUCTURA real (qué se ve y se dice en los 3 primeros segundos, cortes, ritmo, estructura, cierre/bucle, por qué funciona) como ficha en ideas/biblioteca_exito.json, para que el generador de ideas y los experimentos la usen. Usar cuando el usuario mande vídeos y diga «analiza este reel», «mira estos reels», «/analizar-reel».
---

# /analizar-reel — fichas de estructura de reels virales (pedido del usuario, 29-nov-2026)

El usuario manda 1–5 vídeos (grabación de pantalla o guardados desde la app) en el chat. Para cada uno, en este orden y con poco uso:

1. **Medir sin mirar (gratis):** con el kit (`PY=~/.venvs/documental-animado/bin/python`; si falta, `instalar_linux.sh`):
   - duración: `ffprobe -v error -show_entries format=duration -of csv=p=0 <video>`;
   - **cortes**: `ffmpeg -i <video> -vf "select='gt(scene,0.3)',showinfo" -an -f null - 2>&1 | grep -o "pts_time:[0-9.]*"` → primer corte y
     cortes por minuto;
   - **voz**: transcripción con tiempos por palabra con faster-whisper (modelo `small`, español o el idioma del vídeo; `word_timestamps=True`)
     → texto de los 3 primeros segundos, palabras en 3 s, palabras por segundo, la última frase.
2. **Mirar poco:** UNA hoja de contactos con 1 fotograma cada 0,5 s de los primeros 3 s + 1 fotograma por corte (máx. 16, a 270 px de ancho):
   `ffmpeg -i <video> -vf "fps=2,scale=270:-2,tile=8x2" -frames:v 1 hoja.jpg` (ajustar). Leerla una vez.
3. **Ficha** (añadir a `ideas/biblioteca_exito.json → fichas`, con `"fuente": "reel analizado"`), campos de siempre (`cuenta`, `fecha`,
   `tema`, `gancho`, `por_que_engancha`, `estructura`, `formato`, `motivo`, `patron`) MÁS la estructura medida:
   `gancho_visual` (qué se ve en el fotograma 0 y qué se mueve), `gancho_texto_pantalla`, `gancho_voz` (lo dicho en 0–3 s), `palabras_3s`,
   `t_primer_corte`, `cortes_por_min`, `palabras_por_s`, `duracion_s`, `cierre` (cómo acaba; ¿bucle?), `sonido` (música/efectos notables),
   `aplicable` (qué copiaríamos en NUESTRO estilo, sin copiar personajes, textos ni marcas).
   Si el patrón es nuevo, añadirlo a `patrones`.
4. **Experimento candidato:** si la ficha muestra algo que no hacemos (p. ej. primer corte a 1 s, texto grande en pantalla todo el vídeo,
   preguntas al espectador a mitad), apuntarlo como idea de experimento en el informe y, si el usuario quiere, `python3 tools/aprendizaje.py
   proponer …` (solo áreas permitidas).
5. Commit + push (`main`, como la tarea). Responder en 4–6 líneas: qué hace cada reel en sus 3 primeros segundos y qué nos llevamos.

No descargar vídeos de internet (red cerrada y normas de las plataformas): solo los que adjunta el usuario. Coste orientativo: ~2–4 % de una
sesión por reel.
