#!/usr/bin/env python3
"""Ciclo de aprendizaje COMPLETO (pedido por el usuario el 28/29-nov-2026): medir → diagnosticar → decidir → experimentar → informe de los lunes.

Claude solo trae los datos de Metricool (3 llamadas) y este script hace TODO el cálculo (barato en uso).

  python3 tools/aprendizaje.py registrar <proyecto> [--pub red=AAAA-MM-DDTHH:MM ...]
        → da de alta un vídeo en aprendizaje/videos.json (título, duración, gancho, idea, visual, experimento, publicaciones).
          Las publicaciones salen de publicaciones/calendario.json; --pub añade las subidas a mano.
  python3 tools/aprendizaje.py pendientes
        → qué hay que medir hoy (vídeos con ≥ 72 h o ≥ 7 días sin medir) y las 3 consultas EXACTAS de getAnalyticsDataByMetrics.
  python3 tools/aprendizaje.py cargar <red> <respuesta.json>
        → guarda la respuesta cruda de Metricool y casa cada fila con su vídeo por la fecha/hora de publicación (±2,5 h).
  python3 tools/aprendizaje.py diagnosticar
        → éxito de cada vídeo frente a la mediana del canal, motivo del fallo (gancho / medio / final / alcance / valor),
          multiplicadores por grupo (ideas/aprendizaje.json), calibración del generador de ideas y estado del experimento.
  python3 tools/aprendizaje.py experimento
        → qué variable prueba el PRÓXIMO vídeo (1 de cada 2 vídeos prueba UNA variable; el otro es el control).
  python3 tools/aprendizaje.py informe [--forzar]
        → los lunes: docs/aprendizaje/semana-AAAA-MM-DD.md («aprendimos X → cambiamos Y → probamos Z») y reglas nuevas
          (máx. 2 cambios por semana, mínimo 3 vídeos por grupo) en aprendizaje/reglas.json.
  python3 tools/aprendizaje.py resumen
        → estado en pocas líneas (para el log del día).
  python3 tools/aprendizaje.py proponer id=… area=… desc=… A=… B=… objetivo=…
        → experimento NUEVO propuesto por el sistema (solo áreas permitidas); se anuncia el lunes y empieza a los 5 días salvo veto.
  python3 tools/aprendizaje.py vetar <id>
        → el usuario no quiere ese experimento: no se hará.
"""
import json, math, re, statistics as st, sys
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
A = RAIZ / "aprendizaje"
VIDEOS, EXPS, REGLAS = A / "videos.json", A / "experimentos.json", A / "reglas.json"
APR_IDEAS = RAIZ / "ideas" / "aprendizaje.json"
CAL = RAIZ / "publicaciones" / "calendario.json"
BRAND = "8415557"; TZ = "+01:00"
# Consultas a Metricool (getAnalyticsDataByMetrics). El orden de las columnas = el orden de la lista.
CONSULTAS = {
    "instagram": ["IGRE02", "IGRE23", "IGRE11", "IGRE30", "IGRE28", "IGRE27", "IGRE24", "IGRE12", "IGRE21"],
    "tiktok": ["TKPO02", "TKPO03", "TKPO06", "TKPO07", "TKPO13", "TKPO14", "TKPO15", "TKPO16"],
    "youtube": ["YTVP02", "YTVP17", "YTVP06", "YTVP08", "YTVP09", "YTVP11", "YTVP12"],
}
NOMBRES = {
    "IGRE02": "fecha", "IGRE23": "vistas", "IGRE11": "alcance", "IGRE30": "salto_3s", "IGRE28": "vistas_3s_pct", "IGRE27": "retencion_pct",
    "IGRE24": "tiempo_medio_s", "IGRE12": "guardados", "IGRE21": "compartidos",
    "TKPO02": "fecha", "TKPO03": "url", "TKPO06": "duracion_s", "TKPO07": "vistas", "TKPO13": "completo_pct", "TKPO14": "tiempo_total_s",
    "TKPO15": "tiempo_medio_s", "TKPO16": "para_ti_pct",
    "YTVP02": "fecha", "YTVP17": "titulo", "YTVP06": "vistas", "YTVP08": "tiempo_medio_s", "YTVP09": "likes", "YTVP11": "comentarios",
    "YTVP12": "compartidos",
}
UMBRAL_MIN = 3          # vídeos mínimos por grupo para sacar conclusiones
CAMBIOS_SEMANA = 2      # reglas nuevas como máximo por semana
EXP_N = 4               # vídeos medidos por brazo para cerrar un experimento
EXP_MEJORA = .10        # mejora mínima para adoptar la variante B

