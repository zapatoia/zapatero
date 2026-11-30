---
name: spyrex
description: Spyrex · hace vídeos virales animados VERTICALES (estilo documental explicativo) (9:16, 1080×1920) para TikTok, Instagram Reels y YouTube Shorts, 100 % animados por código, con voz de ElevenLabs sincronizada palabra por palabra, subtítulos, efectos de sonido y final en bucle. Usar cuando el usuario diga «Hazme un vídeo sobre…», «hazme un vídeo viral de…», «haz un vídeo de…», «quiero un reel/short/TikTok sobre…», «documental animado» o pida un vídeo vertical explicativo sobre cualquier tema.
---

# Spyrex · vídeos virales animados (verticales)

El usuario escribe **«Hazme un vídeo sobre X»** y tú haces el vídeo COMPLETO y lo entregas: idea → guion con fuentes → escenas → prueba
visual → voz → verificación → render → QA → MP4 abierto. No entregues planes ni partes.

**Regla de oro: una vez que empiezas, no le preguntas nada al usuario.** Tú decides tema exacto, duración, guion, escenas, efectos y
reintentos, y sigues hasta entregar. La única pregunta es la de la voz (§ 0), una sola vez en la vida del kit.

Cada regla de este archivo es obligatoria: salió de corregir vídeos reales. Si el usuario corrige algo nuevo, añádelo a § 9 en el mismo turno.

## Mapa
```
SKILL.md · LEEME.md · LICENCIA.txt · perfil.json (lo crea el instalador) · requirements.txt
instalar/                     instalador (Mac, Windows, Linux) y configuración de la voz (voz_ia.py)
motor/nucleo/                 voz + Whisper, mezcla y máster de audio, subtítulos, QA, fuentes libres (no lo cambies salvo para arreglar un error)
motor/herramientas/           ElevenLabs, verificación con Whisper, máster
motor/sfx/                    biblioteca de 101 efectos de sonido reales (el motor alterna variantes solo)
motor/variantes/vertical/     EL MOTOR: motor.py (línea de comandos) + voz_eleven.py + módulos de escenas escenas_*.py
ejemplos/paralisis-sueno/     un vídeo completo de ejemplo (guion, voz y palabras): míralo antes de tu primer vídeo
```
Llama `<SKILL>` a la carpeta de este archivo y `PY` al Python del kit: está en `perfil.json → python` (lo escribe el instalador; en
Windows usa esa ruta entre comillas). `MOTOR` = `<SKILL>/motor/variantes/vertical/motor.py`, `VOZ` = `<SKILL>/motor/variantes/vertical/voz_eleven.py`.

