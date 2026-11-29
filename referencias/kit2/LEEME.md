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
