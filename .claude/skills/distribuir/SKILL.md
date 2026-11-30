---
name: distribuir
description: Programa vídeos ya terminados en Instagram Reels, YouTube Shorts y TikTok con el conector de Metricool, en los siguientes huecos libres (14:30 y 19:30 Europe/Madrid) de cada red. Usar cuando el usuario escriba /distribuir, pida «distribúyelo/distribúyelos», «prográmalo en redes» o un lote «y distribúyelos».
---

# /distribuir [vídeos] — programar en redes (Metricool)

Plan completo y lo verificado del conector: `docs/DISTRIBUCION.md` (léelo antes). Base fija: `config/redes.json`.
Registro de huecos: `publicaciones/calendario.json` (fuente de verdad junto con `getScheduledPosts`).

## Antes de programar
- **SIN PEDIR OK (decisión del usuario, 2026-11-28: «total confianza»):** los títulos, textos y hashtags NO se enseñan antes ni esperan aprobación.
  Se generan con su estilo (`config/redes.json → formato_texto`: «🤯 TÍTULO EN MAYÚSCULAS + emoji del tema», 5 hashtags máx.) y se programan directamente.
  Se informan DESPUÉS, en el informe final.
- Cada vídeo debe tener `documentales/NN-tema/publicacion.json` y su MP4 final (`final/NN-tema.mp4` en los vídeos con final en bucle, desde el 29-nov; en los antiguos con outro, `final/NN-tema-v2.mp4`); el resto del
  proyecto (guion, audio, publicacion.json…) con commit **empujado** a `main`, y el MP4 subido a la rama `medios` (paso 3). Si falta el
  `publicacion.json`, generarlo (formato en `docs/DISTRIBUCION.md` §5) y seguir.
- No preguntar por huecos manuales: se usa el cursor de `calendario.json`. Si el usuario dice que ha programado algo a mano, apuntarlo en
  `calendario.json → ocupado_manual` y mover el cursor de esa red.
- Las tools son `mcp__Metricool_Social_Media_Management__*` (si no se ven, ToolSearch «metricool»).

## Pasos
0. **Comprobar lo de ayer (antes de programar nada nuevo):** para cada post de `calendario.json → publicaciones` con fecha ya pasada y
   `estado: "programado"`: si `getScheduledPosts` (rango desde 3 días atrás) aún lo devuelve (fecha pasada y sin publicar) o con estado de error,
   **falló** → volver a crearlo igual en el siguiente hueco libre de esa red, marcar el viejo `estado: "fallido"` y el nuevo `"reprogramado"`, y
   avisar en el informe (si el viejo sigue en Metricool, pedir al usuario que lo borre: el conector no borra). Si ya no aparece → `estado: "publicado"`.
1. **Ocupado** = `calendario.json` (cursor `siguiente_libre` por red + `publicaciones`) ∪ `getScheduledPosts(brandId 8415557, hoy → +90 días, Europe/Madrid)`.
2. **Huecos**: para cada red por separado, desde su `siguiente_libre`, los huecos 14:30 / 19:30 que no estén ocupados (**un hueco está ocupado si hay
   CUALQUIER post de esa red a ±90 min**, p. ej. el 21 a las 20:30 ocupa el de 19:30; el cursor puede ir por detrás de posts ya programados:
   se saltan) y que caigan ≥ 60 min
   en el futuro; se asignan en el orden de los vídeos. Las redes NO tienen por qué ir alineadas (cada una con su cursor).
3. **Medio** (desde el 29-nov los MP4 NO van a `main`): `python3 tools/medios.py subir documentales/NN-tema/final/NN-tema.mp4` → lo sube a la
   rama `medios` e imprime la URL `https://raw.githubusercontent.com/zapatoia/zapatero/<hash>/<ruta>` (por hash, nunca por rama). Comprobar con
   `curl -sI` que responde 200 y que el `Content-Length` coincide con el fichero local. (Vídeos antiguos ya en `main`: su URL por hash de `main`.)
