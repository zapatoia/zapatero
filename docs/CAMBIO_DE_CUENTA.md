# Cambio a una cuenta nueva de Claude (preparado el 29-nov-2026)

El proyecto vive entero en GitHub (`zapatoia/zapatero`, rama `main`), en Metricool y en ElevenLabs: **nada de eso depende de la cuenta de Claude.**
Lo único que está en la cuenta de Claude y hay que rehacer es lo de esta lista.

## 1 · En la cuenta nueva (lo hace el usuario en claude.ai)
1. **GitHub**: conectar la MISMA cuenta de GitHub (claude.ai/code → conectar GitHub). La app de Claude ya está instalada en el repo.
2. **Conector de Metricool**: Ajustes → Conectores → añadir Metricool e iniciar sesión con la MISMA cuenta de Metricool (marca `telocuentobro`).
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
- Horario: `CRON_TZ=Europe/Madrid 47 7 * * *` · sesión NUEVA en cada disparo · aviso push (sin email) · conector: Metricool.
- **Crearla PAUSADA** (o sin activar) hasta hacer la prueba manual y medir el uso.
- Texto exacto (prompt) de la tarea:

```
Tarea diaria automática del canal de documentales animados (la pidió el usuario el 2026-11-28; nadie supervisa en directo, no preguntes nada).

Repositorio: zapatoia/zapatero. Si no está en esta sesión, añádelo con add_repo (acceso push) y clónalo. Ponte en la rama main actualizada (git fetch origin main, checkout main, pull).

Lee y sigue AL PIE DE LA LETRA el archivo docs/AUTOMATIZACION.md del repositorio. En resumen: preparar el kit; comprobar los topes de seguridad (créditos de ElevenLabs en publicaciones/creditos_eleven.json y cola del calendario); /ideas 2 con datos frescos de Metricool (competidores de Instagram como fuente principal); producir los 2 vídeos con el pipeline completo, duración variable de 45 s a 1:30, y verificación de la voz con Whisper (regrabar solo la frase que falle, máximo 2 intentos; si sigue mal o el QA no pasa, ese vídeo no se programa); /distribuir en Instagram, YouTube y TikTok en los siguientes huecos libres (textos con el estilo del usuario, sin pedir OK); guardar sesión y log del día; commit y push directamente a main (permiso del usuario, sin pull request).

Termina con un mensaje de 5 a 8 líneas para el usuario: los títulos, cuándo sale cada uno en cada red, créditos de ElevenLabs restantes estimados y cualquier vídeo no programado y por qué.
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
