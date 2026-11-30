"""Escenas del documental 25 («Tu calendario de 2026 volverá a servir en 2037»).

Pieza reutilizable: `G["cal_pared"]` / `self.cal_pared(c, x, y, w, anio, mes, t, rot, a, col_hl, circ, cab)` = calendario mensual de pared
(anillas, cabecera roja con mes y año, letras L M X J V S D, rejilla con el día 1 en su sitio real: datetime). Reutiliza la mano de
`escenas_zurdo` (`G["mano_zurdo"]`).

pared     pared con el calendario colgado de un clavo. modo "gancho": la mano se acerca desde el fotograma 0, lo agarra en tira_word
          (se inclina y baja), sello_word = sello rojo sello_txt (¡ZAS!) y la mano lo suelta. modo "cierre": empieza descolgado en la mano;
          cuelga_word = lo vuelve a colgar y la mano vuelve a su sitio del fotograma 0 (bucle).
comparar  dos calendarios de enero (anios [a, b]) sobre la mesa: a_word / b_word (entran; por defecto al empezar), dia_word (columna del
          día de la semana del 1 de enero + píldora «1 DE ENERO: JUEVES»), encaja_word (se juntan y se superponen: «MISMO CALENDARIO ✓»),
          chips [{word, txt}] (pastillas con ✓). dia_retraso / encaja_retraso: segundos después de la palabra.
semanas   365 días: contador que rueda (dias_word), 52 fichas de semana (7 puntos) que se llenan, semanas_word (se ponen verdes,
          «52 × 7 = 364»), sobra_word (ficha roja suelta «+1 DÍA»).
rueda     rueda de los 7 días con flecha en el día del 1 de enero de `anio`; pasos [{word, anio}]: la flecha avanza (+1 / +2) y el año
          cambia; los bisiestos llevan pastilla BISIESTO.
anios     fichas desde..hasta con la letra del día en que empieza cada año (se revelan una a una); bisiestos con ✕ si coinciden;
          seis_word (píldora «6 U 11 AÑOS»), once_word (la última se enciende y se une con la primera: «11 AÑOS ✓»).
pascua    calendario de abril (anio, mes, dia) que empieza con el año anterior coincidente y cambia de año en flip_word sin que se mueva
          nada; domingo_word (columna D + píldora), abril_word (círculo rojo que se dibuja alrededor del día).
"""
import calendar as _cal
import datetime as _dt
import math

import numpy as np
import skia

MESES = ["", "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"]
DIAS = ["L", "M", "X", "J", "V", "S", "D"]
DIAS_L = ["LUNES", "MARTES", "MIÉRCOLES", "JUEVES", "VIERNES", "SÁBADO", "DOMINGO"]


def primer_dia(anio, mes=1): return _dt.date(anio, mes, 1).weekday()


