# AUTOMATIZACIÓN DIARIA — 1 vídeo por ejecución, 2 ejecuciones cada mañana

> Creada el 2026-11-28 a petición del usuario; **rehecha el 2026-11-29** tras la prueba (ver «Prueba del 29-nov»). La lanza una **tarea
> programada de Claude en la nube** a las **07:47 y a las 12:47 (Europe/Madrid)**, cada una en una sesión nueva y con **1 solo vídeo**
> (las dos horas caen en ventanas de 5 h distintas del límite de sesión). **Nadie supervisa en directo**: sigue esto al pie de la letra y
> **no preguntes nada**. Objetivo de gasto por ejecución: **≤ 35 % de la sesión y ≤ 5 % de la semana** (subido dos veces el 1-dic: el usuario casi solo usa Claude
> para esta tarea y pidió gastar más uso donde mejore la calidad; ver «Uso extra para calidad» abajo). Lo que NO se relaja: no leer skills enteros
> sin necesidad, no meter webs ni las ~45 ideas en el contexto principal, render en segundo plano.

## Estado
- **Cuenta nueva de Claude (desde el 2026-11-29):** tarea `trig_01QV9TBQyBJ5DhRD93dQQnAz` («Vídeos diarios: 2 vídeos + distribución»),
  cron `CRON_TZ=Europe/Madrid 47 7,12 * * *`, sesión nueva en cada disparo, aviso push (sin email). Conector de Metricool y repositorio
  `zapatoia/zapatero` añadidos por el usuario en claude.ai. **ACTIVA desde el 29-nov (12:50)**: 2.ª prueba manual correcta (documental 23 subido,
  programado y registrado; ~33 min). Primera ejecución automática: 30-nov 07:47.
- Entorno «Default»: script de configuración = `pip install moviepy elevenlabs pillow` + el instalador del kit (deja el kit listo antes de
  que Claude arranque).
- Tarea antigua (cuenta anterior): `trig_01LnEdK2H5uTmnoDDv9AAi9z`, PAUSADA; no se usa.

## Prueba del 29-nov (lanzada a mano a las 09:44, sesión `cse_01V3nka2KQBUEHhmwRYxkGgM`)
- Resultado: produjo el documental **22 «¿Por qué hay atascos sin ningún accidente?»** (voz v4 en una toma, 968 caracteres, Whisper ok, QA ok)
  pero **NO lo pudo subir**: la tarea no tenía el repositorio entre sus fuentes y el proxy de git rechazó el push (403). Sin push no hay URL
  del MP4 → no se programó. El trabajo quedó en aquel contenedor (bundle `tarea-2026-11-29.bundle` enviado al usuario).
- Uso: sesión **3 % → 34 %** (≈ 31 % de la ventana de 5 h) y semana **0 % → 5 %** por UN vídeo. ~1 h 05 min.
- Por qué gastó tanto: el contexto llegó a ~400.000 tokens y cada paso lo relee entero (≈ 44 M tokens leídos en total). Lo inflaron:
  (1) ~15 min peleando con `apt` (mirrors HTTP con 503) para instalar el kit; (2) leer skills enteros (`documental-animado` 383 líneas,
  `ideas`, `lote`, `distribuir`, historial); (3) ronda de ideas completa con ~84 ideas y muchas webs en el contexto principal;
  (4) un módulo de escenas nuevo desde cero con simulaciones de prueba; (5) el render cortado por un límite de 10 min y relanzado;
  (6) varias imágenes de revisión. Detectar tarde que no había push hizo que todo ese gasto fuera en balde.

## Permiso del usuario (2026-11-29): rama `medios`
- Los MP4 ya NO van a `main` (`.gitignore`): se suben con `python3 tools/medios.py subir <mp4>` a la rama `medios` (push normal) y su URL
  por hash va a Metricool. **El día 1 de cada mes** (ejecución de las 07:47, DESPUÉS de distribuir el vídeo del día): `python3 tools/medios.py
  vaciar` (único force-push permitido, solo en `medios`; Metricool ya tiene su copia de todo lo programado).

