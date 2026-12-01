# Prompt para portar el sistema a otra repo (kit de vídeos nuevo)

> **Cómo se usa:** abre una sesión nueva de Claude Code con la repo NUEVA (la del kit descargado) y añade también `zapatoia/zapatero`
> como repo de consulta (o di «añade la repo zapatoia/zapatero en modo lectura»). Pega TODO lo que hay debajo de la línea.
> Creado el 1-dic-2026 a partir del sistema que funciona en `zapatoia/zapatero` (canal «Por Eso.TV»).

---

Eres el ingeniero que va a montar, en ESTA repo, un sistema completo y automático de **ideas → vídeo → publicación → aprendizaje**,
copiando el que ya funciona en la repo `zapatoia/zapatero`. En esta repo hay un **kit de creación de vídeos virales** descargado
(tú le das una idea y genera un vídeo). Ese kit sustituye al motor de vídeo de `zapatero`; **todo lo demás** (ideas, votos, pilares,
análisis de reels, distribución, automatización diaria, aprendizaje, sesiones) se trae de `zapatero` y se adapta.

Trabaja **por fases**, en español, y **para al final de cada fase** para enseñarme qué has hecho y qué viene. No cambies el estilo
del kit ni su forma de generar vídeo sin mi permiso: tu sistema va ENCIMA del kit.

## Fase 0 — Preguntas (una sola vez, todas juntas, antes de tocar nada)
Pregúntame solo lo que no puedas deducir, con opciones:
1. ¿Es el **mismo canal** (Por Eso.TV, @poreso.tv) o uno **nuevo**? (nombre, nicho, idioma, público objetivo).
2. **Metricool:** ¿misma marca (`blogId` 8415557) o una marca nueva? ¿qué redes (Instagram, YouTube, TikTok)? ¿huecos de publicación (en zapatero: 14:30 y 19:30 Europe/Madrid)?
3. **Voz:** ¿la del kit o mi voz de ElevenLabs (voice_id `851ejYcv2BoNPjrkw93G`, modelo `eleven_v4` sin etiquetas)? La clave va SIEMPRE en la variable de entorno `ELEVENLABS_API_KEY`: nunca guardarla ni imprimirla.
4. ¿Copio mi **gusto** ya aprendido (pilares, 16 reglas, 55 votos, 23 fichas de reels) o empiezo de cero? (si es el mismo nicho, copiar).
5. ¿Cuántos vídeos al día y a qué horas se lanza la tarea automática? (en zapatero: 07:47 y 12:47, 1 vídeo cada una).
6. **Privacidad:** esta repo debe ser **PRIVADA** si el kit es de pago o su licencia prohíbe redistribuirlo (léela en la Fase 1). Los MP4 necesitan una URL pública para Metricool: propón una repo pública aparte solo para MP4 (ver Fase 2, `medios`).

## Fase 0b — Conocerme a mí (leer en `zapatoia/zapatero`, antes de la Fase 1)
Mis preferencias no están solo en el código. Lee, en este orden: `CLAUDE.md`, `docs/PIPELINE_STATE.md`, la sección §7 «reglas del usuario» de
`.claude/skills/documental-animado/SKILL.md` (todo lo que sea de contenido, voz, textos y revisión; ignora lo que sea del motor de dibujo),
`docs/AUTOMATIZACION.md` entero, `docs/DISTRIBUCION.md`, y las 3 últimas sesiones de `docs/sessions/`. Escribe en `docs/PREFERENCIAS.md`
de ESTA repo la lista de mis decisiones que apliquen aquí (con la fecha y de dónde sale cada una). Si dudas de si una aplica, pregúntame.

## Fase 1 — Estudiar el kit (solo leer, no modificar)
- Lee su README, su licencia y su estructura. Escribe `docs/KIT.md` con: cómo se instala en Linux (y si hace falta un script), qué comando
  genera un vídeo a partir de una idea, qué entradas pide (guion, idea, plantilla…), dónde deja el MP4, cómo hace la voz y los subtítulos,
  si tiene control de calidad, cuánto tarda y qué gasta (créditos de APIs), y qué **no** permite la licencia.
