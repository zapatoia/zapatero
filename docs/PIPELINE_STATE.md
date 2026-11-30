# PIPELINE_STATE — estado ACTUAL del proyecto

> Última actualización: 2026-12-01 (sesión `docs/sessions/2026-11-30-03.md`, rama `claude/happy-hypatia-yjil94`; todo lo de la sesión, salvo este guardado, también en `main`).
> **Este documento solo guarda lo VIGENTE** (aligerado el 1-dic: pesaba 97 KB y cada sesión lo leía entero). Todo el historial hasta el
> 1-dic, sin borrar nada, está en [`docs/archivo/PIPELINE_STATE-historial-hasta-2026-12-01.md`](archivo/PIPELINE_STATE-historial-hasta-2026-12-01.md);
> el detalle de cada sesión, en `docs/sessions/`; lo de cada día de la tarea automática, en `docs/automatizacion/`.

## 1. Cómo usar este documento
- **Al empezar una sesión:** `CLAUDE.md` → este documento → la última sesión de `docs/sessions/` (o `/resume-session`). No cambiar nada hasta que el usuario lo pida.
- **Al terminar:** `/save-session` reescribe aquí lo que haya cambiado (estado vigente) y añade la sesión al §16. Lo que deje de ser vigente se mueve
  al archivo de historial (nunca se borra).
- Reglas operativas: `CLAUDE.md`; reglas del vídeo: `.claude/skills/documental-animado/SKILL.md` §7 (obligatorias).

## 2. Qué es el proyecto
- **Canal «Por Eso.TV»** (@poreso.tv desde el 30-nov; antes «Te lo cuento bro», cuenta de Instagram perdida). Documentales animados
  **verticales 9:16**, 45 s – 1:30, 100 % animados por código (kit `documental-animado`, motor `motor/variantes/vertical/motor.py`, 60 fps, −14 LUFS)
  con la **voz del usuario** (ElevenLabs, voice_id `851ejYcv2BoNPjrkw93G`, `eleven_v4` sin etiquetas, una toma, verificada con Whisper).
- Final en **bucle** + «Pásaselo a…» dentro de la voz (sin outro); **portada** «POR ESO.TV» morada en el fotograma 0; marca en `marca/`.
- Formato 3D antiguo **archivado** en la rama `archivo-3d` (`docs/archivo/3D.md`). Kit 2.0, estilo premium y estilo 3.0: descartados / en espera.

## 3. Estado en una frase (1-dic)
- **Todo automático:** tarea `trig_01QV9TBQyBJ5DhRD93dQQnAz` a las **07:47 y 12:47** Madrid, 1 vídeo cada una → `/distribuir` en Instagram, YouTube
  y TikTok (Metricool, marca `8415557`, huecos fijos **14:30 y 19:30**) → registrar para aprender → push a `main`. Guía: `docs/AUTOMATIZACION.md`.
- Últimos vídeos: **25** calendario 2037 y **26** lápiz/grafeno (publicados el 30-nov en las 3 redes, verificado). El 21 y el 23 se cancelaron al
  cambiar de cuentas; el 24 salió en las cuentas antiguas (solo se mide en YouTube).
- **Uso extra para calidad (1-dic, pedido del usuario):** presupuesto por ejecución ≤ 35 % de la sesión y ≤ 5 % de la semana (2.ª subida: 3 versiones del arranque, verificación independiente de datos,
  espectador de prueba, 3 títulos, análisis visual del mejor/peor vídeo los lunes); ronda de ideas con el
  mismo modelo que la sesión (no Sonnet), 2 borradores de guion, revisión visual a fondo (hasta 3 renders), abogado del diablo también a las 12:47
  (`docs/AUTOMATIZACION.md` 2-extra; orden de la tarea actualizada).
- **Mañana 1-dic 07:47:** sale de la **cola del usuario** «¿Cuántas veces más vas a ver a tus padres?» (`ideas/banco.json → cola_usuario`).
- **Generador de ideas** renovado el 30-nov/1-dic (ver §5). **Votos del usuario:** 55 (`ideas/votos.json`), 16 reglas; la ronda lee el resumen `ideas/gusto.json` (16 KB, todos los votos con motivo). **Biblioteca:** 23 fichas, 5 de reels analizados el 30-nov (`ideas/biblioteca_exito.json`).