## Permiso del usuario (2026-11-28)
- Al terminar, **fusionar el trabajo en `main` y hacer push a `main`** directamente (sin pull request). Si el push se rechaza: `git fetch origin main`,
  `git merge --no-edit origin/main`, resolver y volver a empujar. Nunca reescribir historia ni forzar.

## Pasos (cada ejecución = 1 vídeo)
0. **Preparar (barato):** repo `zapatoia/zapatero` en `main` actualizado (`git fetch origin main && git checkout main && git pull`). El kit
   ya viene instalado por el script del entorno: comprobar con `[ -x ~/.venvs/documental-animado/bin/python ]`; solo si falta, correr
   `bash .claude/skills/documental-animado/instalar/instalar_linux.sh` (trae plan B por HTTPS; no improvisar arreglos de apt).
   **Leer solo lo imprescindible:** este archivo, `CLAUDE.md` (cabecera) y, de `documental-animado/SKILL.md`, §0 y §7 (con `sed -n` por
   secciones, no el archivo entero). `lote`, `ideas` y `distribuir` solo la parte del paso que toque, cuando toque. Nada del historial.
0b. **PUSH PRIMERO (obligatorio, antes de gastar nada):** `git push --dry-run origin main`. Si falla (403 / «no está en las fuentes»):
   no producir; informe «la tarea no tiene acceso de escritura al repo: añadir zapatoia/zapatero a la tarea en claude.ai» y fin.
1. **Topes de seguridad (antes de gastar nada):**
   - **Metricool:** si las herramientas de Metricool no están (ToolSearch «metricool»), no producir nada: informe
     «la tarea no tiene el conector de Metricool» y fin (sin él no hay ideas ni distribución).
   - **ElevenLabs:** `python3 tools/eleven_saldo.py` (saldo real; si sale con código 2, usar `publicaciones/creditos_eleven.json`).
     ~1.000–1.400 créditos por vídeo. Si quedan < 3.000 créditos del plan **y** `publicaciones/creditos_eleven.json → recarga_payg.usd` es 0 o no existe → no generar voz ni
     programar; informe «sin créditos» y fin. Si HAY recarga (el usuario metió 5 $ el 29-nov), seguir: ElevenLabs la usa sola al acabarse el plan;
     el único freno entonces es que la API responda «quota_exceeded» (recarga agotada) → avisar en el informe y parar. Si la API responde
     «quota_exceeded», parar igual. Tras la voz, restar los caracteres reales (`audio/eleven_gasto.json`).
   - **Cola: SIN LÍMITE (decisión del usuario, 29-nov):** cada ejecución hace SIEMPRE su vídeo (2 al día), aunque la cola vaya muchos días
     adelantada; se programan en los siguientes huecos libres de cada red. (Antes había un tope de cola de 4–6 días: eliminado.)
1b. **Lo de ayer (solo en la ejecución de las 07:47):** paso 0 de `/distribuir` (comprobar que lo programado se publicó y reprogramar lo que
   falló). El día 1 de cada mes, además, `getBestTimeToPostByNetwork` (solo INFORMAR; los huecos 14:30 y 19:30 los fijó el usuario y
   **nunca se cambian sin que él lo pida**).
1a. **¿Terminó bien la ejecución anterior? (cada ejecución, barato; usuario 29-nov):** la de las 07:47 revisa la de ayer a las 12:47; la de las
   12:47 revisa la de hoy a las 07:47. (Las ejecuciones automáticas empiezan el 30-nov a las 07:47: esa primera no revisa nada.) Mirar en `docs/automatizacion/AAAA-MM-DD.md` su sección `## Ejecución HH:MM` y su línea
   `estado: OK`. Si falta la sección, falta el `estado: OK` o su vídeo no está en `publicaciones/calendario.json`: **empezar el mensaje final
   con «⚠️ La ejecución de las HH:MM del DD no terminó bien: <motivo o "no dejó log">»** y anotarlo en el log de hoy. No se rehace aquí (sería
   doble gasto en una ejecución y riesgo de cortar por el límite de 5 h); los huecos no quedan vacíos porque se usan los siguientes libres.
   **Cada ejecución, al terminar, escribe en el log del día su sección `## Ejecución 07:47` o `## Ejecución 12:47` con la línea
   `estado: OK` (o `estado: FALLO — motivo`)**: es lo que mira la siguiente.