4. **Un post por vídeo y red** con `createScheduledPost(blogId=8415557, date=<ISO con desfase>, info=<JSON>)`:
   - comunes: `providers:[{"network":…}]`, `publicationDate:{"dateTime":"AAAA-MM-DDTHH:MM:00","timezone":"Europe/Madrid"}`, `text`, `media:[url]`,
     `autoPublish:true`, `draft:false`, `videoCoverMilliseconds` = `portada_ms`. **Vídeos con portada del canal (`"bucle": true`, desde el
     29-nov): `portada_ms` = 0** (el fotograma 0 ES la portada). Mandarlo en Instagram, TikTok **y también YouTube** (solo surte efecto si el
     canal está verificado / TikTok de empresa). Si Metricool responde `VIDEO_THUMBNAIL_NOT_APPLICABLE` (rechaza el post ENTERO), repetir ese
     post SIN `videoCoverMilliseconds` y apuntarlo en `config/redes.json → portada_no_admitida` para no volver a intentarlo en esa red.
     **YouTube (29-nov, el usuario tuvo que poner la portada a mano):** además, sacar la portada como imagen
     (`ffmpeg -i final/NN-tema.mp4 -frames:v 1 -q:v 2 final/NN-tema-portada.jpg`), subirla con `python3 tools/medios.py subir
     documentales/NN-tema/final/NN-tema-portada.jpg` y mandarla en el post de YouTube como `videoThumbnailUrl` (en lugar de
     `videoCoverMilliseconds`). YouTube solo la aplica si el canal está VERIFICADO (youtube.com/verify, lo hace el usuario). Si Metricool
     responde `VIDEO_THUMBNAIL_NOT_APPLICABLE`, repetir el post sin ella.
   - **Primer comentario OBLIGATORIO** (decisión del usuario, 29-nov; Instagram y YouTube, `firstCommentText`): una pregunta corta y fácil de
     contestar sobre el vídeo («¿Tú lo has resuelto alguna vez: sí o no?»; estilo en `config/redes.json → primer_comentario`, texto en
     `publicacion.json → primer_comentario`; si falta, escribirla y guardarla ahí). Ningún post de IG o YouTube sin ella. En TikTok la API no
     lo permite (el texto de TikTok no se toca: estilo fijo del usuario). No se mide ni se analiza (el usuario no lo quiere: ahorro de uso).
     **Mención del kit (usuario, 30-nov):** el `firstCommentText` es la pregunta + salto de línea + `config/redes.json → primer_comentario.mencion_kit`
     («🎬 ¿Quieres hacer vídeos así? El kit está en el enlace de mi perfil»). En todos los vídeos de IG y YouTube.
     **En YouTube (usuario, 30-nov) usar `primer_comentario.mencion_kit_youtube`** (con `https://spyrex.bio`, que YouTube convierte en enlace pulsable); en Instagram, `mencion_kit`.
   - **Hashtag del tema:** si `ideas/aprendizaje.json → por_hashtag` tiene datos, usar el hashtag temático que mejor ha funcionado entre los que encajen.
   - instagram: `instagramData:{"type":"REEL","showReelOnFeed":true,"isAiGenerated":true}`.
   - youtube: `youtubeData:{"title","type":"short","privacy":"public","madeForKids":false,"category":"EDUCATION","tags":[…],"isAiGeneratedContent":true}`.
   - tiktok: texto en UNA línea (sin saltos), `tiktokData:{"privacyOption":"PUBLIC_TO_EVERYONE","title","autoAddMusic":false,"isAigc":true}`.
   - Declaración de IA en las tres redes (decisión del usuario, 2026-11-28).
5. Tras cada post creado: añadir a `calendario.json → publicaciones` {video, red, fecha, id, uuid, plannerUrl, estado:"programado"} y avanzar el
   `siguiente_libre` de esa red. Si un post falla, apuntarlo con `estado:"error"` y el mensaje, y no mover el cursor.
6. **Verificar** con `getScheduledPosts` que cada post está (red, hora, texto, medio, y en IG/YouTube `firstCommentText` no vacío). Commit + push de `calendario.json`.
7. **Informe**: tabla vídeo × red con fecha/hora y enlace del planner, errores y siguiente hueco libre de cada red.

## Reglas
- Nunca repetir un vídeo ya presente en `calendario.json → publicaciones` para la misma red, salvo petición expresa.
- El conector **no puede borrar**: si algo sale mal, `updateScheduledPost` (con el contenido completo) o pedir al usuario que lo borre en Metricool.
- Los textos no necesitan el OK del usuario (decisión del 2026-11-28). Sí se le informa al terminar.
