#!/usr/bin/env python3
"""Votos del usuario sobre ideas de vídeo (pedido del usuario, 30-nov-2026): el generador de ideas sigue siendo AUTOMÁTICO, pero aprende del gusto
del usuario cuando éste quiere votar unas cuantas ideas (opcional, nunca bloquea nada).

  python3 tools/votos.py proponer [N]        elige N ideas (por defecto 5) de la reserva y de la última ronda, mezcladas (una «de contraste»
                                             de nota baja para comprobar si la rúbrica acierta), las numera y guarda qué se propuso.
  python3 tools/votos.py cargar ideas.json   carga una lista de ideas ELEGIDAS A MANO (JSON: titulo, categoria, formula, fuente, puntos?, gancho, gancho_pantalla, escena, giro, pasalo) como votación pendiente.
  python3 tools/votos.py votar 1=si 2=no:«motivo» 3=meh/B …   (/B = el gancho que prefiere de los propuestos; «4/A» vota solo el gancho)
                                             registra los votos de las ideas propuestas (si / meh / no; el motivo es opcional pero vale mucho).
  python3 tools/votos.py regla "texto"       guarda una REGLA de gusto escrita (la deduce Claude de los motivos tras cada votación; máx. 3 por votación). Lo lee /ideas.
  python3 tools/votos.py resumen             calcula el «gusto del usuario»: multiplicadores por categoría, fórmula y tipo de fuente
                                             (solo con ≥ 3 votos por grupo; 0,7–1,3) y qué tal acierta la rúbrica. Lo lee /ideas (Fase 1d).

Archivo: ideas/votos.json (variable de entorno VOTOS_ARCHIVO para pruebas). Sin votos, todo vale 1,0 y el flujo sigue igual.
"""
import json, os, re, sys, statistics as st
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BANCO = RAIZ / "ideas/banco.json"
VOTOS = Path(os.environ.get("VOTOS_ARCHIVO", RAIZ / "ideas/votos.json"))
MIN_GRUPO, MULT_MIN, MULT_MAX = 3, .7, 1.3
VALOR = {"si": 1.0, "meh": .5, "no": 0.0}


def leer(p, defecto):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return defecto

def escribir(p, d): Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

def estado_inicial(): return {"_doc": "Votos del usuario sobre ideas (tools/votos.py). Lo lee /ideas Fase 1d.", "pendientes": {}, "propuestas": {}, "votos": [], "gusto": {}}

def fuente_tipo(idea):
    s = str(idea.get("senal", "")).lower()
    if re.search(r"@|competidor|veces su media|haceclick|nuncatelo|proyecto_atom|quee_hacer|unminuto|duocare|lanerd|curiosfer|shockk|elporque", s): return "competidor"
    if re.search(r"web|efem[eé]ride|tendencia|reddit|short|temporada|estudio", s): return "web"
    return "propia"

def _palabras(t):
    t = re.sub(r"\(.*?\)", " ", str(t).lower())
    return {w for w in re.findall(r"[a-záéíóúñü0-9]+", t) if len(w) > 3}

def parecida(t, otros, umbral=.5):
    """Misma idea con otro título (p. ej. «¿Cuántos cuadrados VES…» y «…HAY…»): solapamiento de palabras ≥ umbral."""
    a = _palabras(t)
    return any(a and (len(a & (o := _palabras(x))) / max(1, min(len(a), len(o)))) >= umbral for x in otros)

def candidatos(d):
    b = leer(BANCO, {}); vistos = {v["titulo"] for v in d["votos"]}
    pil = {x["id"] for x in leer(RAIZ / "ideas/pilares.json", {}).get("pilares", [])}
    excluir = list(vistos) + [x.get("titulo", "") for x in b.get("descartadas", []) + b.get("hechas", [])]
    cands = [dict(x) for x in b.get("reserva", []) if x.get("estado") not in ("aparcada", "elegida") and x.get("titulo")]
    if b.get("rondas"):
        for x in b["rondas"][-1].get("elegidas", []):
            if x.get("titulo"): cands.append(dict(x))
    out, usados = [], set()
    for c in cands:
        if c["titulo"] in vistos or c["titulo"] in usados or parecida(c["titulo"], excluir): continue
        if c.get("pilar") and pil and c["pilar"] not in pil: continue          # pilar retirado
        usados.add(c["titulo"]); c["fuente"] = fuente_tipo(c); c["puntos"] = c.get("puntos") or 0; out.append(c)
    return out