# Catálogo de experimentos (texto Y visual). A = lo que se hace ahora (control); B = la variante. Se prueban en orden.
CATALOGO = [
    dict(id="gancho_tipo", area="gancho", objetivo="salto_3s", desc="Tipo de gancho de la 1.ª frase",
         A="pregunta directa («¿Por qué…?»)", B="situación en 2.ª persona («Llevas media hora parado…») con la pregunta después"),
    dict(id="gancho_formula", area="gancho", objetivo="salto_3s", desc="Fórmula del gancho (catálogo ideas/formulas_gancho.md)",
         A="pregunta directa («¿Por qué…?»)", B="UNA fórmula del catálogo ideas/formulas_gancho.md que no sea la pregunta directa (la que mejor encaje con la idea); apuntar formula_gancho en guion.json"),
    dict(id="ritmo_visual", area="visual", objetivo="retencion", desc="Ritmo de cambios de escena",
         A="una escena nueva cada ~8–10 s", B="una escena nueva cada ~4–5 s (más escenas cortas, mismas piezas)"),
    dict(id="duracion", area="duracion", objetivo="retencion", desc="Duración del vídeo",
         A="60–75 s", B="45–55 s (misma idea, menos detalle)"),
    dict(id="protagonista", area="visual", objetivo="retencion", desc="Quién protagoniza las escenas",
         A="objetos y diagramas", B="un personaje con cara (cara_b) que vive la situación"),
    dict(id="gancho_escrito", area="gancho", objetivo="salto_3s", desc="Texto del gancho escrito (gancho_pantalla)",
         A="la misma pregunta del título", B="una cifra o dato sorprendente («22 COCHES. NINGÚN ACCIDENTE.»)"),
    dict(id="cierre", area="guion", objetivo="valor", desc="Última frase antes de la outro",
         A="dato útil / consejo", B="giro final inesperado que obliga a revisarlo (bucle)"),
]


def leer(p, defecto):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except FileNotFoundError: return defecto
def escribir(p, d):
    Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def ahora(): return datetime.now()
def fecha_pub(s):
    s = str(s); s = re.sub(r"[^0-9]", "", s)[:12]
    return datetime.strptime(s.ljust(12, "0"), "%Y%m%d%H%M")


# ---------------------------------------------------------------------------- registro
def tipo_gancho(frase):
    f = frase.strip().lower()
    if f.startswith("¿") or f.endswith("?"): return "pregunta"
    if re.match(r"^(mira|imagina|fíjate|pon|haz|intenta|prueba|cierra|toca|aguanta)\b", f): return "reto"
    if re.search(r"\b(llevas|estás|te |tu |tú |has )", f): return "situacion"
    if re.search(r"\d", f): return "cifra"
    return "afirmacion"

def tramo(d):
    return "<55s" if d < 55 else "55-70s" if d < 70 else "70-85s" if d < 85 else ">85s"

def estructura(g, pal):
    """Desmonta la ESTRUCTURA del vídeo a partir de su guion y de los tiempos reales de cada palabra (gratis: no mira imágenes)."""
    if not pal: return {}
    lineas = g.get("lineas", []); por_linea = {}
    for p in pal: por_linea.setdefault(p.get("linea", 1), []).append(p)
    cambios = [por_linea[n][0]["s"] for n, l in enumerate(lineas, 1) if l.get("escena") and n in por_linea][1:]
    dur = pal[-1]["e"]; t0 = pal[0]["s"]
    gancho = lineas[0]["texto"] if lineas else ""
    gp = g.get("gancho_pantalla"); gp = gp.get("txt") if isinstance(gp, dict) else gp
    ult = lineas[-1]["texto"].strip() if lineas else ""
    return dict(
        t_primera_palabra=round(t0, 2),
        palabras_3s=sum(1 for p in pal if p["s"] < 3.0),
        palabras_gancho=len(gancho.split()),
        t_primer_cambio=round(cambios[0], 1) if cambios else None,
        n_cambios=len(cambios),
        cambios_por_min=round(60 * len(cambios) / dur, 1) if dur else None,
        palabras_por_s=round(len(pal) / max(.1, dur - t0), 2),
        frase_media=round(len(pal) / max(1, len(lineas)), 1),
        cifra_en_gancho=bool(re.search(r"\d", (gancho or "") + " " + (gp or ""))),
        gancho_escrito_palabras=len(gp.split()) if gp else 0,
        bucle=bool(g.get("bucle")), final_abierto=bool(ult) and ult[-1] not in ".!?",
    )

