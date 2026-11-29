# Métricas disponibles en Metricool para el ciclo de aprendizaje (consultado 29-nov-2026)

Consulta hecha con `getAnalyticsAvailableMetrics`, preparando el ciclo de aprendizaje del martes 1-dic.
**No hay curva de retención segundo a segundo** en ninguna red: solo medias por vídeo. El diagnóstico «dónde falla» se hace con:
**gancho** = tasa de salto en 3 s (Instagram) · **medio** = tiempo medio visto ÷ duración · **final** = % que lo ve entero (TikTok) ·
**valor** = guardados y compartidos por alcance.

## Instagram Reels (`network=instagram`, `connector=reels`) — la mejor
- `reelsSkipRate` (IGRE30): % que salta en los **primeros 3 s** → calidad del GANCHO.
- `reelsViewRate` (IGRE28): % de vistas de más de 3 s.
- `retention` (IGRE27): % medio del vídeo visto. `averageWatchTime` (IGRE24), `videoViewTotalTime` (IGRE25).
- `views` (IGRE23), `reach` (IGRE11), `likes`, `comments`, `saved` (IGRE12), `shares` (IGRE21), `reposts`, `interactions`, `engagement`.
- No usar: `videoViews` (IGRE13) ni `videoViewsTotal` (IGRE15), obsoletas.

## TikTok (`network=tiktok`, `connector=posts`)
- `fullVideoWatchedRate` (TKPO13): % que lo ve **entero** → calidad del FINAL/ritmo.
- `totalTimeWatched` (TKPO14), media calculada TKPO15 (tiempo medio visto), `duration` (TKPO06).
- `views`, `reach`, `likes`, `comments`, `shares`, `engagement`.
- Origen de las vistas: `forYou` (TKPO16), `follow`, `hashtag`, `sound`, `personalProfile`, `search` → si el algoritmo lo empuja (Para ti).

## YouTube (`network=youtube`, conector `videos published in range`, comprobado el 29-nov)
- `YTVP02` fecha y hora, `YTVP17` título, `YTVP06` vistas, `YTVP08` duración media vista, `YTVP09` likes, `YTVP11` comentarios, `YTVP12` compartidos.
- El conector `videos` (YTVI*) está obsoleto: no usar.

## Comprobado el 29-nov con datos reales
- Cada fila = una publicación; la 1.ª columna pedida (`IGRE02` / `TKPO02` / `YTVP02`) es la fecha y hora de publicación (`20261128143007`):
  así se casa cada fila con su vídeo (`publicaciones/calendario.json`, ±20 min).
- TikTok: `TKPO06` = duración (s), `TKPO07` = vistas; `TKPO13`/`TKPO15`/`TKPO16` pueden venir vacías en vídeos de pocos días.
- Instagram: `IGRE27` (retención) puede venir vacía; el script usa entonces `IGRE24` ÷ duración.
- Todo esto lo usa `tools/aprendizaje.py` (consultas exactas: `python3 tools/aprendizaje.py pendientes`).
