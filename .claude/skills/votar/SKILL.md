---
name: votar
description: Muestra unas cuantas ideas de vídeo para que el usuario las vote (sí / meh / no, con motivo opcional) y guarda sus votos para que el generador de ideas aprenda su gusto. Usar cuando el usuario escriba /votar o diga «dame ideas para votar», «quiero votar ideas», «enséñame ideas». OPCIONAL: el generador de ideas sigue siendo automático y nunca espera a los votos.
---

# /votar — que el generador de ideas aprenda tu gusto (pedido del usuario, 30-nov-2026)

1. Ejecutar `python3 tools/votos.py proponer 5` (cambiar el 5 si el usuario pide más o menos) y enseñarle las ideas TAL CUAL salen (número, título, gancho en pantalla, concepto corto).
   No decir de cuál es la nota ni de dónde viene cada una (es parte de la prueba: una es «de contraste»).
1b. **Votar GANCHOS (1-dic):** cada idea se enseña con **3 ganchos de tipos distintos** (A/B/C: p. ej. pregunta, reto «mira/prueba esto», cifra que choca,
   situación en 2.ª persona, afirmación que contradice) y su **pilar** (`ideas/pilares.json`). Si la idea no los trae, escribirlos y cargar la votación con
   `python3 tools/votos.py cargar archivo.json` (cada idea con `"pilar"` y `"ganchos": [{"tipo": "…", "texto": "…"}, …]`). Al usuario le basta con decir
   qué gancho prefiere («3 sí, el B»). Con ≥ 3 votos por tipo, `/ideas` usa el tipo preferido cuando no hay datos de salto en 3 s.
   Las ideas que se proponen salen de los pilares; como mucho 1 «para explorar» fuera de ellos.
2. Esperar su respuesta en lenguaje natural («1 sí, 2 no porque es muy típica, 3 meh…»). Convertirla en
   `python3 tools/votos.py votar "1=si/B" "2=no:muy típica" "3=meh/A" …` (la letra = gancho elegido; «4/C» vota solo el gancho) (el motivo es opcional pero muy valioso: pedirlo con una sola pregunta corta solo si falta en los «no»).
2b. **Deducir reglas (obligatorio tras cada votación):** de los motivos (y de lo que se repite entre los «sí» y los «no») escribir 1–3 reglas CORTAS y accionables con
   `python3 tools/votos.py regla "…"` (p. ej. «preferir ideas que el espectador pueda probar mientras ve el vídeo»; «evitar ganchos que afirman sin abrir una pregunta»). No inventar: solo lo que sus motivos respaldan; no duplicar.
3. Tras guardar, decirle en 2–3 líneas qué ha aprendido el sistema (`python3 tools/votos.py resumen`): qué categorías/fuentes le gustan más y si la rúbrica acierta con su gusto.
4. Commit + push de `ideas/votos.json` en la rama de la sesión (a `main` solo si el usuario lo pide; la tarea diaria lo leerá cuando esté en `main`).

Reglas: nunca bloquear nada esperando votos; sin votos todo vale 1,0. Con ≥ 3 votos por grupo el multiplicador va de 0,7 a 1,3 (lo aplica `/ideas`, Fase 1d).
