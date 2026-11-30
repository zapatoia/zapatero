---
name: ideas
description: Genera muchísimas ideas de vídeo a partir de señales virales (competidores de Instagram en Metricool —la fuente principal—, estadísticas propias de Metricool, tendencias y efemérides de la web) y las filtra a fondo hasta quedarse con las N mejores, cada una con gancho y concepto listos para producir. Usar cuando el usuario pida «haz N vídeos (y distribúyelos)» SIN dar títulos, «/ideas N», «dame ideas», «busca ideas virales».
---

# /ideas N — de cero a N conceptos ganadores (pedido del usuario, 28 nov 2026)

**Uso habitual:** el usuario escribe «haz 6 vídeos y distribúyelos». Entonces:
`/ideas 6` (este skill, sin preguntar nada) → `/lote 6` con los 6 títulos/ganchos elegidos (`.claude/skills/lote/SKILL.md`, tal cual) →
`/distribuir` (`.claude/skills/distribuir/SKILL.md`, sin pedir OK a los textos) → informe final. **No se pregunta nada en ningún paso.**
Si solo pide ideas («dame ideas», «/ideas 10»), se entrega la lista de elegidas + reserva y se para.

Archivos:
- `ideas/banco.json` — hechas (no repetir), reserva (ideas buenas sin usar), descartadas, **rendimiento** real por vídeo, **vetos**, historial de rondas.
- `ideas/rondas/AAAA-MM-DD-HHMM.md` — la ronda completa: señales, las ~80 ideas, filtro, puntuaciones, top 15 investigado, elegidas y por qué.
- `ideas/pilares.json` — los 4 PILARES del canal (línea editorial sacada de los votos del usuario, 30-nov): se genera y se elige SOLO dentro de ellos.
- `ideas/fuentes/` — instantáneas con fecha de cada ronda: `competidores-AAAA-MM-DD.md` (top de competidores) y `canal-AAAA-MM-DD.md` (tus vídeos).

## Fase 0 · Contexto SIEMPRE ACTUALIZADO (pedido del usuario: nada de datos estáticos)
Cada ronda reconstruye el estado; lo guardado en `banco.json` es solo el historial, nunca se da por actual:
- **Vídeos hechos**: volver a listar `documentales/[0-9]*/guion.json` (título) y añadir a `banco.json → hechas` los que falten (nº, título,
  categoría, fórmula, ruta). Así cuentan también los vídeos hechos fuera del flujo de ideas.
- **Publicados**: leer `publicaciones/calendario.json → publicaciones` y casar cada vídeo con sus fechas por red.
- Leer `ideas/pilares.json` (pilares con ejemplos de «sí» y «no») y **`ideas/gusto.json`** (reglas, gusto, TODOS los votos con su motivo y el gancho elegido, ganchos; resumen pequeño que genera `tools/votos.py resumen`) ANTES de generar nada. **No leer `ideas/votos.json` entero** (es el historial y pasa de 80 KB).
- Leer `ideas/banco.json` (reserva, descartadas, vetos) y `documental-animado/SKILL.md` §7 (tono: pocas cifras, conceptos animados, gancho
  con acción, nada político salvo petición, explicaciones para un niño de 12 años).
- Fecha de publicación prevista (siguientes huecos en `calendario.json`): efemérides y temporada de ESA semana.
- **Ganchos:** al escribir el gancho de cada idea, mirar `ideas/formulas_gancho.md` y proponer el que mejor encaje (sin forzarlo: la pregunta directa sigue valiendo). Si el vídeo tiene un experimento de gancho asignado, manda el brazo asignado.