1b2. **Mantenimiento (solo a las 07:47, milisegundos):** `python3 tools/mantenimiento.py` (topes: biblioteca 80 fichas, reserva 40,
   descartadas 60, logs de > 60 días al archivo) para que lo que se lee cada día no crezca sin límite.
1c. **Medir y aprender (solo a las 07:47; barato, el cálculo lo hace el script):** `python3 tools/aprendizaje.py pendientes` → por cada red
   que liste, UNA llamada `getAnalyticsDataByMetrics` con los parámetros EXACTOS que imprime; guardar la respuesta tal cual en
   `aprendizaje/crudo/AAAA-MM-DD-<red>.json` y `python3 tools/aprendizaje.py cargar <red> <archivo>`. Después
   `python3 tools/aprendizaje.py diagnosticar` (éxito, motivo del fallo, multiplicadores, calibración de ideas, experimento).
   **Los lunes:** `python3 tools/aprendizaje.py informe` → `docs/aprendizaje/semana-*.md` y su resumen de 2 líneas en el mensaje final.
   **Además los lunes (1-dic, uso extra):** mirar la hoja de contactos del MEJOR y del PEOR vídeo medido de la semana junto a sus métricas (salto en 3 s,
   retención) y escribir en el informe 3 diferencias concretas de gancho, ritmo o imagen que expliquen el resultado, y 1 cambio para la semana.
   **Experimentos nuevos (usuario, 29-nov):** si el informe dice «QUEDA ≤ 1 EXPERIMENTO», proponer UNO con
   `python3 tools/aprendizaje.py proponer id=… area=… desc=… A=… B=… objetivo=…`, inspirado en las fichas de competidores
   (`ideas/biblioteca_exito.json`) y en lo aprendido (`ideas/aprendizaje.json`). Solo áreas permitidas (gancho, ritmo_visual, duracion,
   escena, gancho_escrito, cierre, guion; el script rechaza el resto): NUNCA voz, estética/kit, estilo de portada, bucle, frase de compartir,
   textos de publicación, hashtags, horarios ni primer comentario. Copiar al mensaje final las líneas «ANUNCIO: …» del informe tal cual
   (empieza a los 5 días salvo que el usuario diga «veta <id>» → `python3 tools/aprendizaje.py vetar <id>`).
   La **estructura** de cada vídeo (palabras en los 3 primeros s, primer corte, cortes/min, velocidad de la voz, cifra en el gancho…) la
   saca `registrar` sola del guion y los tiempos, y entra en los grupos del aprendizaje.
