# Fórmulas de gancho (catálogo en español para vídeos sin cara)

> Estado: **BORRADOR, NO ACTIVO** (30-nov-2026). Ningún skill ni tarea lo lee todavía. Se activará solo si el usuario lo aprueba (ver «Cómo se usaría»).
> Origen de la idea: el catálogo de 26 fórmulas de [Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) (licencia MIT).
> Aquí NO se copia su texto: se han elegido y reescrito 10 fórmulas que encajan con nuestros vídeos (curiosidades, sin cara, 45–90 s) con ejemplos de nuestros propios vídeos.

## Reglas comunes (confirman las nuestras de SKILL.md §7)
1. **Dos ganchos a la vez:** lo que se dice (≈2 s) y lo que se ve escrito (`gancho_pantalla`, ≤ 6 palabras, MAYÚSCULAS). Se escriben por separado; el escrito es el más corto y directo.
2. **Sin preámbulo:** nada de «hoy os cuento…», saludos ni «en este vídeo».
3. **Un número o un dato concreto** vale más que un adjetivo («43 trillones», no «un montón»).
4. **El primer fotograma ya se mueve** (arranque en acción) y el final enlaza con el gancho (bucle).
5. **El gancho promete algo que el vídeo cumple antes de la mitad.**
6. **Dato dudoso nunca como hecho:** la fórmula no justifica afirmar lo que no tiene fuente.
7. **Límite honesto:** estas fórmulas evitan ganchos flojos, pero **no predicen qué vídeo irá bien** (el propio autor de la idea mide que casi no separa éxitos de fracasos de un mismo creador). Manda la retención real que mida Metricool.

## Las 10 fórmulas

| id | Fórmula | Plantilla | Ejemplo (nuestro tema) | Pantalla (≤ 6 palabras) | Cuándo sirve / riesgo |
|---|---|---|---|---|---|
| F1 | **Nadie te cuenta** | «Nadie te cuenta que {dato curioso}.» | «Nadie te cuenta que tu calendario de 2026 vuelve en 2037.» | TU CALENDARIO VUELVE EN 2037 | Dato que sorprende y es verificable. Riesgo: exagerar. |
| F2 | **La cifra** | «{Cifra concreta} {cosa}.» | «43 trillones de posiciones tiene un cubo de Rubik.» | 43 TRILLONES DE POSICIONES | Escalas imposibles (nuestra categoría fuerte). Riesgo: cifra sin fuente. |
| F3 | **Lo haces mal** | «Estás {haciendo X} mal, y no es culpa tuya. {Giro}.» | «Estás tirando tu calendario viejo… y aún te sirve.» | LO ESTÁS TIRANDO MAL | Hábito cotidiano con giro. Riesgo: tono de regañina. |
| F4 | **Si tienes X, esto es para ti** | «Si {situación concreta}, esto te lo explica en {N} segundos.» | «Si te tiembla el párpado, esto te lo explica en 40 segundos.» | ¿TE TIEMBLA EL PÁRPADO? | Síntoma o situación que mucha gente vive. Riesgo: salud → solo con fuentes. |
| F5 | **En plena acción** | Empezar haciendo la cosa: «Mira lo que pasa cuando {acción}.» | «Escribes tu nombre con un lápiz… y fabricas grafeno.» | FABRICAS GRAFENO AL ESCRIBIR | Objetos y acciones animables desde el fotograma 0. Riesgo: confundir si no se entiende el objeto. |
| F3b | **Mito y giro** | «“{Creencia común}.” No: {giro}.» | «“Si te afeitas, te sale más barba.” No funciona.» | AFEITARSE NO DA MÁS BARBA | Mitos con evidencia clara. Riesgo: mito que no sea tan claro. |
| F6 | **Fecha o temporada** | «{Cosa} cambia/llega el {fecha}: {qué hacer} antes.» | «Antes de comprar el calendario de 2027, mira este.» | ANTES DE COMPRAR TU CALENDARIO | Efemérides (Nochevieja, cambio de hora). Caduca rápido: publicar en su ventana. |
| F7 | **Spoiler primero** | «{Resultado}. Te cuento por qué.» | «Tu calendario de 2026 sirve en 2037. Te cuento por qué.» | SIRVE EN 2037. ¿POR QUÉ? | Cuando el resultado ya engancha. Riesgo: regalar el giro final. |
| F8 | **A mitad de frase** | «…y por eso {consecuencia}.» (empieza en medio de la explicación) | «…y por eso nunca lo resuelves.» (Rubik) | …Y POR ESO NUNCA LO RESUELVES | Curiosidad inmediata; encaja con el bucle. Riesgo: que se oiga incompleto sin imagen clara. |
| F9 | **Escala o comparación** | «{A} es {N} veces {B}.» / «Cabe {N} {B} en {A}.» | «Un cubo de Rubik tiene más posiciones que granos de arena hay en todas las playas.» (**ejemplo de forma: verificar con fuente antes de usar**) | MÁS POSICIONES QUE GRANOS DE ARENA | Comparaciones visuales. Riesgo: comparación inventada. |

> Nota sobre ids: F3b es una variante de F3 (mito). Si se activa, renumerar de F1 a F10.

## Cómo se usaría (propuesta, **no aplicada**)
- **Experimento `gancho_tipo`** (ya activo: A = pregunta directa, B = situación en 2.ª persona): el brazo B pasaría a ser «una fórmula de este catálogo que no sea la pregunta directa», y cada `guion.json` guardaría `"formula_gancho": "F4"` para que `tools/aprendizaje.py` pueda comparar **por fórmula** cuando haya datos (ya hay muestras pequeñas: con pocos vídeos solo orienta).
- **`/ideas`**: al proponer cada idea, sugerir 2 ganchos de formulas distintas y quedarse con el que mejor encaje (sin puntuador numérico: no discrimina bien).
- Las 4 reglas de arriba (1–4) ya las cumple el kit; la 5 y la 6 se comprueban a mano al revisar el guion.
- Coste en uso de Claude: añade ≈ 1 página de instrucciones por ejecución. Se puede dejar fuera de la tarea diaria y usarla solo cuando el usuario pida ganchos nuevos.

## Pendiente de decisión del usuario
1. ¿Activar el cambio del experimento (brazo B por fórmulas + campo `formula_gancho`)?
2. ¿Usar el catálogo en `/ideas` y en la tarea diaria, o solo a petición?