def proponer(n=5):
    d = leer(VOTOS, estado_inicial()); c = sorted(candidatos(d), key=lambda x: -x["puntos"])
    if not c: print("No hay ideas nuevas que proponer (todas votadas o la reserva está vacía)."); return
    elegidas, por_cat = [], {}
    def meter(x):
        cat = x.get("categoria", "?")
        if x in elegidas or por_cat.get(cat, 0) >= 2: return False
        elegidas.append(x); por_cat[cat] = por_cat.get(cat, 0) + 1; return True
    for x in c:                                   # 1) la mejor «propia» (para comprobar si las ideas atrevidas gustan)
        if x["fuente"] == "propia" and meter(x): break
    contraste = c[(2 * len(c)) // 3] if len(c) >= 6 else c[-1]    # 2) una de nota baja, de contraste
    for x in c:                                   # 3) el resto por nota, máx. 2 por categoría
        if len(elegidas) >= max(1, n - 1): break
        meter(x)
    if contraste not in elegidas and len(elegidas) < n: elegidas.append(contraste)
    for x in c:                                   # por si faltan
        if len(elegidas) >= n: break
        if x not in elegidas: elegidas.append(x)
    d["pendientes"] = {}; d["propuestas"] = d.get("propuestas", {})
    print(f"IDEAS PARA VOTAR ({len(elegidas)}). Responde p. ej.:  1 sí · 2 no (por qué) · 3 meh · …\n")
    for i, x in enumerate(elegidas, 1):
        d["pendientes"][str(i)] = x["titulo"]
        d["propuestas"][x["titulo"]] = dict(categoria=x.get("categoria", "?"), formula=x.get("formula", "?"), fuente=x["fuente"], puntos=x["puntos"],
                                             gancho_pantalla=x.get("gancho_pantalla"), pilar=x.get("pilar"), ganchos=x.get("ganchos"))
        concepto = (x.get("concepto") or "")[:230].rstrip()
        print(f"{i}. {x['titulo']}\n   gancho en pantalla: {x.get('gancho_pantalla', '—')} · {x.get('categoria', '?')}\n   {concepto}{'…' if len(x.get('concepto') or '') > 230 else ''}")
        for j, gch in enumerate(x.get("ganchos") or []): print(f"   {LETRAS[j]}) [{gch.get('tipo', '?')}] {gch.get('texto', '')}")
        print()
    escribir(VOTOS, d)

LETRAS = "ABCDE"

def votar(tokens):
    d = leer(VOTOS, estado_inicial()); hechos = 0; hoy = datetime.now().strftime("%Y-%m-%d")
    for t in tokens:
        m = re.match(r"^(\d+)\s*(?:=\s*(si|sí|no|meh))?\s*(?:/\s*([a-e]))?\s*(?::\s*(.*))?$", t.strip(), re.I)
        if not m or not (m.group(2) or m.group(3)): print(f"no entiendo «{t}» (formato: 2=no:motivo · 3=si/B · 4/A)"); continue
        num, v, letra, motivo = m.group(1), (m.group(2) or "").lower().replace("í", "i"), (m.group(3) or "").upper(), (m.group(4) or "").strip()
        titulo = d["pendientes"].get(num)
        if not titulo: print(f"la idea {num} no está pendiente (usa 'proponer' o 'cargar' primero)"); continue
        p = d["propuestas"].get(titulo, {}); gs = p.get("ganchos") or []
        if letra:
            i = LETRAS.index(letra)
            if i >= len(gs): print(f"  {num}: no hay gancho {letra}"); continue
            d.setdefault("votos_ganchos", []).append(dict(fecha=hoy, titulo=titulo, elegido=gs[i].get("tipo"), texto=gs[i].get("texto"),
                                                         mostrados=[x.get("tipo") for x in gs]))
            print(f"  {num}. gancho {letra} [{gs[i].get('tipo')}] elegido")
        if v:
            p = {k: val for k, val in p.items() if k != "ganchos"}
            d["votos"].append(dict(fecha=hoy, titulo=titulo, voto=v, motivo=motivo, **p)); hechos += 1
            print(f"  {num}. {titulo} → {v}{' · ' + motivo if motivo else ''}")
        d["pendientes"].pop(num)
    escribir(VOTOS, d); print(f"{hechos} voto(s) guardado(s). Total: {len(d['votos'])}."); resumen(silencio=True)

def cargar(archivo):
    d = leer(VOTOS, estado_inicial()); L = json.loads(Path(archivo).read_text(encoding="utf-8"))
    d["pendientes"] = {}; d.setdefault("propuestas", {})
    for i, x in enumerate(L, 1):
        d["pendientes"][str(i)] = x["titulo"]
        d["propuestas"][x["titulo"]] = {k: x.get(k) for k in ("categoria", "formula", "fuente", "puntos", "gancho", "gancho_pantalla", "escena", "giro", "pasalo", "pilar", "ganchos")}
        d["propuestas"][x["titulo"]]["categoria"] = x.get("categoria", "?"); d["propuestas"][x["titulo"]]["fuente"] = x.get("fuente", "propia")
    escribir(VOTOS, d); print(f"{len(L)} ideas cargadas para votar")

def regla(texto):
    d = leer(VOTOS, estado_inicial()); R = d.setdefault("reglas", [])
    if any(r["texto"].strip().lower() == texto.strip().lower() for r in R): print("esa regla ya existe"); return
    R.append(dict(fecha=datetime.now().strftime("%Y-%m-%d"), texto=texto.strip(), votos=len(d["votos"]))); escribir(VOTOS, d); print(f"regla guardada ({len(R)} en total)")

def media(vs): return sum(VALOR[v["voto"]] for v in vs) / len(vs)

def resumen(silencio=False):
    d = leer(VOTOS, estado_inicial()); V = d["votos"]; g = {}
    for campo, clave in (("categoria", "por_categoria"), ("formula", "por_formula"), ("fuente", "por_fuente"), ("pilar", "por_pilar")):
        grupos = {}
        for v in V: grupos.setdefault(v.get(campo, "?"), []).append(v)
        g[clave] = {k: dict(n=len(vs), gusto=round(media(vs), 2), mult=round(max(MULT_MIN, min(MULT_MAX, .7 + .6 * media(vs))), 2))
                    for k, vs in grupos.items() if k not in ("?", None) and len(vs) >= MIN_GRUPO}
    si = [v["puntos"] for v in V if v["voto"] == "si" and v.get("puntos")]; no = [v["puntos"] for v in V if v["voto"] == "no" and v.get("puntos")]
    g["rubrica"] = dict(n=len(V), media_puntos_si=round(st.mean(si), 1) if si else None, media_puntos_no=round(st.mean(no), 1) if no else None,
                        nota="si la nota media de los «sí» no supera a la de los «no», la rúbrica no acierta con tu gusto" if si and no else "faltan votos")
    G = d.get("votos_ganchos", []); tipos = {}
    for x in G:
        for tp in x.get("mostrados") or []: tipos.setdefault(tp, [0, 0]); tipos[tp][0] += 1
        if x.get("elegido"): tipos.setdefault(x["elegido"], [0, 0]); tipos[x["elegido"]][1] += 1
    g["ganchos"] = {tp: dict(mostrado=a, elegido=b, tasa=round(b / a, 2)) for tp, (a, b) in tipos.items() if a}
    con = {tp: x for tp, x in g["ganchos"].items() if x["mostrado"] >= MIN_GRUPO}
    g["gancho_preferido"] = max(con, key=lambda tp: con[tp]["tasa"]) if con else None
    g["motivos_no"] = [dict(titulo=v["titulo"], motivo=v["motivo"]) for v in V if v["voto"] == "no" and v.get("motivo")][-12:]
    g["actualizado"] = datetime.now().strftime("%Y-%m-%d"); d["gusto"] = g; escribir(VOTOS, d)
    # 1-dic: resumen PEQUEÑO para /ideas (votos.json pasa de 80 KB y la ronda diaria no necesita el historial)
    escribir(RAIZ / "ideas/gusto.json", {"_doc": "Resumen del gusto del usuario para /ideas (lo genera tools/votos.py resumen; no editar a mano). "
             "El historial completo está en ideas/votos.json.", "votos": len(V), "gusto": g,
             "reglas": [r["texto"] for r in d.get("reglas", [])],
             "si": [v["titulo"] for v in V if v["voto"] == "si"][-40:],
             # 1-dic: TODOS los votos en una línea (título · voto · motivo · pilar · gancho elegido): es lo que enseña el porqué de su gusto
             "votos_resumidos": [" · ".join(x for x in (v["titulo"], v["voto"], v.get("motivo") or "", v.get("pilar") or "",
                                  next((f"gancho elegido: {gv['texto']}" for gv in reversed(d.get("votos_ganchos", [])) if gv["titulo"] == v["titulo"]), ""))
                                  if x) for v in V]})
    if silencio: return
    print(f"{len(V)} votos. Multiplicadores (solo grupos con ≥ {MIN_GRUPO} votos):")
    for k in ("por_categoria", "por_formula", "por_fuente", "por_pilar"): print(f"  {k}: {g[k] or 'aún sin grupos con votos suficientes'}")
    print(f"  rúbrica: {g['rubrica']}")
    print(f"  ganchos: {g['ganchos'] or 'aún sin votos de ganchos'} · preferido: {g['gancho_preferido'] or '—'}")
    for r in d.get("reglas", []): print(f"  REGLA · {r['texto']}")
    [print(f"  NO · {m['titulo']} → {m['motivo']}") for m in g["motivos_no"]]


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__)
    elif a[0] == "proponer": proponer(int(a[1]) if len(a) > 1 else 5)
    elif a[0] == "votar": votar(a[1:])
    elif a[0] == "cargar": cargar(a[1])
    elif a[0] == "regla": regla(" ".join(a[1:]))
    elif a[0] == "resumen": resumen()
    else: sys.exit(__doc__)
