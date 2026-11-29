"""Escenas del documental 24 («Parálisis del sueño: te despiertas y no puedes moverte»). Primer vídeo con final en BUCLE + portada.

paralisis    dormitorio de noche visto de lado: persona boca arriba con los ojos muy abiertos que van de un lado a otro.
             modo "gancho": quieto_word (candados en mano, pecho y pies), grito_word (bocadillo vacío «…»), sombra_word (silueta en la
             puerta), nombre_word (ficha nombre_txt). modo "cierre": empieza con los candados puestos; dedo_word (el dedo se mueve y los
             candados saltan con chispas); al final todo vuelve al estado del fotograma 0 (ojos abiertos, sin candados ni sombra) → bucle.
interruptor  cerebro arriba, panel «MÚSCULOS» con palanca y la persona dormida abajo con un bocadillo de sueño:
             apaga_word (palanca a OFF, el cuerpo se tiñe de azul), sueno_word (en el sueño corre; el cuerpo no se mueve),
             despierta_word (el cerebro se enciende: MENTE ON / CUERPO OFF).
personas     cuadrícula de 100 personas: ocho_word (se encienden 8, «8 DE CADA 100»), estudiantes_word (28 con birrete, «28 DE CADA 100»).
consejos     tres tarjetas: items [{word, tipo: poco/arriba/horario, txt}]; segundos_word (cronómetro «SEGUNDOS – 2 MIN»),
             inofensivo_word (sello verde «INOFENSIVO»).
La primera escena deja a la persona por debajo de y≈600 (encima va la portada del canal).
"""
import math

import numpy as np
import skia


