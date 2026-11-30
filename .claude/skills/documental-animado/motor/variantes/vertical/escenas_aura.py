"""Escenas del reel de prueba para AURA ESPAI (centro de ioga y terapias, Andorra la Vella), 30-nov-2026. Vídeo de CLIENTE, no del canal.

Estética de su marca (auraespai.com): fondo arena #EDE9E3, verde azulado del logo #09635C / #4F6B66, marrón de sus textos #4D3F3F,
y el sol amarillo y el mar azul del mural de su sala. Logo real: `logo` = ruta al PNG (relativa al proyecto).

respira   círculo que respira sobre arena. modo "gancho": en el fotograma 0 está en calma; avisos del móvil (avisos [txt]) caen y se
          amontonan hasta calma_word, donde salen volando y el círculo respira. modo "cierre": respira y acaba exactamente como el 0 (bucle).
          rotulo_word / rotulo_txt: rótulo dentro del círculo («RESPIRA»).
valle     Pirineo en capas con el sol del mural; pin_word = cae el pin «ANDORRA LA VELLA»; puerta_word = tarjeta con la dirección.
clases    figura que cambia de postura en cada palabra: items [{word, txt, pose}] (pose: loto, arbol, pinza, aereo, plancha) y
          píldoras con el nombre de cada clase.
horario   arco del sol de 07:00 a 21:00: manana_word (sale el sol), noche_word (se pone y sale la luna). etiqueta abajo.
terapias  tres medallones: items [{word, txt, ico}] (ico: reiki, cuenco, piedras).
marca     logo real + lema en dos líneas (l1_word/l1_txt, l2_word/l2_txt) + pie (pie_txt).
"""
import math

import numpy as np
import skia

ARENA, ARENA2, VERDE, VERDE2, MARRON, SOL, MAR = "#EDE9E3", "#DCD2C4", "#09635C", "#4F6B66", "#4D3F3F", "#F2B41E", "#2550B8"

POSES = {   # articulaciones respecto al suelo de la esterilla (y hacia arriba negativa)
    "loto":    dict(head=(0, -255), neck=(0, -195), hip=(0, -45), kl=(-115, -22), kr=(115, -22), fl=(35, -12), fr=(-35, -12),
                    el=(-85, -115), er=(85, -115), hl=(-110, -40), hr=(110, -40)),
    "arbol":   dict(head=(0, -455), neck=(0, -395), hip=(0, -235), kl=(-4, -118), kr=(95, -165), fl=(0, 0), fr=(14, -148),
                    el=(-105, -470), er=(105, -470), hl=(-22, -560), hr=(22, -560)),
    "pinza":   dict(head=(150, -95), neck=(95, -112), hip=(-70, -42), kl=(40, -28), kr=(40, -28), fl=(165, -14), fr=(165, -14),
                    el=(135, -62), er=(135, -62), hl=(190, -24), hr=(190, -24)),
    "aereo":   dict(head=(0, -175), neck=(0, -235), hip=(0, -390), kl=(-62, -470), kr=(62, -470), fl=(-118, -560), fr=(118, -560),
                    el=(-52, -185), er=(52, -185), hl=(-64, -112), hr=(64, -112)),
    "plancha": dict(head=(-205, -128), neck=(-150, -112), hip=(10, -82), kl=(90, -46), kr=(95, -46), fl=(170, -6), fr=(178, -6),
                    el=(-150, -40), er=(-140, -40), hl=(-112, -8), hr=(-100, -8)),
}
HUESOS = [("neck", "hip"), ("hip", "kl"), ("kl", "fl"), ("hip", "kr"), ("kr", "fr"), ("neck", "el"), ("el", "hl"), ("neck", "er"), ("er", "hr")]