## 4. Piezas del sistema (dónde está cada cosa)
| Pieza | Dónde | Notas |
|---|---|---|
| Producir un vídeo | `.claude/skills/documental-animado/SKILL.md` | §0 instalación (`instalar/instalar_linux.sh`), §7 reglas del usuario, §7 punto 5b **gancho visual** (1-dic) |
| Lotes | `.claude/skills/lote/SKILL.md` (`/loteN`) | uno a uno, pipeline completo |
| Ideas | `.claude/skills/ideas/SKILL.md` (`/ideas N`) | pilares, rúbrica /140, abogado del diablo, 5 finalistas |
| Votar ideas | `.claude/skills/votar/SKILL.md`, `tools/votos.py` | ideas + ganchos (A/B/C); reglas y gusto en `ideas/votos.json` |
| Distribuir | `.claude/skills/distribuir/SKILL.md`, `docs/DISTRIBUCION.md` | textos «🤯 TÍTULO + emoji» + 5 hashtags, sin OK; `publicaciones/calendario.json` |
| MP4 | rama `medios` (`tools/medios.py`) | los MP4 no van a `main`; se vacía el día 1 de cada mes (Metricool guarda su copia: comprobado 1-dic) |
| Aprender | `tools/aprendizaje.py` → `aprendizaje/`, `ideas/aprendizaje.json` | medir ≥ 72 h, diagnosticar, experimentos (1 de cada 2), informe de los lunes |
| Spyrex (producto) | `producto/spyrex/`, `tools/empaquetar_spyrex.py`, `web/spyrex/` (Netlify, spyrex.bio), `anuncios/` | kit de animación + voz a 9,99 € en Gumroad |
| Clientes | `clientes/aura-espai/` | vídeo de muestra; no entra en el kit |

## 5. Generador de ideas (estado 1-dic)
- **5 pilares** (`ideas/pilares.json`; cambios del usuario el 1-dic: entran **«¿Qué hacer si…?» bien ejecutado** —emergencias tuyas con solución inesperada, no plagas— y **«Costumbres que haces sin saber por qué»**; sale **«Pruébalo tú ahora»**): **Costumbres**, **Escala imposible**, **Tu cuerpo y tu cerebro
  (lo que te pasa a ti)** (el favorito) y **Tu vida en números** (sustituye a «Lo cotidiano», retirado por 0 «sí») y **¿Qué hacer si…?**. Fuera: mitos y «qué hacer si» de plagas o de casa sin giro.
- **Rúbrica /140:** «Cena» ×3 y **«Tu gusto» ×3** (estricto: 5 solo para «sí» votados de pilares con gusto ≥ 0,7); competidores, patrón y arbitraje ×1.
  Regla de chispa: `cena` ≤ 2 no pasa. La rúbrica aún no acierta con el gusto del usuario (media «sí» < «no»): por eso pesan votos y reglas.
- **Ronda:** ~45 ideas dentro de pilares (los «sí» de la reserva entran siempre), filtro, top 10 verificado (**abriendo la fuente** en las webs
  permitidas), **5 finalistas de ≥ 3 pilares (máx. 2 por pilar)**, **abogado del diablo** y elección final del agente principal. **Máx. 1 vídeo de sueño cada 10 días** (usuario: ya hay 09, 13 y 24).
  Patrones nuevos de los reels del usuario: gancho de transformación/zoom que revela el objeto, metáfora visual continua (2 reels), paradoja de dos casos, promesa numerada, compartir emocional.
  Pasada de 90 días de Metricool solo los lunes. TikTok: solo web (no hay competidores en Metricool); YouTube: si el usuario añade canales.
- Cada vídeo guarda `nota`, `desglose` (con `cena` y `gusto`) y `pilar` en `guion.json → idea_ficha` → **revisión de «Cena» con datos el 28-dic**.
- **Cola del usuario** (`banco.json → cola_usuario`): ideas que el usuario fija; la tarea las produce antes que cualquier otra.
- Prueba del 30-nov noche: `ideas/rondas/2026-11-30-prueba-generador.md` (48 ideas; elegida «padres»). Una ronda ≈ 9 min y ~270 k tokens.

## 6. Entorno
- Red del entorno Default: ElevenLabs, Hugging Face (Whisper), auraespai.com, spyrex.bio, resultaaquee.com y, **desde el 1-dic, fuentes para verificar
  datos:** es/en.wikipedia.org, **www.ine.es** (con «www.»), pubmed.ncbi.nlm.nih.gov, www.nasa.gov, www.who.int. El resto de webs da 403 (BBC, nobelprize…).
- `ELEVENLABS_API_KEY` solo del entorno (nunca guardarla ni imprimirla). Saldo: `tools/eleven_saldo.py` (~84.500 el 30-nov; ~900 por vídeo; renueva el 26-dic).
- **El repositorio `zapatoia/zapatero` es PÚBLICO** (Metricool descarga los MP4 por URL raw): ver §15.

