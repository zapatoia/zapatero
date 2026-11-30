---
name: save-session
description: Guarda el contexto completo de la sesión para continuar en un chat nuevo. Actualiza docs/PIPELINE_STATE.md (documento maestro), crea docs/sessions/AAAA-MM-DD-NN.md con el resumen de la sesión, comprueba que CLAUDE.md remite a PIPELINE_STATE.md, y hace commit y push. Usar cuando el usuario escriba /save-session o pida guardar el estado/contexto.
---

# /save-session — guardar el estado del proyecto

Objetivo: que un Claude **sin ningún contexto** pueda continuar el trabajo leyendo solo el repositorio.

## Pasos (en orden, sin saltarse ninguno)

1. **Reunir datos reales** (no inventar nada):
   - `git log --oneline -30`, `git tag -n`, `git status --short`, `git branch --show-current`.
   - `ls documentales/ docs/ docs/sessions/`; duración de los vídeos nuevos con `ffprobe -v error -show_entries format=duration -of csv=p=0 <mp4>` (un fichero por llamada).
   - Informes de `build/<id>/report.json`, `qa.md`, `sfx_report.md` si existen (copiar lo relevante a `docs/<id>-vK/`).
   - Repasar la conversación de esta sesión: peticiones del usuario en orden, qué se hizo, qué falló y por qué, qué quedó pendiente, qué decisiones dejó abiertas el usuario.

2. **Actualizar `docs/PIPELINE_STATE.md`** — SOLO EL ESTADO VIGENTE (aligerado el 1-dic con permiso del usuario: pesaba 97 KB; objetivo ≤ 15 KB).
   Reescribir las secciones que hayan cambiado. Lo que deje de ser vigente NO se borra: se MUEVE (literal) al final de
   `docs/archivo/PIPELINE_STATE-historial-hasta-2026-12-01.md` (o a un archivo de historial nuevo con fecha si ese pasa de 150 KB). Secciones, en este orden:
   1. Cómo usar este documento
   2. Qué es el proyecto (formato, voz, bucle, portada, lo descartado)
   3. Estado en una frase + siguiente paso exacto (automatización, últimos vídeos, cola del usuario)
   4. Piezas del sistema (tabla: dónde está cada cosa)
   5. Generador de ideas (pilares, rúbrica, ronda, votos)
   6. Entorno (red permitida, claves, saldo, visibilidad del repo)
   7. Arreglos recientes (para no repetirlos; los de > 2 semanas, al historial)
   15. Decisiones que debe tomar el usuario (incluye «Recordar al usuario», que lee `/resume-session`)
   16. Índice de sesiones (enlaces a docs/sessions/ y líneas de la tarea automática)
   El detalle de vídeos, versiones y cambios pedidos vive en `docs/sessions/` y `docs/automatizacion/`; aquí solo lo que hace falta para trabajar hoy.
   Escribir en español, con datos concretos (rutas, comandos, números). Sin relleno.

3. **Crear `docs/sessions/AAAA-MM-DD-NN.md`** (fecha de hoy; NN = siguiente número del día, empezando en 01) con: qué pidió el usuario, qué se hizo, qué falló (y cómo se resolvió o no), qué queda, commits de la sesión.

4. **Comprobar `CLAUDE.md`** (y que siga el aviso del comando `/loteN` → `.claude/skills/lote/SKILL.md`): debe decir al principio que al empezar una sesión hay que leer `docs/PIPELINE_STATE.md` y la última sesión, y debe incluir la regla de protección (no modificar narrador, estilo ni pipeline base sin permiso explícito; tags vK al aprobar versiones). Si falta, añadirlo.

5. **Commit y push** en la rama de trabajo actual:
   - `git add -A` (excepto `build/`, que está ignorado) y commit con mensaje `Guardar estado de sesión AAAA-MM-DD-NN` + líneas de atribución que indique el sistema.
   - `git push -u origin <rama>` (reintentar hasta 4 veces con espera si falla la red).
   - **Nunca** hacer push a `main` ni crear la pull request salvo que el usuario lo pida.

6. **Responder al usuario** con: rama en la que está todo, commit, el índice de PIPELINE_STATE.md, y el recordatorio de unir la rama a `main` (o pedir que se abra la pull request). Si algo falló (push, ffprobe, ficheros que faltan), decirlo claramente.