## Fase 1 · Señales (se piden de nuevo en cada ronda)
1. **Competidores de Instagram (Metricool) — LA FUENTE PRINCIPAL (decisión del usuario).** Últimos 30 días, por tramos de 3–4 días porque
   el volumen es grande (~800 Reels/mes; una sola llamada de 30 días pasa de 100.000 tokens y la rechaza):
   - pasada A, ligera, para todo el mes: `IGCR01` cuenta, `IGCR05` fecha, `IGCR09` interacciones (tramos de 7 días);
   - calcular la **mediana de interacciones de cada cuenta** y el **«veces su media»** de cada Reel (interacciones ÷ mediana de su cuenta);
   - **VELOCIDAD (29-nov):** además, `velocidad` = interacciones ÷ días desde la publicación (mínimo 1) y **«veces su velocidad»** = velocidad ÷
     mediana de velocidad de su cuenta. Un Reel de ≤ 7 días con «veces su velocidad» ≥ 5 está **EN RACHA**: es la señal más fuerte (tema que el
     algoritmo empuja AHORA). La señal de competidores de un tema = el mayor de «veces su media» y «veces su velocidad», +1 punto si está en racha;
   - pasada B, con texto, solo en los tramos donde caen los ~30 Reels con más «veces su media» y más interacciones absolutas:
     `IGCR01, IGCR09, IGCR03` (y `IGCR04` url si hace falta), tramos de 2–3 días.
   - Descartar los Reels promocionales («comenta X», «link en mi perfil», venta de cursos o herramientas) y los de temas que chocan con los vetos.
   - De cada Reel ganador sacar: TEMA, ÁNGULO y FÓRMULA DEL GANCHO (nunca el guion). Agrupar por patrones («¿haces X? lo haces mal», mito
     corregido, cuerpo/sueño cotidiano, reto de números…) y ver qué patrón tiene más «veces su media».
   - **ROBUSTEZ DE LA SEÑAL (usuario, 30-nov: «no basarse solo en los Reels recientes con más interacciones de unas pocas cuentas»):**
     (a) **Cuentas apagadas:** si una cuenta tiene < 6 Reels en los últimos 30 días o su mediana reciente es muy baja (< 500 interacciones), marcarla
     «apagada» en el archivo de fuentes: no aporta señal de la semana (sí patrones). (b) **Suelo ABSOLUTO (2.ª versión, usuario 30-nov):** solo cuenta como Reel viral el que tiene **≥ 10.000 interacciones** (≥ 5.000 si su cuenta tiene mediana > 1.000).
     Un «veces su media» alto sobre una mediana < 500 NO es señal por sí solo (la mediana baja lo infla): manda el número absoluto. Al puntuar, limitar «veces su media» a 50×. (c) **Un Reel suelto vale como máximo señal 3.** Sube a 4–5 solo si el TEMA o el PATRÓN lo respaldan ≥ 2 Reels de
     ≥ 2 cuentas distintas, o está EN RACHA con ≥ 10× y la cuenta tiene ≥ 6 Reels en 30 días. (d) **Pasada C, evergreen (SOLO LOS LUNES, para ahorrar uso — 1-dic):** además de los últimos 30 días,
     mirar los últimos 90 (solo `IGCR01, IGCR05, IGCR09`, tramos de 7 días) y quedarse con lo que sigue funcionando semana tras semana: los temas
     atemporales pesan igual que los de la semana. (e) **Fuentes independientes de Instagram** (ver 2b y 3): web, Reddit, Shorts. (f) En el informe, pedir
     al usuario que añada MÁS competidores en Metricool si hay < 15 cuentas activas. (g) **Fuente general de virales de IA (usuario 30-nov):** Metricool solo ve las cuentas que se le añaden (no hay forma legal de descubrir Reels virales en general: el scraping está prohibido). La mejor fuente general es el FEED del usuario: cuando vea un Reel viral de IA, que lo mande con `/analizar-reel` o añada su cuenta en Metricool → Competidores. Las fichas `reel analizado` valen 4 en la rúbrica. Pedirle en el informe 3–5 cuentas virales de IA nuevas al mes y retirar las que lleven 30 días apagadas.
   - Guardar el top 30 en `ideas/fuentes/competidores-AAAA-MM-DD.md` (tabla cuenta · fecha · interacciones · veces su media · tema · patrón).
   - Si un tema ganador ya es un vídeo nuestro (p. ej. la barba del 17 hizo 48 k en un competidor), es una confirmación: subir el peso de esa
     categoría y fórmula, no repetir el tema.
   - **Competidores de YouTube (1-dic):** el conector `competitor videos` de YouTube existe (`YTCV01` fecha, `YTCV03` canal, `YTCV04` url, `YTCV06` título,
     `YTCV07` vistas, `YTCV09` likes). Si `getAnalyticsDataByMetrics` devuelve datos, tratarlos como los de Instagram (mediana por canal, «veces su media»,
     suelo de 50.000 vistas para contar como viral, robustez igual). Si viene vacío, pedir en el informe al usuario que añada 3–5 canales de Shorts de
     curiosidades en Metricool → Competidores → YouTube. **TikTok no tiene competidores en Metricool** (solo web: ver 3).
