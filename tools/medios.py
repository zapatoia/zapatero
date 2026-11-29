#!/usr/bin/env python3
"""Rama `medios`: los MP4 NUEVOS ya no entran en `main` (limpieza pedida por el usuario el 29-nov-2026).

Metricool necesita una URL pública del MP4 para descargarlo al programar; esa URL sale de un commit de la rama `medios`, que solo guarda
los MP4 y se VACÍA cada mes (Metricool ya tiene su copia en static.metricool.com en cuanto el post está programado). Así el repo deja de crecer.

  python3 tools/medios.py subir documentales/NN-tema/final/NN-tema.mp4
        → añade el MP4 a la rama `medios` (sin tocar la rama actual ni el directorio de trabajo) y la empuja.
          Imprime la URL raw por HASH de commit para `media` de Metricool. Reintenta si otra ejecución empujó a la vez.
  python3 tools/medios.py vaciar
        → recrea `medios` vacía (solo LEEME) con push --force. Solo con todos sus vídeos ya programados en Metricool (lo hace la tarea
          de las 07:47 el día 1 de cada mes). Permiso del usuario (29-nov) para force-push SOLO en `medios`.
  python3 tools/medios.py estado
        → qué MP4 hay en `medios` y cuánto ocupan.
"""
import os, subprocess, sys, tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REPO = "zapatoia/zapatero"; RAMA = "medios"
LEEME = ("# Rama `medios`\n\nSolo guarda los MP4 recién hechos para que Metricool los descargue al programarlos. Se vacía cada mes "
         "(`python3 tools/medios.py vaciar`). Los vídeos publicados viven en las redes y en Metricool. No trabajar en esta rama.\n")


def git(*a, env=None, entrada=None):
    r = subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True, env=env, input=entrada)
    if r.returncode: raise RuntimeError(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout.strip()

def padre():
    try: git("fetch", "-q", "origin", f"{RAMA}:refs/remotes/origin/{RAMA}")
    except RuntimeError: return None                                    # aún no existe
    return git("rev-parse", f"refs/remotes/origin/{RAMA}")

def commit_con(ficheros, base, msg):
    """ficheros: {ruta_en_rama: ruta_local}. Construye el árbol con un índice temporal (no toca el índice ni el directorio de trabajo)."""
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(d) / "indice"))
        if base: git("read-tree", base, env=env)
        else: git("read-tree", "--empty", env=env)
        for ruta, local in ficheros.items():
            blob = git("hash-object", "-w", str(local))
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{ruta}", env=env)
        arbol = git("write-tree", env=env)
    return git("commit-tree", arbol, *(["-p", base] if base else []), "-m", msg)

def subir(mp4):
    p = Path(mp4).resolve()
    if not p.exists(): sys.exit(f"no existe {p}")
    ruta = p.relative_to(RAIZ).as_posix()
    for intento in range(4):
        base = padre()
        extra = {} if base else {"LEEME.md": _leeme()}
        c = commit_con({**extra, ruta: p}, base, f"medio: {ruta}")
        try:
            git("push", "-q", "origin", f"{c}:refs/heads/{RAMA}"); break
        except RuntimeError as e:
            if intento == 3: raise
            print(f"push rechazado ({e}); reintento")
    print(f"https://raw.githubusercontent.com/{REPO}/{c}/{ruta}")

def _leeme():
    f = Path(tempfile.gettempdir()) / "medios-LEEME.md"; f.write_text(LEEME, encoding="utf-8"); return f

def vaciar():
    c = commit_con({"LEEME.md": _leeme()}, None, "medios: vaciada (los MP4 ya están en Metricool)")
    git("push", "-q", "--force", "origin", f"{c}:refs/heads/{RAMA}")
    print(f"rama {RAMA} vaciada → {c[:7]}")

def estado():
    base = padre()
    if not base: print(f"la rama {RAMA} aún no existe"); return
    filas = git("ls-tree", "-r", "-l", base).splitlines()
    tot = 0
    for f in filas:
        meta, ruta = f.split("\t", 1); tam = int(meta.split()[3]); tot += tam
        if ruta.endswith(".mp4"): print(f"{tam / 1e6:7.1f} MB  {ruta}")
    print(f"total {tot / 1e6:.1f} MB en {RAMA} ({base[:7]})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    if a[0] == "subir": subir(a[1])
    elif a[0] == "vaciar": vaciar()
    elif a[0] == "estado": estado()
    else: print(__doc__); sys.exit(1)
