"""Escenas del documental 26 («Cada vez que escribes con un lápiz, rompes capas de grafeno»).

Piezas reutilizables:
  G["lapiz"](c, x, y, largo, ang, a)         lápiz hexagonal amarillo con punta afilada; (x, y) = punta de grafito; ang en grados (0 = goma a la derecha).
  G["red_hex"](c, w, h, b, a, col, atomos)   red hexagonal de carbono (enlaces + átomos) centrada en 0,0 y recortada a w×h (b = enlace en px).
  G["hoja_iso"](c, x, y, w, a, col, brillo)  una hoja de átomos en perspectiva isométrica (rombo con la red dentro).
  G["gato"](c, x, y, s, a, t, bigote)        gato sentado (bigote 0..1 resalta un bigote).

lapiz     hoja de papel en la mesa y el lápiz gigante que escribe una firma. modo "gancho": escribe desde el fotograma 0; capas_word = lupa
          sobre el trazo con hojas que se despegan; super_word = píldora SUPERMATERIAL; preg_word = «?» que salta. modo "cierre": el trazo
          se rebobina (el lápiz vuelve por la firma) y acaba vacío, igual que el fotograma 0 (bucle).
mina      lápiz gigante en horizontal con ventana de corte: plomo_word (píldora PLOMO tachada), grafito_word (núcleo brilla + etiqueta),
          arcilla_word (granos marrones + etiqueta «+ ARCILLA»).
libro     pila isométrica de hojas de carbono que se va formando; libro_word (píldora COMO UN LIBRO), hojas_word (las hojas se separan
          como páginas), atomo_word (corte de lado con un átomo y la cota «1 ÁTOMO DE GROSOR»).
desliz    vista de lado: punta de grafito (capas) que roza el papel; roza_word empieza a moverse, suelta_word se sueltan copos que se
          quedan en el papel, escribe_word píldora «POR ESO ESCRIBE ✓».
millones  regla con 1 mm ampliado y rayitas que se llenan; mm_word cota, cuenta_word..fin_word contador que rueda hasta 3.000.000.
cinta     bloque de grafito y cinta adhesiva: anio_word chapa 2004, cinta_word la cinta baja, se pega y arranca una hoja; grafeno_word la
          hoja brilla con su red y etiqueta GRAFENO; nobel_word medalla dorada + píldora NOBEL DE FÍSICA 2010.
hamaca    dos postes y una hamaca de red hexagonal: acero_word píldora «MÁS FUERTE QUE EL ACERO», hamaca_word etiqueta 1 m², gato_word
          el gato cae y la red se hunde un poco, bigote_word el bigote brilla y píldora «PESA COMO 1 BIGOTE».
"""
import math

import numpy as np
import skia