def registrar(proy, pubs_extra):
    p = RAIZ / "documentales" / proy
    g = leer(p / "guion.json", None)
    if g is None: sys.exit(f"no existe {p}/guion.json")
    pal = leer(p / "palabras.json", [])
    dur = round(pal[-1]["e"], 1) if pal else None
    lineas = g.get("lineas", [])
    esc = [l["escena"]["tipo"] for l in lineas if l.get("escena")]
    vis = g.get("visual", {}) if isinstance(g.get("visual"), dict) else {}
    banco = leer(RAIZ / "ideas" / "banco.json", {})
    idea = next((h for h in reversed(banco.get("hechas", [])) if proy in json.dumps(h, ensure_ascii=False)
                 or g.get("titulo", "#") in json.dumps(h, ensure_ascii=False)), {})
    fic = g.get("idea_ficha") or {}                                # 1-dic: nota, desglose y pilar guardados en el guion
    cal = leer(CAL, {})
    pubs = {x["red"]: x["fecha"] for x in cal.get("publicaciones", []) if x.get("video") == proy}
    for s in pubs_extra:
        red, f = s.split("=", 1); pubs[red] = f
    vids = leer(VIDEOS, {"_doc": "Un registro por vídeo publicado (lo escribe tools/aprendizaje.py).", "videos": []})
    exps = leer(EXPS, estado_exp_inicial())
    asign = exps.get("asignaciones", {}).get(proy)
    estr = estructura(g, pal)
    v = dict(id=proy, titulo=g.get("titulo"), registrado=ahora().strftime("%Y-%m-%d"), duracion_s=dur, estructura=estr,
             tramo=tramo(dur) if dur else None,
             gancho_texto=lineas[0]["texto"] if lineas else "", gancho_tipo=tipo_gancho(lineas[0]["texto"]) if lineas else None,
             gancho_pantalla=g.get("gancho_pantalla"),
             formula_gancho=g.get("formula_gancho"),
             idea=dict(nota=fic.get("nota") or idea.get("nota") or idea.get("puntuacion"), categoria=fic.get("categoria") or idea.get("categoria"),
                       formula=fic.get("formula") or idea.get("formula"), desglose=fic.get("desglose") or idea.get("desglose"),
                       pilar=fic.get("pilar") or idea.get("pilar")),
             visual=dict(kit=vis.get("kit", "kit1"), protagonista=vis.get("protagonista"), estructura=vis.get("estructura"),
                         n_escenas=len(esc), escenas=esc, seg_por_escena=round(dur / max(1, len(esc)), 1) if dur else None),
             experimento=asign, publicaciones=pubs, metricas={}, exito=None, diagnostico=None)
    prev = next((x for x in vids["videos"] if x["id"] == proy), None)
    if prev:                                                       # volver a registrar no borra lo ya medido
        for k in ("metricas", "exito", "diagnostico", "indicadores"):
            if prev.get(k): v[k] = prev[k]
    vids["videos"] = [x for x in vids["videos"] if x["id"] != proy] + [v]
    escribir(VIDEOS, vids)
    print(f"registrado {proy}: {dur} s, gancho {v['gancho_tipo']}, {len(esc)} escenas, publicaciones {pubs or '—'}, experimento {asign or '—'}")


# ---------------------------------------------------------------------------- medir
def pendientes():
    vids = leer(VIDEOS, {"videos": []})["videos"]; hoy = ahora(); falta = []; desde = None
    for v in vids:
        for red, f in v.get("publicaciones", {}).items():
            t = fecha_pub(f); edad = hoy - t; m = v.get("metricas", {}).get(red, {})
            etapa = "7d" if edad >= timedelta(days=7) else "72h" if edad >= timedelta(hours=72) else None
            if etapa and etapa not in m:
                falta.append((v["id"], red, etapa)); desde = min(desde or t, t)
    if not falta:
        print("Nada que medir hoy."); return
    for x in falta: print(f"medir {x[0]} en {x[1]} ({x[2]})")
    f0 = (desde - timedelta(days=1)).strftime("%Y-%m-%dT00:00:00") + TZ; f1 = hoy.strftime("%Y-%m-%dT23:59:59") + TZ
    for red in sorted({x[1] for x in falta}):
        print(f"\n{red}: getAnalyticsDataByMetrics(brandId=\"{BRAND}\", from=\"{f0}\", to=\"{f1}\", metrics={json.dumps(CONSULTAS[red])})")
        print(f"  → guardar la respuesta tal cual en aprendizaje/crudo/{hoy:%Y-%m-%d}-{red}.json y: python3 tools/aprendizaje.py cargar {red} <ese archivo>")