2. **Tu canal (Metricool, últimos 90 días, SIEMPRE de nuevo):**
   - TikTok: `TKPO02` fecha, `TKPO05` texto, `TKPO07` vistas, `TKPO08` likes, `TKPO10` compartidos, `TKPO13` % vídeo completo, `TKPO15` tiempo medio.
   - Instagram Reels: `IGRE02`, `IGRE03`, `IGRE23` vistas, `IGRE12` guardados, `IGRE21` compartidos, `IGRE27` retención, `IGRE30` % que salta en 3 s.
   - YouTube: `YTVP02`, `YTVP17` título, `YTVP06` vistas, `YTVP08` duración media vista, `YTVP12` compartidos.
   Casar cada post con su vídeo (texto/título y fecha; los del flujo nuevo, por `calendario.json`) y **sobrescribir** `banco.json → rendimiento`
   con los valores de hoy (`_actualizado` = fecha). Guardar la tabla en `ideas/fuentes/canal-AAAA-MM-DD.md`. Medias por categoría y fórmula:
   vistas, (compartidos+guardados)/1.000 vistas, retención, salto en 3 s. Pesa cada vez más a medida que hay vídeos con ≥ 72 h publicados;
   un gancho con salto en 3 s alto = fórmula de gancho a evitar.
2b. **ARBITRAJE DE IDIOMAS (29-nov): temas que triunfan en INGLÉS y casi nadie ha hecho en español.**
   - Si en Metricool hay competidores en inglés (en `banco.json → competidores_instagram` con `"idioma": "en"`), entran en la pasada A/B
     como los demás y sus ganadores se marcan como «arbitraje».
   - Siempre, además, 3 búsquedas web en paralelo (modo standard) del tipo «most viewed science/explainer shorts this week», «viral
     curiosity reels <mes año>», «r/todayilearned top this week» → 5–10 temas candidatos.
   - Para cada candidato, UNA búsqueda en español («<tema en español> reel/tiktok/short»): si no hay una versión en español popular, es
     **arbitraje** (llegas primero a tu público con una idea ya probada). Si ya está muy hecho en español, no cuenta.
3. **Web (WebSearch, 3–5 búsquedas en paralelo, modo standard):** efemérides y temporada de la semana de publicación, preguntas «por qué» muy
   buscadas, noticias curiosas recientes de ciencia/espacio/naturaleza (no tragedias). **Fuentes independientes (30-nov):** además, 2 búsquedas de temas
   curiosos MUY compartidos fuera de Instagram (r/todayilearned y r/explainlikeimfive top del mes/año, Shorts de ciencia y curiosidades más vistos) para
   tener ideas que no dependan de lo que hagan unos pocos competidores.
   **TikTok y YouTube (1-dic, sin scraping):** 2 búsquedas más en paralelo: «TikTok Creative Center trending hashtags Spain education/science» (temas y
   hashtags en subida esta semana en España) y «most viewed YouTube Shorts curiosidades/science <mes año>». Solo se toma el TEMA; cuenta como señal
   externa (×1) salvo que el mismo tema también lo respalde Instagram o YouTube de Metricool (entonces suma a la robustez como fuente independiente).

## Fase 1b · Aprender de TUS resultados (`ideas/aprendizaje.json`)
- Con la tabla del canal de la Fase 1, para cada vídeo con ≥ 72 h publicado: puntuación de éxito = media normalizada (frente a la mediana de tus
  vídeos) de vistas, (compartidos+guardados)/1.000 vistas, retención IG (`IGRE27`), % vídeo completo TikTok (`TKPO13`) y, en negativo, salto en 3 s
  (`IGRE30`). Agrupar por categoría, fórmula, tipo de gancho (pregunta / afirmación / acción / reto) y duración (45–60 / 60–75 / 75–90 s), y por **hashtag temático** usado (`por_hashtag`).