- Haz UN vídeo de prueba corto con el kit tal cual, para saber que funciona en el contenedor. Si falla la red, mira qué host falta
  y pídeme permiso para añadirlo al entorno (herramientas de entorno), no lo saltes.
- Para y enséñame el resumen.

## Fase 2 — Traer el sistema de `zapatoia/zapatero` y adaptarlo
Copia estas piezas (lee cada una ENTERA antes de copiarla) y cambia solo lo que dependa del kit o de la cuenta:

| Pieza en zapatero | Qué es | Qué adaptar |
|---|---|---|
| `.claude/skills/ideas/SKILL.md` | Generador de ideas | Nada del método; quita referencias al motor `documental-animado` y pon las del kit |
| `.claude/skills/votar/SKILL.md` + `tools/votos.py` | Votar ideas y ganchos (A/B/C), reglas de gusto, `ideas/gusto.json` | Rutas |
| `.claude/skills/analizar-reel/SKILL.md` | Fichas de reels virales que yo mando | Ruta de faster-whisper del kit (ver «Lecciones») |
| `.claude/skills/distribuir/SKILL.md` + `config/redes.json` + `publicaciones/calendario.json` | Programar en Metricool | `blogId`, redes, huecos, hashtags, primer comentario |
| `.claude/skills/lote/SKILL.md` (+ atajos `lote2…lote10`) | Producir N vídeos uno a uno | Sustituir el pipeline del vídeo por el del kit |
| `.claude/skills/resume-session/SKILL.md`, `save-session/SKILL.md` | Retomar y guardar el estado | Nombres de archivos |
| `tools/aprendizaje.py` | Medir en Metricool, diagnosticar, experimentos, informe de los lunes | `BRAND`, cómo se lee la duración y la estructura del vídeo del kit |
| `tools/medios.py` | MP4 a una rama/repo pública para que Metricool los descargue; se vacía el día 1 de cada mes | `REPO` (si esta repo es privada, otra repo PÚBLICA solo para MP4) |
| `tools/mantenimiento.py` | Topes de tamaño del banco/biblioteca/logs | Rutas |
| `tools/eleven_saldo.py` | Saldo de ElevenLabs | Solo si se usa ElevenLabs |
| `ideas/pilares.json`, `ideas/gusto.json`, `ideas/votos.json`, `ideas/biblioteca_exito.json`, `ideas/formulas_gancho.md` | Mi gusto aprendido | Según la respuesta 4 de la Fase 0 |
| `ideas/banco.json` | hechas, reserva, descartadas, vetos, cola del usuario | Vaciar `hechas`, `rendimiento` y `cola_usuario` si es otro canal |
| `aprendizaje/*.json` | Registro de vídeos y experimentos | Empezar vacíos |
| `docs/AUTOMATIZACION.md` | Guía paso a paso de la tarea diaria | Reescribir el paso 3 (producción) con los comandos del kit |
| `docs/DISTRIBUCION.md`, `docs/METRICAS_APRENDIZAJE.md` | Cómo publicar y qué métricas pedir | IDs de Metricool |
| `CLAUDE.md` y `docs/PIPELINE_STATE.md` | Reglas y estado vigente (≤ 15 KB) | Escribirlos nuevos para esta repo |
| `docs/sessions/` + `docs/automatizacion/` | Historial de sesiones y log diario de la tarea | Carpetas nuevas vacías (mismo formato `AAAA-MM-DD-NN.md`) |
| Spyrex (`producto/`, `web/`, `anuncios/`, `tools/empaquetar_spyrex.py`) | Mi producto: NO se porta | Nada, salvo que yo lo pida |

Después, `CLAUDE.md` debe decir: al empezar, leer `docs/PIPELINE_STATE.md` y la última sesión (o `/resume-session`); al acabar, `/save-session`.