2. **Idea (barata):**
   - **COLA DEL USUARIO PRIMERO (1-dic):** si `ideas/banco.json → cola_usuario` tiene ideas, la de esta ejecución es la PRIMERA de la cola (ya pasó
     la ronda y el abogado del diablo; trae ficha completa): producirla tal cual y **quitarla de la cola al usarla**. A las 07:47 la ronda se hace igual,
     pero solo para dejar la `"siguiente"` de las 12:47 (si la cola tiene otra idea, las 12:47 usan la cola antes que la `"siguiente"`).
   - **07:47:** ronda de ideas con **un subagente con el MISMO modelo que la sesión** (herramienta Agent SIN `model`; antes `sonnet`, cambiado el 1-dic para que las ideas y su nota sean mejores) que sigue `.claude/skills/ideas/SKILL.md` (incluida la ROBUSTEZ de la
     señal, el test de la cena y `ideas/gusto.json` si existe) con datos frescos de Metricool y fuentes independientes, y devuelve las **5 MEJORES**, todas dentro de un pilar de `ideas/pilares.json`, **de al menos 3 pilares distintos (máx. 2 por pilar)** (título,
     gancho, concepto, fuentes verificadas, nota, desglose con `cena`, `pilar`) y guarda la ronda en `ideas/rondas/`. **Las 2 finales las elige el agente principal**
     (30-nov, usuario): relee las 5 fichas con el test de la cena y la variedad, descarta las de `cena` ≤ 2 y pasa el **ABOGADO DEL DIABLO** (`.claude/skills/ideas/SKILL.md`
     Fase 5b: la razón más fuerte por la que fracasaría cada una; si no se puede rebatir, cae). La 1.ª se produce ahora; la 2.ª se apunta en `ideas/banco.json` como
     `"siguiente"` para las 12:47, **con su `nota`, `desglose` y `pilar`**. Así las webs y las ~45 ideas no entran en el contexto principal.
   - **Al producir (las dos ejecuciones):** copiar `nota`, `desglose` (con `cena`), `pilar`, `categoria` y `formula` de la idea a `guion.json → "idea_ficha"`
     y a `banco.json → hechas`. Sin eso no se puede comprobar si el generador acierta (revisión de «Cena» prevista el 28-dic).
   - **12:47:** usar la idea `"siguiente"` del banco (sin nueva ronda) y **borrarla del banco al usarla** (si no, se repetiría otro día). Si no hay, tomar primero una idea de la reserva **votada «sí» por el usuario** (`voto_usuario` con «: si»; la de su pilar con más `gusto` en `ideas/gusto.json`, con el gancho que eligió en `gancho_elegido_usuario`), verificando antes su dato central con 1–2 búsquedas; si no queda ninguna, la mejor de la reserva con nota ≥ 90; solo si
     tampoco, subagente como arriba pero pidiendo 1.
2-extra. **USO EXTRA PARA CALIDAD (usuario, 1-dic; en las DOS ejecuciones):**
   - **Guion en 2 borradores:** escribir 2 guiones completos con estructuras distintas (uno basado en la ficha de `ideas/biblioteca_exito.json`
     cuyo patrón mejor encaje: metáfora visual continua, paradoja de dos casos, promesa numerada, zoom que revela el objeto…) y elegir el mejor con
     esta lista: gancho de SITUACIÓN que suena a reacción real (o el brazo del experimento), vocabulario de la calle, que dé «juego» (giro en la
     mitad), cada frase con una imagen clara, 45 s – 1:30 sin relleno, «pásaselo a…» con destinatario, final que enlaza con el gancho, reglas de
     `ideas/gusto.json`. Releerlo UNA vez como el espectador de 15–35 años y recortar lo que sobre ANTES de pagar la voz.
   - **Una metáfora o escenario que guíe el vídeo** cuando la idea lo permita (p. ej. calendario de casillas para «vida», pila que crece para
     «escala»), en vez de 8 escenas sueltas sin relación.
   - **12:47:** antes de producir la `"siguiente"`, volver a pasarle el ABOGADO DEL DIABLO con ojos nuevos y verificar otra vez su dato central;
     si cae, usar un «sí» votado de la reserva (como si no hubiera `"siguiente"`).
   - **3 versiones del arranque (1-dic, 2.ª subida):** antes del render final, preparar 3 variantes de los primeros 3 s (imagen y acción distintas, mismo
     texto de voz) con `prueba 0 1 2.5` de cada una, y quedarse con la que mejor cumpla el gancho visual (grande, acción antes de 1 s, se entiende sin leer).
   - **Verificación independiente de datos:** con el guion ya cerrado y ANTES de pagar la voz, un subagente nuevo (mismo modelo, sin el contexto de la
     sesión) recibe SOLO el texto del guion y las fuentes, comprueba cada cifra y cada afirmación abriendo las fuentes permitidas y devuelve
     «OK» o la lista de frases a corregir (máx. 10 líneas). Se corrige lo que diga antes de grabar.
   - **Espectador de prueba:** con el vídeo renderizado, otro subagente nuevo recibe SOLO la hoja de contactos, los 3 fotogramas del gancho y el
     texto de la voz con tiempos, y responde como un espectador de 15–35 años: ¿en qué segundo dejaría de verlo y por qué?, ¿qué no se entiende?,
     ¿se lo mandaría a alguien? (máx. 8 líneas). Si señala un problema arreglable (escena vacía, imagen que no se entiende, tramo lento), se
     corrige y se re-renderiza (dentro del máximo de 3 renders). Apuntar su respuesta en el log.
   - **Textos de publicación:** escribir 3 títulos «🤯 TÍTULO + emoji» distintos y elegir el que mejor abre la pregunta (sin cambiar el estilo del usuario).