def instalar(V, G):
    TI, texto, ancho, fuente, color, relleno, trazo, rrc = (G[k] for k in ("TI", "texto", "ancho", "fuente", "color", "relleno", "trazo", "rrc"))
    resorte, aparece, CX, AU, W = G["resorte"], G["aparece"], G["CX"], G["AU"], G["W"]
    SUP = G["SUP"]
    SUP.setdefault("grafito", dict(a="#2E3340", b="#0E1016", txt="#FFFFFF", sub="#D5DAE6", acc="#FFD23F", tierra="#262B36", borde="#8A93A8", grid=False))
    SUP.setdefault("pizarra", dict(a="#16454F", b="#06171B", txt="#FFFFFF", sub="#CBEFF3", acc="#FFD23F", tierra="#123A42", borde="#5FB8C4", grid=False))
    FNT = {}

    def F(peso, px):
        k = (peso, px)
        if k not in FNT: FNT[k] = fuente("Inter", peso, px)
        return FNT[k]

    def tw(self, e, s, k):
        return self.ta(s[k], e) if s.get(k) else 1e9

    def _io(u): u = TI.clamp(u); return u * u * (3 - 2 * u)
    def lin(x0, y0, x1, y1, cols, a=1.0, pos=None):
        return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [color(x, a) for x in cols], pos))
    def blur(col, a, s): return skia.Paint(AntiAlias=True, Color=color(col, a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s))

    def check(c, x, y, r, a, col="#3DDC84"):
        if a <= 0 or r <= 0: return
        c.drawCircle(x, y, r, relleno(col, a))
        p = skia.Path(); p.moveTo(x - r * .45, y); p.lineTo(x - r * .1, y + r * .35); p.lineTo(x + r * .5, y - r * .35)
        c.drawPath(p, trazo("#FFFFFF", r * .22, a))

    def pill_pop(self, c, txt, x, y, S, u, k, fnt, fondo):
        """Píldora con escala de resorte alrededor de su centro real (pildora() ajusta x a la zona segura en coordenadas absolutas)."""
        w = ancho(txt, fnt) + 44; xr = min(max(x, 40 + w / 2), 950 - w / 2); sc = .7 + .3 * k
        c.save(); c.translate(xr, y); c.scale(sc, sc); c.translate(-xr, -y)
        r = self.pildora(c, txt, xr, y, S, u, fnt=fnt, fondo=fondo); c.restore(); return r

    # ---------------------------------------------------------------- fondo común (degradado + viñeta + motas)
    def fondo(c, t, S, seed=0):
        c.drawRect(skia.Rect(-80, -80, W + 80, 1320), lin(0, 0, 0, 1250, [S["a"], S["b"]]))
        c.drawCircle(CX, 560, 560, blur("#FFFFFF", .06, 150))
        for k in range(16):
            rng = np.random.default_rng(seed * 31 + k)
            x0, y0, r = rng.random() * W, rng.random() * 1150, 3 + rng.random() * 10
            x = (x0 + 12 * math.sin(t * .4 + k)) % W; y = (y0 - t * (5 + 5 * rng.random())) % 1180
            c.drawCircle(x, y, r, blur("#FFFFFF", .04 + .04 * math.sin(t * 1.2 + k), r * .8))
        c.drawRect(skia.Rect(-80, -80, W + 80, 1320), skia.Paint(Shader=skia.GradientShader.MakeRadial((CX, 640), 900, [color("#000000", 0), color("#000000", .45)], [.55, 1.0])))

    def banda(c):
        """Degradado oscuro bajo la franja de texto cuando la escena tiene superficies claras abajo."""
        c.drawRect(skia.Rect(-80, 1060, W + 80, 1330), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 1060), (0, 1190)], [color("#0B0D12", 0), color("#0B0D12", .92)])))

    # ---------------------------------------------------------------- pieza: red hexagonal de carbono
    _RED = {}

    def _red(w, h, b):
        k = (int(w), int(h), round(b, 1))
        if k in _RED: return _RED[k]
        pth = skia.Path(); at = []
        dx, dy = b * math.sqrt(3), b * 1.5
        nx, ny = int(w / dx) + 3, int(h / dy) + 3
        pts = set()
        for j in range(-ny, ny + 1):
            for i in range(-nx, nx + 1):
                cx_ = i * dx + (dx / 2 if j % 2 else 0); cy_ = j * dy
                v = [(cx_ + b * math.cos(math.radians(90 + 60 * q)), cy_ + b * math.sin(math.radians(90 + 60 * q))) for q in range(6)]
                if abs(cx_) > w / 2 + b or abs(cy_) > h / 2 + b: continue
                pth.addPoly([skia.Point(*p) for p in v], True)
                for p in v: pts.add((round(p[0], 1), round(p[1], 1)))
        at = [p for p in pts if abs(p[0]) <= w / 2 + 1 and abs(p[1]) <= h / 2 + 1]
        _RED[k] = (pth, at); return _RED[k]

    def red_hex(c, w, h, b, a=1.0, col="#9FE8FF", atomos=True, r_at=None):
        if a <= 0: return
        pth, at = _red(w, h, b)
        c.save(); c.clipRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), skia.ClipOp.kIntersect, True)
        c.drawPath(pth, trazo(col, max(1.2, b * .16), .75 * a))
        if atomos:
            r = r_at or b * .22
            pa = relleno(col, a); pb = relleno("#FFFFFF", .7 * a)
            for (x, y) in at:
                c.drawCircle(x, y, r, pa); c.drawCircle(x - r * .3, y - r * .3, r * .35, pb)
        c.restore()

    def hoja_iso(c, x, y, w, a=1.0, col="#9FE8FF", brillo=0.0, b=None, base="#1D2A3A"):
        """Hoja cuadrada de átomos vista en isométrico (rombo de w de ancho y w/2 de alto) centrada en (x, y)."""
        if a <= 0: return
        c.save(); c.translate(x, y); c.scale(1, .5); c.rotate(45)
        s = w / math.sqrt(2)
        if brillo > 0: c.drawRect(skia.Rect(-s / 2 - 14, -s / 2 - 14, s / 2 + 14, s / 2 + 14), blur(col, .45 * brillo * a, 26))
        c.drawRect(skia.Rect(-s / 2, -s / 2, s / 2, s / 2), relleno(base, .82 * a))
        red_hex(c, s, s, b or s / 11, a, col)
        c.drawRect(skia.Rect(-s / 2, -s / 2, s / 2, s / 2), trazo(col, 3, .8 * a))
        c.restore()

    G["red_hex"] = red_hex; G["hoja_iso"] = hoja_iso

    # ---------------------------------------------------------------- pieza: lápiz
    def lapiz(c, x, y, largo=560, ang=40.0, a=1.0, grosor=74):
        """Punta (grafito) en (x, y); el cuerpo sube hacia ang grados (0 = hacia la derecha, + = hacia arriba)."""
        if a <= 0: return
        g = grosor; cono = g * 1.45; cuerpo = largo - cono - g * .9 - g * .55
        c.save(); c.translate(x, y); c.rotate(-ang)
        c.drawRRect(rrc(largo / 2 + 18, 26, largo, g * .7, g * .35), blur("#000000", .35 * a, 18))       # sombra
        # cono de madera + grafito
        p = skia.Path(); p.moveTo(0, 0); p.lineTo(cono, -g / 2); p.lineTo(cono, g / 2); p.close()
        c.drawPath(p, lin(0, -g / 2, 0, g / 2, ["#F3D3A6", "#E2B47E", "#B98550"], a))
        for q in (-1, 0, 1):
            c.drawLine(cono, q * g / 3, cono * .28, q * g * .08, trazo("#9A6A3A", 2, .35 * a))
        pg = skia.Path(); pg.moveTo(0, 0); pg.lineTo(cono * .3, -g * .15); pg.lineTo(cono * .3, g * .15); pg.close()
        c.drawPath(pg, lin(0, -g * .15, 0, g * .15, ["#5A5F6A", "#2A2D34", "#16181D"], a))
        c.drawLine(cono * .05, -1, cono * .25, -g * .1, trazo("#C9D0DD", 2, .6 * a))
        # dientes del afilado
        dz = skia.Path(); dz.moveTo(cono, -g / 2)
        for q in range(7): dz.lineTo(cono - (8 if q % 2 == 0 else 0), -g / 2 + g * (q + 1) / 7)
        dz.lineTo(cono + 4, g / 2); dz.lineTo(cono + 4, -g / 2); dz.close()
        # cuerpo hexagonal (3 caras)
        x0, x1 = cono, cono + cuerpo
        for k, (ya, yb, cols) in enumerate(((-g / 2, -g / 6, ["#FFE27A", "#FFD23F"]), (-g / 6, g / 6, ["#FFC21A", "#F5B400"]), (g / 6, g / 2, ["#E09A00", "#B97A00"]))):
            c.drawRect(skia.Rect(x0, ya, x1, yb), lin(0, ya, 0, yb, cols, a))
        c.drawPath(dz, relleno("#FFD23F", a))
        c.drawLine(x0 + 4, -g / 6, x1, -g / 6, trazo("#C98E00", 1.5, .6 * a)); c.drawLine(x0 + 4, g / 6, x1, g / 6, trazo("#9A6A00", 1.5, .6 * a))
        c.drawRect(skia.Rect(x0 + 10, -g / 2 + 4, x1 - 6, -g / 2 + 9), relleno("#FFFFFF", .35 * a))           # reflejo
        # virola metálica + goma
        fx = x1; fw = g * .9
        c.drawRect(skia.Rect(fx, -g / 2 - 2, fx + fw, g / 2 + 2), lin(0, -g / 2, 0, g / 2, ["#F2F4F8", "#A9B0BE", "#6C7384"], a))
        for q in range(4): c.drawLine(fx + fw * (q + 1) / 5, -g / 2, fx + fw * (q + 1) / 5, g / 2, trazo("#5A6070", 2, .5 * a))
        gx = fx + fw
        c.drawRRect(rrc(gx + g * .25, 0, g * .6, g + 2, g * .22), lin(0, -g / 2, 0, g / 2, ["#FFA3B0", "#FF7A8E", "#D9506A"], a))
        c.restore()

    G["lapiz"] = lapiz

    # ---------------------------------------------------------------- pieza: gato sentado
    def gato(c, x, y, s=1.0, a=1.0, t=0.0, bigote=0.0):
        """(x, y) = base del gato (donde se sienta)."""
        if a <= 0: return
        c.save(); c.translate(x, y); c.scale(s, s)
        col, osc, cla = "#F29A4A", "#C96A24", "#FFD2A6"
        cola = skia.Path(); cola.moveTo(70, -20); cola.cubicTo(150, -10, 150, -120, 110 + 10 * math.sin(t * 2.2), -170)
        c.drawPath(cola, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=24, StrokeCap=skia.Paint.kRound_Cap, Color=color(osc, a)))
        c.drawOval(skia.Rect(-85, -170, 85, 0), lin(0, -170, 0, 0, [col, osc], a))                       # cuerpo
        c.drawOval(skia.Rect(-45, -130, 45, -10), relleno(cla, .8 * a))                                   # pecho
        for sx in (-1, 1): c.drawOval(skia.Rect(sx * 45 - 26, -24, sx * 45 + 26, 4), relleno(cla, a))   # patitas
        hy = -215
        for sx in (-1, 1):                                                                                  # orejas
            p = skia.Path(); p.moveTo(sx * 30, hy - 50); p.lineTo(sx * 70, hy - 105); p.lineTo(sx * 78, hy - 30); p.close(); c.drawPath(p, relleno(osc, a))
            p2 = skia.Path(); p2.moveTo(sx * 42, hy - 52); p2.lineTo(sx * 66, hy - 88); p2.lineTo(sx * 70, hy - 45); p2.close(); c.drawPath(p2, relleno("#FFB3B8", a))
        c.drawOval(skia.Rect(-82, hy - 75, 82, hy + 62), lin(0, hy - 75, 0, hy + 62, [col, osc], a))
        for q in range(3): c.drawLine(-12 + 12 * q, hy - 72, -10 + 12 * q, hy - 46, trazo(osc, 6, .7 * a))  # rayas
        parp = 1 if (t % 3.1) > .12 else .15
        for sx in (-1, 1):
            c.drawOval(skia.Rect(sx * 32 - 15, hy - 10 - 17 * parp, sx * 32 + 15, hy - 10 + 17 * parp), relleno("#2B3A12", a))
            c.drawOval(skia.Rect(sx * 32 - 5, hy - 10 - 13 * parp, sx * 32 + 5, hy - 10 + 13 * parp), relleno("#0A0A0A", a))
            c.drawCircle(sx * 32 + 5, hy - 16, 4 * parp, relleno("#FFFFFF", a))
        c.drawPath(skia.Path.Polygon([(-9, hy + 14), (9, hy + 14), (0, hy + 24)], True), relleno("#E8707E", a))
        c.drawLine(0, hy + 24, -10, hy + 34, trazo("#5A2A10", 3, a)); c.drawLine(0, hy + 24, 10, hy + 34, trazo("#5A2A10", 3, a))
        for sx in (-1, 1):
            for q in range(3):
                y0 = hy + 18 + q * 9; hl = bigote if (sx == 1 and q == 0) else 0
                if hl > 0: c.drawLine(sx * 34, y0, sx * 128, y0 - 14 + q * 12, trazo("#FFE15A", 12, .55 * hl * a))
                c.drawLine(sx * 34, y0, sx * 128, y0 - 14 + q * 12, trazo("#FFE15A" if hl > .5 else "#FFFFFF", 3 + 2 * hl, .9 * a))
        c.restore()

    G["gato"] = gato

    # ---------------------------------------------------------------- escena: lápiz que escribe (gancho / cierre)
    PX0, PY0, PANCHO = 200, 955, 440

    def firma(u):
        """Punto de la firma (bucles de cursiva) para u en 0..1."""
        n = 5.0; ph = 2 * math.pi * n * u
        x = PX0 + PANCHO * u - 34 * math.sin(ph) + 18 * math.sin(ph * .5)
        y = PY0 - 46 * (1 - math.cos(ph)) * (0.75 + .25 * math.sin(u * 7)) + 18 * math.sin(u * 3.1)
        return x, y

    def papel(c, a=1.0):
        c.save(); c.translate(CX, 880); c.rotate(-3)
        c.drawRRect(rrc(18, 30, 860, 640, 10), blur("#000000", .45 * a, 26))
        c.drawRRect(rrc(0, 0, 860, 640, 10), lin(0, -320, 0, 320, ["#FFFCF2", "#F1E9D6"], a))
        for k in range(14): c.drawLine(-430, -250 + 40 * k, 430, -250 + 40 * k, trazo("#8EB4E8", 2, .5 * a))
        c.drawLine(-330, -320, -330, 320, trazo("#E88A8A", 2.5, .6 * a))
        c.restore()

    def trazo_firma(c, p0, p1, a=1.0, grosor=9):
        if p1 <= p0: return
        pth = skia.Path(); n = max(2, int(260 * (p1 - p0)))
        for i in range(n + 1):
            x, y = firma(p0 + (p1 - p0) * i / n)
            (pth.moveTo if i == 0 else pth.lineTo)(x, y)
        pp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=grosor, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Color=color("#3A3E48", .92 * a))
        c.drawPath(pth, pp)
        pp2 = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=grosor * .35, StrokeCap=skia.Paint.kRound_Cap, Color=color("#9AA2B2", .45 * a))
        c.save(); c.translate(-1.5, -2); c.drawPath(pth, pp2); c.restore()

    def e_lapiz(self, c, e, t, S):
        s = e["spec"]; cierre = s.get("modo") == "cierre"
        fondo(c, t, S, 3)
        # mesa: vetas oscuras
        for k in range(10): c.drawLine(-80, 80 + 120 * k, W + 80, 92 + 120 * k, trazo("#000000", 3, .16))
        papel(c)
        if not cierre:
            p = _io((t - e["t0"]) / 3.2) * .62 + .38 * _io((t - e["t0"] - 3.2) / 2.6) if t > e["t0"] else 0
            p = min(1.0, p)
        else:
            fin = self.fin_s - .04; t0 = e["t0"]
            p = 1 - _io((t - t0) / max(.5, fin - t0))
            if t >= fin: p = 0.0
        trazo_firma(c, 0, p)
        x, y = firma(p)
        lev = 6 * math.sin(p * 40) if 0 < p < 1 else 0
        lapiz(c, x, y - 4 + lev * .3, 430, 50 + lev * .4)
        banda(c)
        if cierre: return
        tc, tsu, tq = tw(self, e, s, "capas_word"), tw(self, e, s, "super_word"), tw(self, e, s, "preg_word")
        if t > tc - .15:                                                     # lupa sobre el trazo
            u = resorte(t - tc + .15, 8, 11); a = TI.clamp((t - tc + .15) / .2)
            lx, ly, R = 560, 700, 190 * u
            fx, fy = firma(.3)
            c.drawLine(fx, fy, lx - R * .6, ly + R * .75, trazo("#FFFFFF", 2.5, .45 * a))
            c.drawLine(fx, fy, lx + R * .1, ly + R, trazo("#FFFFFF", 2.5, .45 * a))
            c.save(); c.translate(lx + R * .78, ly + R * .78); c.rotate(-45)
            c.drawRRect(rrc(0, 70 * u, 46 * u, 150 * u, 20 * u), lin(-23, 0, 23, 0, ["#5A3A24", "#8A5A34", "#4A2E1C"], a)); c.restore()
            c.drawCircle(lx, ly, R + 16, relleno("#C9CED8", a)); c.drawCircle(lx, ly, R + 6, relleno("#6C7384", a))
            c.save(); c.clipRRect(skia.RRect.MakeOval(skia.Rect(lx - R, ly - R, lx + R, ly + R)), skia.ClipOp.kIntersect, True)
            c.drawRect(skia.Rect(lx - R, ly - R, lx + R, ly + R), lin(0, ly - R, 0, ly + R, ["#1B2438", "#0A0F1C"], a))
            for k in range(5):                                               # hojas que se despegan
                dk = TI.clamp((t - tc - .25 - .22 * k) / .9)
                yy = ly + 70 - 30 * k - 50 * _io(dk) * (k >= 3)
                xx = lx - 10 + 70 * _io(dk) * (k >= 3) * (1 if k == 4 else .5)
                hoja_iso(c, xx, yy, 250 * u, a, "#7FE3FF" if k < 4 else "#FFD23F", brillo=.6 if k >= 3 else 0, b=11, base="#14304A")
            c.restore()
            c.drawCircle(lx, ly, R, trazo("#FFFFFF", 4, .7 * a))
            c.drawArc(skia.Rect(lx - R * .8, ly - R * .8, lx + R * .8, ly + R * .8), 200, 50, False, trazo("#FFFFFF", 8, .35 * a))
        if t > tsu:
            u = aparece(t - tsu, .15); k = resorte(t - tsu, 9, 12)
            c.drawRRect(rrc(CX, 430, 440, 84, 42), blur("#FFD23F", .5 * u, 22))
            pill_pop(self, c, "SUPERMATERIAL", CX, 430, S, u, k, F(900, 46), "#7A5A00")
        if t > tq:
            ds = t - tq; k = resorte(ds, 7, 9); u = aparece(ds, .1)
            c.save(); c.translate(820, 1060 - 20 * abs(math.sin(ds * 5)) * math.exp(-ds * 2)); c.scale(.4 + .6 * k, .4 + .6 * k)
            c.drawCircle(0, 0, 70, blur("#FFD23F", .4 * u, 26)); texto(c, "?", 0, 0, F(900, 150), "#FFD23F", alfa=u, sombra=(4, 12, .5)); c.restore()

    # ---------------------------------------------------------------- escena: la mina por dentro
    def e_mina(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, 4); dt0 = t - e["t0"]
        tp, tg, ta_ = tw(self, e, s, "plomo_word"), tw(self, e, s, "grafito_word"), tw(self, e, s, "arcilla_word")
        ent = _io(dt0 / .5)
        cy = 620; x0 = 70 - 600 * (1 - ent)
        c.save(); c.translate(0, 10 * math.sin(t * 1.3))
        lapiz(c, x0, cy, 880, 0, 1, 220)
        # ventana de corte en el cuerpo
        wx0, wx1, g = x0 + 340, x0 + 640, 220
        c.save(); c.clipRect(skia.Rect(wx0, cy - g / 2, wx1, cy + g / 2))
        c.drawRect(skia.Rect(wx0, cy - g / 2, wx1, cy + g / 2), lin(0, cy - g / 2, 0, cy + g / 2, ["#F3D3A6", "#D9A46C", "#B98550"]))
        for k in range(9): c.drawLine(wx0, cy - g / 2 + 12 + 24 * k, wx1, cy - g / 2 + 16 + 24 * k, trazo("#9A6A3A", 2, .35))
        hl = TI.clamp((t - tg) / .3)
        if hl > 0: c.drawRect(skia.Rect(wx0, cy - 50, wx1, cy + 50), blur("#9FE8FF", .5 * hl, 20))
        c.drawRect(skia.Rect(wx0, cy - 34, wx1, cy + 34), lin(0, cy - 34, 0, cy + 34, ["#6A707C", "#30343C", "#1A1C22"]))
        for k in range(26):                                                  # brillo del grafito
            rng = np.random.default_rng(400 + k); xx = wx0 + rng.random() * (wx1 - wx0); yy = cy - 30 + rng.random() * 60
            c.drawCircle(xx, yy, 2 + 2 * rng.random(), relleno("#DDE6F5", .25 + .35 * hl * (.5 + .5 * math.sin(t * 4 + k))))
        ua = TI.clamp((t - ta_) / .5)
        for k in range(18):                                                  # granos de arcilla
            rng = np.random.default_rng(500 + k); xx = wx0 + 20 + rng.random() * (wx1 - wx0 - 40); yy = cy - 24 + rng.random() * 48
            r = (5 + 4 * rng.random()) * resorte(t - ta_ - .03 * k, 9, 12) if t > ta_ + .03 * k else 0
            if r > 0: c.drawCircle(xx, yy, r, relleno("#B9773E", .95)); c.drawCircle(xx - r * .3, yy - r * .3, r * .35, relleno("#E8B07A", .9))
        c.restore()
        c.drawRect(skia.Rect(wx0, cy - g / 2, wx1, cy + g / 2), trazo("#FFFFFF", 3, .55))
        c.restore()
        if t > tp:                                                           # PLOMO tachado
            u = aparece(t - tp, .12); k = resorte(t - tp, 9, 12)
            x_, w_ = pill_pop(self, c, "PLOMO", CX, 370, S, u, k, F(900, 54), "#3A3E48")
            ux = TI.clamp((t - tp - .25) / .25)
            if ux > 0:
                c.drawLine(x_ - w_ / 2 - 10, 332, x_ - w_ / 2 - 10 + (w_ + 20) * ux, 408, trazo("#E5322D", 12, u))
            if ux > 0: texto(c, "Pb", CX + 210, 370, F(800, 40), "#8A93A8", alfa=u * .8)
        if t > tg:
            u = aparece(t - tg - .1, .15)
            c.drawLine(x0 + 490, cy - 40, x0 + 490, 860, trazo("#9FE8FF", 4, u)); c.drawCircle(x0 + 490, cy - 2, 9, relleno("#9FE8FF", u))
            self.pildora(c, "GRAFITO", x0 + 490, 900, S, u, fnt=F(900, 48), fondo="#1E4A6A")
        if t > ta_:
            u = aparece(t - ta_ - .25, .15)
            self.pildora(c, "+ ARCILLA", x0 + 490, 1010, S, u, fnt=F(800, 38), fondo="#7A4A20")

    # ---------------------------------------------------------------- escena: el grafito es un libro
    def e_libro(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, 5); dt0 = t - e["t0"]
        tl, th, tat = tw(self, e, s, "libro_word"), tw(self, e, s, "hojas_word"), tw(self, e, s, "atomo_word")
        n = 8; sep = 26 + 34 * _io((t - th) / .8)
        foco = _io((t - tat) / .6)
        bx, by = CX, 720 - 230 * foco
        ws = 560 - 180 * foco
        for k in range(n):
            ti = e["t0"] + .05 + .16 * k
            if t < ti: continue
            u = resorte(t - ti, 9, 12); a = TI.clamp((t - ti) / .12)
            yy = by + (n / 2 - k) * sep - 140 * (1 - u) + 4 * math.sin(t * 1.5 + k * .7)
            top = k == n - 1
            hoja_iso(c, bx, yy, ws, a * (1 - .5 * foco * (not top)), "#7FE3FF" if not top else "#FFD23F", brillo=(.4 + .3 * math.sin(t * 3)) * top * TI.clamp((t - th) / .5), b=14, base="#11263C")
        if t > tl and t < tat:
            u = aparece(t - tl, .15) * TI.clamp((tat - t) / .2)
            self.pildora(c, "COMO UN LIBRO", CX, 330, S, u, fnt=F(900, 48), fondo="#3A2A7A")
        if t > th:
            u = aparece(t - th - .3, .15)
            self.pildora(c, "HOJAS DE CARBONO", CX, 1080, S, u * TI.clamp(1 - foco * 4), fnt=F(800, 40), fondo="#1E4A6A")
        if foco > 0:                                                          # corte de lado: una hoja = una fila de átomos
            a = foco; y0 = 980
            c.drawRRect(rrc(CX, y0, 800, 200, 30), relleno("#0A0F1C", .85 * a)); c.drawRRect(rrc(CX, y0, 800, 200, 30), trazo("#FFD23F", 3, .6 * a))
            for i in range(13):
                x = CX - 330 + 55 * i; u = resorte(t - tat - .02 * i, 9, 12) if t > tat + .02 * i else 0
                if i < 12: c.drawLine(x, y0, x + 55, y0, trazo("#FFD23F", 5, .7 * a * TI.clamp(u)))
                c.drawCircle(x, y0, 17 * u, relleno("#FFD23F", a)); c.drawCircle(x - 5, y0 - 5, 6 * u, relleno("#FFFFFF", .8 * a))
            # cota
            uc = aparece(t - tat - .4, .15)
            xx = CX + 360
            c.drawLine(xx, y0 - 20, xx, y0 + 20, trazo("#FFFFFF", 4, uc)); c.drawLine(xx - 12, y0 - 20, xx + 12, y0 - 20, trazo("#FFFFFF", 4, uc)); c.drawLine(xx - 12, y0 + 20, xx + 12, y0 + 20, trazo("#FFFFFF", 4, uc))
            self.pildora(c, "1 ÁTOMO DE GROSOR", CX, y0 - 70, S, uc, fnt=F(900, 40), fondo="#7A5A00")

    # ---------------------------------------------------------------- escena: las hojas se sueltan en el papel
    def e_desliz(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, 6)
        tr, tsu, tes = tw(self, e, s, "roza_word"), tw(self, e, s, "suelta_word"), tw(self, e, s, "escribe_word")
        yp = 900                                                             # superficie del papel
        c.drawRect(skia.Rect(-80, yp, W + 80, 1200), lin(0, yp, 0, 1200, ["#F6EEDA", "#CDBF9E"]))
        for k in range(8):                                                   # fibras del papel
            rng = np.random.default_rng(600 + k); xx = rng.random() * W
            c.drawLine(xx, yp + 10 + 30 * rng.random(), xx + 140, yp + 14 + 30 * rng.random(), trazo("#B9A884", 2, .4))
        c.drawRect(skia.Rect(-80, 1150, W + 80, 1320), lin(0, 1150, 0, 1300, ["#000000", "#000000"], .0))
        mov = TI.clamp((t - tr + .1) / 2.4)
        px = 560 - 380 * _io(mov) + 6 * math.sin(t * 18) * (0 < mov < 1)
        # copos que se quedan en el papel (detrás de la punta)
        nfl = 9
        for k in range(nfl):
            tk = tsu - .2 + .22 * k
            if t < tk: continue
            u = _io((t - tk) / .35); fx = 560 - 45 * k - 10
            for q in range(2 + k % 2):
                yy = yp - 9 - 12 * q - 30 * (1 - u)
                c.drawRRect(rrc(fx + 6 * q, yy, 72 - 10 * q, 7, 3.5), relleno("#3A3E48", .95 * u))
                for j in range(5): c.drawCircle(fx + 6 * q - 28 + 14 * j, yy, 4, relleno("#9FE8FF", .8 * u))
        # punta de grafito (capas) vista de lado
        c.save(); c.translate(px, yp - 8)
        lapiz(c, 0, 0, 560, 58, 1, 150)
        c.restore()
        c.save(); c.translate(px, yp - 8)
        cl = skia.Path(); cl.moveTo(-6, 0); cl.lineTo(150, -190); cl.lineTo(240, -110); cl.close()
        c.save(); c.clipPath(cl, skia.ClipOp.kIntersect, True)
        for k in range(16):
            yy = -6 - 13 * k; off = 10 * math.sin(t * 6 + k) * (0 < mov < 1)
            c.drawRect(skia.Rect(-20 + off, yy - 4, 260 + off, yy + 4), relleno("#2E3240"))
            for j in range(18): c.drawCircle(-14 + off + 15 * j, yy, 3, relleno("#7FE3FF", .7))
        c.restore(); c.restore()
        banda(c)
        if t > tr - .1 and mov < 1:                                         # flechas de roce
            u = aparece(t - tr + .1, .12) * TI.clamp((1 - mov) / .1)
            for q in range(3):
                xx = px + 120 + 60 * q - (t * 300 % 60)
                c.drawLine(xx, yp + 40, xx + 40, yp + 40, trazo("#E5322D", 6, .7 * u))
            p = skia.Path(); p.moveTo(px + 110, yp + 30); p.lineTo(px + 90, yp + 40); p.lineTo(px + 110, yp + 50); p.close()
        if t > tsu:
            u = aparece(t - tsu - .5, .15)
            self.pildora(c, "SE QUEDAN EN EL PAPEL", CX, 380, S, u * TI.clamp((tes - t + .3) / .2), fnt=F(800, 40), fondo="#1E4A6A")
        if t > tes:
            u = aparece(t - tes, .15); k = resorte(t - tes, 9, 12)
            x_, w_ = pill_pop(self, c, "POR ESO ESCRIBE", CX - 40, 380, S, u, k, F(900, 46), "#1F7A4A")
            check(c, x_ + w_ / 2 + 46, 380, 36 * k, u)

    # ---------------------------------------------------------------- escena: 3 millones en 1 mm
    def e_millones(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, 7)
        tm, tc, tf = tw(self, e, s, "mm_word"), tw(self, e, s, "cuenta_word"), tw(self, e, s, "fin_word")
        ent = _io((t - e["t0"]) / .45)
        # regla
        ry = 820; c.save(); c.translate(0, 220 * (1 - ent))
        c.drawRRect(rrc(CX, ry, 860, 150, 16), lin(0, ry - 75, 0, ry + 75, ["#F2D98A", "#D9B456"]))
        c.drawRRect(rrc(CX, ry, 860, 150, 16), trazo("#8A6A1A", 3, .7))
        mm = 70
        for k in range(-6, 7):
            x = CX + k * mm; L = 60 if k % 5 == 0 else 36
            c.drawLine(x, ry - 75, x, ry - 75 + L, trazo("#3A2A10", 4 if k % 5 == 0 else 3))
        texto(c, "mm", CX + 380, ry + 40, F(800, 30), "#5A4210")
        c.restore()
        # 1 mm ampliado (lupa rectangular) con las hojas que se llenan
        um = resorte(t - tm, 8, 11) if t > tm else 0
        if um > 0:
            a = TI.clamp((t - tm) / .2)
            c.drawLine(CX, ry - 75, CX - 300 * um, 640, trazo("#FFFFFF", 2.5, .5 * a)); c.drawLine(CX + mm, ry - 75, CX + 300 * um, 640, trazo("#FFFFFF", 2.5, .5 * a))
            bx0, bx1, by0, by1 = CX - 300 * um, CX + 300 * um, 290, 640
            c.drawRRect(rrc(CX, (by0 + by1) / 2, 600 * um + 20, 370, 22), relleno("#0A0F1C", .9 * a))
            fill = _io((t - tc) / max(.6, tf - tc + .4)) if t > tc else 0
            nl = int(110 * fill)
            for i in range(nl):
                x = bx0 + 6 + (bx1 - bx0 - 12) * i / 110
                c.drawLine(x, by0 + 20, x, by1 - 20, trazo("#7FE3FF", 2.2, .85))
            c.drawRRect(rrc(CX, (by0 + by1) / 2, 600 * um + 20, 370, 22), trazo("#FFD23F", 4, .8 * a))
            texto(c, "1 MILÍMETRO", CX, 1000, F(900, 46), "#FFD23F", alfa=aparece(t - tm - .2, .12), tracking=.06, sombra=(3, 10, .4))
            if t > tc:
                v = int(round(3_000_000 * _io((t - tc) / max(.6, tf - tc + .25)) / 1000)) * 1000
                k = resorte(t - tf, 9, 12) if t > tf else 0
                c.save(); c.translate(CX, (by0 + by1) / 2); sc = 1 + .12 * math.sin(math.pi * TI.clamp(k)) * (t > tf); c.scale(sc, sc)
                c.drawRRect(rrc(0, 0, 660, 160, 30), blur("#000000", .6, 20))
                texto(c, f"{v:,}".replace(",", "."), 0, -12, F(900, 112), "#FFFFFF", tnum=True, sombra=(4, 14, .6))
                texto(c, "HOJAS", 0, 66, F(800, 34), "#7FE3FF", tracking=.12)
                c.restore()

    # ---------------------------------------------------------------- escena: cinta adhesiva y Nobel
    def e_cinta(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, 8)
        tan, tc, tg, tn = tw(self, e, s, "anio_word"), tw(self, e, s, "cinta_word"), tw(self, e, s, "grafeno_word"), tw(self, e, s, "nobel_word")
        # bloque de grafito (isométrico)
        bx, by = CX, 900
        c.drawOval(skia.Rect(bx - 330, by + 80, bx + 330, by + 150), blur("#000000", .5, 20))
        top = skia.Path.Polygon([(bx - 300, by), (bx, by - 120), (bx + 300, by), (bx, by + 120)], True)
        lf = skia.Path.Polygon([(bx - 300, by), (bx, by + 120), (bx, by + 220), (bx - 300, by + 100)], True)
        rt = skia.Path.Polygon([(bx + 300, by), (bx, by + 120), (bx, by + 220), (bx + 300, by + 100)], True)
        c.drawPath(lf, relleno("#2A2D34")); c.drawPath(rt, relleno("#1A1C22"))
        for k in range(8):
            c.drawLine(bx - 300, by + 12 * k, bx, by + 120 + 12 * k, trazo("#5A606C", 1.5, .5)); c.drawLine(bx + 300, by + 12 * k, bx, by + 120 + 12 * k, trazo("#4A505A", 1.5, .5))
        c.drawPath(top, lin(bx - 300, by - 120, bx + 300, by + 120, ["#7A8290", "#4A505C", "#30343C"]))
        c.drawLine(bx - 160, by - 30, bx + 40, by - 110, trazo("#FFFFFF", 6, .18 + .08 * math.sin(t * 2)))
        # cinta: baja, se pega y sube arrancando una hoja
        ub = _io((t - tc + .5) / .5); us = _io((t - tc - .25) / .7)
        if t > tc - .5:
            yb = by - 460 + 460 * ub - 300 * us
            if us > 0:                                                        # hoja arrancada pegada a la cinta
                gl = TI.clamp((t - tg) / .4)
                hoja_iso(c, bx, yb + 14, 380, 1, "#FFD23F" if gl > 0 else "#7FE3FF", brillo=gl * (.6 + .3 * math.sin(t * 4)), b=13, base="#30343C")
            c.save(); c.translate(bx, yb)
            c.drawRRect(rrc(0, -150, 170, 300, 8), relleno("#F5E6B8", .55)); c.drawRRect(rrc(0, -150, 170, 300, 8), trazo("#FFFFFF", 2, .5))
            for q in range(4): c.drawLine(-80, -260 + 90 * q, 80, -240 + 90 * q, trazo("#FFFFFF", 3, .12))
            c.restore()
            # rollo arriba
            ry_ = max(300, yb - 220); c.drawCircle(bx + 260, ry_, 80, relleno("#E9D8A0", .9)); c.drawCircle(bx + 260, ry_, 44, relleno("#8A7A50"))
            c.drawCircle(bx + 260, ry_, 80, trazo("#FFFFFF", 3, .4))
        if t > tan:
            u = aparece(t - tan, .15); k = resorte(t - tan, 9, 12)
            pill_pop(self, c, "2004", 250, 330, S, u, k, F(900, 56), "#1E4A6A")
        if t > tg:
            u = aparece(t - tg - .1, .15)
            self.pildora(c, "GRAFENO", CX + 230, 560, S, u * TI.clamp((tn - t) / .2 + 1) * (t < tn + .2), fnt=F(900, 50), fondo="#7A5A00")
        if t > tn:                                                            # medalla
            ds = t - tn; k = resorte(ds, 7, 10); u = aparece(ds, .1)
            mx, my = CX - 40, 410
            c.save(); c.translate(mx, my - 40 * (1 - k)); c.scale(.3 + .7 * k, .3 + .7 * k)
            c.drawLine(-50, -175, 0, -110, trazo("#2F6BFF", 26, u)); c.drawLine(50, -175, 0, -110, trazo("#E5322D", 26, u))
            c.drawCircle(0, 0, 135, blur("#FFD23F", .55 * u, 30))
            c.drawCircle(0, 0, 120, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((-40, -40), 200, [color("#FFF3B0", u), color("#E8B230", u), color("#A9741A", u)], [0, .55, 1])))
            c.drawCircle(0, 0, 96, trazo("#A9741A", 5, u))
            texto(c, "NOBEL", 0, -8, F(900, 44), "#6A4A0A", alfa=u, tracking=.06); texto(c, "2010", 0, 36, F(800, 30), "#6A4A0A", alfa=u, tnum=True)
            ang = (t * 90) % 360; c.drawArc(skia.Rect(-110, -110, 110, 110), ang, 30, False, trazo("#FFFFFF", 8, .45 * u))
            c.restore()
            self.pildora(c, "NOBEL DE FÍSICA 2010", CX, 1100, S, aparece(ds - .3, .15), fnt=F(900, 42), fondo="#7A5A00")

    # ---------------------------------------------------------------- escena: hamaca de grafeno con gato
    def e_hamaca(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, S, 9)
        tac, th, tg, tb = tw(self, e, s, "acero_word"), tw(self, e, s, "hamaca_word"), tw(self, e, s, "gato_word"), tw(self, e, s, "bigote_word")
        x0, x1, yh = 150, 890, 760
        ent = _io((t - e["t0"]) / .5)
        for x in (x0, x1):                                                    # postes
            c.drawRRect(rrc(x, 900, 34, 500 * ent, 10), lin(x - 17, 0, x + 17, 0, ["#6A4A2A", "#9A7046", "#5A3A1E"]))
            c.drawCircle(x, yh - 10, 18, relleno("#C9CED8"))
        c.drawOval(skia.Rect(60, 1130, 980, 1190), blur("#000000", .4, 18))
        ug = resorte(t - tg, 6, 8) if t > tg else 0
        sag = 70 + 50 * TI.clamp(ug) + 10 * math.sin(t * 1.6)
        # malla: tiras a lo largo con cosenos
        def yy(x, off=0): u = (x - x0) / (x1 - x0); return yh + off + sag * math.sin(math.pi * u)
        apar = TI.clamp((t - th + .2) / .5) if t > th - .2 else .35
        col = "#7FE3FF"
        for f in range(7):                                                    # filas de la red (en perspectiva)
            off = -30 + 10 * f
            p = skia.Path(); p.moveTo(x0, yy(x0, off))
            for i in range(1, 61): x = x0 + (x1 - x0) * i / 60; p.lineTo(x, yy(x, off))
            c.drawPath(p, trazo(col, 2.5, .5 + .4 * apar))
        for i in range(0, 41):                                                # zigzag de la red hexagonal
            x = x0 + (x1 - x0) * i / 40
            for f in range(6):
                off = -30 + 10 * f; xb = x + (x1 - x0) / 80 * (1 if f % 2 else -1)
                c.drawLine(x, yy(x, off), xb, yy(xb, off + 10), trazo(col, 2, .35 + .4 * apar))
                if (i + f) % 2 == 0: c.drawCircle(x, yy(x, off), 3.2, relleno("#FFFFFF", .5 + .4 * apar))
        c.drawLine(x0, yh - 10, x0, yy(x0, -30), trazo("#C9CED8", 4)); c.drawLine(x1, yh - 10, x1, yy(x1, -30), trazo("#C9CED8", 4))
        if t > th:
            u = aparece(t - th - .2, .15)
            self.pildora(c, "1 m² DE GRAFENO", CX, 600, S, u * TI.clamp((tg - t + .2) / .2 + (t < tg)), fnt=F(800, 38), fondo="#1E4A6A")
        if t > tg - .1:                                                       # el gato cae en la hamaca
            ds = t - tg + .1; yc = yy(CX, -10) + 6 - 520 * (1 - _io(ds / .45))
            gato(c, CX, yc, 1.25, TI.clamp(ds / .1), t, bigote=TI.clamp((t - tb) / .3))
            ku = aparece(ds - .5, .15)
            self.pildora(c, "4 KG", CX + 250, yc - 260, S, ku, fnt=F(900, 44), fondo="#7A4A20")
        if t > tac:
            u = aparece(t - tac, .12); k = resorte(t - tac, 9, 12)
            if t < tb + .2: pill_pop(self, c, "MÁS FUERTE QUE EL ACERO", CX, 330, S, u * TI.clamp((tb + .2 - t) / .2), k, F(900, 42), "#3A3E48")
        if t > tb:
            u = aparece(t - tb - .2, .15); k = resorte(t - tb - .2, 9, 12)
            pill_pop(self, c, "PESA COMO 1 BIGOTE", CX, 330, S, u, k, F(900, 44), "#7A5A00")

    # ---------------------------------------------------------------- efectos
    def efectos_lapiz(self, e, pon, libre):
        s = e["spec"]; tp = s["tipo"]; sf = lambda tt, n, v: self.sfx(TI.f_de_t(max(0, tt)), n, v)
        g = lambda k: self.ta(s[k], e) if s.get(k) else None
        if tp == "lapiz":
            if s.get("modo") == "cierre":
                sf(e["t0"] + .3, "rotulador", .35); sf(self.fin_s - 1.0, "desliz", .3)
            else:
                sf(0.02, "rotulador", .55); sf(1.6, "rotulador", .45); sf(3.3, "rotulador", .4)
                if g("capas_word") is not None: sf(g("capas_word") - .3, "zum", .55); sf(g("capas_word") + .3, "hoja", .5); sf(g("capas_word") + .7, "hoja", .4)
                if g("super_word") is not None: sf(g("super_word") - .05, "destello", .6); sf(g("super_word") + .1, "impacto", .5)
                if g("preg_word") is not None: sf(g("preg_word") + .05, "boing", .5)
        if tp == "mina":
            sf(e["t0"] + .02, "whoosh", .5)
            if g("plomo_word") is not None: sf(g("plomo_word") - .05, "pop", .5); sf(g("plomo_word") + .25, "error", .6)
            if g("grafito_word") is not None: sf(g("grafito_word"), "destello", .5); sf(g("grafito_word") + .1, "pop", .4)
            if g("arcilla_word") is not None: sf(g("arcilla_word"), "burbuja", .5); sf(g("arcilla_word") + .25, "pop", .4)
        if tp == "libro":
            for k in range(8): sf(e["t0"] + .05 + .16 * k, "toc", .35)
            if g("libro_word") is not None: sf(g("libro_word") - .05, "pagina", .6)
            if g("hojas_word") is not None: sf(g("hojas_word"), "hoja", .5)
            if g("atomo_word") is not None: sf(g("atomo_word") - .1, "zum", .5); sf(g("atomo_word") + .4, "ding", .5)
        if tp == "desliz":
            sf(e["t0"] + .02, "whoosh", .4)
            if g("roza_word") is not None: sf(g("roza_word"), "rotulador", .7); sf(g("roza_word") + 1.1, "rotulador", .55)
            if g("suelta_word") is not None:
                for k in range(0, 9, 2): sf(g("suelta_word") - .2 + .22 * k, "pop", .3)
            if g("escribe_word") is not None: sf(g("escribe_word"), "correcto", .7)
        if tp == "millones":
            sf(e["t0"] + .05, "desliz", .45)
            if g("mm_word") is not None: sf(g("mm_word"), "zum", .5)
            if g("cuenta_word") is not None and g("fin_word") is not None:
                a_, b_ = g("cuenta_word"), g("fin_word") + .25
                for j in range(12): sf(a_ + (b_ - a_) * j / 12, "toc", .3)
                sf(b_, "clac", .6); sf(b_ + .05, "impacto", .55)
        if tp == "cinta":
            sf(e["t0"] + .03, "whoosh", .4)
            if g("anio_word") is not None: sf(g("anio_word"), "pop", .5)
            if g("cinta_word") is not None: sf(g("cinta_word") - .5, "rasgar", .7); sf(g("cinta_word") + .25, "rasgar", .6)
            if g("grafeno_word") is not None: sf(g("grafeno_word"), "revelacion", .6)
            if g("nobel_word") is not None: sf(g("nobel_word") - .3, "riser", .45); sf(g("nobel_word"), "campana", .6); sf(g("nobel_word") + .3, "aplauso", .4)
        if tp == "hamaca":
            sf(e["t0"] + .03, "whoosh", .4)
            if g("acero_word") is not None: sf(g("acero_word") - .05, "golpe", .6); sf(g("acero_word") + .05, "impacto", .5)
            if g("hamaca_word") is not None: sf(g("hamaca_word"), "pop", .45)
            if g("gato_word") is not None: sf(g("gato_word") - .1, "zum", .45); sf(g("gato_word") + .3, "boing", .6)
            if g("bigote_word") is not None: sf(g("bigote_word"), "destello", .6); sf(g("bigote_word") + .25, "ding", .5)

    for k, fn in (("lapiz", e_lapiz), ("mina", e_mina), ("libro", e_libro), ("desliz", e_desliz), ("millones", e_millones), ("cinta", e_cinta), ("hamaca", e_hamaca)):
        setattr(V, "e_" + k, fn); setattr(V, "efectos_" + k, efectos_lapiz)