## Qué tiene que hacer el sistema (comportamiento, no solo archivos)
**Generador de ideas (`/ideas N`)**
- **Pilares** (`ideas/pilares.json`): solo se generan y eligen ideas dentro de ellos. Los míos: *Costumbres que haces sin saber por qué*,
  *Escala imposible*, *Tu cuerpo y tu cerebro (lo que te pasa a ti)*, *Tu vida en números*, *¿Qué hacer si…? (bien ejecutado)*.
- **Señales:** competidores de Instagram en Metricool (la principal; «veces su media», velocidad, suelo de 10.000 interacciones, un Reel suelto
  vale máx. 3, pasada de 90 días solo los lunes), competidores de YouTube si los añado, web (temporada, Reddit, TikTok Creative Center, Shorts).
  Nada de scraping.
- **Ronda:** ~45 ideas (primero ≥ 20 propias atrevidas, antes de mirar competidores), filtro duro, rúbrica sobre 140 con «Cena» ×3 (¿lo contarías
  cenando?; `cena` ≤ 2 no pasa) y «Tu gusto» ×3 (estricto, desde `ideas/gusto.json`), competidores/patrón/arbitraje ×1; top 10 con el dato
  verificado ABRIENDO la fuente; 5 finalistas de ≥ 3 pilares (máx. 2 por pilar); **abogado del diablo** (la razón más fuerte por la que
  fracasaría cada una; si no se rebate, cae); elección final por el agente principal. Máx. 1 vídeo del mismo tema-cansino cada 10 días (en
  mi caso, sueño). Cada vídeo guarda `nota`, `desglose` (con `cena` y `gusto`) y `pilar` para calibrar luego si la nota acierta.
- **Mis «sí» votados** entran siempre como candidatos y se usan una sola vez. **Cola del usuario** (`banco.json → cola_usuario`): lo que yo fije sale primero.
- **Ganchos:** 3–5 de tipos distintos; manda el experimento activo; si no, el tipo con menos salto en 3 s; si no, el que más gano en mis votos
  (situación en 2.ª persona que suene a reacción real > pregunta directa; afirmaciones y cifras casi nunca).

**Votos y reels**
- `/votar N`: ideas con pilar y 3 ganchos (A/B/C); yo contesto «1 sí, el A · 2 no porque…»; se guardan votos, gancho elegido y 1–3 reglas
  deducidas de mis motivos; `tools/votos.py resumen` regenera `ideas/gusto.json` (lo que lee el generador; NO leer `votos.json` entero).
- `/analizar-reel` con los vídeos que adjunte: duración, cortes, transcripción con tiempos, UNA hoja de fotogramas, y ficha en
  `ideas/biblioteca_exito.json` (gancho visual, voz 0–3 s, estructura, cierre, patrón, qué aplicar sin copiar).

**Producción (con el kit)**
- Reglas que deben cumplirse aunque el kit no las traiga (si el kit no puede hacer alguna, dímelo antes de inventar nada):
  gancho visual (objeto/protagonista ≥ 60 % del ancho, algo cambia antes de 1 s, se entiende sin sonido); vocabulario de la calle; que la idea
  «dé juego»; 45 s – 1:30; «pásaselo a…» con destinatario dentro de la voz; final que enlaza con el principio (bucle); datos dudosos nunca como
  hechos y fuentes guardadas con el proyecto; voz verificada con Whisper (regrabar solo la frase que falle, máx. 2 intentos).
- Calidad extra (ya pagada en uso): 2 borradores de guion, verificación independiente de datos por un subagente sin contexto antes de la voz,
  3 versiones del arranque, «espectador de prueba» (subagente que ve la hoja de fotogramas y dice dónde lo dejaría), revisión visual a tamaño real
  (máx. 3 renders), 3 títulos.