2a. **Verificar los datos ABRIENDO la fuente (1-dic):** antes de escribir el guion, cada cifra que se diga en voz se comprueba en el texto de la fuente,
   no en el extracto del buscador. Webs permitidas en la red: es/en.wikipedia.org, www.ine.es (con «www.»), pubmed.ncbi.nlm.nih.gov, www.nasa.gov,
   www.who.int (`curl -sL <url> | python3 -c …` para buscar la cifra). Si la cifra no aparece o no coincide, se corrige o se dice como aproximación.
2b. **Experimento y reglas (cada ejecución):** `python3 tools/aprendizaje.py experimento <proyecto>` asigna al vídeo su brazo: si es **B**,
   aplicar la variante que imprime (UNA sola variable; todo lo demás igual); si es **A**, vídeo normal. Leer `aprendizaje/reglas.json` y
   aplicar las reglas aprendidas (son pocas y concretas). Apuntar en `guion.json` → `"experimento"` el brazo asignado.
   **Si el experimento es `gancho_formula` y el brazo es B:** elegir UNA fórmula de `ideas/formulas_gancho.md` (la que mejor encaje con la idea, que no sea la pregunta directa) y apuntar `"formula_gancho": "F#"` en `guion.json`. Si es A, pregunta directa y sin `formula_gancho`. Mientras el activo sea `gancho_tipo` no se usan fórmulas para forzar el gancho (no mezclar experimentos).
