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

## YouTube
- El conector `videos` está **entero obsoleto** («Do not use»). El martes, probar `getAnalyticsAvailableMetrics` con `network=youtube`
  y los conectores `videos published in range` / `all videos` para encontrar vistas y duración media de visualización de los Shorts.