- Con ≥ 3 vídeos en un grupo: multiplicador = clamp(éxito medio del grupo, 0,6, 1,5); con menos, 1,0. Guardar en `aprendizaje.json` con fecha.
- **Los lunes** (o si han pasado ≥ 7 días desde `historial_semanal[-1]`): análisis a fondo de la semana → 3–5 conclusiones concretas («los ganchos
  de acción retienen un 20 % más», «lo de cuerpo funciona, lo de mapas no») en `conclusiones` e `historial_semanal`, y un párrafo en el informe.
- En la Fase 4, el criterio «Encaje con tu canal» = nota base × multiplicador de su categoría × el de su fórmula (máx. 5).

- **Ciclo de aprendizaje completo (29-nov, `tools/aprendizaje.py`):** el éxito por vídeo, los multiplicadores (`por_categoria`, `por_formula`,
  `por_gancho`, `duracion`, y los VISUALES `por_protagonista`, `por_ritmo`, `por_kit`) y `salto_3s_por_gancho` los calcula el script
  (`diagnosticar`); aquí solo se LEEN de `ideas/aprendizaje.json`. Si existe `pesos_rubrica` (calibración semanal: el criterio que mejor
  predice el éxito sube ×1,10 y el que peor ×0,90, entre 0,6 y 1,5), multiplicar con ellos los pesos de la Fase 4. Aplicar también
  `aprendizaje/reglas.json`. **Al pasar una idea a `hechas`, guardar `"nota"` (total) y `"desglose"` ({criterio: nota 1–5})**: sin eso
  no se puede calibrar el generador.

## Fase 1d · Gusto del usuario (votos, OPCIONAL; pedido del usuario 30-nov)
El generador es AUTOMÁTICO y no espera a nadie. Pero si existe `ideas/gusto.json → gusto` (lo calcula `python3 tools/votos.py resumen` cuando el usuario
vota ideas con `/votar`): (1) multiplicar el criterio «Encaje» y la nota por `por_categoria`, `por_formula` y `por_fuente` (0,7–1,3, ya solo con ≥ 3 votos por
grupo); (2) leer `motivos_no` como VETOS SUAVES (no repetir ese tipo de idea) y **`ideas/gusto.json → reglas`** como reglas de gusto escritas (aplicarlas al generar y al elegir); (3) mirar `rubrica`: si la nota media de los «sí» no supera a la de los «no»,
escribirlo en el informe («la rúbrica no acierta con tu gusto») y priorizar el criterio «Cena» y la originalidad sobre la señal de competidores. Sin votos, todo vale 1,0.

## Fase 1c · Fichas de éxito → biblioteca (`ideas/biblioteca_exito.json`) (pedido del usuario, 28-nov)
Para los **10 Reels de competidores con más «veces su media»** (sin promocionales), una ficha cada uno:
`cuenta · fecha · interacciones · veces su media · tema · gancho literal (1.ª frase del texto) · por qué engancha · estructura deducida
(p. ej. situación frustrante → misterio → culpable inesperado → consejo) · formato deducido (duración aprox., explicación / reto / lista / historia)
· motivo del éxito (universal, sorpresa, utilidad, emoción, compartible con destinatario…) · patrón reutilizable (frase general, p. ej.
«situación cotidiana frustrante con culpable inesperado») · qué es dato y qué es deducido` (Metricool solo da texto e interacciones: el vídeo no se ve).
- Las fichas de reels analizados (`/analizar-reel`) traen además la estructura MEDIDA (`palabras_3s`, `t_primer_corte`, `cortes_por_min`,
  `palabras_por_s`, `gancho_visual`): pasarla en la ficha de la idea elegida para que el guion y las escenas la imiten (ritmo y arranque).
