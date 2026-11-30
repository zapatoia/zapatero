# Cambio a una cuenta nueva de Claude (preparado el 29-nov-2026)

El proyecto vive entero en GitHub (`zapatoia/zapatero`, rama `main`), en Metricool y en ElevenLabs: **nada de eso depende de la cuenta de Claude.**
Lo único que está en la cuenta de Claude y hay que rehacer es lo de esta lista.

## 1 · En la cuenta nueva (lo hace el usuario en claude.ai)
1. **GitHub**: conectar la MISMA cuenta de GitHub (claude.ai/code → conectar GitHub). La app de Claude ya está instalada en el repo.
2. **Conector de Metricool**: Ajustes → Conectores → añadir Metricool e iniciar sesión con la MISMA cuenta de Metricool (marca `8415557`, canal Por Eso.TV).
3. **Entorno de la nube** (claude.ai/code → entornos → el entorno por defecto, o uno nuevo):
   - Acceso de red: **limitado**, con **gestores de paquetes: sí** y **servidores MCP: sí**.
   - Hosts permitidos (copiar tal cual):
     `api.elevenlabs.io`, `huggingface.co`, `cas-bridge.xethub.hf.co`, `cdn-lfs.hf.co`, `cdn-lfs-us-1.hf.co`, `us.aws.cdn.hf.co`, `cas-server.xethub.hf.co`
   - Variable de entorno: `ELEVENLABS_API_KEY` = la clave de ElevenLabs (la nueva, la que lee el saldo).
   - Script de configuración (setup script): `pip install moviepy elevenlabs pillow`
   - (El entorno antiguo «instagram-reels-autopublisher», con Facebook Graph, es de un intento anterior y NO hace falta.)
4. **En la cuenta antigua**: dejar la tarea diaria `trig_01LnEdK2H5uTmnoDDv9AAi9z` **PAUSADA** (ya lo está) o borrarla, para que nunca haya
   dos tareas programando los mismos huecos.

## 2 · La tarea diaria (la vuelve a crear Claude en la cuenta nueva, con `create_trigger`)
- Nombre: `Vídeos diarios: 2 vídeos + distribución`
- Horario: `CRON_TZ=Europe/Madrid 47 7,12 * * *` (rehecha el 29-nov: 1 vídeo por ejecución). Id en esta cuenta: `trig_01QV9TBQyBJ5DhRD93dQQnAz` · sesión NUEVA en cada disparo · aviso push (sin email) · conector: Metricool · **repositorio `zapatoia/zapatero` con escritura** (se añade en claude.ai: sin él no puede subir nada).
- **Crearla PAUSADA** (o sin activar) hasta hacer la prueba manual y medir el uso.
- Texto exacto (prompt) de la tarea:

```
Tarea automática del canal de documentales animados (pedida por el usuario; se ejecuta a las 07:47 y a las 12:47 de Madrid, 1 vídeo por ejecución SIEMPRE, sin límite de cola; nadie supervisa en directo, no preguntes nada).

Repositorio: zapatoia/zapatero. Si no está en esta sesión o el push se rechaza, añádelo con la herramienta mcp__claude-code-remote__add_repo (cárgala con ToolSearch "select:mcp__claude-code-remote__add_repo" si no la ves) con owner="zapatoia", repo="zapatero", access="push", y clónalo. Ponte en la rama main actualizada (git fetch origin main, checkout main, pull). ANTES de gastar nada, comprueba que puedes subir: git push --dry-run origin main. Si falla incluso tras add_repo, no produzcas nada y termina avisando de que la tarea no tiene acceso de escritura al repo.

Lee y sigue AL PIE DE LA LETRA docs/AUTOMATIZACION.md (lee solo las secciones que indica, no skills enteros). En resumen: el kit ya viene instalado por el entorno (instálalo solo si falta); topes de seguridad (push, Metricool, créditos de ElevenLabs; la cola ya NO limita: cada ejecución hace su vídeo); a las 07:47 medir y aprender con tools/aprendizaje.py (pendientes → consultas a Metricool → cargar → diagnosticar; los lunes, informe); idea: a las 07:47 ronda de /ideas con un subagente sonnet que devuelva solo las 2 mejores (produce la 1.ª y deja la 2.ª como "siguiente" en ideas/banco.json), a las 12:47 usa esa "siguiente"; experimento asignado con tools/aprendizaje.py experimento <proyecto> y reglas de aprendizaje/reglas.json; producir 1 vídeo con el pipeline completo reutilizando piezas y módulos de escenas existentes (código nuevo solo para lo propio del concepto), duración 45 s a 1:30, voz verificada con Whisper (regrabar solo la frase que falle, máximo 2 intentos; si sigue mal o el QA no pasa, no se programa); /distribuir en Instagram, YouTube y TikTok en los siguientes huecos libres (textos con el estilo del usuario, sin pedir OK); tools/aprendizaje.py registrar <proyecto>; log breve del día; commit y push directamente a main (permiso del usuario, sin pull request).

Termina con un mensaje de 3 a 6 líneas para el usuario: el título con el enlace al MP4, cuándo sale en cada red, créditos de ElevenLabs restantes y, si no se programó, por qué.
```

## 3 · Comprobación en la sesión nueva (poco uso)
`git log -1` en `main` · `[ -n "$ELEVENLABS_API_KEY" ]` + `python3 tools/eleven_saldo.py` (saldo real) · una consulta de solo lectura a Metricool
(`getBrandSettings` / `getScheduledPosts`: deben verse los 3 posts del documental 21 del 2 y 3-dic) · instalar el kit
(`bash .claude/skills/documental-animado/instalar/instalar_linux.sh`) · crear la tarea diaria PAUSADA · actualizar en `docs/AUTOMATIZACION.md`
el id nuevo de la tarea.

## 4 · Qué NO se pierde y qué sí
- Se conserva TODO lo del proyecto: código, kit, vídeos, guiones, ideas, aprendizaje, calendario, decisiones y el plan del martes (GitHub);
  los posts programados (Metricool); los créditos y la voz (ElevenLabs).
- Solo se pierde el historial de chats de la cuenta antigua: por eso el resumen de cada sesión está en `docs/sessions/`.