def cargar(red, ruta):
    d = leer(ruta, None)
    if d is None: sys.exit(f"no existe {ruta}")
    filas = d.get("rows", d) if isinstance(d, dict) else d
    cols = [NOMBRES[c] for c in CONSULTAS[red]]
    vids = leer(VIDEOS, {"videos": []}); hoy = ahora(); n = 0
    # 1-dic: casar cada fila con la publicación MÁS CERCANA de TODO el calendario (vídeos Y anuncios). Antes valía cualquier vídeo a ±2,5 h
    # y los anuncios de las 21:30 se habrían mezclado con el vídeo de las 19:30. Las horas de Metricool vienen en hora de Madrid (29-nov).
    todas = [(x.get("video"), x.get("fecha")) for x in leer(CAL, {}).get("publicaciones", []) if x.get("red") == red and x.get("fecha")
             and x.get("estado") != "cancelado"]
    cancel = {(x.get("video"), x.get("fecha")) for x in leer(CAL, {}).get("publicaciones", []) if x.get("red") == red and x.get("estado") == "cancelado"}
    for v in vids["videos"]:
        f = v.get("publicaciones", {}).get(red)
        if f and (v["id"], f) not in todas and (v["id"], f) not in cancel: todas.append((v["id"], f))
    for fila in filas:
        r = dict(zip(cols, fila))
        try: t = fecha_pub(r["fecha"])
        except Exception: continue
        dist = sorted((abs((fecha_pub(f) - t).total_seconds()) / 60, vid) for vid, f in todas)
        cerca = [x for x in dist if x[0] <= 20]
        if not cerca:                                  # sin nada a ±20 min: solo si hay UN único candidato a ±2,5 h
            amplio = [x for x in dist if x[0] <= 150]
            cerca = amplio if len(amplio) == 1 else []
        if not cerca: continue
        if len(cerca) > 1 and cerca[0][0] == cerca[1][0]:
            print(f"  aviso: fila {r['fecha']} empata entre {cerca[0][1]} y {cerca[1][1]}: no se carga"); continue
        elegido = cerca[0][1]
        for v in vids["videos"]:
            f = v.get("publicaciones", {}).get(red)
            if v["id"] != elegido or not f: continue
            edad = hoy - fecha_pub(f)
            etapa = "7d" if edad >= timedelta(days=7) else "72h" if edad >= timedelta(hours=72) else "fresco"
            met = {k: (num(x) if k not in ("fecha", "url", "titulo") else x) for k, x in r.items()}
            met["medido"] = hoy.strftime("%Y-%m-%d %H:%M")
            v.setdefault("metricas", {}).setdefault(red, {})[etapa] = met; n += 1
    escribir(VIDEOS, vids)
    print(f"{red}: {len(filas)} filas, {n} casadas con vídeos registrados")


# ---------------------------------------------------------------------------- diagnosticar
def indicadores(v):
    """Indicadores por vídeo con la medida más madura de cada red (7d si existe, si no 72h)."""
    out = {}; dur = v.get("duracion_s") or None
    def mad(red):
        m = v.get("metricas", {}).get(red, {}); return m.get("7d") or m.get("72h")
    ig, tk, yt = mad("instagram"), mad("tiktok"), mad("youtube")
    vistas = [x.get("vistas") for x in (ig, tk, yt) if x and x.get("vistas") is not None]
    if vistas: out["vistas"] = sum(vistas)
    if ig and ig.get("salto_3s") is not None: out["salto_3s"] = ig["salto_3s"]
    rets = []
    for x in (ig, tk, yt):
        if x and dur and x.get("tiempo_medio_s"): rets.append(min(1.5, x["tiempo_medio_s"] / dur))
    if ig and ig.get("retencion_pct"): rets.append(ig["retencion_pct"] / 100)
    if rets: out["retencion"] = sum(rets) / len(rets)
    if tk and tk.get("completo_pct") is not None: out["completo"] = tk["completo_pct"]
    acc = sum((x or {}).get("compartidos") or 0 for x in (ig, tk, yt)) + ((ig or {}).get("guardados") or 0)
    if vistas and sum(vistas) > 0: out["valor"] = 1000 * acc / sum(vistas)
    return out

def mediana(xs):
    xs = [x for x in xs if x is not None]; return st.median(xs) if xs else None

def diagnosticar(silencio=False):
    vids = leer(VIDEOS, {"videos": []}); V = [v for v in vids["videos"] if v.get("metricas")]
    ind = {v["id"]: indicadores(v) for v in V}
    med = {k: mediana([i.get(k) for i in ind.values()]) for k in ("vistas", "salto_3s", "retencion", "completo", "valor")}
    base = len([i for i in ind.values() if i.get("vistas")]) >= UMBRAL_MIN
    ABS = dict(salto_3s=40.0, retencion=.45, completo=15.0, valor=8.0)     # referencias fijas mientras haya < 3 vídeos medidos
    for v in V:
        i = ind[v["id"]]; partes = []; motivo = []
        ref = lambda k: (med[k] if base and med[k] else ABS.get(k))
        if i.get("vistas") and base and med["vistas"]: partes.append(i["vistas"] / med["vistas"])
        if i.get("retencion") and ref("retencion"): partes.append(i["retencion"] / ref("retencion"))
        if i.get("completo") and ref("completo"): partes.append(i["completo"] / ref("completo"))
        if i.get("valor") is not None and ref("valor"): partes.append(max(.2, i["valor"] / ref("valor")))
        if i.get("salto_3s") and ref("salto_3s"): partes.append(ref("salto_3s") / i["salto_3s"])
        v["exito"] = round(max(.2, min(3, sum(partes) / len(partes))), 2) if partes else None
        if i.get("salto_3s") and i["salto_3s"] > ref("salto_3s") * 1.15: motivo.append(f"GANCHO: el {i['salto_3s']:.0f} % salta en los 3 primeros segundos")
        if i.get("retencion") and i["retencion"] < ref("retencion") * .85: motivo.append(f"MEDIO: solo ve el {100 * i['retencion']:.0f} % del vídeo de media")
        if i.get("completo") is not None and i["completo"] < ref("completo") * .85: motivo.append(f"FINAL: solo el {i['completo']:.0f} % lo ve entero en TikTok")
        if base and i.get("vistas") and med["vistas"] and i["vistas"] < .6 * med["vistas"] and not motivo:
            motivo.append("ALCANCE/TEMA: gancho y retención normales pero el algoritmo no lo movió (tema o momento)")
        if i.get("valor") is not None and i["valor"] < ref("valor") * .7: motivo.append(f"VALOR: {i['valor']:.1f} guardados+compartidos por 1.000 vistas")
        v["indicadores"] = {k: round(x, 3) for k, x in i.items()}
        v["diagnostico"] = motivo or (["BIEN: por encima de la referencia en todo lo medido"] if partes else ["sin datos suficientes"])
    escribir(VIDEOS, vids)
    multiplicadores(V)
    calibrar(V)
    revisar_experimento(V)
    if not silencio:
        for v in V: print(f"{v['id']}: éxito {v['exito']} · " + " | ".join(v["diagnostico"]))
        if not V: print("Aún no hay vídeos medidos.")

