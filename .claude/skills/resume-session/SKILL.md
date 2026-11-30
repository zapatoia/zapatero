---
name: resume-session
description: Retoma el proyecto en un chat nuevo. Lee CLAUDE.md, docs/PIPELINE_STATE.md, la última sesión de docs/sessions/ y el git log reciente, y responde con un resumen breve (dónde estamos, qué quedó pendiente, siguiente paso propuesto) SIN hacer ningún cambio. Usar cuando el usuario escriba /resume-session o pida retomar/ponerse al día.
---

# /resume-session — retomar el contexto (solo lectura)

**No modificar nada** (ni ficheros, ni git, ni renders, ni llamadas a ElevenLabs) hasta que el usuario lo diga.

## Pasos

1. Leer completos, en este orden:
   - `CLAUDE.md`
   - `docs/PIPELINE_STATE.md`
   - la última sesión: el fichero más reciente de `docs/sessions/` (orden alfabético = cronológico, `AAAA-MM-DD-NN.md`)
2. Ejecutar (solo lectura): `git branch --show-current`, `git status --short`, `git log --oneline -15`, `git tag -n`.
3. Formato activo = documentales 9:16 (ver `CLAUDE.md`): comprobar en silencio `[ -x ~/.venvs/documental-animado/bin/python ] && echo kit-listo`; si no está, decir en el resumen que antes del próximo vídeo hay que correr `bash .claude/skills/documental-animado/instalar/instalar_linux.sh` (2–3 min) y leer `.claude/skills/documental-animado/SKILL.md`. Solo si el usuario pide el formato 3D archivado (está en la rama `archivo-3d`, ver `docs/archivo/3D.md`):
   comprobar en silencio que el entorno está listo (sin instalar nada todavía): `python3 -c "import moderngl, numpy, PIL, scipy, soundfile, pyloudnorm"` y `[ -n "$ELEVENLABS_API_KEY" ] && echo clave-presente` (no imprimir la clave). Si falta algo, mencionarlo en el resumen con el comando de instalación de `docs/archivo/3D.md`, pero no ejecutarlo.
3b. **Automatización diaria (estado al 29-nov):** tarea `trig_01QV9TBQyBJ5DhRD93dQQnAz`, ACTIVA, 07:47 y 12:47 (1 vídeo cada una). Comprobar
   con `get_trigger` (solo lectura) que sigue activa y mirar el último log `docs/automatizacion/AAAA-MM-DD.md` (secciones «## Ejecución HH:MM»
   con `estado: OK`). Si alguna falló o está pausada, decirlo lo primero en el resumen. No cambiarla sin que el usuario lo pida.
3a. Ya hecho el 29-nov (no recordarlo más): prueba de la tarea, ciclo de aprendizaje completo (+ estructura automática y experimentos nuevos
   con veto), aprendizaje visual; kit 2.0 DESCARTADO por el usuario (no proponerlo).
3d. **SPYREX (desde el 30-nov):** recordar en UNA línea la **tanda mensual de anuncios** (4 versiones nuevas cada mes, a las 21:30, cada 3–4 días;
   la 1.ª tanda sale el 2, 5, 9 y 12-dic; la siguiente se prepara después del 12-dic con el gancho que mejor funcionó; ver `anuncios/` y
   `docs/PIPELINE_STATE.md` §15). Si es la primera sesión tras el 30-nov, recordar también: enlace en la bio, web pública, fijar el anuncio.
3c. **Mejoras pendientes que el usuario pidió recordar** (`docs/PIPELINE_STATE.md` §15, «Recordar al usuario»): mencionarlas en una línea al
   final del resumen mientras sigan pendientes: (1) ~~limpieza de MP4~~: HECHA el 29-nov (rama `medios`, `tools/medios.py`); (2) ~~clave de ElevenLabs con saldo~~: resuelto el 28-nov, ya no recordarlo.
4. Responder en español, breve (máx. ~15 líneas):
   - **Dónde estamos**: versión actual, último vídeo, rama y si hay cambios sin commit.
   - **Pendiente**: lo que quedó abierto, incluidas las decisiones que tocan al usuario.
   - **Siguiente paso propuesto**: uno, concreto.
   - Recordar en una línea que para pedir varios vídeos basta con `/loteN (títulos/hooks)` (skill `.claude/skills/lote/SKILL.md`).
   - Terminar preguntando qué quiere hacer. No empezar ningún trabajo por iniciativa propia.