- Añadirlas a `biblioteca_exito.json → fichas` (acumulativo, sin duplicar el mismo Reel) y recalcular `patrones`: cada patrón reutilizable con
  cuántas fichas lo respaldan y su «veces su media» medio, **SUMANDO `patrones_historico`** (lo que dejaron las fichas archivadas por
  `tools/mantenimiento.py`: n y suma de «veces su media»), para que la memoria de qué funciona no se pierda nunca. La biblioteca crece ronda a ronda: es la memoria de **por qué** funciona en tu nicho.

## Fase 2 · Generar ~45 ideas DENTRO DE LOS PILARES (simplificado el 1-dic: menos cantidad, más crítica, menos uso)
**Las ideas votadas «sí» por el usuario que sigan en la reserva (`voto_usuario` con «: si») entran SIEMPRE como candidatas** (con el gancho que eligió, `gancho_elegido_usuario`), cuentan dentro de las ~45 y solo caen si un dato no se puede verificar. **Cada idea lleva `pilar` (id de `ideas/pilares.json`).** Una idea que no encaja en ningún pilar NO se genera (excepción: como mucho 1 por ronda marcada `pilar: "explorar"`, que solo puede ir a la reserva o a una votación, nunca a las elegidas). Repartir las ideas entre los pilares (≥ 6 por pilar; son 5 desde el 1-dic) para que haya variedad.
Mezclar señales con fórmulas probadas. **Cada idea nace como MINI CONCEPTO** (no solo título): `gancho · situación · estructura (3–5 pasos)
· giro final · patrón de éxito de la biblioteca en el que se apoya · categoría · señal`. Inspirarse en los **patrones** (el porqué), no en el tema
del Reel: de «situación cotidiana frustrante con culpable inesperado» pueden salir ideas nuevas propias (la cola del súper más lenta…).
Fórmulas: «¿Qué pasaría si…?» · «¿Por qué…?» (cuerpo, cosas cotidianas) · mito → «No funciona» · cifra/afirmación que choca («Si tienes 20 años…»)
· historia oculta de un objeto cotidiano · escala imposible (comparar tamaños/tiempos) · reto/juego de 30 s · «tu cuerpo hace esto sin que lo sepas»
· «esto lo haces mal» · origen de una palabra/costumbre · lo que pasa segundo a segundo / hora a hora · «la verdad sobre…».
**Series (pedido del usuario, 28-nov):** proponer también 3–5 ideas de SERIE (un tema que da para 2–3 partes con gancho propio cada una,
p. ej. «Tu cuerpo mientras duermes · parte 1/3: los primeros 10 minutos»). Reglas: como mucho UNA serie activa (`banco.json → series`);
si se elige, la parte 1 entra en este lote y las siguientes quedan reservadas como prioridad de las próximas rondas (una por ronda, para que
salgan en días seguidos); cada parte acaba con «parte 2 mañana» y su título lleva «(1/3)»; cada parte se entiende sola.
**Orden de trabajo (30-nov): PRIMERO las propias atrevidas, ANTES de mirar competidores, para que no las contagien.** Pasada aparte de **≥ 20 ideas propias atrevidas**:
partir de un objeto, hábito o cosa cotidiana y buscar un DATO VERIFICABLE que cambie cómo se ve («no tenía ni idea»), pasando cada una por el **test de la cena**
(¿se lo contarías a alguien cenando?; si no, fuera). Entre las 20, **≥ 4 de «¿Qué hacer si…?»** (emergencias tuyas con solución inesperada) y **≥ 4 de «Costumbres que haces sin saber por qué»** (1-dic: «Pruébalo tú ahora» retirado por el usuario; nada de ilusiones ópticas que «marean»). Luego: ~12 de competidores de Instagram/YouTube (temas y patrones respaldados por ≥ 2 Reels o cuentas; adaptados a
nuestro estilo y a España), ~8 de fuentes independientes (web, Reddit, TikTok, Shorts), y ~5 inspiradas en lo que mejor ha funcionado en el canal (menos si casi no hay datos).