def _cubo(x, cortes, resto):
    if x is None: return None
    for lim, nom in cortes:
        if x < lim: return nom
    return resto

def multiplicadores(V):
    a = leer(APR_IDEAS, {})
    grupos = dict(por_categoria=lambda v: (v.get("idea") or {}).get("categoria"), por_formula=lambda v: (v.get("idea") or {}).get("formula"),
                  por_pilar=lambda v: (v.get("idea") or {}).get("pilar"),
                  por_gancho=lambda v: v.get("gancho_tipo"), duracion=lambda v: v.get("tramo"),
                  por_protagonista=lambda v: (v.get("visual") or {}).get("protagonista"),
                  por_ritmo=lambda v: None if not (v.get("visual") or {}).get("seg_por_escena") else
                  ("rapido<6s" if v["visual"]["seg_por_escena"] < 6 else "medio6-10s" if v["visual"]["seg_por_escena"] < 10 else "lento>10s"),
                  por_kit=lambda v: (v.get("visual") or {}).get("kit"),
                  por_primer_corte=lambda v: _cubo((v.get("estructura") or {}).get("t_primer_cambio"), [(2.5, "corte<2,5s"), (5, "corte2,5-5s")], "corte>5s"),
                  por_ritmo_cortes=lambda v: _cubo((v.get("estructura") or {}).get("cambios_por_min"), [(6, "<6cortes/min"), (10, "6-10cortes/min")], ">10cortes/min"),
                  por_velocidad_voz=lambda v: _cubo((v.get("estructura") or {}).get("palabras_por_s"), [(2.6, "voz<2,6pal/s"), (3.2, "voz2,6-3,2pal/s")], "voz>3,2pal/s"),
                  por_palabras_3s=lambda v: _cubo((v.get("estructura") or {}).get("palabras_3s"), [(6, "<6pal_en_3s"), (9, "6-8pal_en_3s")], "≥9pal_en_3s"),
                  por_cifra_gancho=lambda v: None if not v.get("estructura") else ("gancho_con_cifra" if v["estructura"].get("cifra_en_gancho") else "gancho_sin_cifra"))
    for campo, clave in grupos.items():
        res = {}
        for v in V:
            k = clave(v)
            if k and v.get("exito") is not None: res.setdefault(str(k), []).append(v["exito"])
        a[campo] = {k: dict(n=len(x), exito_medio=round(sum(x) / len(x), 2),
                            multiplicador=round(max(.6, min(1.5, sum(x) / len(x))), 2) if len(x) >= UMBRAL_MIN else 1.0) for k, x in res.items()}
    saltos = {}
    for v in V:
        s = (v.get("indicadores") or {}).get("salto_3s")
        if s is not None and v.get("gancho_tipo"): saltos.setdefault(v["gancho_tipo"], []).append(s)
    a["salto_3s_por_gancho"] = {k: dict(n=len(x), salto_medio=round(sum(x) / len(x), 1)) for k, x in saltos.items()}
    a["actualizado"] = ahora().strftime("%Y-%m-%d")
    escribir(APR_IDEAS, a)

def spearman(x, y):
    def rk(z):
        o = sorted(range(len(z)), key=lambda i: z[i]); r = [0] * len(z)
        for p, i in enumerate(o): r[i] = p
        return r
    rx, ry = rk(x), rk(y); n = len(x)
    return 1 - 6 * sum((a - b) ** 2 for a, b in zip(rx, ry)) / (n * (n * n - 1)) if n > 2 else None

