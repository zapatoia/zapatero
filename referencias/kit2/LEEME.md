# Kit 2.0 (provisional) — referencias del usuario (28/29-nov-2026)

**Objetivo (pedido del usuario, PRIORITARIO el martes 1-dic):** crear un kit NUEVO y provisional llamado **«kit 2.0»** que se vea como la
«plantilla» que usan muchos competidores (dorzzen.sleep, lanerdipedia, renderlab.es, metachoexplora, victordiagonal…), **sin sustituir
ni tocar el kit actual («kit 1»)**. Solo lo VISUAL: la forma de presentar, la estructura, la voz y el QA del kit 1 se mantienen.

## Material
- `referencia-huevos-fritos.mp4` — vídeo completo (73,6 s, 576×1024, 30 fps). Referencia PRINCIPAL: analizar fotograma a fotograma
  animaciones, estilo, textos y transiciones.
- `referencia-tiktok-01.mov` — grabación de pantalla de otro reel (384×848, baja resolución). También le gusta: referencia secundaria.
- `capturas/` — 5 capturas de otros reels con el mismo estilo (personas, perro, cama, agua, calendario, tazas…).

## Lo que ya se ve en las capturas (análisis inicial del 29-nov)
1. **Subtítulos arriba** (~1/6 de la altura), 2–4 palabras visibles; la palabra actual en blanco y negrita dentro de un **rectángulo azul
   de selección con dos tiradores redondos** (esquina superior izquierda e inferior derecha), resto de palabras en gris apagado.
2. **Textura de grano/papel** sobre toda la imagen (ropa, sábanas, fondos).
3. **Personajes y objetos GRANDES** que llenan el encuadre; nada de mitades vacías.
4. **Sombreado rico**: degradados suaves, luz de borde, sombras de contacto, brillos, estelas/siluetas fantasma, bokeh, partículas.
5. **Escenario a pantalla completa** en cada plano (habitación de noche, cama, agua, mesa con tazas).
6. Personajes estilo «avatar» vectorial (cabeza grande, ojeras, expresiones claras).

## Plan
Analizar el MP4 fotograma a fotograma → `motor/variantes/kit2/` al lado del kit 1 → **prueba sin gastar voz**: re-render del documental 21
(párpado) con el kit 2.0 reutilizando su voz → comparar lado a lado → el usuario decide. No copiar personajes ni logos de nadie.

## OBLIGATORIO: lo que el kit 2.0 HEREDA del kit 1 (petición del usuario, 29-nov)
El kit 2.0 solo cambia el ASPECTO. Debe construirse ENCIMA del motor vertical actual (subclase de `Vertical` en
`motor/variantes/vertical/motor.py` o reutilizando sus piezas), nunca desde cero, para conservar sin excepción:
- **Voz `eleven_v4` sin etiquetas** (`voz_eleven.py`, `outro.py`: la misma voz, el mismo pipeline de voz y Whisper).
- **Primeros 2 segundos**: `gancho_pantalla` desde el fotograma 0, arranque en plena acción (voz ≤ 0,3 s) y **final en bucle** (kit §7).
- Todas las reglas de `SKILL.md` §7 salvo las puramente visuales que el kit 2.0 sustituya (p. ej. el estilo del subtítulo), el QA, los efectos
  de sonido, el outro y la distribución.
Antes de dar por bueno el kit 2.0, comprobar en la prueba que se cumplen estos puntos.

## Estado (29-nov-2026): primera versión hecha → `motor/variantes/kit2/motor.py`
Subclase `Kit2` de `Vertical` (importa el motor del kit 1 por ruta; el kit 1 no se ha tocado). Hereda escenas, voz v4, gancho escrito,
bucle, QA, SFX y outro. Cambia solo lo visual (análisis de `capturas/` y `fotogramas/hoja-huevos-0*.jpg`):
1. **Subtítulos arriba** (y≈238, 2 filas máx., ventana que avanza): palabras dichas en blanco al 58 %, la actual en blanco negrita;
   la `key` de la línea (si tiene ≤ 3 palabras) dentro del **rectángulo azul de selección con tiradores** (#3D7BFF). Ya no hay palabra grande abajo.
2. **Pantalla completa**: la franja de gráficos del kit 1 (y 0–1200) se amplía ×1,10 y baja (empieza en y=270, bordes fundidos); detrás,
   la misma escena desenfocada y oscurecida llena el encuadre (efecto bokeh/profundidad de campo).
3. **Acabado**: bloom suave en las luces, viñeta y grano animado.
4. **Transiciones suaves** (fundido + leve zoom y desenfoque, 0,5 s) en lugar de barridos/tarjetas.
5. **Gancho escrito** (`gancho_pantalla`, se hereda): texto grande en 1–2 líneas dentro de la selección azul, en y≈600 (`y_kit2`).
Uso: `PY variantes/kit2/motor.py <proyecto> prueba|render` (igual que el kit 1; `outro.py` funciona igual sobre el resultado).
Prueba: el documental 21 re-renderizado con el kit 2.0 y su voz guardada (sin gastar créditos) → `documentales/21-parpado-tiembla/final/21-parpado-tiembla-kit2.mp4`.

**Pendiente para un kit 2.0 «de verdad»** (si el usuario aprueba la dirección): escenas NUEVAS pensadas para el kit 2.0 con objetos
y personajes que llenen el encuadre (ahora se reutilizan las del kit 1, solo ampliadas), texturas realistas (madera, azulejos, tela), luz
de borde y sombras de contacto, partículas/vapor/brillos, rótulos de neón dentro de la escena («BAR»), planos más largos (5–12 s) con
cámara lenta continua.
- Prueba hecha (29-nov): solo los primeros 24,5 s del 21 (el usuario no quiso el vídeo entero) → `documentales/21-parpado-tiembla/final/21-parpado-tiembla-kit2-muestra.mp4`
  y comparativa lado a lado `21-parpado-tiembla-kit1-vs-kit2.mp4` (izquierda kit 1, derecha kit 2.0).
- **Aviso de peso:** el grano animado dispara el tamaño (24,5 s = 64 MB a crf 20; 26 MB a crf 26). Antes de usarlo en producción: grano más
  suave o que cambie cada 4–6 cuadros, o crf 24–26 solo en el kit 2.0.

## DECISIÓN DEL USUARIO (29-nov-2026): KIT 2.0 DESCARTADO
«El kit 2.0 no lo quiero: mantener esta estética que seguimos manteniendo.» Se queda el kit 1 (motor vertical) para todo.
`motor/variantes/kit2/motor.py` queda archivado (no se usa ni se mantiene; nada del flujo lo importa). No proponerlo otra vez salvo que el usuario lo pida.