def instalar(V, G):
    TI, texto, ancho, fuente, color, relleno, trazo, rrc = (G[k] for k in ("TI", "texto", "ancho", "fuente", "color", "relleno", "trazo", "rrc"))
    resorte, aparece, CX, AU, W = G["resorte"], G["aparece"], G["CX"], G["AU"], G["W"]
    mano = G.get("mano_zurdo")
    SUP = G["SUP"]
    SUP.setdefault("pared", dict(a="#1F5552", b="#0B2524", txt="#FFFFFF", sub="#CFEDEA", acc="#FFD23F", tierra="#174240", borde="#5FB8B0", grid=False))
    SUP.setdefault("mesa", dict(a="#5A3A24", b="#22140B", txt="#FFFFFF", sub="#F3DCC4", acc="#FFD23F", tierra="#4A2E1C", borde="#C99A6A", grid=False))
    FNT = {}

    def F(peso, px):
        k = (peso, px)
        if k not in FNT: FNT[k] = fuente("Inter", peso, px)
        return FNT[k]

    def tw(self, e, s, k, extra=None):
        if not s.get(k): return 1e9
        return self.ta(s[k], e) + float(s.get(extra, 0) if extra else 0)

    def _io(u): u = TI.clamp(u); return u * u * (3 - 2 * u)
    def lin(y0, y1, cols): return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [color(x) for x in cols]))
    def blur(col, a, s): return skia.Paint(AntiAlias=True, Color=color(col, a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s))

    # ---------------------------------------------------------------- sonidos propios
    def s_rasgar():
        d = .35; n = int(d * AU.SR); t = np.arange(n) / AU.SR
        env = np.minimum(1, t / .02) * np.exp(-t / .12)
        return AU._banda(AU._ruido(n, 251), 1500, 9000) * env * (1 + .6 * np.sin(2 * np.pi * 38 * t))
    AU.SFX.setdefault("rasgar", (s_rasgar, -24))

    # ---------------------------------------------------------------- fondos (degradado + viñeta + partículas lentas)
    def fondo(c, t, S, tipo="pared"):
        c.drawRect(skia.Rect(-80, -80, W + 80, 1320), lin(0, 1250, [S["a"], S["b"]]))
        if tipo == "pared":
            for k in range(13): c.drawRect(skia.Rect(k * 90 - 20, -80, k * 90 + 25, 1320), relleno("#FFFFFF", .025))
            c.drawCircle(CX - 120, 360, 520, blur("#FFF4D6", .10, 120))                        # luz de lámpara
            c.drawRect(skia.Rect(-80, 1190, W + 80, 1320), lin(1190, 1320, ["#0A1E1D", "#061212"]))   # rodapié oscuro
        elif tipo == "mesa":
            for k in range(9):
                y = 40 + 150 * k
                c.drawLine(-80, y, W + 80, y + 6, trazo("#000000", 3, .18))
                for q in range(5):
                    xx = (k * 173 + q * 241) % 1100
                    c.drawLine(xx, y + 30 + 15 * q % 90, xx + 160, y + 34 + 15 * q % 90, trazo("#FFE2B8", 2, .05))
            c.drawCircle(CX, 650, 600, blur("#FFD9A0", .10, 140))
        for k in range(14):                                                                        # motas de polvo / bokeh
            rng = np.random.default_rng(250 + k)
            x0, y0, r = rng.random() * W, rng.random() * 1150, 4 + rng.random() * 12
            x = (x0 + 14 * math.sin(t * .35 + k)) % W; y = (y0 - t * (6 + 5 * rng.random())) % 1180
            c.drawCircle(x, y, r, blur("#FFFFFF", .05 + .05 * math.sin(t * 1.3 + k), r * .8))
        # viñeta
        c.drawRect(skia.Rect(-80, -80, W + 80, 1320), skia.Paint(Shader=skia.GradientShader.MakeRadial((CX, 640), 900, [color("#000000", 0), color("#000000", .45)], [.55, 1.0])))

    # ---------------------------------------------------------------- pieza: calendario de pared
    def cal_pared(c, x, y, w, anio, mes, t=0.0, rot=0.0, a=1.0, col_hl=0.0, circ=None, cab="#D23A2E", anio_txt=None, flip=0.0, sombra=True, col_idx=None):
        """(x, y) = centro de la cabecera arriba (donde van las anillas). col_hl: 0..1 resalta la columna del día 1. circ: {día: 0..1}
        dibuja un círculo rojo que se traza. flip 0..1: la cabecera da media vuelta (para cambiar el año sin tocar la rejilla)."""
        if a <= 0: return 0
        k = w / 520; hc, hw, ch = 130 * k, 44 * k, 56 * k; h = hc + hw + 6 * ch + 26 * k
        cw = (w - 36 * k) / 7
        c.save(); c.translate(x, y); c.rotate(rot)
        if sombra: c.drawRRect(rrc(14 * k, h / 2 + 22 * k, w, h, 22 * k), blur("#000000", .38 * a, 22 * k))
        for q in range(3): c.drawRRect(rrc(3 * q * k, h / 2 + 5 * q * k, w, h, 20 * k), relleno("#E2D9C6", a))      # hojas de debajo
        c.drawRRect(rrc(0, h / 2, w, h, 20 * k), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (0, h)], [color("#FFFDF6", a), color("#F0E8D6", a)])))
        # cabecera (con flip vertical)
        fy = abs(math.cos(math.pi * flip)) if flip > 0 else 1.0
        c.save(); c.translate(0, hc / 2); c.scale(1, max(.02, fy)); c.translate(0, -hc / 2)
        c.drawRRect(rrc(0, hc / 2, w, hc, 20 * k), lin(0, hc, [cab, "#9E2018"]) if a >= 1 else relleno(cab, a))
        c.drawRect(skia.Rect(-w / 2, hc - 24 * k, w / 2, hc), relleno("#9E2018", a))
        texto(c, MESES[mes], 0, hc * .36, F(800, int(34 * k)), "#FFE7E2", alfa=a, tracking=.08)
        texto(c, str(anio_txt or anio), 0, hc * .70, F(900, int(62 * k)), "#FFFFFF", alfa=a, tnum=True)
        c.restore()
        # anillas
        for q in range(6):
            ax = -w / 2 + w * (q + .5) / 6
            c.drawRRect(rrc(ax, 0, 12 * k, 40 * k, 6 * k), relleno("#5A6070", a)); c.drawRRect(rrc(ax - 2 * k, -6 * k, 5 * k, 26 * k, 3 * k), relleno("#C9CED8", a))
        # días de la semana
        p0 = primer_dia(anio, mes); nd = _cal.monthrange(anio, mes)[1]
        y0 = hc + hw / 2 + 4 * k
        if col_hl > 0:
            cx_ = -w / 2 + 18 * k + cw * ((p0 if col_idx is None else col_idx) + .5)
            c.drawRRect(rrc(cx_, y0 + (hw + 6 * ch) / 2 - hw / 2, cw * .94, hw + 6 * ch, 14 * k), relleno("#FFD23F", .55 * col_hl * a))
        for d in range(7):
            texto(c, DIAS[d], -w / 2 + 18 * k + cw * (d + .5), y0, F(800, int(24 * k)), "#D23A2E" if d == 6 else "#6A6F7A", alfa=a)
        for dia in range(1, nd + 1):
            idx = p0 + dia - 1; col, fil = idx % 7, idx // 7
            xx = -w / 2 + 18 * k + cw * (col + .5); yy = hc + hw + ch * (fil + .5)
            texto(c, str(dia), xx, yy, F(700, int(28 * k)), "#D23A2E" if col == 6 else "#1C2030", alfa=a, tnum=True)
            if circ and circ.get(dia, 0) > 0:
                u = circ[dia]; r = ch * .48
                pth = skia.Path(); pth.addArc(skia.Rect(xx - r, yy - r, xx + r, yy + r), -100, 350 * TI.clamp(u))
                c.drawPath(pth, trazo("#E5322D", 6 * k, a))
        c.restore()
        return h

    G["cal_pared"] = cal_pared
    V.cal_pared = staticmethod(cal_pared)

    def check(c, x, y, r, a, col="#3DDC84"):
        if a <= 0: return
        c.drawCircle(x, y, r, relleno(col, a))
        p = skia.Path(); p.moveTo(x - r * .45, y); p.lineTo(x - r * .1, y + r * .35); p.lineTo(x + r * .5, y - r * .35)
        c.drawPath(p, trazo("#FFFFFF", r * .22, a))

    def cruz(c, x, y, r, a, col="#E5322D"):
        if a <= 0: return
        c.drawLine(x - r, y - r, x + r, y + r, trazo(col, r * .3, a)); c.drawLine(x + r, y - r, x - r, y + r, trazo(col, r * .3, a))

    # ---------------------------------------------------------------- escenas
    P0 = (830, 1240)                    # palma de la mano en el fotograma 0 (y al acabar el cierre)
    PG = (CX + 240, 1030)               # esquina de abajo a la derecha del calendario

    def e_pared(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; cierre = s.get("modo") == "cierre"
        fondo(c, t, S, "pared")
        cx, cy = CX, 600                                     # clavo (la placa de la portada va en y≈330–520)
        rot, dy, hx, hy, pose, ma = 0.0, 0.0, P0[0], P0[1], "abierta", 1.0
        st = 1e9
        if not cierre:
            tt, st = tw(self, e, s, "tira_word"), tw(self, e, s, "sello_word")
            ua = _io(dt0 / max(.4, tt - e["t0"]))                          # se acerca desde el fotograma 0
            hx, hy = P0[0] + (PG[0] - P0[0]) * ua, P0[1] + (PG[1] - P0[1]) * ua
            if t > tt:
                ut = _io((t - tt) / .35) * (1 - _io((t - st - .35) / .4))   # tira… y lo suelta tras el sello
                pose = "puno" if t < st + .35 else "abierta"
                rot, dy = 9 * ut, 46 * ut
                hy += dy
                if t > st + .35:                                          # se aparta
                    uv = _io((t - st - .35) / .9); hx += 380 * uv; hy += 300 * uv
                    rot += 3 * math.exp(-(t - st - .75) * 2.5) * math.sin((t - st - .75) * 9) if t > st + .75 else 0
        else:
            tc = tw(self, e, s, "cuelga_word"); fin = self.fin_s - .05
            uc = _io((t - tc + .2) / .55)
            rot, dy = 9 * (1 - uc), 46 * (1 - uc)
            pose = "puno" if t < tc + .35 else "abierta"
            hx, hy = PG[0], PG[1] + dy
            if t > tc + .35:
                ur = _io((t - tc - .35) / max(.3, fin - tc - .35))
                hx, hy = PG[0] + (P0[0] - PG[0]) * ur, PG[1] + (P0[1] - PG[1]) * ur
                if t > tc + .3: rot += 2.2 * math.exp(-(t - tc - .3) * 3) * math.sin((t - tc - .3) * 10)
        sway = .8 * math.sin(t * 1.4) * TI.clamp(dt0 / 1.5) if not cierre else 0.0
        # clavo + cuerda
        c.drawCircle(cx, cy - 46, 9, relleno("#C9CED8")); c.drawCircle(cx - 2, cy - 48, 3, relleno("#FFFFFF", .8))
        c.save(); c.translate(cx, cy - 46); c.rotate(rot + sway); c.translate(-cx, -(cy - 46))
        c.drawLine(cx, cy - 46, cx - 150, cy + 4 + dy, trazo("#3A3020", 4)); c.drawLine(cx, cy - 46, cx + 150, cy + 4 + dy, trazo("#3A3020", 4))
        cal_pared(c, cx, cy + dy, 540, s.get("anio", 2026), s.get("mes", 1), t)
        # sello
        if t > st:
            ds = t - st; u = aparece(ds, .06); sc = 1.9 - .9 * TI.clamp(resorte(ds, 10, 14))
            c.save(); c.translate(cx + 40, cy + 330 + dy); c.rotate(-12); c.scale(sc, sc)
            f = F(900, 54); ww = ancho(s.get("sello_txt", "VALE PARA 2037"), f) + 60
            c.drawRRect(rrc(0, 0, ww, 104, 16), relleno("#FFFFFF", .55 * u)); c.drawRRect(rrc(0, 0, ww, 104, 16), trazo("#E5322D", 9, u))
            texto(c, s.get("sello_txt", "VALE PARA 2037"), 0, 0, f, "#E5322D", alfa=u)
            c.restore()
            if ds < .5:
                for q in range(10):
                    an = q * .63; rr = 160 + 260 * ds
                    c.drawLine(cx + 40 + rr * math.cos(an), cy + 330 + rr * math.sin(an), cx + 40 + (rr + 40) * math.cos(an), cy + 330 + (rr + 40) * math.sin(an), trazo("#FFE15A", 8, 1 - ds * 2))
        c.restore()
        if mano:
            mano(c, hx, hy, 1.25, rot=-28, pose=pose, a=ma, t=t, manga="#3D7BFF")

    def e_comparar(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; A, B = s.get("anios", [2026, 2037])
        fondo(c, t, S, "mesa")
        ta_ = self.ta(s["a_word"], e) - .25 if s.get("a_word") else e["t0"] - 1
        tb_ = self.ta(s["b_word"], e) - .25 if s.get("b_word") else e["t0"] - 1
        td, te = tw(self, e, s, "dia_word", "dia_retraso"), tw(self, e, s, "encaja_word", "encaja_retraso")
        ue = _io((t - te) / .7)
        hl = TI.clamp((t - td) / .3)
        for j, (an, tin) in enumerate(((A, ta_), (B, tb_))):
            ua = resorte(t - tin, 8, 11) if t > tin else 0
            if ua <= 0: continue
            sg = -1 if j == 0 else 1
            x0, y0, r0 = CX + sg * 215, 520 + 20 * j, sg * 5
            x = x0 + sg * 700 * (1 - ua) + (CX - x0) * ue + (sg * 14 * ue if j == 0 else 0)
            y = y0 + (400 - y0) * ue; r = r0 * (1 - ue) + (-3 if j == 0 else 0) * ue
            r += .6 * math.sin(t * 1.3 + j)
            a = 1.0 if j == 0 else (1 - .12 * ue)
            cal_pared(c, x, y, 410 + 70 * ue, an, 1, t, rot=r, a=a, col_hl=hl, circ={1: TI.clamp((t - td) / .45)})
        if t > td and ue < 1:
            u = aparece(t - td, .15) * (1 - ue)
            self.pildora(c, f"1 DE ENERO: {DIAS_L[primer_dia(A)]}", CX, 1010, S, u, fnt=self.F["pillb"], fondo="#7A4A10")
        if t > te:
            u = aparece(t - te - .55, .15); k = resorte(t - te - .55, 9, 12)
            c.save(); c.translate(CX, 960); c.scale(.8 + .2 * k, .8 + .2 * k)
            self.pildora(c, f"{A} = {B}", 0, 0, S, u, fnt=self.F["pillb"], fondo="#1F7A4A")
            c.restore()
            check(c, CX + 250, 370, 46 * TI.clamp(resorte(t - te - .6, 9, 12)), u)
        for q, ch in enumerate(s.get("chips", [])):
            tc = self.ta(ch["word"], e)
            if t < tc: continue
            u = aparece(t - tc, .15); k = resorte(t - tc, 10, 13); xq = CX - 280 + 280 * q
            c.save(); c.translate(xq, 1060 - 20 * (1 - k)); x_, w_ = self.pildora(c, ch["txt"], 0, 0, S, u, fnt=self.F["pill"], fondo="#0B2A1C")
            check(c, x_ + w_ / 2 - 4, -26, 18, u); c.restore()

    def e_semanas(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, "liso")
        td, tsm, tso = tw(self, e, s, "dias_word"), tw(self, e, s, "semanas_word"), tw(self, e, s, "sobra_word")
        T = 1.7
        u = _io((t - td + .1) / T) if t > td - .1 else 0
        n = int(round(365 * u))
        k = resorte(t - td, 9, 12) if t > td else 0
        texto(c, str(max(n, 0)), CX, 250, F(900, 150), "#FFD23F", alfa=TI.clamp(k * 1.5), tnum=True, sombra=(4, 14, .4))
        texto(c, "DÍAS", CX, 345, F(800, 40), "#FFFFFF", alfa=TI.clamp(k * 1.5), tracking=.1)
        if t < td + .2:                                                   # antes de la cuenta: interrogante que late
            uq = TI.clamp((t - e["t0"]) / .25) * TI.clamp((td + .2 - t) / .2)
            c.save(); c.translate(CX, 270); sq = 1 + .06 * math.sin(t * 7); c.scale(sq, sq)
            c.drawCircle(0, 0, 110, blur("#FFD23F", .25 * uq, 40)); texto(c, "?", 0, 0, F(900, 190), "#FFD23F", alfa=uq); c.restore()
        verde = t > tsm
        for i in range(52):
            col, fil = i % 13, i // 13
            x, y = CX + (col - 6) * 66, 470 + fil * 72
            ti = td - .1 + T * (i + 1) / 53
            a = aparece(t - ti, .12)
            if a <= 0:
                c.drawRRect(rrc(x, y, 56, 56, 10), trazo("#FFFFFF", 2, .12)); continue
            uw = TI.clamp((t - tsm - .02 * i) / .2) if verde else 0
            base = "#2C4A8A" if uw < .5 else "#1F9A5A"
            sc = 1 + .15 * math.sin(math.pi * uw)
            c.save(); c.translate(x, y); c.scale(sc, sc)
            c.drawRRect(rrc(0, 3, 56, 56, 10), relleno("#000000", .3 * a)); c.drawRRect(rrc(0, 0, 56, 56, 10), relleno(base, a))
            for d in range(7): c.drawCircle(-21 + 7 * d, 0 if d % 2 == 0 else 8, 3, relleno("#FFFFFF", .8 * a))
            c.restore()
        if verde:
            u2 = aparece(t - tsm - .4, .15)
            self.pildora(c, "52 SEMANAS × 7 = 364", CX, 790, S, u2, fnt=self.F["pillb"], fondo="#1F7A4A")
        if t > tso:
            ds = t - tso; k2 = resorte(ds, 7, 9); y = 960 - 30 * abs(math.sin(ds * 4)) * math.exp(-ds * 1.5)
            c.save(); c.translate(CX, y); c.scale(.4 + .6 * k2, .4 + .6 * k2)
            c.drawCircle(0, 0, 70, blur("#FF5A5A", .5, 30)); c.drawRRect(rrc(0, 0, 90, 90, 16), relleno("#E5322D"))
            c.drawCircle(0, 0, 9, relleno("#FFFFFF"))
            c.restore()
            texto(c, "+1 DÍA", CX + 170, 960, F(900, 60), "#FF6A5A", alfa=aparece(ds - .1, .12), sombra=(3, 10, .4))

    def e_rueda(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, "liso")
        pasos = [dict(t=e["t0"] - 5, anio=s.get("anio", 2026))] + [dict(t=self.ta(p["word"], e), anio=p["anio"]) for p in s.get("pasos", [])]
        cum = 0; act = pasos[0]; prev = None; pos = primer_dia(pasos[0]["anio"])
        ang_pos = pos
        for i, p in enumerate(pasos):
            p["d"] = primer_dia(p["anio"])
            if i: p["salto"] = (p["d"] - pasos[i - 1]["d"]) % 7; p["cum"] = pasos[i - 1]["cum"] + p["salto"]
            else: p["salto"] = 0; p["cum"] = p["d"]
        for i, p in enumerate(pasos):
            if t >= p["t"]: act = p; prev = pasos[i - 1] if i else None
        ua = _io((t - act["t"]) / .6) if prev else 1
        ang_pos = (prev["cum"] if prev else act["cum"]) + (act["cum"] - (prev["cum"] if prev else act["cum"])) * ua
        cx, cy, R = CX, 640, 255
        c.drawCircle(cx, cy, R + 70, relleno("#0E0A2A", .6)); c.drawCircle(cx, cy, R + 70, trazo(S["borde"], 4, .5))
        for d in range(7):
            an = math.radians(-90 + d * 360 / 7)
            x, y = cx + R * math.cos(an), cy + R * math.sin(an)
            on = max(0, 1 - abs(((ang_pos - d + 3.5) % 7) - 3.5))
            r = 50 + 12 * on
            c.drawCircle(x, y, r + 10, blur("#FFD23F", .5 * on, 18))
            c.drawCircle(x, y, r, relleno("#FFD23F" if on > .5 else "#2A2460"))
            texto(c, DIAS[d], x, y, F(900, 46), "#1A1440" if on > .5 else "#D9CCFF")
        an = math.radians(-90 + ang_pos * 360 / 7)
        c.drawLine(cx, cy, cx + (R - 80) * math.cos(an), cy + (R - 80) * math.sin(an), trazo("#FFD23F", 12))
        c.drawCircle(cx + (R - 80) * math.cos(an), cy + (R - 80) * math.sin(an), 16, relleno("#FFD23F"))
        c.drawCircle(cx, cy, 120, relleno("#141040")); c.drawCircle(cx, cy, 120, trazo("#6A58C8", 4))
        k = resorte(t - act["t"], 9, 12) if prev else 1
        texto(c, "1 DE ENERO", cx, cy - 45, F(800, 28), "#D9CCFF", tracking=.06)
        c.save(); c.translate(cx, cy + 22); c.scale(.85 + .15 * k, .85 + .15 * k)
        texto(c, str(act["anio"]), 0, 0, F(900, 76), "#FFFFFF", tnum=True); c.restore()
        if _cal.isleap(act["anio"]):
            self.pildora(c, "BISIESTO", cx, cy + 92, S, aparece(t - act["t"] - .1, .15), fnt=self.F["pill"], fondo="#7A1E5A")
        if prev and t - act["t"] < 1.6:
            u = aparece(t - act["t"] - .2, .12) * TI.clamp((act["t"] + 1.6 - t) / .25)
            texto(c, f"+{act['salto']}", cx + 300, cy - 300, F(900, 96), "#FFD23F" if act["salto"] == 1 else "#FF6A8A", alfa=u, sombra=(4, 12, .4))
        texto(c, DIAS_L[act["d"]], cx, 1030, F(900, 64), "#FFD23F", alfa=TI.clamp((t - e["t0"]) / .3), tracking=.04, sombra=(3, 10, .4))

    def e_anios(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, "mesa"); a0, a1 = s.get("desde", 2026), s.get("hasta", 2037)
        ts6, ts11 = tw(self, e, s, "seis_word"), tw(self, e, s, "once_word")
        d0 = primer_dia(a0); L0 = _cal.isleap(a0)
        n = a1 - a0 + 1; pos = {}
        for i, an in enumerate(range(a0, a1 + 1)):
            col, fil = i % 4, i // 4
            x, y = CX + (col - 1.5) * 210, 330 + fil * 180
            pos[an] = (x, y)
            ti = e["t0"] + .15 + .2 * i; u = resorte(t - ti, 9, 12) if t > ti else 0
            if u <= 0: continue
            d = primer_dia(an); igual = d == d0 and _cal.isleap(an) == L0
            fin = an == a1
            on = TI.clamp((t - ts11) / .3) if fin else 0
            c.save(); c.translate(x, y + 30 * (1 - u)); sc = .8 + .2 * u + .08 * math.sin(math.pi * on); c.scale(sc, sc)
            if i == 0 or on > 0: c.drawRRect(rrc(0, 0, 200, 160, 22), blur("#3DDC84" if on > 0 or i == 0 else "#FFD23F", .7, 16))
            c.drawRRect(rrc(0, 6, 186, 146, 18), relleno("#000000", .3)); c.drawRRect(rrc(0, 0, 186, 146, 18), relleno("#FFFBF0"))
            c.drawRRect(rrc(0, -50, 186, 46, 18), relleno("#D23A2E")); c.drawRect(skia.Rect(-93, -40, 93, -27), relleno("#D23A2E"))
            texto(c, str(an), 0, -50, F(900, 32), "#FFFFFF", tnum=True)
            texto(c, DIAS[d], 0, 14, F(900, 66), "#1F9A5A" if (igual and (i == 0 or on > 0)) else ("#1C2030" if d != d0 else "#B5821A"))
            if _cal.isleap(an):
                texto(c, "BISIESTO", 0, 56, F(800, 19), "#9A3A7A", tracking=.06)
                if d == d0: cruz(c, 62, 10, 18, aparece(t - ti - .25, .1))
            c.restore()
        if t > ts6:
            u = aparece(t - ts6, .15)
            self.pildora(c, "11 AÑOS ✓" if t > ts11 + .2 else "6 U 11 AÑOS", CX, 900, S, u, fnt=self.F["pillb"], fondo="#1F7A4A" if t > ts11 + .2 else "#7A4A10")
        if t > ts11:
            (xa, ya), (xb, yb) = pos[a0], pos[a1]
            u = _io((t - ts11) / .8)
            p = skia.Path(); p.moveTo(xa - 100, ya); p.cubicTo(xa - 190, ya + 200, xb - 300, yb + 200, xb - 105, yb + 20)
            m = skia.PathMeasure(p, False); L_ = m.getLength(); seg = skia.Path(); m.getSegment(0, L_ * u, seg, True)
            c.drawPath(seg, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, Color=color("#3DDC84"), StrokeCap=skia.Paint.kRound_Cap,
                                       PathEffect=skia.DashPathEffect.Make([22, 16], -t * 60)))
            check(c, xb + 80, yb - 70, 30 * TI.clamp(resorte(t - ts11 - .6, 9, 12)), TI.clamp((t - ts11 - .6) / .1))

    def e_pascua(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, "liso"); an, mes, dia = s.get("anio", 2037), s.get("mes", 4), s.get("dia", 5)
        tf, tdo, tab = tw(self, e, s, "flip_word"), tw(self, e, s, "domingo_word"), tw(self, e, s, "abril_word")
        if s.get("desde"): previo = s["desde"]
        else: previo = an - 11
        fu = TI.clamp((t - tf) / .45) if s.get("flip_word") else 1.0
        anio_txt = previo if fu < .5 else an
        flip = fu if 0 < fu < 1 else 0
        if not s.get("flip_word"): anio_txt = an
        cal_pared(c, CX, 330, 560, an, mes, t, rot=.6 * math.sin(t * 1.2), col_hl=TI.clamp((t - tdo) / .3), circ={dia: TI.clamp((t - tab) / .5)},
                  anio_txt=anio_txt, flip=flip, col_idx=_dt.date(an, mes, dia).weekday())
        if t > tf and s.get("flip_word") and t < tdo:
            self.pildora(c, "NO SE MUEVE NI UN DÍA", CX, 1000, S, aparece(t - tf - .5, .15), fnt=self.F["pillb"], fondo="#7A4A10")
        if t > tdo:
            self.pildora(c, "DOMINGO DE RESURRECCIÓN", CX, 1000, S, aparece(t - tdo, .15), fnt=self.F["pillb"], fondo="#7A1E2A")
        if t > tab:
            u = aparece(t - tab - .4, .15); k = resorte(t - tab - .4, 9, 12)
            c.save(); c.translate(CX, 1100); c.scale(.8 + .2 * k, .8 + .2 * k)
            self.pildora(c, f"{previo} Y {an}: {dia} DE ABRIL", 0, 0, S, u, fnt=self.F["pill"], fondo="#1F7A4A"); c.restore()

    # ---------------------------------------------------------------- efectos
    def efectos_calendario(self, e, pon, libre):
        s = e["spec"]; tp = s["tipo"]; sf = lambda tt, n, v: self.sfx(TI.f_de_t(max(0, tt)), n, v)
        g = lambda k, extra=None: (self.ta(s[k], e) + float(s.get(extra, 0) if extra else 0)) if s.get(k) else None
        if tp == "pared":
            if s.get("modo") == "cierre":
                if g("cuelga_word") is not None: sf(g("cuelga_word") - .15, "hoja", .7); sf(g("cuelga_word") + .3, "clac", .7)
                sf(self.fin_s - .9, "desliz", .35)
            else:
                sf(0.02, "desliz", .45)
                if g("tira_word") is not None: sf(g("tira_word") - .05, "rasgar", .9); sf(g("tira_word") + .1, "hoja", .6)
                if g("sello_word") is not None: sf(g("sello_word") - .35, "riser", .5); sf(g("sello_word"), "sello", 1.0); sf(g("sello_word") + .05, "impacto", .6)
        if tp == "comparar":
            if g("a_word") is not None: sf(g("a_word") - .3, "desliz", .6)
            else: sf(e["t0"] + .02, "desliz", .6); sf(e["t0"] + .15, "hoja", .5)
            if g("b_word") is not None: sf(g("b_word") - .3, "desliz", .6)
            if g("dia_word") is not None: sf(g("dia_word", "dia_retraso"), "rotulador", .6); sf(g("dia_word", "dia_retraso") + .1, "pop", .4)
            if g("encaja_word") is not None: sf(g("encaja_word", "encaja_retraso"), "zum", .5); sf(g("encaja_word", "encaja_retraso") + .55, "correcto", .7)
            for ch in s.get("chips", []): sf(self.ta(ch["word"], e) - .05, "pop", .55)
        if tp == "semanas":
            if g("dias_word") is not None:
                for j in range(12): sf(g("dias_word") + 1.7 * j / 12, "toc", .35)
                sf(g("dias_word") + 1.75, "clac", .6)
            if g("semanas_word") is not None: sf(g("semanas_word"), "barrido", .6); sf(g("semanas_word") + .4, "ding", .5)
            if g("sobra_word") is not None: sf(g("sobra_word") - .1, "boing", .6); sf(g("sobra_word") + .1, "error", .4)
        if tp == "rueda":
            sf(e["t0"] + .05, "whoosh", .4)
            for p in s.get("pasos", []):
                tt = self.ta(p["word"], e); sf(tt, "giro", .6); sf(tt + .55, "clac", .6)
                if _cal.isleap(p["anio"]): sf(tt + .3, "nivel", .5)
        if tp == "anios":
            for i in range(s.get("hasta", 2037) - s.get("desde", 2026) + 1): sf(e["t0"] + .15 + .2 * i, "toc", .45)
            if g("seis_word") is not None: sf(g("seis_word") - .1, "pop", .5)
            if g("once_word") is not None: sf(g("once_word"), "subida", .5); sf(g("once_word") + .6, "correcto", .7)
        if tp == "pascua":
            sf(e["t0"] + .05, "hoja", .5)
            if g("flip_word") is not None: sf(g("flip_word"), "pagina", .7)
            if g("domingo_word") is not None: sf(g("domingo_word"), "rotulador", .5)
            if g("abril_word") is not None: sf(g("abril_word") - .05, "rotulador", .7); sf(g("abril_word") + .45, "campana", .5)

    for k, fn in (("pared", e_pared), ("comparar", e_comparar), ("semanas", e_semanas), ("rueda", e_rueda), ("anios", e_anios), ("pascua", e_pascua)):
        setattr(V, "e_" + k, fn); setattr(V, "efectos_" + k, efectos_calendario)