def calibrar(V):
    """Nota prevista por /ideas frente al éxito real. Con ≥ 6 pares: correlación; con desglose por criterio, ajuste de pesos ±10 %/semana."""
    a = leer(APR_IDEAS, {})
    pares = [(v["idea"]["nota"], v["exito"], v["idea"].get("desglose")) for v in V
             if (v.get("idea") or {}).get("nota") is not None and v.get("exito") is not None]
    cal = dict(n=len(pares), actualizado=ahora().strftime("%Y-%m-%d"))
    if len(pares) >= 6:
        cal["rho_nota_exito"] = round(spearman([p[0] for p in pares], [p[1] for p in pares]), 2)
        con = [p for p in pares if isinstance(p[2], dict)]
        if len(con) >= 6:
            crit = sorted({k for p in con for k in p[2]}); cor = {}
            for k in crit:
                xs = [(p[2].get(k), p[1]) for p in con if num(p[2].get(k)) is not None]
                if len(xs) >= 6: cor[k] = round(spearman([float(x[0]) for x in xs], [x[1] for x in xs]), 2)
            cal["correlacion_por_criterio"] = cor
            pesos = a.get("pesos_rubrica", {}); ult = a.get("pesos_rubrica_fecha")
            if cor and (not ult or ahora() - datetime.strptime(ult, "%Y-%m-%d") >= timedelta(days=7)):
                mejor, peor = max(cor, key=cor.get), min(cor, key=cor.get)
                pesos[mejor] = round(min(1.5, pesos.get(mejor, 1.0) * 1.10), 2)
                if peor != mejor: pesos[peor] = round(max(.6, pesos.get(peor, 1.0) * .90), 2)
                a["pesos_rubrica"] = pesos; a["pesos_rubrica_fecha"] = ahora().strftime("%Y-%m-%d")
    a["calibracion"] = cal; escribir(APR_IDEAS, a)


# ---------------------------------------------------------------------------- experimentos
def estado_exp_inicial():
    return {"_doc": "1 de cada 2 vídeos prueba UNA variable (B); el otro es el control (A = lo de siempre). Lo gestiona tools/aprendizaje.py.",
            "catalogo": CATALOGO, "activo": 0, "contador": 0, "asignaciones": {}, "cerrados": []}

# Lo ÚNICO que un experimento puede tocar (decisión del usuario, 29-nov). Nunca: voz, estética/kit, estilo de la portada, bucle, frase de
# compartir, texto de publicación y hashtags, horarios, primer comentario.
AREAS_PERMITIDAS = {"gancho", "ritmo_visual", "duracion", "escena", "gancho_escrito", "cierre", "guion"}
OBJETIVOS = {"salto_3s", "retencion", "completo", "valor", "vistas"}
DIAS_AVISO = 5     # un experimento propuesto espera ≥ 5 días (se anuncia en el informe del lunes) antes de empezar; el usuario puede vetarlo

def proponer(campos):
    """El sistema propone un experimento NUEVO (lo escribe Claude el lunes, inspirado en las fichas de competidores y en lo aprendido)."""
    e = leer(EXPS, estado_exp_inicial())
    x = dict(campos); faltan = [k for k in ("id", "area", "desc", "A", "B", "objetivo") if not x.get(k)]
    if faltan: sys.exit(f"faltan campos: {faltan}")
    if x["area"] not in AREAS_PERMITIDAS: sys.exit(f"área NO permitida «{x['area']}» (permitidas: {sorted(AREAS_PERMITIDAS)})")
    if x["objetivo"] not in OBJETIVOS: sys.exit(f"objetivo no válido (válidos: {sorted(OBJETIVOS)})")
    if any(c["id"] == x["id"] for c in e["catalogo"] + e.setdefault("propuestos", [])): sys.exit("ya existe un experimento con ese id")
    x.update(propuesto=ahora().strftime("%Y-%m-%d"), estado="anunciado")
    e["propuestos"].append(x); escribir(EXPS, e)
    print(f"propuesto «{x['id']}»: empezará a partir del {(ahora() + timedelta(days=DIAS_AVISO)):%d-%m} si el usuario no lo veta. "
          f"Anunciarlo en el informe/mensaje del lunes: «la semana que viene probaré: {x['desc']} ({x['B']} frente a {x['A']})».")

def vetar(id_):
    e = leer(EXPS, estado_exp_inicial()); n = 0
    for x in e.get("propuestos", []) + e["catalogo"][e["activo"]:]:
        if x["id"] == id_: x["estado"] = "vetado"; n += 1
    escribir(EXPS, e); print(f"vetado «{id_}»" if n else f"no hay ningún experimento pendiente «{id_}»")

def _promover(e):
    """Pasa al catálogo los propuestos que ya cumplieron el plazo de aviso sin veto; quita del catálogo pendiente los vetados."""
    hoy = ahora()
    for x in list(e.get("propuestos", [])):
        if x.get("estado") == "vetado": continue
        if hoy - datetime.strptime(x["propuesto"], "%Y-%m-%d") >= timedelta(days=DIAS_AVISO):
            x["estado"] = "en_catalogo"; e["catalogo"].append({k: x[k] for k in ("id", "area", "objetivo", "desc", "A", "B")})
            e["propuestos"].remove(x)
    while e["activo"] < len(e["catalogo"]) and e["catalogo"][e["activo"]].get("estado") == "vetado":
        e["activo"] += 1