def instalar(V, G):
    TI, texto, ancho, fuente, color, relleno, trazo, rrc = (G[k] for k in ("TI", "texto", "ancho", "fuente", "color", "relleno", "trazo", "rrc"))
    resorte, aparece, CX, AU, W = G["resorte"], G["aparece"], G["CX"], G["AU"], G["W"]
    G["SUP"].setdefault("dormitorio", dict(a="#1B1840", b="#07061A", txt="#FFFFFF", sub="#D8D2FF", acc="#FFD23F", tierra="#221C4A",
                                         borde="#6A5ACD", grid=False))
    FNT = {}
    def F(peso, px):
        k = (peso, px)
        if k not in FNT: FNT[k] = fuente("Inter", peso, px)
        return FNT[k]
    def tw(self, e, s, k): return self.ta(s[k], e) if s.get(k) else 1e9
    def _io(u): u = TI.clamp(u); return u * u * (3 - 2 * u)

    # ---------------------------------------------------------------- sonidos propios
    def s_candado():
        d = .18; n = int(d * AU.SR); t = np.arange(n) / AU.SR
        return np.sin(2 * np.pi * 1900 * t) * np.exp(-t / .02) + .6 * AU._banda(AU._ruido(n, 401), 2000, 7000) * np.exp(-t / .01)
    def s_palanca():
        d = .25; n = int(d * AU.SR); t = np.arange(n) / AU.SR
        return np.sin(2 * np.pi * 180 * t) * np.exp(-t / .04) + .5 * AU._banda(AU._ruido(n, 402), 600, 3000) * np.exp(-t / .03)
    for nom, fn, db in (("candado", s_candado, -27), ("palanca", s_palanca, -25)):
        AU.SFX.setdefault(nom, (fn, db))

    # ---------------------------------------------------------------- piezas
    def fondo_cuarto(c, t, luz=1.0):
        c.drawRect(skia.Rect(-60, -60, W + 60, 1300), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1200)], [color("#221D52"), color("#0B0920")])))
        # ventana con luna
        wx, wy = 90, 170
        c.drawRRect(rrc(wx + 120, wy + 150, 240, 300, 14), relleno("#0E1640"))
        c.drawCircle(wx + 170, wy + 80, 34, relleno("#FFF3C4", .95))
        c.drawCircle(wx + 185, wy + 72, 30, relleno("#0E1640"))
        for i in range(6): c.drawCircle(wx + 30 + 37 * i, wy + 40 + (i * 53) % 220, 2.5, relleno("#FFFFFF", .5 + .4 * math.sin(t * 2 + i)))
        c.drawRRect(rrc(wx + 120, wy + 150, 240, 300, 14), trazo("#4A3F8A", 12))
        c.drawLine(wx + 120, wy, wx + 120, wy + 300, trazo("#4A3F8A", 8)); c.drawLine(wx, wy + 150, wx + 240, wy + 150, trazo("#4A3F8A", 8))
        # haz de luna sobre la cama
        c.drawPath(skia.Path.Polygon([(wx, wy + 300), (wx + 240, wy + 300), (720, 1000), (260, 1000)], True), relleno("#C9C2FF", .06 * luz))
        # puerta
        dx = 820
        c.drawRect(skia.Rect(dx - 95, 390, dx + 95, 920), relleno("#120F2C")); c.drawRect(skia.Rect(dx - 95, 390, dx + 95, 920), trazo("#3A3270", 8))
        c.drawCircle(dx - 60, 660, 8, relleno("#8C82D8"))
        # suelo
        c.drawRect(skia.Rect(-60, 920, W + 60, 1300), relleno("#120F2C"))

    def persona(c, t, x, y, ojos=1.0, azul=0.0, dedo=0.0, mira=None):
        """Persona boca arriba vista de lado (cabeza a la izquierda). ojos: 1 abiertos, 0 cerrados. dedo: 0–1 el índice se levanta."""
        # cama
        c.drawRRect(rrc(x + 230, y + 95, 720, 90, 20), relleno("#3B2E6E")); c.drawRRect(rrc(x + 230, y + 60, 700, 40, 18), relleno("#EDE8FF"))
        c.drawRect(skia.Rect(x - 110, y - 60, x - 85, y + 170), relleno("#2A2152")); c.drawRect(skia.Rect(x + 560, y + 20, x + 585, y + 170), relleno("#2A2152"))
        c.drawRRect(rrc(x - 20, y + 25, 150, 60, 28), relleno("#FFFFFF", .92))                      # almohada
        # manta con respiración
        r = 1 + .02 * math.sin(t * 1.6)
        p = skia.Path(); p.moveTo(x + 70, y + 70); p.cubicTo(x + 140, y - 45 * r, x + 420, y - 35 * r, x + 560, y + 5)
        p.lineTo(x + 575, y + 75); p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y - 40), (0, y + 75)], [color("#5B4BC4"), color("#3A2F8E")])))
        for k in range(3): c.drawLine(x + 200 + 110 * k, y - 25 * r, x + 230 + 110 * k, y + 60, trazo("#2E2575", 4, .6))
        # brazo por fuera de la manta
        c.drawLine(x + 150, y - 5, x + 330, y + 0, trazo("#F2C9A5", 26)); c.drawCircle(x + 340, y + 0, 17, relleno("#F2C9A5"))
        a_ = dedo * .9
        c.drawLine(x + 350, y - 2, x + 350 + 26 * math.cos(-a_), y - 2 + 26 * math.sin(-a_), trazo("#F2C9A5", 9))
        # cabeza de perfil mirando arriba
        hx, hy = x + 40, y - 5
        c.drawCircle(hx, hy, 62, relleno("#F2C9A5"))
        pelo = skia.Path(); pelo.addArc(skia.Rect(hx - 64, hy - 64, hx + 64, hy + 64), 95, 175); c.drawPath(pelo, relleno("#3A2418"))
        c.drawCircle(hx + 6, hy - 58, 12, relleno("#F2C9A5"))                                         # nariz arriba
        # ojo (visto desde arriba-lado)
        ex, ey = hx + 22, hy - 30
        mira = math.sin(t * 5.3) * .7 + math.sin(t * 2.1) * .3 if mira is None else mira
        if ojos > .05:
            c.drawOval(skia.Rect(ex - 20, ey - 11 * ojos, ex + 20, ey + 11 * ojos), relleno("#FFFFFF"))
            c.drawCircle(ex + 9 * mira, ey, 7 * min(1, ojos * 1.4), relleno("#2B1A10"))
        else:
            c.drawLine(ex - 18, ey, ex + 18, ey, trazo("#3A2418", 4))
        c.drawLine(hx + 26, hy + 14, hx + 40, hy + 14, trazo("#8A4A3A", 4))                          # boca
        if azul > 0:
            c.drawRRect(rrc(x + 220, y + 10, 660, 210, 50), relleno("#3D7BFF", .28 * azul))

    def candado(c, x, y, a, roto=0.0):
        if a <= 0: return
        c.save(); c.translate(x, y - 40 * roto); c.rotate(25 * roto); s_ = .7 + .3 * a; c.scale(s_, s_)
        c.drawArc(skia.Rect(-17, -40 - 14 * roto, 17, -6 - 14 * roto), 180, 180, False, trazo("#D8DCE6", 7, a))
        c.drawRRect(rrc(0, 0, 46, 38, 8), relleno("#F2C14E", a)); c.drawCircle(0, -2, 5, relleno("#5A3E08", a))
        c.restore()

    # ---------------------------------------------------------------- escenas
    def e_paralisis(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; cierre = s.get("modo") == "cierre"
        fondo_cuarto(c, t)
        px, py = 300, 880
        tq, tg, ts, tn, td = (tw(self, e, s, k) for k in ("quieto_word", "grito_word", "sombra_word", "nombre_word", "dedo_word"))
        dedo = 0.0
        if cierre:
            dedo = .5 + .5 * math.sin((t - td) * 9) if td < t < td + 1.2 else 0.0
        # sombra en la puerta
        if not cierre and t > ts:
            a = TI.clamp((t - ts) / .9) * (.85 + .15 * math.sin(t * 6))
            c.drawCircle(820, 520, 44, relleno("#000000", a)); c.drawRRect(rrc(820, 720, 130, 330, 60), relleno("#000000", a))
            for sx in (-1, 1): c.drawCircle(820 + sx * 15, 515, 5, relleno("#FF4A4A", a * (1 if (t * .9) % 1 > .08 else .1)))
        c.save(); c.translate(500, 860); c.scale(1.32, 1.32); c.translate(-500, -860)   # persona y cama grandes
        persona(c, t, px, py, dedo=dedo)
        # candados: gancho → aparecen; cierre → ya puestos y saltan con el dedo
        pos = [(px + 345, py - 40), (px + 270, py - 70), (px + 520, py - 30)]
        for j, (x, y) in enumerate(pos):
            if cierre:
                ub = TI.clamp((t - td - .5 - .12 * j) / .45)
                a = 1 - ub
                candado(c, x, y, a, roto=ub)
                if 0 < ub < 1:
                    for q in range(6):
                        an = q * 1.05 + j; rr = 30 + 70 * ub
                        c.drawCircle(x + rr * math.cos(an), y + rr * math.sin(an), 5 * (1 - ub), relleno("#FFE15A", 1 - ub))
            else:
                candado(c, x, y, TI.clamp((t - tq - .15 * j) / .25))
        # bocadillo de grito vacío
        if not cierre and t > tg:
            ua = aparece(t - tg, .2) * TI.clamp((tg + 2.2 - t) / .3)
            bx, by = px + 160, py - 210
            c.drawRRect(rrc(bx, by, 170, 90, 40), relleno("#FFFFFF", .92 * ua)); c.drawPath(skia.Path.Polygon([(bx - 50, by + 35), (bx - 20, by + 40), (bx - 95, by + 95)], True), relleno("#FFFFFF", .92 * ua))
            for k in range(3): c.drawCircle(bx - 40 + 40 * k, by, 9, relleno("#7A70B8", ua * (.4 + .6 * ((t * 3 + k * .33) % 1))))
        # sudor (arranque en acción desde el fotograma 0, gancho)
        if not cierre:
            for k in range(2):
                u = ((dt0 * .7 + k * .5) % 1)
                c.drawOval(skia.Rect(px + 10 + 30 * k - 6, py - 95 + 60 * u - 10, px + 10 + 30 * k + 6, py - 95 + 60 * u + 10), relleno("#9FD8FF", .8 * (1 - u)))
        c.restore()
        if not cierre and t > tn:
            self.pildora(c, s.get("nombre_txt", "PARÁLISIS DEL SUEÑO"), CX, 1110, S, aparece(t - tn, .15), fnt=self.F["pillb"], fondo="#5A2A8A")

    def e_interruptor(self, c, e, t, S):
        s = e["spec"]
        ta, tsn, tdp = (tw(self, e, s, k) for k in ("apaga_word", "sueno_word", "despierta_word"))
        c.drawRect(skia.Rect(-60, -60, W + 60, 1300), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1200)], [color("#16224A"), color("#070B1C")])))
        # cerebro
        on = TI.clamp((t - tdp) / .4); bx, by = CX, 300
        c.drawOval(skia.Rect(bx - 150, by - 100, bx + 150, by + 100), skia.Paint(AntiAlias=True, Color=color("#FFD23F", .45 * on), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40)))
        c.drawOval(skia.Rect(bx - 130, by - 85, bx + 130, by + 85), relleno("#F4A3B8" if on < .5 else "#FFC2D0"))
        for k in range(5): c.drawArc(skia.Rect(bx - 110 + 40 * k, by - 60, bx - 60 + 40 * k, by + 40), 200, 140, False, trazo("#C96A88", 6))
        texto(c, "MENTE " + ("ON" if on > .5 else "…"), bx, by + 130, F(800, 40), "#7CFFB0" if on > .5 else "#8A93B8")
        # panel con palanca
        off = TI.clamp((t - ta) / .3); pyp = 620
        c.drawRRect(rrc(CX, pyp, 420, 170, 26), relleno("#0D1430")); c.drawRRect(rrc(CX, pyp, 420, 170, 26), trazo("#3D7BFF", 4))
        texto(c, "MÚSCULOS", CX - 70, pyp - 40, F(800, 40), "#FFFFFF")
        texto(c, "ON" if off < .5 else "OFF", CX - 70, pyp + 30, F(900, 52), "#7CFFB0" if off < .5 else "#FF5A5A")
        ang = math.radians(-50 + 100 * _io(off)); kx, ky = CX + 120, pyp + 30
        c.drawRRect(rrc(kx, ky, 70, 110, 30), relleno("#1C2550"))
        c.drawLine(kx, ky, kx + 70 * math.sin(ang), ky - 70 * math.cos(ang), trazo("#D8DCE6", 14)); c.drawCircle(kx + 70 * math.sin(ang), ky - 70 * math.cos(ang), 18, relleno("#FF5A5A" if off > .5 else "#7CFFB0"))
        # persona dormida + sueño
        c.save(); c.translate(160, 0)
        persona(c, t, 150, 990, ojos=1.0 if t > tdp else 0.0, azul=off, mira=0.0)
        c.restore()
        if t > tsn:
            ua = aparece(t - tsn, .25) * (1 - TI.clamp((t - tdp) / .3))
            bx2, by2 = 620, 830
            c.drawOval(skia.Rect(bx2 - 150, by2 - 75, bx2 + 150, by2 + 75), relleno("#FFFFFF", .9 * ua))
            for k, (x_, y_, r_) in enumerate(((bx2 - 170, by2 + 90, 14), (bx2 - 200, by2 + 120, 9))): c.drawCircle(x_, y_, r_, relleno("#FFFFFF", .9 * ua))
            ph = t * 9; fx = bx2 - 60 + 120 * ((t * .35) % 1)
            c.drawCircle(fx, by2 - 35, 13, relleno("#3D3A6E", ua))
            c.drawLine(fx, by2 - 22, fx, by2 + 15, trazo("#3D3A6E", 7, ua))
            for sg in (-1, 1):
                c.drawLine(fx, by2 + 15, fx + 18 * math.sin(ph) * sg, by2 + 48, trazo("#3D3A6E", 7, ua))
                c.drawLine(fx, by2 - 10, fx - 16 * math.sin(ph) * sg, by2 + 10, trazo("#3D3A6E", 6, ua))
        if t > tdp:
            self.pildora(c, "CUERPO: OFF", CX + 110, 1120, S, aparece(t - tdp - .3, .15), fnt=self.F["pillb"], fondo="#7A1E2A")

    def e_personas(self, c, e, t, S):
        s = e["spec"]; t8, te = tw(self, e, s, "ocho_word"), tw(self, e, s, "estudiantes_word")
        c.drawRect(skia.Rect(-60, -60, W + 60, 1300), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1200)], [color("#1B1840"), color("#07061A")])))
        est = t > te; n_on = 28 if est else 8; t_on = te if est else t8
        rng = np.random.default_rng(24); orden = rng.permutation(100)
        x0, y0, dx, dy = CX - 360, 250, 80, 72
        for i in range(100):
            fx, fy = x0 + dx * (i % 10), y0 + dy * (i // 10)
            rk = int(np.where(orden == i)[0][0]); lit = rk < n_on and t > t_on + .03 * rk
            ap = aparece(t - e["t0"] - .004 * i, .2)
            col = "#FFD23F" if lit else "#4A4680"
            c.drawCircle(fx, fy - 16, 11, relleno(col, ap)); c.drawRRect(rrc(fx, fy + 10, 26, 30, 10), relleno(col, ap))
            if est and lit: c.drawRect(skia.Rect(fx - 14, fy - 32, fx + 14, fy - 27), relleno("#FFFFFF", ap))
        if t > t8:
            u = aparece(t - t_on, .2); k = resorte(t - t_on, 9, 12)
            c.save(); c.translate(CX, 1010); c.scale(.85 + .15 * k, .85 + .15 * k)
            texto(c, f"{n_on} DE CADA 100", 0, 0, F(900, 84), "#FFD23F", alfa=u)
            texto(c, "ESTUDIANTES" if est else "PERSONAS, ALGUNA VEZ", 0, 80, F(800, 38), "#FFFFFF", alfa=u)
            c.restore()

    def e_consejos(self, c, e, t, S):
        s = e["spec"]; tsg, tin = tw(self, e, s, "segundos_word"), tw(self, e, s, "inofensivo_word")
        c.drawRect(skia.Rect(-60, -60, W + 60, 1300), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1200)], [color("#1E1A4A"), color("#08071C")])))
        for k, it in enumerate(s.get("items", [])):
            ti = self.ta(it["word"], e); u = aparece(t - ti, .2); k_ = resorte(t - ti, 10, 13)
            if u <= 0: continue
            y = 260 + 200 * k; x = CX - 30 + 60 * (1 - k_)
            c.drawRRect(rrc(x, y, 700, 160, 30), relleno("#141A3A", .95 * u)); c.drawRRect(rrc(x, y, 700, 160, 30), trazo("#6A5ACD", 4, u))
            ix = x - 250
            if it["tipo"] == "poco":
                c.drawRRect(rrc(ix, y, 90, 50, 10), trazo("#FFFFFF", 5, u)); c.drawRect(skia.Rect(ix - 38, y - 18, ix - 20, y + 18), relleno("#FF5A5A", u))
                c.drawRect(skia.Rect(ix + 45, y - 10, ix + 54, y + 10), relleno("#FFFFFF", u))
            elif it["tipo"] == "arriba":
                c.drawRRect(rrc(ix, y + 20, 130, 30, 10), relleno("#5B4BC4", u)); c.drawCircle(ix - 50, y - 5, 20, relleno("#F2C9A5", u))
                texto(c, "↑", ix - 50, y - 45, F(900, 36), "#FFD23F", alfa=u)
            else:
                c.drawCircle(ix, y, 42, trazo("#FFFFFF", 5, u)); an = t * 4
                c.drawLine(ix, y, ix + 30 * math.cos(an), y + 30 * math.sin(an), trazo("#FFD23F", 5, u)); c.drawLine(ix, y, ix + 20 * math.cos(-an * 1.7), y + 20 * math.sin(-an * 1.7), trazo("#FFFFFF", 5, u))
            texto(c, it["txt"], x - 160, y, F(800, 46), "#FFFFFF", alinear="i", alfa=u)
        if t > tsg:
            u = aparece(t - tsg, .2)
            c.drawRRect(rrc(CX, 920, 520, 90, 45), relleno("#2A2060", u)); texto(c, "DE SEGUNDOS A 2 MIN", CX, 920, F(800, 40), "#FFFFFF", alfa=u)
        if t > tin:
            u = aparece(t - tin, .15); k = resorte(t - tin, 9, 11)
            c.save(); c.translate(CX + 170, 1060); c.rotate(-8); c.scale(.7 + .3 * k, .7 + .3 * k)
            c.drawRRect(rrc(0, 0, 360, 86, 14), trazo("#3DDC84", 7, u)); texto(c, "INOFENSIVO", 0, 0, F(900, 44), "#3DDC84", alfa=u)
            c.restore()

    # ---------------------------------------------------------------- efectos
    def efectos_paralisis(self, e, pon, libre):
        s = e["spec"]; tp = s["tipo"]; sf = lambda tt, n, v: self.sfx(TI.f_de_t(max(0, tt)), n, v)
        g = lambda k: self.ta(s[k], e) if s.get(k) else None
        if tp == "paralisis":
            if s.get("modo") == "cierre":
                sf(e["t0"] + .05, "latido", .5)
                if g("dedo_word") is not None:
                    sf(g("dedo_word"), "toc", .6)
                    for j in range(3): sf(g("dedo_word") + .5 + .12 * j, "candado", .9)
                    sf(g("dedo_word") + .7, "destello", .5)
            else:
                sf(0.02, "latido", .6)
                if g("quieto_word") is not None:
                    for j in range(3): sf(g("quieto_word") + .15 * j, "candado", .9)
                if g("grito_word") is not None: sf(g("grito_word") + .1, "susurro", .5)
                if g("sombra_word") is not None: sf(g("sombra_word") - .1, "zumbido", .5); sf(g("sombra_word") + .4, "latido", .6)
                if g("nombre_word") is not None: sf(g("nombre_word") - .15, "desliz", .5); sf(g("nombre_word") + .1, "pop", .5)
        if tp == "interruptor":
            if g("apaga_word") is not None: sf(g("apaga_word"), "palanca", 1.0)
            if g("sueno_word") is not None: sf(g("sueno_word") - .1, "pop", .5); sf(g("sueno_word") + .2, "paso", .4)
            if g("despierta_word") is not None: sf(g("despierta_word"), "electrico", .5); sf(g("despierta_word") + .3, "pop", .5)
        if tp == "personas":
            sf(e["t0"] + .1, "barrido", .5)
            if g("ocho_word") is not None: sf(g("ocho_word"), "destello", .5); sf(g("ocho_word") + .25, "pop", .6)
            if g("estudiantes_word") is not None: sf(g("estudiantes_word"), "barrido", .5); sf(g("estudiantes_word") + .5, "pop", .6)
        if tp == "consejos":
            for it in s.get("items", []): sf(self.ta(it["word"], e) - .2, "desliz", .6); sf(self.ta(it["word"], e) + .05, "pop", .5)
            if g("segundos_word") is not None: sf(g("segundos_word"), "tictic", .6)
            if g("inofensivo_word") is not None: sf(g("inofensivo_word"), "sello", .9)

    for k, fn in (("paralisis", e_paralisis), ("interruptor", e_interruptor), ("personas", e_personas), ("consejos", e_consejos)):
        setattr(V, "e_" + k, fn); setattr(V, "efectos_" + k, efectos_paralisis)