## Fase 2b · Ángulo propio SIN estropear la idea (pedido del usuario, 28-nov)
Solo para las ideas de competidor que lleguen al top 10 (no para todas; ahorro de uso, 1-dic): escribir **dos versiones del concepto**, (A) la del ángulo/gancho más cercano a lo que
funcionó y (B) un ángulo propio distinto (otra perspectiva, otro protagonista, otro gancho, otra estructura), y puntuar AMBAS con la rúbrica
completa de la Fase 4. **Se queda la de más nota; si empatan o B baja aunque sea 1 punto, se queda A.** Nunca se cambia el dato central ni se
debilita el gancho por diferenciarse. Aun quedándose A, el guion, el texto del gancho y el dibujo se escriben de cero (nunca la frase literal del
competidor). Apuntar en la ronda qué versión ganó y por qué.

## Fase 3 · Filtro duro (fuera sin puntuar)
Fuera si: **no encaja en ningún pilar** (salvo la única de «explorar»); choca con un «no» de `pilares.json` o con una regla de `gusto.json`; choca con un **veto** de `banco.json`; repite tema o ángulo de una **hecha** (o de otra idea de la misma ronda); no se puede
verificar con fuentes fiables; necesita fotos/vídeo reales, logos o personas reales para entenderse; es demasiado nicho (no le importa a
alguien de 15 a 45 años en España); no da para 60–90 s; el gancho no se puede decir en ≤ 8 palabras. Apuntar cada descarte con su motivo.

## Fase 4 · Puntuación (1–5 por criterio, con peso)
| Criterio | Peso |
|---|---|
| Gancho en 3 s (¿te para el dedo? ¿hay acción o pregunta que te toca a ti?) | ×3 |
| **Concepto completo**: la estructura mantiene hasta el final y el giro sorprende (se puntúa el concepto entero, no el título) | **×2** |
| **Patrón de éxito**: se apoya en un patrón de la biblioteca con buen «veces su media». Las fichas que **aporta el usuario** (`fuente: "reel analizado"`, elegidas a mano) valen **4** aunque no tengan cifras (5 si las tienen) | **×1** (antes ×2; 1-dic) |
| Hueco de curiosidad (necesitas saber la respuesta) | ×2 |
| Universal (le pasa / le importa a casi todo el mundo) | ×2 |
| **Señal de competidores de Instagram/YouTube** (el mayor de «veces su media» y «veces su velocidad»; EN RACHA = 5; aplicar la ROBUSTEZ de la Fase 1: un Reel suelto = máx. 3) | **×1** (antes ×2; 1-dic: las ideas de competidor eran las que peor votaba el usuario) |
| **Cena (30-nov): ¿se lo contarías a alguien cenando? ¿te hace decir «no tenía ni idea» / «¿en serio?»?** Es el criterio de CHISPA: lo cumplen o no, sin medias tintas (5 = lo cuentas seguro; 3 = «vale, curioso»; 1 = ya lo sabía o da igual). Guardar en `desglose` con la clave `cena` | **×3** |
| Otra señal externa (web, efeméride, tendencia de la semana) | ×1 |
| Encaje con lo que funciona en TU canal (categoría/fórmula con buen rendimiento) | ×2 |
| Animable literal con el kit (objetos y conceptos que se dibujan; protagonista, mano, ojo, mapas…) | ×2 |
| Giro o remate final (cierre que vuelve al gancho) | ×1 |
| Datos sólidos y fáciles (2–3 cifras con fuente) | ×1 |
| **Compartible**: ¿a QUIÉN se lo mandarías? («pásaselo al que siempre va pegado»): destinatario claro y gracioso = 5 (los compartidos son lo que más alcance da; 29-nov) | **×3** |
| **Arbitraje de idiomas**: triunfa en inglés y casi nadie lo ha hecho en español | **×1** (antes ×2) |
| **TU GUSTO (1-dic):** se puntúa con `ideas/gusto.json` y `ideas/pilares.json`, nunca a ojo: **ESTRICTO (1-dic: en la 1.ª prueba casi todas sacaban 5 y la nota no separaba):** 5 = SOLO si la idea es un «sí» del usuario (`voto_usuario`) o casi igual a uno Y su pilar tiene `gusto` ≥ 0,7 (en una ronda normal, como mucho 3–5 ideas llegan a 5); 4 = idea nueva que cumple de lleno ≥ 2 reglas suyas y su pilar tiene `gusto` ≥ 0,7; 3 = encaja en un pilar sin más, o su pilar tiene `gusto` < 0,5; 2 = se parece a un «meh» o roza un motivo «no»; 1 = se parece a un «no» o choca con una regla (y entonces ya debería haber caído en la Fase 3). Guardar en `desglose` con la clave `gusto` | **×3** |
Máximo 140 (1-dic: «Tu gusto» ×3 entra y competidores, patrón y arbitraje bajan a ×1; el total no cambia). Se puntúa el **concepto entero**: un gancho bueno con desarrollo flojo pierde puntos. Ordenar y quedarse con el **top 10**. **Regla de chispa (30-nov): una idea con `cena` ≤ 2 NO pasa a las elegidas aunque su nota total sea alta** (suele ser un tema ya visto o sin gancho emocional); puede quedarse en la reserva.