def experimento(proy=None):
    e = leer(EXPS, estado_exp_inicial()); _promover(e); escribir(EXPS, e)
    if e["activo"] >= len(e["catalogo"]):
        print("Sin experimento activo: vídeo normal (control). " + ("Hay uno anunciado esperando su plazo." if e.get("propuestos") else
              "PROPONER UNO NUEVO el lunes: python3 tools/aprendizaje.py proponer id=… area=… desc=… A=… B=… objetivo=…")); return
    x = e["catalogo"][e["activo"]]; brazo = "B" if e["contador"] % 2 == 1 else "A"
    print(f"PRÓXIMO VÍDEO → experimento «{x['id']}» ({x['desc']}), brazo {brazo}: {x[brazo]}")
    print(f"  (A = control: {x['A']} · B = variante: {x['B']} · se mide por: {x['objetivo']})")
    if proy:
        e["asignaciones"][proy] = dict(id=x["id"], brazo=brazo, valor=x[brazo]); e["contador"] += 1; escribir(EXPS, e)
        print(f"  asignado a {proy}")

def revisar_experimento(V):
    e = leer(EXPS, estado_exp_inicial())
    if e["activo"] >= len(e["catalogo"]): return
    x = e["catalogo"][e["activo"]]; obj = x["objetivo"]
    val = lambda v: (v.get("indicadores") or {}).get(obj if obj != "valor" else "valor")
    brazos = {"A": [], "B": []}
    for v in V:
        a = v.get("experimento") or {}
        if a.get("id") == x["id"] and val(v) is not None: brazos[a["brazo"]].append(val(v))
    x["medidos"] = {k: len(b) for k, b in brazos.items()}
    if min(len(b) for b in brazos.values()) >= EXP_N:
        ma, mb = st.mean(brazos["A"]), st.mean(brazos["B"])
        mejora = (ma - mb) / ma if obj == "salto_3s" else (mb - ma) / ma
        gana = "B" if mejora >= EXP_MEJORA else "A"
        e["cerrados"].append(dict(id=x["id"], fecha=ahora().strftime("%Y-%m-%d"), A=round(ma, 3), B=round(mb, 3),
                                  mejora_B=round(mejora, 3), gana=gana, adoptar=x[gana]))
        e["activo"] += 1; e["contador"] = 0
    escribir(EXPS, e)


