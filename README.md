# Te lo cuento bro · documentales animados verticales

Fábrica de **documentales animados en vertical (9:16)** para **TikTok, Instagram Reels y YouTube Shorts**. Cada vídeo dura entre 45 s y 1:30,
está animado al 100 % por código (mapas con vuelo de cámara, cifras que ruedan, barras, listas, flujos…) y lleva la voz del canal sincronizada
palabra por palabra con subtítulos cinéticos.

Todo el proceso, de la idea a la publicación, lo hace **Claude Code** siguiendo las skills de este repositorio. Dos veces al día corre solo en la nube.

```
idea ─► guion con fuentes ─► voz (ElevenLabs) ─► verificación (Whisper) ─► animación + render ─► QA ─► programación en redes (Metricool) ─► medición y aprendizaje
```

---

## Qué hace

| Paso | Qué ocurre | Dónde |
|---|---|---|
| **Ideas** | Busca señales virales (competidores en Metricool, estadísticas propias, tendencias, efemérides), genera muchas ideas y se queda con las mejores, con gancho incluido. | `/ideas` · `ideas/` |
| **Guion** | Guion corto con gancho en los 3 primeros segundos y las fuentes de cada dato. Los datos dudosos nunca se presentan como hechos. | `documentales/NN-tema/guion.json` |
| **Voz** | Una sola toma con ElevenLabs. Whisper comprueba que se dice lo que pone el guion. La última frase se regraba para que enlace con el gancho y el vídeo funcione en bucle. | `motor/nucleo/`, `motor/herramientas/` |
| **Animación** | Motor HTML/JS (d3 + mapa del mundo) dirigido desde Python. Portada del canal en el fotograma 0 y efectos de sonido reales. | `.claude/skills/documental-animado/motor/` |
| **QA** | Comprueba el audio (−14 LUFS), la sincronía, la duración y los fotogramas clave antes de dar el vídeo por bueno. | `qa.json` de cada proyecto |
| **Distribución** | Programa el vídeo en las tres redes en los siguientes huecos libres (14:30 y 19:30, hora de Madrid), con título, hashtags y una pregunta en el primer comentario. | `/distribuir` · `publicaciones/` |
| **Aprendizaje** | Mide cada vídeo cuando lleva ≥ 72 h publicado, diagnostica dónde falla, propone experimentos y saca un informe cada lunes. | `tools/aprendizaje.py` · `aprendizaje/` |

## Estructura

```
.claude/skills/
  documental-animado/    el kit: SKILL.md (reglas obligatorias en §7), instalador y motor de render
  ideas/                 generador y filtro de ideas
  lote/, lote2…lote10    producción en lote, un vídeo detrás de otro
  distribuir/            programación en Metricool
  analizar-reel/         desmonta reels virales y guarda su estructura
  resume-session/, save-session/   continuidad entre sesiones
documentales/NN-tema/    un proyecto por vídeo: guion, audio, palabras, QA, publicación
ideas/                   banco de ideas, biblioteca de reels de éxito, rondas
aprendizaje/             vídeos medidos, reglas aprendidas, experimentos
publicaciones/           calendario de huecos por red y control de créditos de voz
tools/                   aprendizaje, medios (MP4), saldo de ElevenLabs, efectos, mantenimiento
docs/                    documento maestro, automatización, distribución, sesiones
```

## Puesta en marcha

1. **Instalar el kit** en Linux (2–3 min):
   ```bash
   bash .claude/skills/documental-animado/instalar/instalar_linux.sh
   ```
   Deja un entorno en `~/.venvs/documental-animado/`. En Mac o Windows, ver `.claude/skills/documental-animado/INSTALAR.md`.
2. **Clave de ElevenLabs** en la variable de entorno `ELEVENLABS_API_KEY`. Nunca se guarda en el repositorio ni se imprime.
3. **Conector de Metricool** en Claude, para distribuir y medir.

## Uso con Claude Code

| Comando | Qué hace |
|---|---|
| `/loteN título 1 / título 2 / …` | Produce N vídeos completos, uno detrás de otro. |
| «Haz N vídeos y distribúyelos» | `/ideas N` → `/lote N` → `/distribuir`, sin preguntas. |
| `/ideas N` | Solo ideas: las N mejores, con gancho y concepto. |
| `/distribuir` | Programa en las tres redes los vídeos terminados que faltan. |
| `/analizar-reel` + vídeos adjuntos | Guarda la estructura de reels de referencia para el generador de ideas. |
| `/resume-session` · `/save-session` | Retoma o guarda el contexto del proyecto entre chats. |

## Automatización diaria

Una tarea programada de Claude en la nube se lanza a las **07:47** y a las **12:47** (Europe/Madrid). Cada ejecución hace **un vídeo**:
mide y aprende (por la mañana), elige la idea, produce el vídeo con el pipeline completo, lo programa en las tres redes y sube el trabajo a
`main`. Tiene topes de seguridad para los créditos de voz y para Metricool. Detalle completo en [`docs/AUTOMATIZACION.md`](docs/AUTOMATIZACION.md);
los registros de cada día están en `docs/automatizacion/`.

## Ramas y archivos

- **`main`**: código, guiones y datos. Los **MP4 finales no se guardan aquí** (`.gitignore`).
- **`medios`**: los MP4 que se publican (`python3 tools/medios.py subir …`). Se vacía el día 1 de cada mes, porque Metricool ya guarda su copia.
- **`archivo-3d`**: el formato 3D low-poly antiguo, archivado ([`docs/archivo/3D.md`](docs/archivo/3D.md)). No se usa.
- `build/` y `.render/` son temporales e ignorados.

## Documentación

- [`CLAUDE.md`](CLAUDE.md): reglas fijas del proyecto (léelo primero).
- [`docs/PIPELINE_STATE.md`](docs/PIPELINE_STATE.md): documento maestro con el estado y las decisiones.
- [`.claude/skills/documental-animado/SKILL.md`](.claude/skills/documental-animado/SKILL.md): cómo se hace un vídeo, paso a paso.
- [`docs/DISTRIBUCION.md`](docs/DISTRIBUCION.md): publicación en redes con Metricool.
- [`docs/METRICAS_APRENDIZAJE.md`](docs/METRICAS_APRENDIZAJE.md): qué se mide y cómo se aprende.
- `docs/sessions/`: resumen de cada sesión de trabajo.