## Fase 5 · Investigación del top 10
Por cada una: 1–2 WebSearch para confirmar que el dato central es cierto y tiene fuente (si no, fuera); **y ABRIR la fuente cuando sea de las webs permitidas en la red (1-dic): es.wikipedia.org, en.wikipedia.org, www.ine.es (siempre con «www.»), pubmed.ncbi.nlm.nih.gov, www.nasa.gov, www.who.int** (`curl -sL <url>` o WebFetch) y comprobar la cifra en el texto, no solo en el extracto del buscador; 3 ganchos alternativos (pregunta,
afirmación, acción) y elegir el mejor; esqueleto en 5 tiempos (gancho → contexto → 2–3 «razones»/pasos → giro → cierre que vuelve al gancho);
escena de gancho con acción concreta («la mano estampa…», «el mundo se da la vuelta…»); destinatario del «Pásaselo a…»; riesgos; **duración propuesta** (45–60 / 60–75 / 75–90 s según lo que dé la idea, sin rellenar).
Repuntuar con lo aprendido.

## Fase 5b · ABOGADO DEL DIABLO (1-dic, antes de elegir; lo hace el agente principal sobre los finalistas)
Para cada finalista, escribir en 1–2 líneas **la razón más fuerte por la que fracasaría**, pasando esta lista: (1) ¿ya está muy visto en redes en español?
(2) ¿lo contarías de verdad en una cena o es «vale, curioso»? (3) ¿el gancho se entiende a la primera sin contexto? (4) ¿hay una imagen potente en los
3 primeros segundos o es solo texto? (5) si es «costumbres» o «qué hacer si», ¿el origen o la solución están en una fuente fiable y no es la leyenda de siempre? (6) ¿el giro recompensa la
espera o decepciona? (7) ¿choca con alguna regla o motivo «no» de `ideas/gusto.json`? Si la crítica se sostiene (no se puede rebatir con un cambio
concreto de gancho o escena), la idea **cae** aunque tenga la nota más alta; si se puede arreglar, se arregla y se apunta el cambio. Guardar la crítica
y la respuesta en la ronda (`abogado`).