# ---------------------------------------------------------------------------- informe semanal y reglas
def informe(forzar=False):
    hoy = ahora()
    if hoy.weekday() != 0 and not forzar:
        print("Hoy no es lunes: sin informe (usa --forzar)."); return
    diagnosticar(silencio=True)
    vids = leer(VIDEOS, {"videos": []})["videos"]; a = leer(APR_IDEAS, {}); e = leer(EXPS, estado_exp_inicial())
    reg = leer(REGLAS, {"_doc": "Reglas aprendidas (las aplican /ideas, el guion y la producción). Máx. 2 nuevas por semana.", "reglas": []})
    semana = [v for v in vids if v.get("exito") is not None]
    aprend, cambios = [], []
    for campo, nombre in (("por_pilar", "pilar"), ("por_gancho", "tipo de gancho"), ("duracion", "duración"), ("por_categoria", "categoría"),
                          ("por_protagonista", "protagonista (visual)"), ("por_ritmo", "ritmo de escenas (visual)"), ("por_formula", "fórmula"),
                          ("por_primer_corte", "primer cambio de escena"), ("por_ritmo_cortes", "cortes por minuto"),
                          ("por_velocidad_voz", "velocidad de la voz"), ("por_palabras_3s", "palabras en los 3 primeros segundos"),
                          ("por_cifra_gancho", "cifra en el gancho")):
        g = {k: x for k, x in (a.get(campo) or {}).items() if x["n"] >= UMBRAL_MIN}
        if len(g) >= 2:
            mej, peo = max(g, key=lambda k: g[k]["exito_medio"]), min(g, key=lambda k: g[k]["exito_medio"])
            dif = g[mej]["exito_medio"] / max(.01, g[peo]["exito_medio"]) - 1
            if mej == peo or dif < .05: continue                          # empate: nada que aprender
            aprend.append(f"{nombre}: «{mej}» rinde un {100 * dif:.0f} % más que «{peo}» (n={g[mej]['n']}/{g[peo]['n']})")
            if dif >= .15 and len(cambios) < CAMBIOS_SEMANA:
                texto = f"Preferir {nombre} «{mej}» frente a «{peo}»"
                if not any(r["regla"] == texto for r in reg["reglas"]):
                    cambios.append(texto); reg["reglas"].append(dict(fecha=hoy.strftime("%Y-%m-%d"), area=campo, regla=texto,
                                                                     evidencia=f"éxito {g[mej]['exito_medio']} vs {g[peo]['exito_medio']}"))
    for c in e.get("cerrados", []):
        if c["fecha"] >= (hoy - timedelta(days=7)).strftime("%Y-%m-%d") and len(cambios) < CAMBIOS_SEMANA:
            texto = f"Experimento {c['id']}: adoptar «{c['adoptar']}»"; cambios.append(texto)
            reg["reglas"].append(dict(fecha=hoy.strftime("%Y-%m-%d"), area="experimento", regla=texto, evidencia=f"mejora B {c['mejora_B']}"))
    cal = a.get("calibracion", {})
    if cal.get("rho_nota_exito") is not None:
        aprend.append(f"el generador de ideas acierta con ρ={cal['rho_nota_exito']} (n={cal['n']}); pesos de la rúbrica: {a.get('pesos_rubrica', {}) or 'sin cambios'}")
    rc = (cal.get("correlacion_por_criterio") or {}).get("cena")      # 1-dic: ¿el criterio «Cena» predice el éxito real?
    if rc is not None:
        aprend.append(f"criterio «Cena»: ρ={rc} con el éxito real " + ("→ predice bien, se mantiene ×3" if rc >= .3 else
                      "→ predice poco: la calibración semanal le baja el peso" if rc < .1 else "→ señal débil, seguir midiendo"))
    elif hoy >= datetime(2026, 12, 28):
        aprend.append("REVISIÓN «Cena» (prevista para el 28-dic): aún no hay ≥ 6 vídeos medidos con `desglose`; revisar que /ideas guarda `idea_ficha` en cada guion")
    act = e["catalogo"][e["activo"]] if e["activo"] < len(e["catalogo"]) else None
    pendientes = len(e["catalogo"]) - e["activo"] + len(e.get("propuestos", []))
    if pendientes <= 1:
        aprend.append("QUEDA ≤ 1 EXPERIMENTO: proponer uno nuevo hoy con `tools/aprendizaje.py proponer` (inspirado en las fichas de competidores y en lo aprendido; solo áreas permitidas) y anunciarlo en el mensaje")
    for x in e.get("propuestos", []):
        if x.get("estado") == "anunciado": aprend.append(f"ANUNCIO: la semana que viene probaré «{x['desc']}»: {x['B']} frente a {x['A']} (si no te gusta, di «veta {x['id']}»)")
    probamos = f"«{act['id']}»: {act['B']} frente a {act['A']} (medido por {act['objetivo']}; llevamos {act.get('medidos', {})})" if act else "nada (catálogo agotado)"
    peores = sorted(semana, key=lambda v: v["exito"])[:2]
    md = [f"# Informe semanal de aprendizaje — {hoy:%Y-%m-%d}", "",
          f"Vídeos medidos en total: {len(semana)} · mínimo por grupo para concluir: {UMBRAL_MIN} · cambios máx./semana: {CAMBIOS_SEMANA}", "",
          "## Aprendimos", *([f"- {x}" for x in aprend] or ["- Aún pocos datos: hacen falta ≥ 3 vídeos medidos por grupo."]), "",
          "## Dónde fallan los peores", *[f"- {v['titulo']} (éxito {v['exito']}): {'; '.join(v['diagnostico'])}" for v in peores], "",
          "## Cambiamos", *([f"- {x}" for x in cambios] or ["- Nada esta semana (sin evidencia suficiente)."]), "",
          "## Probamos esta semana", f"- {probamos}", ""]
    out = RAIZ / "docs" / "aprendizaje" / f"semana-{hoy:%Y-%m-%d}.md"; out.parent.mkdir(parents=True, exist_ok=True); out.write_text("\n".join(md), encoding="utf-8")
    escribir(REGLAS, reg)
    a = leer(APR_IDEAS, {}); a.setdefault("historial_semanal", []).append(dict(fecha=hoy.strftime("%Y-%m-%d"), aprendimos=aprend, cambiamos=cambios, probamos=probamos))
    a["conclusiones"] = (aprend + a.get("conclusiones", []))[:8]; escribir(APR_IDEAS, a)
    print(f"aprendimos {len(aprend)} · cambiamos {len(cambios)} · probamos {act['id'] if act else '—'} → {out.relative_to(RAIZ)}")

def resumen():
    vids = leer(VIDEOS, {"videos": []})["videos"]; e = leer(EXPS, estado_exp_inicial()); reg = leer(REGLAS, {"reglas": []})
    med = [v for v in vids if v.get("exito") is not None]
    act = e["catalogo"][e["activo"]]["id"] if e["activo"] < len(e["catalogo"]) else "—"
    print(f"Aprendizaje: {len(vids)} vídeos registrados, {len(med)} medidos · experimento activo «{act}» ({e['contador']} asignados) · "
          f"{len(reg['reglas'])} reglas aprendidas")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    c = a[0]
    if c == "registrar": registrar(a[1], [x for x in a[2:] if "=" in x and not x.startswith("--")])
    elif c == "pendientes": pendientes()
    elif c == "cargar": cargar(a[1], a[2])
    elif c == "diagnosticar": diagnosticar()
    elif c == "experimento": experimento(a[1] if len(a) > 1 else None)
    elif c == "informe": informe("--forzar" in a)
    elif c == "resumen": resumen()
    elif c == "proponer": proponer(dict(x.split("=", 1) for x in a[1:] if "=" in x))
    elif c == "vetar": vetar(a[1])
    else: print(__doc__); sys.exit(1)