def instalar(V, G):
    TI, texto, ancho, fuente, color, relleno, trazo, rrc = (G[k] for k in ("TI", "texto", "ancho", "fuente", "color", "relleno", "trazo", "rrc"))
    resorte, aparece, CX, W = G["resorte"], G["aparece"], G["CX"], G["W"]
    SUP = G["SUP"]
    SUP.setdefault("arena", dict(a="#F4F0EA", b="#E3D9CC", txt="#4D3F3F", sub="#6A5151", acc="#09635C", tierra="#E3D9CC", borde="#B9AD9C", grid=False))
    SUP.setdefault("valle", dict(a="#F6EBD8", b="#E9DCC6", txt="#4D3F3F", sub="#6A5151", acc="#09635C", tierra="#E3D9CC", borde="#B9AD9C", grid=False))
    FNT, IMG = {}, {}

    def F(peso, px):
        k = (peso, px)
        if k not in FNT: FNT[k] = fuente("Inter", peso, px)
        return FNT[k]

    def tw(self, e, s, k): return self.ta(s[k], e) if s.get(k) else 1e9
    def io(u): u = TI.clamp(u); return u * u * (3 - 2 * u)
    def lin(y0, y1, cols): return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [color(x) for x in cols]))
    def blur(col, a, s): return skia.Paint(AntiAlias=True, Color=color(col, a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s))
    def fondo(c, a="#F4F0EA", b="#E3D9CC"): c.drawRect(skia.Rect(-80, -80, W + 80, 2000), lin(0, 1300, [a, b]))

    def img(self, rel):
        if rel not in IMG:
            from pathlib import Path
            p = self.proy / rel
            IMG[rel] = skia.Image.open(str(p)) if p.exists() else None
        return IMG[rel]

    def pastilla(c, txt, x, y, a, fondo_=VERDE, col="#FFFFFF", px=36):
        f = F(800, px); w = ancho(txt, f) + 56
        c.drawRRect(rrc(x, y, w, px * 1.9, px * .95), relleno(fondo_, a)); texto(c, txt, x, y, f, col, alfa=a, tracking=.03)

    # ---------------------------------------------------------------- 1 · respira (gancho / cierre)
    def circulo(c, t, k, a=1.0, cy=640):
        r = 190 * (1 + .14 * k)
        for i in range(4, 0, -1):
            c.drawCircle(CX, cy, r + 46 * i * (1 + .2 * k), relleno(VERDE2, .05 * a))
        c.drawCircle(CX, cy, r + 28, blur(SOL, .25 * a, 40))
        c.drawCircle(CX, cy, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((CX - 50, cy - 60), r * 1.3, [color("#FBE7B0"), color(SOL)]), Alphaf=a))

    def aviso(c, txt, x, y, rot, a):
        c.save(); c.translate(x, y); c.rotate(rot)
        f = F(700, 30); w = max(360, ancho(txt, f) + 120)
        c.drawRRect(rrc(4, 10, w, 92, 22), blur("#000000", .18 * a, 14))
        c.drawRRect(rrc(0, 0, w, 92, 22), relleno("#FFFFFF", .97 * a))
        c.drawCircle(-w / 2 + 44, 0, 20, relleno("#E0584B", a)); texto(c, "!", -w / 2 + 44, 0, F(900, 26), "#FFFFFF", alfa=a)
        texto(c, txt, -w / 2 + 80, 0, f, "#2A2526", alinear="i", alfa=a)
        c.restore()

    def e_respira(self, c, e, t, S):
        s = e["spec"]; fondo(c); modo = s.get("modo"); tc = tw(self, e, s, "calma_word")
        fin = self.fin_s
        if modo == "cierre":
            ua = 1 - io((t - (fin - .7)) / .7)                                   # la respiración se apaga: último cuadro = fotograma 0
            k = ua * .5 * (1 - math.cos((t - e["t0"]) * 2 * math.pi / 3.2))
        else:
            k = .5 * (1 - math.cos(max(0, t - tc) * 2 * math.pi / 3.2)) if t > tc else 0
        circulo(c, t, k)
        tr = tw(self, e, s, "rotulo_word")
        if s.get("rotulo_txt") and t > tr:
            ur = aparece(t - tr, .3) * (1 - io((t - (fin - .7)) / .5) if modo == "cierre" else 1)
            texto(c, s["rotulo_txt"], CX, 640, F(900, 58), MARRON, alfa=ur, tracking=.12)
        if modo == "gancho":
            av = s.get("avisos", []); n = len(av)
            for i, txt in enumerate(av):
                ti = .25 + i * max(.12, (tc - .5) / max(1, n))
                if t < ti: continue
                rng = np.random.default_rng(11 + i)
                x0, y0, rot = CX + (rng.random() - .5) * 360, 420 + (i % 6) * 125 + rng.random() * 30, (rng.random() - .5) * 16
                u = resorte(t - ti, 10, 12); y = y0 - 300 * (1 - u)
                if t > tc:                                                       # salen volando al llegar la calma
                    uv = io((t - tc - .02 * i) / .45); x0 += (x0 - CX) * 3 * uv; y -= 500 * uv; a = 1 - uv
                else:
                    a = 1
                    x0 += 6 * math.sin(t * 30 + i) * TI.clamp((t - ti) / .2) * (1 if t > tc - .6 else 0)   # vibran antes de irse
                if a > .01: aviso(c, txt, x0, y, rot, a)

    # ---------------------------------------------------------------- 2 · valle (Pirineo + pin)
    def e_valle(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; fondo(c, "#F7EEDD", "#EADCC5")
        tp, td = tw(self, e, s, "pin_word"), tw(self, e, s, "puerta_word")
        sy = 560 - 60 * io(dt0 / 3)
        c.drawCircle(CX + 190, sy, 120, blur(SOL, .35, 60)); c.drawCircle(CX + 190, sy, 92, relleno(SOL))
        capas = [("#B7C8C3", 800, 1.0), ("#8FA9A3", 880, .8), ("#6F8F88", 960, .6), ("#4F6B66", 1050, .45)]
        for k, (col, base, par) in enumerate(capas):
            p = skia.Path(); p.moveTo(-60, 1185); xs = np.linspace(-60, W + 60, 9)
            rng = np.random.default_rng(5 + k)
            for i, x in enumerate(xs):
                h = base - (40 + 150 * rng.random()) + 8 * math.sin(dt0 * .5 * par + i)
                if i == 0: p.lineTo(x, h)
                else: p.quadTo(x - 60, h - 70 * rng.random(), x, h)
            p.lineTo(W + 60, 1185); p.close(); c.drawPath(p, relleno(col))
        # río (el Valira) como cinta azul del mural
        p = skia.Path(); p.moveTo(CX - 420, 1180); p.cubicTo(CX - 100, 1120, CX + 160, 1080, CX + 40, 1010)
        c.drawPath(p, trazo(MAR, 22, .55))
        if t > tp:
            u = resorte(t - tp, 9, 11); py = 780 - 380 * (1 - u)
            c.drawOval(skia.Rect(CX - 40, 800, CX + 40, 820), relleno("#000000", .2 * TI.clamp((t - tp) / .3)))
            pa = skia.Path(); pa.addCircle(CX, py - 70, 52); c.drawPath(pa, relleno("#C8553D"))
            c.drawPath(skia.Path.Polygon([(CX - 45, py - 48), (CX + 45, py - 48), (CX, py + 12)], True), relleno("#C8553D"))
            c.drawCircle(CX, py - 70, 18, relleno(ARENA))
            ua = aparece(t - tp - .25, .25); pastilla(c, "ANDORRA LA VELLA", CX, 400, ua, VERDE)
        if t > td:
            u = resorte(t - td, 9, 12); y = 1110 + 200 * (1 - u)
            c.drawRRect(rrc(CX, y + 8, 720, 150, 30), blur("#000000", .2, 18))
            c.drawRRect(rrc(CX, y, 720, 150, 30), relleno("#FFFFFF", .96))
            texto(c, "AURA ESPAI", CX, y - 28, F(900, 44), VERDE, tracking=.18)
            texto(c, "C/ Na Maria Pla, 10 · Andorra la Vella", CX, y + 30, F(600, 30), MARRON)

    # ---------------------------------------------------------------- 3 · clases (figura que cambia de postura)
    def figura(c, pose_a, pose_b, u, x0, y0, sc, a=1.0):
        P = {k: (pose_a[k][0] + (pose_b[k][0] - pose_a[k][0]) * u, pose_a[k][1] + (pose_b[k][1] - pose_a[k][1]) * u) for k in pose_a}
        pt = lambda k: (x0 + P[k][0] * sc, y0 + P[k][1] * sc)
        for a_, b_ in HUESOS:
            c.drawLine(*pt(a_), *pt(b_), trazo(VERDE, 34 * sc, a))
        hx, hy = pt("head"); c.drawCircle(hx, hy, 40 * sc, relleno(VERDE, a))
        c.drawCircle(hx + 6 * sc, hy - 38 * sc, 16 * sc, relleno(VERDE, a))                    # moño

    def e_clases(self, c, e, t, S):
        s = e["spec"]; fondo(c); it = s.get("items", [])
        ts = [self.ta(q["word"], e) for q in it]
        act = max([i for i, x in enumerate(ts) if t >= x - .15] or [0])
        prev = max(0, act - 1); u = io((t - ts[act] + .15) / .4) if act > 0 else 1
        pa, pb = POSES[it[prev]["pose"]], POSES[it[act]["pose"]]
        y0 = 760
        c.drawRRect(rrc(CX, y0 + 12, 560, 26, 13), relleno(ARENA2))                              # esterilla
        c.drawOval(skia.Rect(CX - 250, y0 + 14, CX + 250, y0 + 44), relleno("#000000", .06))
        aer = (it[act]["pose"] == "aereo") * u + (it[prev]["pose"] == "aereo") * (1 - u)
        if aer > .01:                                                                            # tela del ioga aéreo
            hy = y0 - 390 * .95
            for dx in (-1, 1):
                c.drawLine(CX + 130 * dx, 250, CX + 70 * dx, hy, trazo(MAR, 14, .8 * aer))
            pp = skia.Path(); pp.moveTo(CX - 70, hy); pp.quadTo(CX, hy + 70, CX + 70, hy); c.drawPath(pp, trazo(MAR, 18, .8 * aer))
        figura(c, pa, pb, u, CX, y0, .95)
        for i, q in enumerate(it):                                                               # píldoras con las clases
            if t < ts[i] - .1: continue
            ua = aparece(t - ts[i] + .1, .2); x = CX + (-215 if i % 2 == 0 else 215) if i < len(it) - 1 or len(it) % 2 == 0 else CX
            y = 940 + 105 * (i // 2); on = i == act
            pastilla(c, q["txt"], x, y, ua, VERDE if on else "#FFFFFF", "#FFFFFF" if on else VERDE, 32)

    # ---------------------------------------------------------------- 4 · horario (arco del sol)
    def e_horario(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; tm, tn = tw(self, e, s, "manana_word"), tw(self, e, s, "noche_word")
        un = io((t - tn) / .7) if t > tn else 0
        c.drawRect(skia.Rect(-80, -80, W + 80, 2000), lin(0, 1300, ["#F7EEDD", "#EADCC5"]))
        if un > 0:
            c.drawRect(skia.Rect(-80, -80, W + 80, 2000), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1300)], [color("#2C3550"), color("#5A4A55")]), Alphaf=un * .5))
        R, cy = 320, 880
        c.drawArc(skia.Rect(CX - R, cy - R, CX + R, cy + R), 180, 180, False, trazo(VERDE2, 6, .5))
        c.drawLine(CX - R - 60, cy, CX + R + 60, cy, trazo(VERDE, 6, .8))
        ts_ = tm - .2; u = io((t - ts_) / max(.6, tn - ts_)) if t > ts_ else 0
        ang = math.pi * (1 - u); sx, sy = CX + R * math.cos(ang), cy - R * math.sin(ang)
        if un < 1:
            c.drawCircle(sx, sy, 90, blur(SOL, .4 * (1 - un), 40)); c.drawCircle(sx, sy, 62, relleno(SOL, 1 - un))
        if un > 0:
            mx, my = CX + R * .55, cy - R * .8
            c.drawCircle(mx, my, 58, relleno("#F4F0EA", un)); c.drawCircle(mx + 26, my - 18, 52, relleno("#3A3F58", un))
        texto(c, "07:00", CX - R, cy + 60, F(900, 52), VERDE if un < .5 else "#F4F0EA", alfa=aparece(t - tm, .2))
        texto(c, "21:00", CX + R, cy + 60, F(900, 52), VERDE if un < .5 else "#F4F0EA", alfa=aparece(t - tn, .2))
        if s.get("etiqueta"): pastilla(c, s["etiqueta"], CX, 1110, aparece(dt0 - .2, .25), VERDE if un < .5 else SOL, "#FFFFFF" if un < .5 else MARRON, 30)

    # ---------------------------------------------------------------- 5 · terapias
    def ico(c, k, x, y, a):
        if k == "reiki":
            c.drawCircle(x, y - 10, 60, blur(SOL, .5 * a, 26))
            for d in (-1, 1):
                p = skia.Path(); p.moveTo(x + 18 * d, y + 60); p.quadTo(x + 60 * d, y + 10, x + 30 * d, y - 40); p.quadTo(x + 8 * d, y - 10, x + 8 * d, y + 60)
                c.drawPath(p, relleno("#E9C8A8", a))
        elif k == "cuenco":
            for i in range(3): c.drawArc(skia.Rect(x - 40 - 22 * i, y - 70 - 22 * i, x + 40 + 22 * i, y + 10 + 22 * i), 220, 100, False, trazo(MAR, 5, a * (.8 - .2 * i)))
            p = skia.Path(); p.moveTo(x - 70, y); p.quadTo(x, y + 90, x + 70, y); p.close(); c.drawPath(p, relleno("#C98B2E", a))
            c.drawRect(skia.Rect(x - 70, y - 6, x + 70, y + 4), relleno("#A86F1E", a))
        elif k == "piedras":
            for i, (w_, h_) in enumerate(((130, 46), (100, 40), (70, 34))):
                c.drawOval(skia.Rect(x - w_ / 2, y + 40 - 42 * i - h_ / 2, x + w_ / 2, y + 40 - 42 * i + h_ / 2), relleno(["#4D3F3F", "#6A5151", "#8A7070"][i], a))

    def e_terapias(self, c, e, t, S):
        s = e["spec"]; fondo(c); it = s.get("items", [])
        pastilla(c, "TERAPIAS", CX, 150, aparece(t - e["t0"] - .1, .25), VERDE, "#FFFFFF", 32)
        for i, q in enumerate(it):
            ti = self.ta(q["word"], e) - .15
            if t < ti: continue
            u = resorte(t - ti, 9, 12); y = 380 + 290 * i; x = CX + (-140 if i % 2 == 0 else 140)
            c.save(); c.translate(x, y); c.scale(.6 + .4 * u, .6 + .4 * u); c.translate(-x, -y)
            c.drawCircle(x, y, 125, relleno("#FFFFFF")); c.drawCircle(x, y, 125, trazo(VERDE2, 4, .5))
            ico(c, q["ico"], x, y, 1.0); c.restore()
            texto(c, q["txt"], x + (230 if i % 2 == 0 else -230), y, F(900, 46), VERDE, alinear="i" if i % 2 == 0 else "d", alfa=aparece(t - ti - .1, .2))

    # ---------------------------------------------------------------- 6 · marca
    def e_marca(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; fondo(c)
        c.drawCircle(CX, 560, 330 + 12 * math.sin(dt0 * 1.6), blur("#FFFFFF", .7, 30))
        lg = img(self, s.get("logo", ""))
        if lg is not None:
            u = io(dt0 / .6); w = 640; h = w * lg.height() / lg.width()
            p = skia.Paint(AntiAlias=True); p.setAlphaf(u)
            c.drawImageRect(lg, skia.Rect(CX - w / 2, 560 - h / 2 + 20 * (1 - u), CX + w / 2, 560 + h / 2 + 20 * (1 - u)), skia.SamplingOptions(skia.FilterMode.kLinear), p)
        for k, (wk, tk) in enumerate((("l1_word", "l1_txt"), ("l2_word", "l2_txt"))):
            tt = tw(self, e, s, wk)
            if s.get(tk) and t > tt - .1:
                texto(c, s[tk], CX, 860 + 76 * k, F(800, 52), MARRON, alfa=aparece(t - tt + .1, .25))
        if s.get("pie_txt"): pastilla(c, s["pie_txt"], CX, 1100, aparece(dt0 - .5, .3), VERDE, "#FFFFFF", 30)

    # ---------------------------------------------------------------- sonidos
    def efectos_aura(self, e, pon, libre):
        s = e["spec"]; tp = s["tipo"]; sf = lambda tt, n, v: self.sfx(TI.f_de_t(max(0, tt)), n, v)
        g = lambda k: self.ta(s[k], e) if s.get(k) else None
        if tp == "respira":
            if s.get("modo") == "gancho":
                for i in range(len(s.get("avisos", []))):
                    tc = g("calma_word") or 2; ti = .25 + i * max(.12, (tc - .5) / max(1, len(s["avisos"])))
                    sf(ti, "noti" if i % 2 == 0 else "vibra", .35)
                if g("calma_word") is not None: sf(g("calma_word"), "viento", .6); sf(g("calma_word") + .05, "campana", .45)
            elif s.get("modo") == "cierre": sf(e["t0"] + .1, "viento", .45)
        if tp == "valle":
            sf(e["t0"] + .05, "pajaros", .3)
            if g("pin_word") is not None: sf(g("pin_word"), "caida", .5); sf(g("pin_word") + .25, "pop", .5)
            if g("puerta_word") is not None: sf(g("puerta_word"), "desliz", .5)
        if tp == "clases":
            for q in s.get("items", []): sf(self.ta(q["word"], e) - .1, "whoosh", .35); sf(self.ta(q["word"], e) + .1, "pop", .4)
        if tp == "horario":
            if g("manana_word") is not None: sf(g("manana_word") - .2, "subida", .4)
            if g("noche_word") is not None: sf(g("noche_word"), "grillos", .35)
        if tp == "terapias":
            for q in s.get("items", []): sf(self.ta(q["word"], e) - .1, "campana" if q["ico"] == "cuenco" else "burbuja", .45)
        if tp == "marca":
            sf(e["t0"] + .05, "revelacion", .55)

    for k, fn in (("respira", e_respira), ("valle", e_valle), ("clases", e_clases), ("horario", e_horario), ("terapias", e_terapias), ("marca", e_marca)):
        setattr(V, "e_" + k, fn); setattr(V, "efectos_" + k, efectos_aura)
