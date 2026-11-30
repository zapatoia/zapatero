# CLAUDE.md — Canal de documentales animados verticales (TikTok · Reels · Shorts)

> **AL EMPEZAR CUALQUIER SESIÓN:** lee `docs/PIPELINE_STATE.md` y la última sesión de `docs/sessions/`, o usa `/resume-session`. No cambies nada
> hasta que el usuario lo pida. Al terminar o si se acaba el contexto: `/save-session`.

## Formato y flujo (decisiones del usuario)
- **Formato:** documentales animados VERTICALES 9:16 con la voz del usuario. Todo en `.claude/skills/documental-animado/SKILL.md`
  (§0 instalación con `instalar/instalar_linux.sh`; **§7 reglas del usuario: obligatorias**). Proyectos en `documentales/NN-tema/`.
  Duración 45 s – 1:30 según la idea. Estética: la del kit actual (kit 2.0 y «estilo premium» descartados; la franja oscura de subtítulos se queda).
- **/loteN** (`/lote5 (títulos/hooks)…`, cualquier N): ejecutar TAL CUAL `.claude/skills/lote/SKILL.md`. Sin preguntar.
- **«Haz N vídeos (y distribúyelos)»** sin títulos → `/ideas N` (`.claude/skills/ideas/SKILL.md`) → `/lote N` → `/distribuir`. Sin preguntar.
  - Ideas (30-nov): rúbrica sobre 140 con «Cena» ×3 y «Tu gusto» ×3 (competidores ×1 desde el 1-dic), 5 pilares (`ideas/pilares.json`; desde el 1-dic «¿Qué hacer si…?» y «Costumbres» sustituyen a «Pruébalo» y «Lo cotidiano»), abogado del diablo, ~45 ideas, 5 finalistas del subagente y elección final por el agente principal. **`/votar`** (opcional): el usuario vota ideas y el generador aprende su gusto (`tools/votos.py`, `ideas/votos.json`); nunca bloquea el flujo automático.
- **Distribución:** Instagram Reels, YouTube Shorts y TikTok vía el conector de **Metricool** (`/distribuir`, `docs/DISTRIBUCION.md`). Huecos
  **14:30 y 19:30** Europe/Madrid, FIJADOS por el usuario. Textos «🤯 TÍTULO + emoji» + 5 hashtags y pregunta en el primer comentario (IG/YT):
  no necesitan OK; se programan y se informa después.
- **Automatización diaria:** tarea en la nube a las **07:47 y 12:47** (1 vídeo cada una), según `docs/AUTOMATIZACION.md`. **Permiso del
  usuario: esa tarea hace push directamente a `main`** (sin pull request).
- **Aprendizaje:** `tools/aprendizaje.py` (medir → diagnosticar → experimentos → informe de los lunes). Ideas de reels que mande el usuario:
  `/analizar-reel`.

- **Spyrex (30-nov):** el kit (solo animación + voz) se vende en Gumroad; web `web/spyrex/` (Netlify), paquete con `python3 tools/empaquetar_spyrex.py`,
  anuncios en `anuncios/` (una tanda de 4 al mes, 21:30, recordársela). Los anuncios no dicen el precio. «Spyrex» se pronuncia «Spáirex» (tts).

## Reglas fijas (resumen; detalle en SKILL.md §7)
- **Canal: «Por Eso.TV» (@poreso.tv) desde el 30-nov** (antes «Te lo cuento bro», cuenta de Instagram perdida). Logo y paleta en `marca/`.
- No cambiar el estilo ni la pipeline base sin permiso explícito del usuario.
- **Voz:** ElevenLabs, voice_id `851ejYcv2BoNPjrkw93G`, modelo **`eleven_v4` SIN etiquetas**, una toma corrida, verificada con Whisper.
  `ELEVENLABS_API_KEY` solo del entorno: **no guardarla ni imprimirla nunca**. No cambiar de voz por cuenta propia.
- **Final en bucle + compartir dentro de la voz, sin outro**; la última frase se regraba para enlazar con el gancho; voz a 0,30 s del inicio.
- **Portada del canal** en el fotograma 0 («POR ESO.TV» + título, en morado). Efectos: biblioteca real `motor/sfx/` al volumen de siempre (sfx_db 8).
- Datos dudosos nunca como hechos; fuentes en cada `guion.json`.

## Git y archivos
- Trabajar en la rama que indique la sesión; la tarea diaria, en `main`. Los **MP4 finales NO van a `main`** (`.gitignore`): se suben a la rama
  `medios` con `python3 tools/medios.py subir …` (se vacía el día 1 de cada mes). `build/` y `.render/` ignorados.
- **Formato 3D low-poly antiguo: ARCHIVADO** en la rama **`archivo-3d`** (no borrarla) y documentado en `docs/archivo/3D.md`. No se usa.
