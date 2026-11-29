# AUTOMATIZACIÓN DIARIA — «haz 2 vídeos y distribúyelos» cada mañana

> Creada el 2026-11-28 a petición del usuario. La lanza una **tarea programada de Claude en la nube** cada día a las **07:47 (Europe/Madrid)**,
> en una sesión nueva. **Nadie supervisa en directo**: sigue esto al pie de la letra y **no preguntes nada**.

## Estado
- **Cuenta nueva de Claude (desde el 2026-11-29):** tarea programada `trig_01QV9TBQyBJ5DhRD93dQQnAz` («Vídeos diarios: 2 vídeos + distribución»),
  cron `CRON_TZ=Europe/Madrid 47 7 * * *`, sesión nueva en cada disparo, aviso push (sin email), texto exacto de `docs/CAMBIO_DE_CUENTA.md` §2.
  **Creada PAUSADA el 2026-11-29.**
- **Ojo:** esta organización no deja guardar conectores en la tarea al crearla desde Claude, así que **la tarea no tiene el conector de Metricool**.
  Antes de activarla, el usuario debe añadírselo en claude.ai (rutinas/tareas programadas → esta tarea → conectores → Metricool); si no, la
  ejecución se para en el paso 1 («la tarea no tiene el conector de Metricool»).
- **Prueba manual lanzada el 2026-11-29 a las 09:44 (Madrid)** → sesión `cse_01V3nka2KQBUEHhmwRYxkGgM`. Uso ANTES (captura del usuario): sesión 3 %, semana 0 %. Uso DESPUÉS: pendiente.
  Conector de Metricool añadido a la tarea por el usuario (comprobado con `get_trigger`).
- Siguiente: terminar la prueba manual (`fire_trigger`) con capturas de «Uso» antes y después; si va bien, activarla (`update_trigger enabled=true`).
- Tarea antigua (cuenta anterior): `trig_01LnEdK2H5uTmnoDDv9AAi9z`, PAUSADA; no se usa (dejarla pausada o borrarla en la cuenta antigua).

## Permiso del usuario (2026-11-28)
- Al terminar, **fusionar el trabajo en `main` y hacer push a `main`** directamente (sin pull request). Si el push se rechaza: `git fetch origin main`,
  `git merge --no-edit origin/main`, resolver y volver a empujar. Nunca reescribir historia ni forzar.

## Pasos
0. **Preparar:** repo `zapatoia/zapatero` en `main` actualizado (`git fetch origin main && git checkout main && git pull`). Kit:
   `bash .claude/skills/documental-animado/instalar/instalar_linux.sh`. Leer `CLAUDE.md`, `.claude/skills/ideas/SKILL.md`, `lote/SKILL.md`,
   `distribuir/SKILL.md`, `documental-animado/SKILL.md` (§0, §7) y, de `docs/PIPELINE_STATE.md`, solo §3 (primeras entradas) y §14 (primera).
   No leer el historial antiguo completo (ahorra uso).
1. **Topes de seguridad (antes de gastar nada):**
   - **Metricool:** si las herramientas `mcp__Metricool_Social_Media_Management__*` no están (ToolSearch «metricool»), no producir nada: informe
     «la tarea no tiene el conector de Metricool» y fin (sin él no hay ideas ni distribución).
   - **ElevenLabs:** primero `python3 tools/eleven_saldo.py` (saldo REAL si la clave tiene «User: Read»; si sale con código 2, seguir con la
     estimación). `publicaciones/creditos_eleven.json` lleva la cuenta (plan Creator 100.000/mes). Estimar ~1.400 créditos por vídeo (menos si es
     corto). Si `restantes_estimados` < 3.000 → no generar voz ni programar; informe «sin créditos» y fin. Si en un vídeo la API responde
     «quota_exceeded», parar igual. Tras cada voz, restar los caracteres reales (`audio/eleven_gasto.json`).
   - **Cola llena:** si en `publicaciones/calendario.json` el `siguiente_libre` de las tres redes está a más de 6 días vista, hacer 0 vídeos hoy
     (informe «cola llena»); si está a 4–6 días, hacer 1.
1b. **Lo de ayer:** paso 0 de `/distribuir` (comprobar que lo programado se publicó y reprogramar lo que falló). El día 1 de cada mes, además,
   consultar `getBestTimeToPostByNetwork` (Instagram, TikTok, YouTube) y solo INFORMAR en el informe; los huecos 14:30 y 19:30 los fijó
   el usuario y **nunca se cambian sin que él lo pida**.
2. **Ideas:** `/ideas 2` (competidores de Instagram en Metricool + tu canal + web, datos frescos), duración variable 45 s–1:30 según la idea.
3. **Producción:** `/lote 2` con esas ideas, pipeline completo. **Control de voz obligatorio:** tras `voz_eleven.py`, `PY motor/nucleo/voz.py <proy> verificar`
   (Whisper). Cada falla real (palabra cambiada/comida, baja confianza confirmada al medir, vocal estirada, pausa rara): regrabar SOLO esa frase y
   encajarla (método del documental 16, `documentales/16-partida-unica/audio/parche_l1.py`, pero con `model_id="eleven_v4"` y sin etiquetas, igual que la toma), máximo 2 intentos por vídeo; si sigue mal, ese vídeo
   **no se programa** (queda en el repo marcado «pendiente de revisión»). QA (`qa.json`) en verde con aceptadas medidas; si no, no se programa.
4. **Distribuir:** `/distribuir` con los vídeos que pasaron (textos con el estilo del usuario, sin pedir OK; Instagram, YouTube y TikTok en los
   siguientes huecos de cada red; verificar con `getScheduledPosts`; actualizar `calendario.json`).
5. **Guardar:** `/save-session` breve (sesión `docs/sessions/AAAA-MM-DD-NN.md`) + log del día `docs/automatizacion/AAAA-MM-DD.md` (ideas elegidas y por
   qué, duración, créditos gastados y restantes, posts con fecha/hora y enlace del planner, avisos de Whisper y cómo se resolvieron, errores).
   Commit y **push a `main`**.
6. Incluir en el log y en el mensaje, si es lunes, las conclusiones semanales de `ideas/aprendizaje.json`.
7. **Mensaje final** (llega al usuario como notificación): 5–8 líneas: los 2 títulos con el **enlace directo a cada MP4** (URL raw de GitHub por hash, para verlo en un toque), cuándo sale cada uno por red, créditos restantes estimados,
   y cualquier vídeo que no se programó y por qué.

## Si algo falla
No inventar resultados. Dejar lo hecho guardado, apuntar el error en el log del día y empujar a `main` igualmente. Al día siguiente se sigue normal.
