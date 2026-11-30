#!/usr/bin/env python3
"""Mantenimiento de la «memoria» del sistema (pedido del usuario, 29-nov-2026): que lo que se lee en cada ejecución NO crezca sin límite.

  python3 tools/mantenimiento.py        → recorta (la tarea lo corre al empezar la ejecución de las 07:47; tarda milisegundos)

- ideas/biblioteca_exito.json: máx. 80 fichas. Se quedan SIEMPRE las aportadas por el usuario (reels analizados) y, del resto, las de más
  «veces su media»/velocidad y las más recientes. Lo recortado va a ideas/archivo/biblioteca-AAAA-MM.json (no se lee; no se pierde).
- ideas/banco.json: reserva máx. 40 (las de más puntos), descartadas máx. 60 (las últimas). `hechas` no se toca (evita repetir temas).
- docs/automatizacion/*.md de hace más de 60 días → docs/automatizacion/archivo/ (no se leen).
"""
import json, shutil
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TOPE_FICHAS, TOPE_RESERVA, TOPE_DESCARTADAS = 80, 40, 60


def leer(p): return json.loads(p.read_text(encoding="utf-8"))
def escribir(p, d): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def archivar(nombre, cosas):
    if not cosas: return
    p = RAIZ / "ideas" / "archivo" / f"{nombre}-{datetime.now():%Y-%m}.json"
    viejo = leer(p) if p.exists() else []
    escribir(p, viejo + cosas)


def biblioteca():
    p = RAIZ / "ideas" / "biblioteca_exito.json"
    if not p.exists(): return "sin biblioteca"
    b = leer(p); f = b.get("fichas", [])
    if len(f) <= TOPE_FICHAS: return f"biblioteca {len(f)} fichas (ok)"
    usuario = [x for x in f if x.get("fuente") == "reel analizado"]
    resto = [x for x in f if x.get("fuente") != "reel analizado"]
    nota = lambda x: (float(x.get("veces_velocidad") or 0) + float(x.get("veces_media") or 0), x.get("fecha", ""))
    resto.sort(key=nota, reverse=True)
    quedan = resto[:max(0, TOPE_FICHAS - len(usuario))]
    fuera = [x for x in resto if x not in quedan]
    hist = b.setdefault("patrones_historico", {})                   # la memoria de los PATRONES no se pierde al archivar fichas
    for x in fuera:
        k = x.get("patron") or "sin patrón"; h = hist.setdefault(k, dict(n=0, suma_veces=0.0, ejemplos=[]))
        h["n"] += 1; h["suma_veces"] += float(x.get("veces_media") or 0)
        if len(h["ejemplos"]) < 3 and x.get("tema"): h["ejemplos"].append(x["tema"])
    archivar("biblioteca", fuera)
    b["fichas"] = usuario + quedan; escribir(p, b)
    return f"biblioteca {len(f)} → {len(b['fichas'])} fichas"


def banco():
    p = RAIZ / "ideas" / "banco.json"
    if not p.exists(): return "sin banco"
    b = leer(p); msg = []
    r = b.get("reserva", [])
    if len(r) > TOPE_RESERVA:
        # Las votadas «sí» por el usuario (voto_usuario) van primero: no se archivan por no tener nota (30-nov).
        r.sort(key=lambda x: (": si" in str(x.get("voto_usuario", "")), float(x.get("puntos") or x.get("nota") or 0)), reverse=True)
        archivar("reserva", r[TOPE_RESERVA:]); b["reserva"] = r[:TOPE_RESERVA]; msg.append(f"reserva {len(r)}→{TOPE_RESERVA}")
    d = b.get("descartadas", [])
    if isinstance(d, list) and len(d) > TOPE_DESCARTADAS:
        archivar("descartadas", d[:-TOPE_DESCARTADAS]); b["descartadas"] = d[-TOPE_DESCARTADAS:]; msg.append(f"descartadas {len(d)}→{TOPE_DESCARTADAS}")
    if msg: escribir(p, b)
    return "banco " + (", ".join(msg) if msg else "ok")


def logs():
    d = RAIZ / "docs" / "automatizacion"; n = 0
    if not d.exists(): return "sin logs"
    lim = datetime.now() - timedelta(days=60)
    for f in d.glob("20*.md"):
        try: fecha = datetime.strptime(f.stem[:10], "%Y-%m-%d")
        except ValueError: continue
        if fecha < lim:
            (d / "archivo").mkdir(exist_ok=True); shutil.move(str(f), str(d / "archivo" / f.name)); n += 1
    return f"logs archivados: {n}"


if __name__ == "__main__":
    print(" · ".join([biblioteca(), banco(), logs()]))