## 0 · Primera vez (una sola vez por ordenador)
1. **Instala tú** (el usuario no escribe comandos). En segundo plano, la primera vez tarda 5–20 min y se puede repetir: sigue donde se quedó.
   - Mac o Linux: `bash "<SKILL>/instalar/instalar.sh"`
   - Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File "<SKILL>\instalar\instalar.ps1"`
   Instala Python 3.12 y las librerías (con uv, sin contraseña), el modelo de Whisper, deja `perfil.json` y hace una prueba sin voz.
   Al final dice «LISTO», la ruta de `PY` y la imagen de la prueba: ábrela y mírala. Si falla, lee el error y el registro que indica,
   arréglalo y vuelve a correrlo. En Linux, si skia falla con `libEGL.so.1`, instala `libegl1 libgl1` con el gestor de paquetes
   (pide al usuario su contraseña solo si hace falta `sudo`). Si no hay `ffmpeg` en el sistema, el kit usa el que trae `imageio-ffmpeg`.
2. **Voz: la única pregunta.** Si `PY "<SKILL>/instalar/voz_ia.py" --estado` ya tiene voz, no preguntes. Si no:
   «Para la voz necesito tu clave de ElevenLabs (elevenlabs.io → Developers → API Keys → crear). Pégamela y la guardo solo en tu ordenador.»
   Cuando la pegue: `PY "<SKILL>/instalar/voz_ia.py" --clave <la clave>`. La valida, la guarda en el `.env` de la skill, elige su voz
   (la suya clonada si la tiene; si no, una de ElevenLabs) y dice su saldo. Otra voz: `--voces` las lista y `--voz "<nombre>"` la fija.
   **Nunca repitas la clave, ni la copies a otro sitio, ni la escribas en ningún archivo del proyecto.**
3. **Firma de la portada (opcional):** si el usuario da su @ o el nombre de su canal, guárdalo en `perfil.json → "etiqueta_portada"`
   (p. ej. `"@MICANAL"`). Sale en la etiqueta amarilla encima del título del fotograma 0. Vacío = sin etiqueta.
4. **Prueba completa sin gastar** (recomendado la primera vez): copia `<SKILL>/ejemplos/paralisis-sueno` a la carpeta de vídeos,
   `PY VOZ <copia> armar` (rehace la voz desde la toma incluida, no gasta) y `PY MOTOR <copia> render`. Si sale el MP4, todo funciona.

## 1 · Flujo de cada vídeo (en orden, sin saltarte nada)
1. **Carpeta del proyecto:** `~/Spyrex/<NN-tema-corto>/` (NN = número correlativo). Nunca dentro de `<SKILL>`.
2. **Idea y duración:** del tema del usuario saca UN ángulo con gancho (§ 3). Duración según la idea: un dato o mito con una explicación
   45–60 s (~100–140 palabras) · 2–3 pasos 60–75 s (~140–175) · progresión o historia con hitos 75–90 s (~175–215). Nunca rellenes.
3. **Guion** en `guion.json` (§ 3 y el ejemplo). **Investiga y verifica cada dato con búsquedas web** y guarda las URL en
   `guion.json → fuentes` y en `descripcion.md`. Si un dato no tiene fuente fiable, quítalo o dilo como lo que es («se cree», «una teoría»).
   Enseña el guion en 3–4 líneas y sigue sin esperar aprobación.
4. **Escenas** (§ 4): reutiliza las de los módulos; crea un módulo nuevo solo para lo propio del tema. `PY MOTOR <proy> escenas` las lista.
5. **Prueba visual SIN voz (gratis):** `PY MOTOR <proy> prueba 0 1.5 4 8 …` → `<proy>/revision/prueba.jpg`. Míralo tú y corrige ANTES de pagar la voz.
6. **Voz:** `PY VOZ <proy>` (una toma corrida de todo el guion, con marcas por palabra → `voz.wav`, `palabras.json`). Gasta créditos de
   ElevenLabs del usuario (≈ 1 por carácter): no pidas permiso, pero al entregar di cuánto costó (`audio/eleven_gasto.json`).
7. **Verificación literal con Whisper:** `PY "<SKILL>/motor/nucleo/voz.py" <proy> verificar` → `voz-verificacion.json` (la exige el QA).
   Si una palabra sale cambiada, comida o estirada, escúchala/mídela; si es real, regraba SOLO esa frase (§ 5). Whisper duda con cifras:
   si solo fallan numerales y lo dicho es correcto, pasa.
8. **Revisión con la voz real:** `prueba` en los momentos clave y `PY MOTOR <proy> secuencia <t> 12` en cada transición. Mira cada imagen (§ 7).
9. **Render:** `PY MOTOR <proy> render` (con 8 GB de RAM añade `--procesos 1`). Mezcla, efectos, máster a −14 LUFS / ≤ −1 dBTP, hoja de
   cuadros y QA. Sale `<proy>/final/<proy>.mp4`.
10. **Bucle:** `PY MOTOR <proy> bucle` → diferencia primer/último fotograma ≤ 18 y mira `revision/bucle.jpg`.
11. **QA:** `qa.json` debe decir `ok: true`. Abre `final/<proy>-hoja.jpg` y míralo entero; revisa a tamaño real un cuadro de cada escena (§ 7).
12. **Entrega:** abre el vídeo (`open` en Mac, `start ""` en Windows, `xdg-open` en Linux) y di en pocas líneas: qué hiciste, cuánto dura,
    créditos de voz gastados y un texto para publicarlo (título corto con emoji + 3–5 hashtags + las fuentes).

Comandos:
```
PY MOTOR <proy> escenas                  escenas con su segundo de entrada
PY MOTOR <proy> prueba 0 1.5 4.2         revision/prueba.jpg (cuadros sueltos; sin voz inventa los tiempos)
PY MOTOR <proy> secuencia 7.9 12         revision/seq-7.9.jpg (12 cuadros seguidos: movimiento y transiciones)
PY MOTOR <proy> render [--procesos 2] [--fps 30]    final/<proy>.mp4 + hoja + qa.json
PY MOTOR <proy> audio | qa | bucle       solo remezcla | solo QA | comprobación del bucle
PY VOZ <proy>                            genera la toma (solo si no hay una guardada) y arma voz.wav + palabras.json
PY VOZ <proy> armar                      rearma desde la toma guardada (no gasta)
```

## 2 · Formato y estilo
- **1080×1920, 60 fps, H.264.** Zonas seguras de TikTok/Reels: nada importante abajo de y=1536 ni a la derecha de x=950. Gráficos centrados en
  x≈520, franja de gráficos y≈150–1150; tipografía cinética en y≈1268–1460.
- **Tipografía cinética:** cada palabra entra cuando se dice; por línea, contexto chico + UNA clave grande (`"key"`), y la clave va al FINAL
  de la frase (si va en medio se lee raro). `"cap": false` cuando la escena ya muestra ese texto. Franja oscura bajo los subtítulos: se queda.
- **Superficies** (`"surface"`): `dark`, `blue`, `light`, `noche`, `clay` y las propias de cada módulo. Nunca dos iguales seguidas ni la misma
  transición dos veces seguidas (`"transicion"`: `whip`, `zoom`, `mask`, `card`, `cut`).
- **Ritmo:** un cambio visual cada 1,5–3 s (en los primeros 5 s, cada ~1,5 s). Nada quieto más de 3 s: cada escena con micro-movimiento propio.
- **Efectos de sonido:** de la biblioteca `motor/sfx/` (`pop`, `whoosh`, `zum`, `barrido`, `desliz`, `destello`, `golpe`, `impacto`, `riser`,
  `revelacion`, `subida`, `bajada`, `ding`, `sello`, `clac`, `correcto`, `error`, `tension`, `latido`, `tecleo`, `reloj`, `moneda`,
  `caja_registradora`, `aplauso`, `trueno`, `ups`…). Cada cosa que aparece o cambia suena, en el hueco ANTES de la palabra, nunca encima.
  Volumen por defecto `sfx_db` 8 (no lo subas). Nada de ruidos en bucle. Sin música salvo que el usuario dé una con derechos.

## 3 · Guion (`guion.json`)
Mira `ejemplos/paralisis-sueno/guion.json`: es la referencia de campos. Lo esencial:
```
{"titulo": "...", "bucle": true, "gancho_pantalla": "¿TE TIEMBLA EL OJO?", "pausa": 0.45, "tope_caracteres": 1600,
 "fuentes": ["https://..."],
 "lineas": [{"texto": "lo que se ve y se dice", "tts": "lo que se manda a la voz", "key": "palabra clave",
             "escena": {"tipo": "...", "surface": "...", "transicion": "...", ...}}, ...]}