## 7. Arreglos del 1-dic (para no repetirlos)
- `tools/aprendizaje.py cargar`: cada fila de métricas se casa con la publicación **más cercana de todo el calendario** (vídeos y anuncios), sin
  canceladas y sin empates (antes los anuncios de las 21:30 se habrían mezclado con el vídeo de las 19:30). 21 y 23 sin publicaciones fantasma.
- `tools/mantenimiento.py`: las ideas votadas «sí» no se archivan al recortar la reserva. `tools/votos.py`: no propone ideas repetidas ni de pilares retirados.

## 15. Decisiones que debe tomar el usuario
- **(1-dic, análisis del sistema) Repo público:** cualquiera descarga gratis el kit de Spyrex, la estrategia y el material de Aura Espai. Propuesta:
  repo principal privado + repo público solo para MP4 (`tools/medios.py`). El cambio de visibilidad lo hace el usuario en GitHub.
- **(1-dic) Spyrex en el canal:** quitar la mención del kit del primer comentario de los vídeos de contenido hasta ~1.000 seguidores y llevar los
  anuncios a una cuenta propia de «así hago mis vídeos con IA»; como mínimo, retrasar los anuncios de Instagram (enlace restringido).
- **(1-dic) Pendientes del análisis:** «veta NN» para parar un vídeo antes de publicarse (5), experimentos con 6 por brazo y medianas (6),
  plantillas de escena por pilar (7, el usuario tiene dudas: explicado en la sesión).
- (30-nov) Precio de lanzamiento real de Spyrex y quitar el 29,99 € tachado; subir zip y textos a Gumroad y reembolso de 7 días; probar el kit en Mac/Windows.
- (30-nov) Restricción de enlaces de Instagram: pedir revisión, quitar el enlace de la bio unos días. Search Console: mirar el sitemap.
- (30-nov) Estilo 3.0 (en espera; pedir de nuevo los vídeos de referencia) y servicio de vídeos para negocios (Aura Espai: idioma y voz).
- **Recordar al usuario (`/resume-session` lo menciona):**
  00. **TANDA MENSUAL DE ANUNCIOS DE SPYREX:** cada mes, 4 versiones nuevas (gancho distinto, otros clips; nunca resubir el mismo MP4) cada 3–4 días
      a las 21:30. 1.ª tanda: 2, 5, 9 y 12-dic. La siguiente, después del 12-dic, con el gancho que mejor haya funcionado.
  - Votar de vez en cuando (`/votar`, 10 ideas, ~5 min): en diciembre ~1 vez por semana; desde enero cada 2–3 semanas. Opcional.