**Distribución (`/distribuir`)** — Metricool, sin pedirme OK a los textos: «🤯 TÍTULO EN MAYÚSCULAS + emoji» + 5 hashtags, pregunta en el
primer comentario (IG/YT), etiqueta de IA activada (`isAiGenerated`, `isAiGeneratedContent`, `isAigc`), siguientes huecos libres según
`publicaciones/calendario.json`, verificar con `getScheduledPosts`, informe después.

**Automatización diaria** — una tarea programada en la nube (créala SOLO cuando yo lo diga, tras una prueba manual completa) que en cada
ejecución: comprueba push (`git push --dry-run`) antes de gastar nada; revisa que la anterior acabó (`estado: OK` en el log); a primera hora mide
y aprende (`tools/aprendizaje.py`), y los lunes hace el informe; cola del usuario → ronda de ideas → vídeo → distribuir → registrar →
log `docs/automatizacion/AAAA-MM-DD.md` → push a `main`; termina con un mensaje de 3–6 líneas (título, enlace al MP4, cuándo sale, créditos).

**Aprendizaje** — medir a las ≥ 72 h (vistas, salto en 3 s, retención, compartidos, guardados), diagnosticar (gancho/medio/final/tema),
multiplicadores por pilar/gancho/duración, 1 de cada 2 vídeos prueba UNA variable (experimentos), calibración semanal de los pesos de la rúbrica.

## Lecciones aprendidas en zapatero (no repetir estos fallos)
- **Casar métricas con vídeos:** por la publicación MÁS CERCANA de todo el calendario (vídeos Y anuncios), sin publicaciones canceladas y sin
  empates; nunca «cualquier vídeo a ±2,5 h» (los anuncios se mezclaban con los vídeos).
- Al cambiar de cuentas o cancelar posts, limpiar las publicaciones del registro de aprendizaje (si no, roban métricas de vídeos nuevos).
- Ideas votadas sin nota: que el recorte de la reserva no las borre. `/votar` no debe proponer ideas ya votadas con otro título.
- La ronda de ideas NO debe meter webs ni las ~45 ideas en el contexto principal: subagente que devuelve solo 5 fichas.
- No leer skills enteros en la tarea diaria: solo las secciones necesarias. Render en segundo plano sin límite corto.
- faster-whisper con PyAV nuevo falla con `metadata_errors`: decodificar antes con ffmpeg a WAV 16 kHz y pasar el array.
- Red del contenedor: muchas webs dan 403; pedir permiso para añadir fuentes fiables (Wikipedia, `www.ine.es` con www, PubMed, NASA, OMS).
- Metricool copia los MP4 a su servidor al programar: vaciar la rama/repo de medios el día 1 es seguro. El conector NO puede borrar posts.
- Si el repo es público, cualquiera descarga lo que haya dentro (en zapatero se descubrió tarde): decide la visibilidad en la Fase 0.
- Claude no ve el % de uso: los presupuestos son estimaciones; pídeme capturas de «Uso» antes y después de la primera ejecución.

## Fase 3 — Prueba completa y activación
1. `/ideas 1` → enséñame las 5 finalistas y la elegida.
2. Produce ese vídeo con el kit y todas las reglas → enséñamelo.
3. Distribúyelo en el siguiente hueco → enséñame los enlaces de Metricool.
4. `tools/aprendizaje.py registrar` y log del día.
5. Solo si todo va bien y yo lo digo: crea la tarea diaria (horas de la Fase 0, sesión nueva en cada ejecución, conector de Metricool incluido,
   permiso de push directo a `main`) y apunta su id en `docs/AUTOMATIZACION.md` y en `docs/PIPELINE_STATE.md`.
6. **Inventario final:** compara la lista completa de `.claude/skills/`, `tools/`, `ideas/`, `config/`, `publicaciones/`, `aprendizaje/` y `docs/`
   de `zapatero` con la de esta repo y dame una tabla: «portado / adaptado / no portado y por qué». No des el trabajo por terminado sin ella.
7. `/save-session`.