```
- Cada línea = una frase. La que abre escena lleva `"escena"`; las siguientes la continúan. El `texto` de todas las líneas, en orden, es
  EXACTAMENTE lo que dice la voz (sincronía palabra a palabra). Nunca cambies el texto después de generar la voz.
- `tts`: cifras en palabras y marcas como se pronuncian; `texto` con la ortografía real.
- **Gancho (primera frase):** una pregunta o una situación que te toca a ti, en ≤ 2 s, y la primera escena ya en plena acción en el fotograma 0.
- **`gancho_pantalla`:** ≤ 6 palabras en MAYÚSCULAS. Con `"bucle": true` es la PORTADA del fotograma 0 (placa oscura con borde amarillo,
  y≈330–520, sin subtítulo en ese fotograma): la primera escena deja su protagonista por debajo de y≈560.
- **Desarrollo:** frases cortas y concretas, palabras de todos los días, una idea por frase, que lo entienda un niño de 12 años.
  Pocas cifras (2–3 por vídeo) y que los CONCEPTOS se animen literalmente (si dice «se lo come», un pez se lo come).
- **Final en bucle + compartir, sin outro:** penúltima línea = invitación a compartir ligada al tema, de colega (≤ 10 palabras: «Pásaselo al que
  siempre va pegado»), nunca «suscríbete» ni «dale like». Última línea = frase INCOMPLETA que se completa con la primera al volver a
  empezar (sin punto final; su `tts` acaba en coma o «…»). La última escena es la MISMA del gancho (mismo `tipo` y `surface`, `modo: "cierre"`)
  y su último fotograma coincide con el fotograma 0. `voz_eleven.py` regraba sola esa última frase para que enlace (~40 créditos).
- Ritmo de voz: ~2,1–2,3 palabras por segundo; `pausa` ≈ 0,45 s. Si sale largo, recorta pausas; `tempo` como mucho 1,05.

## 4 · Escenas
- **Lee la cabecera (docstring) de cada módulo** antes de diseñar: dice cada escena, sus campos y sus efectos. Módulos incluidos:
  `escenas_cotidianas` (ojo, reloj 24 h, batería, despertador) · `escenas_tiempo` · `escena_arbol` (árbol genealógico) · `escenas_mosquito`
  (insectos, naturaleza, cadenas de comida) · `escenas_sueno` (dormir, cerebro, neuronas) · `escenas_tierra` (globo, corte de la Tierra,
  túnel, mapa de España; HUD de viaje) · `escenas_dia` (ciudad, interruptor de la noche, animales, corales, planeta) · `escenas_ajedrez`
  (tableros, cifras gigantes) · `escenas_barba` (protagonista en primer plano `cara_b`, laboratorio, ADN) · `escenas_auris` (tecnología paso
  a paso, ondas, chips) · `escenas_vida` (reloj de arena, memoria, tarta) · `escenas_zurdo` (mano ilustrada, cerebro, escuela) ·
  `escenas_parpado` (ojo grande, salud, «sospechosos», calendario, médico) · `escenas_paralisis` (dormitorio, cuadrícula de personas,
  consejos) · `escenas_rubik` (cubo 3D real, cifras enormes) · `escenas_politica` (urna, documento, cita, nómina). Además, en `motor.py`:
  `map`, `geo`, `globo`, `mundo`, `stat`, `fecha`, `lista`, `barras`, `gente`, `radio`, `artico`, `bolas`, `penalti`.
- **Piezas reutilizables:** protagonista de cuerpo entero (`self.persona_t`, caras normal/cansado/dormido…), protagonista en primer plano
  (`self.cara_b`), ojo grande (`_ojo`), mano (`_mano`: abierta/puño/lápiz/tijeras), cubo 3D (`self.cubo3d`), HUD que avanza (`hud`).
- **Tema nuevo que no encaja:** crea `motor/variantes/vertical/escenas_<tema>.py` copiando la estructura de un módulo parecido (función
  `instalar`, métodos `e_<tipo>` y `efectos_<tipo>`) y engánchalo al final de `motor.py` como los demás. Reutiliza piezas; código nuevo
  solo para lo propio del concepto.
- **Variedad:** no repitas la misma escena de gancho ni el mismo decorado dominante que el vídeo anterior del usuario.
- **Nivel de acabado:** cada objeto protagonista con varias piezas, degradados de dos tonos, reflejo suave, sombra de contacto y textura
  sutil. Fondos nunca lisos (degradado + viñeta + partículas o bokeh). Protagonista grande (≥ 50 % del ancho) y al centro.

## 5 · Voz (ElevenLabs)
- Voz: `perfil.json → voz_id` (la que eligió el usuario). Modelo `eleven_v4`, español, **sin etiquetas de emoción**; las pausas se marcan
  con puntos suspensivos («Tranquilo... nadie lo está viendo»). `voz_eleven.py` ya lo hace así.
- **Una sola toma corrida** de todo el guion. Tope por vídeo `tope_caracteres` (por defecto 2.500, reintentos incluidos).
- **Antes de pagar otra toma, lee por qué falló.** Para una sola frase mal dicha: regrábala sola (con `previous_text`/`next_text` de las
  frases vecinas para que la entonación case) y encájala; nunca rehagas la toma entera por una palabra.
- La primera palabra empieza a 0,30 s exactos (lo hace `voz_eleven.py`): las redes se comen las primeras centésimas.
- Nunca recortes la voz a mano ni regeneres una voz que el usuario ya aprobó sin decirle lo que cuesta.

## 6 · QA automático (`qa.json`)
Exige: voz al inicio · pausas ≤ 0,8 s · ninguna palabra cortada · pasada literal del `voz.wav` contra el guion · zona segura ·
−14 LUFS / ≤ −1 dBTP. Si algo falla, arréglalo. Si mides que una alerta es falsa (p. ej. fondos a sangre que «tocan» la zona segura, o
Whisper que oye mal una palabra bien dicha), escríbelo en `guion.json → "qa_aceptadas": {"<prueba>": "medido: …"}` y díselo al usuario.
Nunca lo uses para tapar un fallo real.

## 7 · Revisión con tus ojos (obligatoria)
En la hoja de cuadros completa y en `prueba` de cada momento clave, pregúntate:
- ¿Lo que se ve representa LITERALMENTE lo que se dice en ese momento? ¿Se entiende sin sonido?
- ¿Hay una sola idea en pantalla? ¿Queda algo de la escena anterior estorbando?
- ¿Algo se encima (texto sobre texto, objeto sobre subtítulo)? ¿Algún texto se sale de su contenedor?
- ¿El protagonista llena la franja de gráficos y está al centro? ¿Los subtítulos se leen?
- ¿Se ve con volumen y textura, o plano como clip-art?
La hoja es pequeña: revisa además a tamaño real (`ffmpeg -ss T -i final.mp4 -frames:v 1 -vf crop=…`) un cuadro de CADA escena en su peor
momento (la cifra más larga, la etiqueta más ancha, todos los bocadillos a la vez). Corrige y vuelve a revisar hasta que todo pase.

## 8 · Contenido
- Datos verificados con fuente (URL); sin cifras inventadas. Lo que sale de un modelo o teoría se dice como tal, con un rango honesto.
- Salud: síntoma → nombre → mecanismo con una metáfora visual → causas → cuándo ir al médico (literal de la fuente) y «información general»
  en `descripcion.md`. Mitos sin pruebas: «se dice mucho, pero no está demostrado».
- Temas históricos o sensibles: rótulos prudentes y con fuente; causas judiciales solo con su estado exacto y verificado.
- **Logos nunca dibujados con código.** El nombre de una marca o partido se puede escribir con nuestra tipografía; su logo, no.
- Fotos solo libres o propias, con crédito. Nada de personas privadas.
- Guion propio: si el usuario trae un vídeo de referencia, se toma solo la idea; nunca textos, personajes ni nombres de otra cuenta.

## 9 · Reglas que salieron de correcciones reales
- Ningún desenfoque, velo ni oscurecido de fondo sin una transición suave de entrada y salida; si no se puede hacer bien, no se pone.
- Progresiones (horas, días, grados, km): el narrador dice cada hito y cada hito es una escena con su contador que rueda.
- Cifras: ajusta el ancho midiendo el caso más ancho, no el actual. Nunca dibujes dos veces la misma etiqueta.
- Si una cifra se nombra al final de su escena, ánclala a la primera palabra de la frase para que dé tiempo a leerla.
- Calendarios: si rueda en días, la etiqueta dice DÍAS.
- Palabras repetidas en la misma escena: ancla con `"palabra#2"`. Revisa siempre las anclas contra `palabras.json`.
- Al dibujar un golpe: polvo y estrella DETRÁS de la mano; rótulo de cómic («¡PLAF!») encima y sin pisar nada.
- `c.save()` siempre con su `c.restore()`, también dentro de condiciones.
- Texto de la franja nunca sobre superficie clara: lo que hay debajo de y≈1190 va oscuro (o una banda oscura suave).
- Ningún tramo de 2–3 s con el decorado vacío: si la frase aún no nombra el objeto, entra algo que la represente.
- Cada vídeo nuevo mejora al anterior en algo visual y en algo de audio: dilo al entregar.

## 10 · Trampas que lo abaratan
1. Escenas de solo texto seguidas: cada frase debe VERSE (objeto, cifra, mapa), no leerse.
2. Escenas largas sin cambio o la misma superficie dos veces seguidas: parece una presentación.
3. Claves que no son la palabra importante, o contexto de más de 4 palabras.
4. Datos redondeados o inventados para que «queden bien».
5. Efectos encima de las palabras o música alta.