## 16. Índice de sesiones
- [2026-11-26-01](sessions/2026-11-26-01.md) — creación del pipeline, vídeo 01 (v1 detallada, v1 minimalista, v2), narrador fijo, sistema de sesiones.
- [2026-11-26-02](sessions/2026-11-26-02.md) — vídeo 01 v3 (audio, iconos con brillo, cámara, encuadres), v4 (guion del usuario, iconos integrados), v5 (voz sin ruido, −16 LUFS, música original); **v5 aprobada (tag `v5`)**.
- [2026-11-27-01](sessions/2026-11-27-01.md) — **formato B**: kit «documental-animado» instalado y motor vertical 9:16 propio; documentales 01 (bombas en Madrid), 02 (Europa sin Francia), 03 (¿el centro del mundo?), 04 (mitad de la humanidad) y 04-v2 (66 s).
- [2026-11-27-02](sessions/2026-11-27-02.md) — juegos 05 (sigue la pelota roja, «perfectísimo») y 06 (penalti de reflejos); outro obligatoria (`outro.py`); **estilo premium** creado (carpeta + `LEEME.md`), vídeo 07 descartado con correcciones apuntadas.
- [2026-11-27-03](sessions/2026-11-27-03.md) — vuelta al estilo del kit; vídeos a partir del guion de reels ajenos: 08 (antepasados), 09 (dormir por venganza, SFX +4 dB), 10 (juego de 30 segundos); 3 módulos de escenas nuevos y reglas de mejora continua y revisión a tamaño real.
- [2026-11-27-04](sessions/2026-11-27-04.md) — vídeos a partir de ideas del usuario: 11 (político, con los programas del PSOE; «no será lo habitual»), 12 (mosquitos, «me gusta»), 13 y 13 v2 (sin dormir, hora a hora); 3 módulos de escenas nuevos; reglas: pocos datos y conceptos animados, sin párpados, sin velos sin transición.
- [2026-11-28-01](sessions/2026-11-28-01.md) — documentales 14 (agujero que atraviesa la Tierra, física real, 2:33), 15 (siempre de día), 16 (ajedrez, idea de un reel; 1.ª frase regrabada dos veces); módulos `escenas_tierra.py`, `escenas_dia.py`, `escenas_ajedrez.py`.
- [2026-11-28-02](sessions/2026-11-28-02.md) — **lote de 4 documentales, uno a uno**: 17 (afeitarse no da más barba), 18 (música sin cables / Bluetooth), 19 (la mitad de tu vida, ley de Paul Janet), 20 (por qué hay tan pocos zurdos); módulos `escenas_barba.py`, `escenas_auris.py`, `escenas_vida.py`, `escenas_zurdo.py`; protagonista en primer plano `cara_b`.
- [2026-11-29-01](sessions/2026-11-29-01.md) — **ElevenLabs v4, primeros 2 s, plan del martes (aprendizaje, kit 2.0), cambio de cuenta preparado**
- [2026-11-28-03](sessions/2026-11-28-03.md) — **distribución**: investigación Metricool/Buffer/APIs; Metricool Starter contratado y conectado a Claude (IG, YouTube, TikTok); plan en `docs/DISTRIBUCION.md`; sin vídeos ni cambios en la pipeline.
- [2026-11-28-04](sessions/2026-11-28-04.md) — **distribución operativa**: §5 aplicado (`config/redes.json`, `publicaciones/calendario.json`, skill `/distribuir`); documental 21 (párpado, `escenas_parpado.py`) programado en IG/YouTube/TikTok; estilo de textos del usuario y textos sin OK.
- [2026-11-29-02](sessions/2026-11-29-02.md) — **cuenta nueva**, prueba de la tarea (22 hecho sin subir), automatización 1 vídeo × 2 ejecuciones, kit 2.0 v1, **ciclo de aprendizaje completo**.
- [2026-11-30-01](sessions/2026-11-30-01.md) — **Spyrex**: README, web de venta (Netlify + Gumroad), kit limpio empaquetado y probado, 4 anuncios programados (2/5/9/12-dic 21:30), mención del kit en el primer comentario; tanda de anuncios mensual.
- 2026-11-29 (tarea automática, prueba): documental 23 «¿Por qué nunca consigues resolver un cubo de Rubik?» (escenas_rubik.py: cubo 3D real reutilizable); programado IG/YT 3-dic 19:30, TikTok 4-dic 14:30. Log: docs/automatizacion/2026-11-29.md
- 2026-11-30 07:47 (tarea automática): documental 25 «Tu calendario de 2026 volverá a servir en 2037» (escenas_calendario.py: calendario de pared reutilizable); programado IG/YT/TikTok 30-nov 14:30. Log: docs/automatizacion/2026-11-30.md
- [2026-11-30-02](sessions/2026-11-30-02.md) — **rebranding a Por Eso.TV** (Instagram perdido): portada morada, @poreso.tv en web/kit/anuncios, anuncios re-renderizados y reprogramados en las cuentas nuevas, dominio spyrex.bio, imagen al compartir, cola a 0; restricción de enlaces en Instagram.
- [2026-11-30-02](sessions/2026-11-30-02.md) (2.ª parte) — garantía 7 días, Search Console, enlace en YouTube, análisis del estilo 3.0 (en espera), skill de Instagram revisada y catálogo de ganchos aplicado (`gancho_formula`).
- [2026-11-30-03](sessions/2026-11-30-03.md) — **votaciones (45 votos, 12 reglas, ganchos), generador con 4 pilares** («Tu vida en números» sustituye a «Lo cotidiano»), «Tu gusto» ×3, abogado del diablo, cola del usuario (padres → 1-dic 07:47); **análisis del sistema**: arreglo de métricas (anuncios/cancelados), fuentes de datos en la red, gancho visual obligatorio, PIPELINE_STATE aligerado.
- 2026-11-30 noche (misma sesión, tras guardar): `/analizar-reel` × 2 (silla para atragantarte — chococlis; por qué envejecemos — dateunshortxtra) → 2 fichas y 2 patrones en `ideas/biblioteca_exito.json`; **5.º pilar «¿Qué hacer si…?» (bien ejecutado)**; luego 3 reels más (siesta, 8 h vs 6 h, casi imposible), votación (c) y «Costumbres» sustituye a «Pruébalo»; `ideas/gusto.json`.