3. **Producción (1 vídeo, pipeline completo, misma calidad):** duración 45 s–1:30 según la idea.
   - **Final en bucle + compartir, SIN outro** (usuario, 29-nov): penúltima línea «Pásaselo a…» ligada al tema; última línea incompleta que se
     completa con la primera (la voz de esa última frase se regraba sola para que ENLACE con el gancho: lo hace `voz_eleven.py`);
     la última escena acaba en la imagen del fotograma 0; `"bucle": true` (activa también la PORTADA del canal en el fotograma 0: título ≤ 6 palabras en `gancho_pantalla`,
     objeto principal de la 1.ª escena por debajo de y≈560; `prueba 0` para verla); `motor.py <proy> bucle` OK; al distribuir `portada_ms: 0`. No usar
     `outro.py`. Se distribuye `final/<proyecto>.mp4` (detalle: `documental-animado/SKILL.md` §7, «FINAL EN BUCLE»).
   - **Escenas: piezas sí, escenas enteras no.** Antes de escribir código, mirar qué módulos `escenas_*.py` y piezas del motor ya existen
     (coches, carreteras, mapas, contadores, barras, personajes, globos, transiciones…) y montar con ellos. Programar nuevo SOLO lo propio
     del concepto (como la «ola de frenazos»), sin simulaciones de prueba sueltas ni versiones descartadas. Cada pieza nueva que sirva para
     otros vídeos se deja reutilizable.
   - **Efectos de sonido:** biblioteca real `motor/sfx/` (ElevenLabs). Usar también los nuevos de estilo viral (`impacto`, `riser`,
     `revelacion`, `correcto`, `error`, `tension`, `caja_registradora`…; lista en `documental-animado/SKILL.md`). Si falta uno:
     `python3 tools/sfx_eleven.py nuevo …` (casi gratis).
   - **Render en segundo plano sin límite corto** (`run_in_background`, timeout ≥ 30 min); esperar a que termine, no relanzar.
   - **Revisión visual a fondo (1-dic, uso extra):** 1 hoja de contactos + recortes a TAMAÑO REAL de 1 fotograma por escena y de cada transición
     (`prueba` con varios tiempos, 6 por imagen) + los 3 del gancho. Buscar: textos tapados o cortados, objetos pequeños o fuera de la zona segura,
     escenas vacías o estáticas > 3 s, saltos raros entre escenas. Corregir y re-renderizar (hasta 3 renders por vídeo).
     **Más los 3 fotogramas del GANCHO VISUAL (0, 1 y 2,5 s; `documental-animado/SKILL.md` §7 punto 5b, 1-dic):** objeto ≥ 60 % del ancho, acción antes de 1 s,
     se entiende sin leer. Si no cumple, se corrige antes del render final.
   - **Control de voz obligatorio:** tras `voz_eleven.py`, `PY motor/nucleo/voz.py <proy> verificar`
   (Whisper). Cada falla real (palabra cambiada/comida, baja confianza confirmada al medir, vocal estirada, pausa rara): regrabar SOLO esa frase y
   encajarla (método del documental 16, `documentales/16-partida-unica/audio/parche_l1.py`, pero con `model_id="eleven_v4"` y sin etiquetas, igual que la toma), máximo 2 intentos por vídeo; si sigue mal, ese vídeo
   **no se programa** (queda en el repo marcado «pendiente de revisión»). QA (`qa.json`) en verde con aceptadas medidas; si no, no se programa.
4. **Distribuir:** `/distribuir` con el vídeo si pasó (textos con el estilo del usuario, sin pedir OK; Instagram, YouTube y TikTok en los
   siguientes huecos de cada red; verificar con `getScheduledPosts`; actualizar `calendario.json`).
   **Primer comentario (IG/YouTube) = pregunta + salto de línea + `config/redes.json → primer_comentario.mencion_kit`** (mención de Spyrex,
   usuario 30-nov). **En YouTube la mención es `mencion_kit_youtube` (con el enlace https://spyrex.bio; usuario 30-nov tarde).** Los anuncios de Spyrex (21:30) no son cosa de la tarea: no tocarlos ni ocupar ese horario.
4b. **Registrar para aprender:** tras programarlo, `python3 tools/aprendizaje.py registrar <proyecto>` (toma las publicaciones de
   `calendario.json`). Sin este paso el vídeo nunca se mide. En el log, la línea de `python3 tools/aprendizaje.py resumen`.
5. **Guardar (breve):** log del día `docs/automatizacion/AAAA-MM-DD.md` (una sección por ejecución: idea y por qué, duración, créditos
   gastados y restantes, posts con fecha/hora y enlace del planner, avisos de Whisper, errores). Sin `/save-session` completo: solo una
   línea en el índice de `docs/PIPELINE_STATE.md` §16 si hubo algo nuevo. Commit y **push a `main`**.
6. Si es lunes (ejecución de las 07:47): incluir en el log y en el mensaje las conclusiones semanales de `ideas/aprendizaje.json`. Añadir una línea final: «Si quieres que aprenda tu gusto, abre Claude y escribe /votar (5 ideas, 1 minuto); es opcional y no bloquea nada.»
7. **Mensaje final** (llega al usuario como notificación): 3–6 líneas: el título con el **enlace directo al MP4** (la URL de `medios` que imprimió `tools/medios.py`),
   cuándo sale en cada red, créditos restantes estimados, y si no se programó, por qué.

## Si algo falla
No inventar resultados. Dejar lo hecho guardado, apuntar el error en el log del día y empujar a `main` igualmente. Al día siguiente se sigue normal.