## Fase 6 · Elegir N con variedad
**Elección final con el modelo principal (usuario, 30-nov).** Si la ronda la hace un subagente (tarea diaria), el subagente devuelve las **5 mejores** (no las 2) **de al menos 3 pilares distintos y como mucho 2 del mismo pilar** (1-dic: en la prueba salieron 3 de «vida» y ninguna de «cuerpo»; si un pilar se queda sin finalista, sube la mejor de ese pilar aunque tenga menos nota), cada una con ficha,
desglose y fuentes; **las N finales las decide el agente principal** (el modelo más potente), releyendo las fichas con el test de la cena, la variedad, los vetos y el
`gusto`. Es la fase que decide la calidad y cuesta poco uso (5 fichas). Si no hay margen de uso, se toman las 2 mejores del subagente que pasen la regla de chispa.
Las N de más puntuación que sobrevivan al abogado del diablo, con estas condiciones: **como mucho 1 vídeo de SUEÑO cada 10 días** (usuario, 1-dic: «no sé si tiene mucho más juego»; ya van 09, 13 y 24; mirar las fechas de `hechas`); **todas dentro de un pilar** y nunca dos del mismo pilar seguidas; nunca dos de la misma categoría seguidas; máximo 2 de la misma fórmula por lote; competidores y canal ya NO obligan (1-dic: pesan menos que tu gusto); alternar ligeras («por qué te pasa…») y de «guau» (escala, qué pasaría si).
Orden del lote = orden de publicación: la más fuerte primero.
**GANCHO PROVOCADOR / DOBLE SENTIDO (usuario, 29-nov; RECURSO OCASIONAL, NO REGLA):** una frase que parece vulgar, políticamente incorrecta
o graciosa y enseguida gira a algo útil o serio («Tócate los huevos una vez al mes, porque te puede salvar la vida»). Usarlo solo cuando el
tema lo dé de forma natural y quede ingenioso (no gratuito ni ofensivo; respetando las normas de las plataformas), como uno de los 5 ganchos
candidatos, y como mucho en ~1 de cada 6–8 vídeos (mirar los `gancho` de los últimos en `banco.json → hechas`). Ficha de referencia en
`biblioteca_exito.json` (thazze_).
**VARIOS GANCHOS POR IDEA (29-nov):** para cada elegida, escribir **5 ganchos de tipos distintos** (pregunta, situación en 2.ª persona, cifra
que choca, reto «mira/prueba esto», afirmación que contradice lo que crees) y elegir UNO: (1) si `python3 tools/aprendizaje.py experimento`
asigna un brazo de `gancho_tipo` o `gancho_escrito`, mandar ese tipo; (2) si no, el tipo con MENOR `salto_3s_por_gancho` en
`ideas/aprendizaje.json` (con n ≥ 3); (3) si no hay datos, el tipo que más gana en los votos de ganchos del usuario (`ideas/gusto.json → gusto → ganchos`,
con ≥ 3 votos); (4) si tampoco, el mejor según la rúbrica. Guardar los 5 en la ficha (`ganchos`) y el elegido en
`gancho`, con su `gancho_pantalla` (≤ 6 palabras, será la PORTADA).
**Nota y desglose SIEMPRE (1-dic; sin esto no se puede calibrar el generador):** cada elegida y cada «siguiente» del banco llevan `nota` (sobre 140), `desglose`
({criterio: 1–5}, con `cena` obligatoria) y `pilar`; al producirla, copiar los tres a `guion.json → idea_ficha` y a `banco.json → hechas`.
Guardar: `ideas/rondas/…md` completo; en `banco.json` → `rondas` (fecha, N, elegidas), `reserva` (las del top 10 no elegidas, con su ficha y
puntuación: se reaprovechan en la siguiente ronda tras recomprobar), `descartadas` (resumen). Commit + push.

## Fase 7 · Pasar al lote
La ficha de cada elegida incluye el patrón de éxito y la ficha de competidor en la que se apoya, para que el guion use esa estructura.
Para cada elegida, el título/gancho que recibe `/lote` incluye la ficha: `TÍTULO — gancho: «…»; escena de gancho: …; esqueleto: …; datos y
fuentes: …; cierre: …; compartir: «Pásaselo a…» (penúltima línea, dentro de la voz) + frase final abierta que enlaza con la primera
(bucle); gancho_pantalla ≤ 6 palabras (será la PORTADA)`. Sin outro (29-nov). El lote decide el resto con su pipeline completo. Al terminar cada vídeo, mover la idea de
«elegida» a `hechas` **y quitarla de la `reserva` si venía de ahí** (también los «sí» votados: una idea votada se usa UNA vez y desaparece de la reserva) (con nº, ruta y, tras distribuir, fechas de publicación).

## Informe (al final del lote, no antes)
Tabla de las N elegidas (puntuación, señal que la respalda —Reel de competidor y sus «veces su media»—, por qué), 5 mejores de la reserva,
resumen de tu canal (qué vídeo va mejor y peor) y qué faltó.

## Reglas
- Nunca copiar un vídeo ajeno: de lo viral se toma el TEMA y el ÁNGULO; guion, datos, dibujo y sonido son propios (§7 del kit).
- Nada de scraping de TikTok/Instagram: solo datos de Metricool y búsqueda web. (La API de YouTube se descartó: el usuario lo cubre con competidores.)
- No preguntar nada al usuario durante la ronda: decide tú con la rúbrica.
