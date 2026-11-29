"""Escenas del documental 23 («¿Por qué nunca consigues resolver un cubo de Rubik?»).

Pieza reutilizable: un CUBO 3×3 EN 3D DE VERDAD (`self.cubo3d`): 26 piezas con su orientación, giros de capa animados (estado = función pura
del tiempo, con caché), proyección en perspectiva, ocultación por profundidad, luz y pegatinas redondeadas. Y su icono isométrico barato
(`self.cubo_iso`) para mostrar cientos a la vez. Sirve para cualquier vídeo de puzles, combinatoria o «posibilidades».
rubik       taller (tapete gris grafito): gancho (el cubo gira capas sin parar; nunca_word: se acelera y tiembla; seis_word: seis fichas de
            color alrededor) / cierre (mezcla_word: se mezcla hasta quedar EXACTAMENTE como en el fotograma 0; veinte_word: 20 puntos en arco
            y pastilla; cuales_word: los puntos se vuelven «?»).
cifra_cubo  cifra larga en odómetro de dos filas bajo un cubo que gira (word, valor, unidad, pill/pill_word).
mar_cubos   mar infinito de cubos mezclados que se aleja; uno resuelto en el centro con anillo dorado (una_word, resuelta_word, txt).
segundo     cronómetro + cubo que prueba una posición cada medio segundo; anos_word: odómetro de años (valor, unidad, pill).
universos   un universo (galaxia en una tesela) que se multiplica en rejilla hasta n (cien_word, universo_word, vidas_word).
dios        cubo que se mezcla (mezcla_word), «2010» (ano_word), ordenadores (pcs_word), «20» dorado (veinte_word) con rayos (dios_word).
camino      campo de posiciones: camino dorado corto (camino_word) que se apaga; tanteo rojo que va y vuelve (tantea/deshace/vuelta_word).
capas       el cubo se resuelve solo con un contador de movimientos y una lista de capas con ✓ (metodo/capa/cien/siempre_word).
"""
import math
from itertools import product

import numpy as np
import skia


def instalar(V, G):
    TI, texto, ancho, fuente, color, capa, relleno, trazo, rrc = (G[k] for k in ("TI", "texto", "ancho", "fuente", "color", "capa", "relleno", "trazo", "rrc"))
    resorte, aparece, CX, AU, W, H = G["resorte"], G["aparece"], G["CX"], G["AU"], G["W"], G["H"]
    G["SUP"].setdefault("taller", dict(a="#3A3F48", b="#121418", txt="#FFFFFF", sub="#D8DDE6", acc="#FFD23F", tierra="#2A2E35", borde="#8A93A3", grid=False))
    FNT = {}
    def F(peso, px, fam="Inter"):
        k = (fam, peso, int(px))
        if k not in FNT: FNT[k] = fuente(fam, peso, int(px))
        return FNT[k]

    # ---------------------------------------------------------------- sonidos propios (eventos cortos y suaves)
    def s_giro():
        """Giro de capa: roce de plástico corto + «clac» seco al encajar."""
        d = .2; n = int(d * AU.SR); t = np.arange(n) / AU.SR
        roce = AU._banda(AU._ruido(n, 401), 900, 5000) * np.exp(-((t - .05) / .035) ** 2) * .55
        clac = np.zeros(n); m = t >= .11; tt = t[m] - .11
        clac[m] = np.sin(2 * np.pi * 2300 * tt) * np.exp(-tt / .008) + .6 * AU._banda(AU._ruido(int(m.sum()), 402), 1500, 7000) * np.exp(-tt / .01)
        return roce + clac
    def s_galaxia():
        d = .6; n = int(d * AU.SR); t = np.arange(n) / AU.SR; u = t / d
        return (np.sin(2 * np.pi * (520 + 260 * u) * t) + .5 * np.sin(2 * np.pi * (780 + 390 * u) * t)) * np.sin(np.pi * u) ** 2
    def s_coro():
        d = 1.1; n = int(d * AU.SR); t = np.arange(n) / AU.SR; u = t / d
        x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((392, .5), (494, .4), (587, .35), (784, .2)))
        return x * np.minimum(1, t / .15) * np.exp(-u * 2.2)
    def s_paso():
        d = .07; n = int(d * AU.SR); t = np.arange(n) / AU.SR
        return np.sin(2 * np.pi * 1700 * t) * np.exp(-t / .012)
    for nom, fn, db in (("giro", s_giro, -29), ("galaxia", s_galaxia, -31), ("coro", s_coro, -30), ("paso_cam", s_paso, -31)):
        AU.SFX.setdefault(nom, (fn, db))

    # ---------------------------------------------------------------- utilidades
    def _io(u): u = TI.clamp(u); return u * u * (3 - 2 * u)
    def _tw(self, e, k): return self.ta(e["spec"][k], e) if e["spec"].get(k) else 1e9
    def _lin(y0, y1, cols, a=1.0, pos=None):
        return skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [color(k, a) for k in cols], pos)
    def _rad(x, y, r, cols, pos=None, a=1.0):
        return skia.GradientShader.MakeRadial((x, y), max(r, .1), [color(k, a) for k in cols], pos)
    def _p(sh): return skia.Paint(AntiAlias=True, Shader=sh)
    def _fade(t, t_in, t_out=1e9, d_in=.18, d_out=.2): return aparece(t - t_in, d_in) * TI.clamp((t_out - t) / d_out)
    def _sombra(c, x, y, rx, ry, a):
        if a > 0: c.drawOval(skia.Rect(x - rx, y - ry, x + rx, y + ry), skia.Paint(AntiAlias=True, Color=color("#000000", a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, ry * .6 + 4)))
    def _franja(c):
        if G.get("SIN_FRANJA"): return                     # interruptor (por defecto: franja como siempre)
        c.drawRect(skia.Rect(-80, 1040, W + 80, H + 80), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 1060), (0, 1300)], [color("#05060C", 0), color("#05060C", .74)])))
    def _glow(c, x, y, r, col, a):
        if a > 0:
            with capa(c, modo=skia.BlendMode.kPlus): c.drawCircle(x, y, r, _p(_rad(x, y, r, [col, "#000000"], None, a)))
    def _polvo(c, t, a, seed=5, n=36, col="#FFFFFF", y0=100, y1=1150):
        rng = np.random.default_rng(seed)
        for k in range(n):
            x = W * ((rng.random() + .01 * t * (rng.random() - .5)) % 1); y = y0 + (y1 - y0) * ((rng.random() - .012 * t * (.5 + rng.random())) % 1)
            c.drawCircle(x, y, 1.5 + 3 * rng.random(), relleno(col, a * (.2 + .4 * rng.random()) * (.6 + .4 * math.sin(t * 1.7 + k))))
    def _comic(c, txt, x, y, px, rot, sc, a, col="#FFE15A"):
        if a <= 0 or not txt: return
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        f = F(900, px); texto(c, txt, 6, 9, f, "#14182A", alfa=a); texto(c, txt, 0, 0, f, col, alfa=a); c.restore()
    def _pill(self, c, txt, x, y, S, a, fondo="#0B1430", grande=True):
        if a > 0 and txt: self.pildora(c, txt, x, y, S, a, fnt=self.F["pillb"] if grande else self.F["pill"], fondo=fondo)

    def fondo(c, t, top, mid, bot, vin=.55, bokeh=None, seed=3):
        c.drawRect(skia.Rect(-80, -80, W + 80, H + 80), _p(_lin(0, H, [top, mid, bot])))
        if bokeh:
            rng = np.random.default_rng(seed)
            for k in range(14):
                x = W * rng.random() + 30 * math.sin(t * .3 + k); y = 120 + 1000 * rng.random() + 20 * math.cos(t * .25 + k); r = 40 + 90 * rng.random()
                c.drawCircle(x, y, r, _p(_rad(x, y, r, [bokeh, "#000000"], None, .10 + .08 * math.sin(t * .8 + k))))
        c.drawRect(skia.Rect(-80, -80, W + 80, H + 80), _p(_rad(CX, 700, 1250, ["#000000", "#000000"], [0, 1], 0)))
        c.drawRect(skia.Rect(-80, -80, W + 80, H + 80), _p(skia.GradientShader.MakeRadial((CX, 680), 1150, [color("#000000", 0), color("#000000", vin)], [.45, 1])))

    # ---------------------------------------------------------------- CUBO 3D
    COL = {(1, 0, 0): "#D72A2A", (-1, 0, 0): "#FF7B12", (0, 1, 0): "#F4F4EE", (0, -1, 0): "#FFD21C", (0, 0, 1): "#17A84B", (0, 0, -1): "#1460D2"}
    DIRS = [np.array(d) for d in COL]
    P0 = [np.array(p) for p in product((-1, 0, 1), repeat=3) if any(p)]
    STK = [[(n, COL[tuple(n)]) for n in DIRS if p @ n == 1] for p in P0]
    TAN = {}
    for n in DIRS:
        a = int(np.argmax(np.abs(n))); t1 = np.zeros(3, int); t1[(a + 1) % 3] = 1; t2 = np.cross(n, t1); TAN[tuple(n)] = (t1, t2)
    I3 = np.eye(3, dtype=int)
    def _rq(a, q):
        c_, s_ = round(math.cos(q * math.pi / 2)), round(math.sin(q * math.pi / 2)); return _rf(a, 0, c_, s_).astype(int)
    def _rf(a, ang, c_=None, s_=None):
        if c_ is None: c_, s_ = math.cos(ang), math.sin(ang)
        if a == 0: return np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]], float)
        if a == 1: return np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]], float)
        return np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1]], float)
    def _mueve(est, mv):
        a, l, d = mv; M = _rq(a, d)
        return tuple((M @ R) if (R @ P0[i])[a] == l else R for i, R in enumerate(est))
    RESUELTO = tuple(I3.copy() for _ in P0)
    def mezcla(seed, n, capas=(-1, 1)):
        rng = np.random.default_rng(seed); out = []; prev = None
        while len(out) < n:
            a = int(rng.integers(3)); l = int(rng.choice(capas)); d = int(rng.choice((-1, 1)))
            if prev and prev[0] == a and prev[1] == l: continue
            out.append((a, l, d)); prev = (a, l)
        return out
    def inversa(mvs): return [(a, l, -d) for a, l, d in reversed(mvs)]
    CACHE = {}
    def estado(clave, base, mvs, k):
        """Estado tras aplicar los k primeros movimientos de mvs a base (memorizado)."""
        key = (clave, k)
        if key in CACHE: return CACHE[key]
        est = base if k == 0 else _mueve(estado(clave, base, mvs, k - 1), mvs[k - 1])
        CACHE[key] = est; return est
    def plan(t, tiempos, dur):
        """Cuántos giros completos hay y el parcial (índice, 0..1) en el instante t."""
        k = 0; parcial = None
        for i, t0 in enumerate(tiempos):
            if t >= t0 + dur: k = i + 1
            elif t >= t0: parcial = (i, TI.clamp((t - t0) / dur)); break
            else: break
        return k, parcial

    def cubo3d(self, c, x, y, s, est, giro=None, yaw=-.62, pitch=.5, a=1.0, sombra=True, brillo_=0.0):
        """Dibuja el cubo: (x, y) centro, s = px por pieza. giro = (a, l, ángulo) para la capa que se mueve."""
        if a <= 0: return
        D = 9.0; f = D
        cy_, sy_ = math.cos(yaw), math.sin(yaw); cp, sp = math.cos(pitch), math.sin(pitch)
        Vw = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cy_, 0, sy_], [0, 1, 0], [-sy_, 0, cy_]])
        Ld = np.array([-.35, .75, .55]); Ld = Ld / np.linalg.norm(Ld)
        if sombra: _sombra(c, x, y + s * 2.35, s * 2.6, s * .42, .45 * a)
        Rg = _rf(giro[0], giro[2]) if giro else None
        caras = []
        ocup = {}
        mats = []
        for i, R in enumerate(est):
            pos = R @ P0[i]; mov = giro is not None and pos[giro[0]] == giro[1]
            M = (Rg @ R) if mov else R.astype(float)
            mats.append((M, mov)); ocup[tuple(pos)] = mov
        for i, (M, mov) in enumerate(mats):
            pos_i = tuple(est[i] @ P0[i])
            stk = {tuple(n): col for n, col in STK[i]}
            for n in DIRS:
                nk = tuple(n); vec = tuple(np.array(pos_i) + (est[i] @ n))
                if nk not in stk and vec in ocup and ocup[vec] == mov: continue
                nw = M @ n; nv = Vw @ nw
                ctrw = M @ (P0[i] + .5 * n); ctr = Vw @ ctrw
                if nv @ (np.array([0, 0, D]) - ctr) <= 0: continue
                t1, t2 = TAN[nk]
                def proj(lp):
                    v = Vw @ (M @ lp); k_ = f / (D - v[2]); return (x + v[0] * k_ * s, y - v[1] * k_ * s)
                base = P0[i] + .5 * n
                cuerpo = [proj(base + .5 * (u * t1 + w * t2)) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                pega = None
                if nk in stk:
                    pega = [proj(base + .003 * n + .41 * (u * t1 + w * t2)) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                lu = max(0.0, float(nv @ Ld)); dist = float(np.linalg.norm(np.array([0, 0, D]) - ctr))
                caras.append((dist, cuerpo, pega, stk.get(nk), lu, nv, mov))
        if giro is not None:
            ax = np.zeros(3); ax[giro[0]] = giro[1]
            cm = Vw @ (Rg @ ax); cr = Vw @ (-.5 * ax)
            dm = np.linalg.norm(np.array([0, 0, D]) - cm); dr = np.linalg.norm(np.array([0, 0, D]) - cr)
            lejos = (dm > dr)
            caras.sort(key=lambda q: (0 if q[6] == lejos else 1, -q[0]))
        else:
            caras.sort(key=lambda q: -q[0])
        with capa(c, alfa=a):
            for dist, cuerpo, pega, col, lu, nv, _m in caras:
                pc = skia.Path(); pc.moveTo(*cuerpo[0]); [pc.lineTo(*q) for q in cuerpo[1:]]; pc.close()
                c.drawPath(pc, relleno(_osc("#2C2F37", .35 + .6 * lu)))
                c.drawPath(pc, trazo("#050608", max(1.0, s * .03)))
                if pega:
                    sh = .58 + .42 * lu
                    cc = _osc(col, sh)
                    pp = skia.Path(); pp.moveTo(*pega[0]); [pp.lineTo(*q) for q in pega[1:]]; pp.close()
                    c.drawPath(pp, relleno(cc)); c.drawPath(pp, trazo(cc, max(2.0, s * .12)))
                    # brillo especular suave (reflejo de la luz en el plástico)
                    spec = max(0.0, float(nv @ np.array([-.2, .55, .81]))) ** 6
                    if spec > .02 or brillo_ > 0:
                        c.drawPath(pp, relleno("#FFFFFF", min(.5, .35 * spec + brillo_)))
    def _osc(col, k):
        v = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)], float) * k
        return "#" + "".join(f"{int(max(0, min(255, q))):02X}" for q in v)

    def cubo_iso(c, x, y, s, cols, a=1.0, brillo_=0.0):
        """Icono isométrico: cols = 27 colores (arriba, izquierda, derecha; 9 cada una)."""
        if a <= 0: return
        ex = np.array([.866, .5]) * s; ez = np.array([-.866, .5]) * s; ey = np.array([0, -1.0]) * s; O = np.array([x, y])
        def P(px, py, pz): return O + (px - .5) * ex + (pz - .5) * ez + (py - .5) * ey
        hull = skia.Path(); pts = [P(0, 1, 0), P(1, 1, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1), P(0, 1, 1)]
        hull.moveTo(*pts[0]); [hull.lineTo(*q) for q in pts[1:]]; hull.close()
        c.drawPath(hull, relleno("#0E0F13", a))
        caras = [(lambda u, v: P(u, 1, v), 1.0), (lambda u, v: P(u, 1 - v, 1), .78), (lambda u, v: P(1, 1 - v, 1 - u), .6)]
        k = 0
        for fn, sh in caras:
            for j in range(3):
                for i in range(3):
                    g = .09; q = [fn((i + g) / 3, (j + g) / 3), fn((i + 1 - g) / 3, (j + g) / 3), fn((i + 1 - g) / 3, (j + 1 - g) / 3), fn((i + g) / 3, (j + 1 - g) / 3)]
                    pp = skia.Path(); pp.moveTo(*q[0]); [pp.lineTo(*z) for z in q[1:]]; pp.close()
                    c.drawPath(pp, relleno(_osc(cols[k], sh), a)); k += 1
        if brillo_ > 0: c.drawPath(hull, relleno("#FFFFFF", brillo_ * a))
    PAL = list(COL.values())
    def cols_azar(seed):
        rng = np.random.default_rng(seed); return [PAL[int(rng.integers(6))] for _ in range(27)]
    RES_ISO = [COL[(0, 1, 0)]] * 9 + [COL[(0, 0, 1)]] * 9 + [COL[(1, 0, 0)]] * 9

    def odometro(c, txt, x, y, px, t, t0, dur, col, a=1.0, maxw=860):
        """Cifra que rueda dígito a dígito (de izquierda a derecha frenando); los no-dígitos quedan fijos."""
        if a <= 0: return
        fnt = F(900, px)
        w = ancho(txt.replace("1", "0"), fnt, tnum=True)
        if w > maxw: fnt = F(900, px * maxw / w); w = ancho(txt.replace("1", "0"), fnt, tnum=True)
        xs = x - w / 2; nd = sum(ch.isdigit() for ch in txt); kd = 0; h = fnt.px * .9
        for ch in txt:
            cw = ancho("0" if ch.isdigit() else ch, fnt, tnum=True)
            cx_ = xs + cw / 2
            if ch.isdigit():
                d = int(ch); te = t0 + dur * (.45 + .55 * kd / max(1, nd - 1)); kd += 1
                if t >= te: pos = float(d)
                else:
                    u = TI.clamp((t - t0) / max(.01, te - t0)); vueltas = 2 + kd % 3
                    pos = d - (vueltas * 10) * (1 - TI.cubic_out(u))
                fl = math.floor(pos); fr = pos - fl
                c.save(); c.clipRect(skia.Rect(cx_ - cw * .6, y - fnt.px * .41, cx_ + cw * .6, y + fnt.px * .41))
                for j, off in ((0, -fr), (1, 1 - fr)):
                    dd = int(fl + j) % 10; yy = y + off * h
                    al = a * (1 - min(1, abs(off))) ** 1.5
                    texto(c, str(dd), cx_, yy, fnt, col, alfa=al, tnum=True)
                c.restore()
            else:
                texto(c, ch, cx_, y, fnt, col, alfa=a, tnum=True)
            xs += cw
    def miles(v): return f"{int(v):,}".replace(",", ".")

    # ---------------------------------------------------------------- tiempos de giro de cada escena (deterministas)
    S0 = mezcla(11, 14)                       # estado del fotograma 0 (y del final, para el bucle)
    E0 = None
    def e0():
        nonlocal E0
        if E0 is None: E0 = estado("s0", RESUELTO, S0, len(S0))
        return E0
    GAN = mezcla(12, 40)

    # ---------------------------------------------------------------- escenas
    def e_rubik(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]
        fondo(c, t, "#4A505B", "#2A2E36", "#0E1014", vin=.6, bokeh="#FFD9A0", seed=4)
        # tapete con rejilla de taller
        c.save(); c.translate(CX, 1020); c.scale(1, .32)
        for r_ in range(1, 9): c.drawCircle(0, 0, r_ * 120, trazo("#FFFFFF", 2, .035))
        c.restore()
        yaw0, pit = -.62 + .16 * math.sin(t * .55), .5 + .05 * math.sin(t * .4)
        if s.get("modo") == "gancho":
            tn = _tw(self, e, "nunca_word")
            tiempos = []; tt = e["t0"] - .02
            while len(tiempos) < len(GAN):
                tiempos.append(tt); tt += .52 if tt < tn - .1 else .34
            dur = .26
            k, par = plan(t, tiempos, dur)
            est = estado("gan", e0(), GAN, k)
            giro = (GAN[par[0]][0], GAN[par[0]][1], GAN[par[0]][2] * math.pi / 2 * TI.cubic_inout(par[1]) if hasattr(TI, "cubic_inout") else GAN[par[0]][2] * math.pi / 2 * _io(par[1])) if par else None
            tb = 0.0
            if tn < 1e8 and 0 < t - tn < .7: tb = math.sin((t - tn) * 50) * 9 * (1 - (t - tn) / .7)
            sc = 132 * (1 + .04 * math.sin(t * 1.3))
            self.cubo3d(c, CX + tb, 640 + 12 * math.sin(t * 1.1), sc, est, giro, yaw0, pit)
            if tn < 1e8 and t > tn:
                for j in range(5):
                    an = -2.4 + j * .35; r0 = 380 + 30 * ((t * 3 + j) % 1)
                    al = _fade(t, tn, tn + .9) * .8
                    c.drawLine(CX + r0 * math.cos(an), 640 + r0 * math.sin(an), CX + (r0 + 60) * math.cos(an), 640 + (r0 + 60) * math.sin(an), trazo("#FFFFFF", 7, al))
            ts = _tw(self, e, "seis_word")
            if ts < 1e8:
                for j, col in enumerate(PAL):
                    tj = ts - .1 + .07 * j
                    if t < tj: continue
                    u = resorte(t - tj, 9, 12); an = -math.pi / 2 + j * math.pi / 3 + .15 * math.sin(t * .6)
                    r_ = 400 * u; xx, yy = CX + r_ * .84 * math.cos(an), 660 + r_ * .8 * math.sin(an)
                    c.drawRRect(rrc(xx + 4, yy + 8, 92, 92, 20), relleno("#000000", .35))
                    c.drawRRect(rrc(xx, yy, 92, 92, 20), _p(_lin(yy - 46, yy + 46, [_osc(col, 1.1), _osc(col, .8)])))
                    c.drawRRect(rrc(xx, yy - 18, 66, 26, 12), relleno("#FFFFFF", .22))
        else:
            tm = _tw(self, e, "mezcla_word"); tv = _tw(self, e, "veinte_word"); tq = _tw(self, e, "cuales_word")
            dur = .1; tiempos = [tm - .1 + .115 * i for i in range(len(S0))]
            k, par = plan(t, tiempos, dur)
            est = estado("s0", RESUELTO, S0, k)
            giro = (S0[par[0]][0], S0[par[0]][1], S0[par[0]][2] * math.pi / 2 * _io(par[1])) if par else None
            sc = 132 * (1 + .04 * math.sin(t * 1.3))
            self.cubo3d(c, CX, 640 + 12 * math.sin(t * 1.1), sc, est, giro, yaw0, pit)
            if tv < 1e8 and t > tv - .1:
                for j in range(20):
                    tj = tv - .1 + .05 * j
                    if t < tj: continue
                    an = math.pi * (1.1 + .8 * j / 19); r_ = 400
                    xx, yy = CX + r_ * math.cos(an), 640 + r_ * .95 * math.sin(an)
                    u = resorte(t - tj, 10, 13); a = aparece(t - tj, .1)
                    q = tq < 1e8 and t > tq + .03 * j
                    if q:
                        uq = resorte(t - tq - .03 * j, 10, 13)
                        c.drawCircle(xx, yy, 26 * uq, relleno("#FFD23F", a)); texto(c, "?", xx, yy, F(900, 34), "#14182A", alfa=a * aparece(t - tq - .03 * j, .08))
                    else:
                        _glow(c, xx, yy, 34, "#FFC23F", .5 * a); c.drawCircle(xx, yy, 13 * u, relleno("#FFD23F", a))
                _pill(self, c, s.get("veinte_txt"), CX, 1110 - 20 * (1 - resorte(t - tv, 9, 12)), S, aparece(t - tv, .15), fondo="#14161C")
        _franja(c)

    def e_cifra_cubo(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; tw = _tw(self, e, "word")
        fondo(c, t, "#0D1530", "#081022", "#03060E", vin=.5, bokeh="#4F7BFF", seed=8)
        _polvo(c, t, .6, seed=9, col="#9DB8FF")
        # cubo que gira entero sobre sí mismo, arriba
        u = resorte(dt0, 7, 9)
        self.cubo3d(c, CX, 400 - 40 * (1 - u), 62, e0(), None, -.62 + t * 1.4, .5, a=aparece(dt0, .15))
        if t > tw - .25:
            v = s["valor"]; dig = miles(int(v)).split(".")
            mitad = (len(dig) + 1) // 2
            filas = [".".join(dig[:mitad]) + ".", ".".join(dig[mitad:])]
            a = aparece(t - tw + .25, .2)
            odometro(c, filas[0], CX, 690, 128, t, tw - .1, 1.6, "#FFFFFF", a)
            odometro(c, filas[1], CX, 840, 128, t, tw + .05, 1.7, "#FFFFFF", a)
            texto(c, s.get("unidad", ""), CX, 960, F(800, 52), "#FFD23F", alfa=aparece(t - tw - .5, .2))
        tp = _tw(self, e, "pill_word")
        _pill(self, c, s.get("pill"), CX, 1080 - 20 * (1 - resorte(t - tp, 9, 12)), S, aparece(t - tp, .15), fondo="#1A2A66")
        _franja(c)

    def e_mar_cubos(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; tu = _tw(self, e, "una_word"); tr = _tw(self, e, "resuelta_word")
        fondo(c, t, "#3A1E14", "#1F0F09", "#0A0503", vin=.62)
        z = 1.5 - .95 * _io(dt0 / 3.2)
        sz = 58 * z; dx = sz * 1.9; dy = sz * 1.7
        cy0 = 620; dim = .7 * _fade(t, tu - .1, 1e9, .3)
        nx = int(W / dx / 2) + 2; ny = int(560 / dy) + 2
        for j in range(-ny, ny + 1):
            for i in range(-nx, nx + 1):
                xx = CX + i * dx + (dx / 2 if j % 2 else 0) + 10 * math.sin(t * .5 + j); yy = cy0 + j * dy
                if yy < 90 or yy > 1180: continue
                if i == 0 and j == 0: continue
                cubo_iso(c, xx, yy, sz, cols_azar(1000 + (i * 7919 + j * 104729) % 100000), 1 - dim)
        # el resuelto
        ur = resorte(t - tu, 8, 11) if t > tu else 0
        ss = sz * (1 + .5 * ur)
        if t > tu: _glow(c, CX, cy0, ss * 2.4, "#FFC23F", .55 * aparece(t - tu, .2))
        cubo_iso(c, CX, cy0, ss, RES_ISO if t > tu - .05 else cols_azar(77), 1.0, .25 * max(0, 1 - (t - tu) / .3) if t > tu else 0)
        if t > tu:
            c.drawCircle(CX, cy0, ss * 1.55 + 6 * math.sin(t * 5), trazo("#FFD23F", 7, aparece(t - tu, .15)))
        _pill(self, c, s.get("txt"), CX, cy0 - ss * 1.55 - 60, S, aparece(t - tr + .1, .15) if tr < 1e8 else 0, fondo="#6A3A00")
        _franja(c)

    def e_segundo(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; tsg = _tw(self, e, "seg_word"); tan = _tw(self, e, "anos_word")
        fondo(c, t, "#2453D6", "#123AA8", "#071C5C", vin=.5, bokeh="#BFD2FF", seed=12)
        # cronómetro
        ua = _io((t - tan + .7) / .5) if tan < 1e8 else 0
        cx_, cy_ = CX, 560 - 250 * ua; sc = 1 - .45 * ua
        mvs = mezcla(31, 60); tiempos = [e["t0"] + .2 + .5 * i for i in range(len(mvs))]
        k, par = plan(t, tiempos, .22)
        est = estado("seg", e0(), mvs, k)
        giro = (mvs[par[0]][0], mvs[par[0]][1], mvs[par[0]][2] * math.pi / 2 * _io(par[1])) if par else None
        self.cubo3d(c, cx_, cy_, 108 * sc, est, giro, -.62 + .2 * math.sin(t * .7), .5, brillo_=.0)
        # reloj al lado
        rx, ry = cx_ + 300 * sc, cy_ - 250 * sc; rr_ = 78 * sc
        al = (aparece(t - tsg + .3, .2) if tsg < 1e8 else 0) * (1 - ua)
        if al > 0:
            c.drawCircle(rx + 4, ry + 8, rr_, relleno("#000000", .3 * al)); c.drawCircle(rx, ry, rr_, relleno("#F4F6FA", al)); c.drawCircle(rx, ry, rr_, trazo("#0B1430", 7 * sc, al))
            c.drawRRect(rrc(rx, ry - rr_ - 14 * sc, 30 * sc, 22 * sc, 6), relleno("#0B1430", al))
            ang = -math.pi / 2 + 2 * math.pi * math.floor((t - e["t0"]) * 2) / 60
            c.drawLine(rx, ry, rx + rr_ * .78 * math.cos(ang), ry + rr_ * .78 * math.sin(ang), trazo("#E5322D", 5 * sc, al))
            c.drawCircle(rx, ry, 7 * sc, relleno("#0B1430", al))
            _pill(self, c, s.get("seg_txt"), CX, cy_ + 330 * sc, S, al * (1 - ua), fondo="#0B1430")
        td = _tw(self, e, "dormir_word")
        if td < 1e8 and tan < 1e8 and td < t < tan + .2:
            _comic(c, "Zzz", rx + 40, ry - 110, 54, -.1, .8 + .2 * resorte(t - td, 10, 13), _fade(t, td, tan, .12, .3), "#FFFFFF")
        if tan < 1e8 and t > tan - .3:
            a = aparece(t - tan + .3, .2)
            odometro(c, miles(int(s["valor"])), CX, 790, 120, t, tan - .2, 1.6, "#FFFFFF", a)
            texto(c, s.get("unidad", ""), CX, 905, F(800, 54), "#FFE15A", alfa=aparece(t - tan - .4, .2))
            _pill(self, c, s.get("pill"), CX, 1000 - 20 * (1 - resorte(t - tan - 1.0, 9, 12)), S, aparece(t - tan - 1.0, .15), fondo="#0B1430")
        _franja(c)

    def _tesela(c, x, y, s, t, a, seed):
        if a <= 0: return
        c.drawRRect(rrc(x, y, s, s, s * .14), _p(_rad(x, y, s * .75, ["#2A1E6A", "#0E0A2A", "#05030E"], [0, .6, 1], a)))
        rng = np.random.default_rng(seed); rot = t * .6 + seed
        for k in range(26):
            r_ = s * .42 * (k / 26) ** .7; an = rot + k * .55 + (k % 2) * math.pi
            c.drawCircle(x + r_ * math.cos(an), y + r_ * .55 * math.sin(an), max(.8, s * .028 * (1 - k / 30)), relleno("#E8DCFF" if k % 3 else "#FFD0F0", a * (.9 - k / 40)))
        c.drawCircle(x, y, s * .07, relleno("#FFF6E0", a))
        c.drawRRect(rrc(x, y, s, s, s * .14), trazo("#8C7CFF", max(1.0, s * .03), .6 * a))

    def e_universos(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]; tc = _tw(self, e, "cien_word"); tu = _tw(self, e, "universo_word"); tv = _tw(self, e, "vidas_word")
        fondo(c, t, "#1A1440", "#0C0826", "#05030E", vin=.55)
        _polvo(c, t, .8, seed=21, n=60, col="#E8DCFF")
        n = int(s.get("n", 99)); cols = 10; cel = 76; gx0 = CX - cel * (cols - 1) / 2; gy0 = 360
        ug = _io((t - tc + .1) / .5) if tc < 1e8 else 0
        # la primera tesela: grande en el centro → su sitio en la rejilla
        big = 360; x1 = CX + (gx0 - CX) * ug; y1 = 620 + (gy0 - 620) * ug; s1 = big + (cel - 10 - big) * ug
        _tesela(c, x1, y1, s1 * (1 + .03 * math.sin(t * 2) * (1 - ug)), t, aparece(dt0, .2), 1)
        cuenta = 1
        if tc < 1e8 and t > tc + .3:
            for k in range(1, n):
                tk = tc + .3 + 1.3 * (k / n) ** .8
                if t < tk: break
                cuenta = k + 1
                i, j = k % cols, k // cols
                _tesela(c, gx0 + i * cel, gy0 + j * cel, (cel - 10) * resorte(t - tk, 12, 14), t, aparece(t - tk, .08), k + 1)
        if tc < 1e8 and t > tc:
            texto(c, f"× {cuenta}", CX, 1150, F(900, 96), "#FFD23F", alfa=aparece(t - tc, .15), tnum=True)
        _pill(self, c, s.get("uni_txt"), CX, 285, S, aparece(t - tu, .15) if tu < 1e8 else 0, fondo="#2A1E6A", grande=False)
        if tv < 1e8 and t > tv - .2:
            _comic(c, s.get("vidas_txt"), CX, 700, 76, -.06, .7 + .3 * resorte(t - tv + .2, 10, 13), aparece(t - tv + .2, .1), "#FFFFFF")
        _franja(c)

    def _rack(c, x, y, s, t, a, seed):
        if a <= 0: return
        c.drawRRect(rrc(x + 6, y + 10, 150 * s, 420 * s, 14), relleno("#000000", .35 * a))
        c.drawRRect(rrc(x, y, 150 * s, 420 * s, 14), _p(_lin(y - 210 * s, y + 210 * s, ["#3A4152", "#1A1E28"], a)))
        rng = np.random.default_rng(seed)
        for k in range(9):
            yy = y - 180 * s + k * 45 * s
            c.drawRRect(rrc(x, yy, 128 * s, 34 * s, 5), relleno("#0E1118", a))
            for j in range(4):
                on = math.sin(t * (4 + 7 * rng.random()) + rng.random() * 6) > .1
                c.drawCircle(x - 42 * s + j * 16 * s, yy, 4 * s, relleno("#5CFF8A" if (j + k) % 3 else "#4FA0FF", a * (.95 if on else .25)))
            c.drawLine(x + 20 * s, yy, x + 55 * s, yy, trazo("#5A6272", 3 * s, a))

    def e_dios(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]
        tb, ta_, tp, tm, tv, td = (_tw(self, e, k) for k in ("bueno_word", "ano_word", "pcs_word", "mezcla_word", "veinte_word", "dios_word"))
        fondo(c, t, "#0E1428", "#080C1A", "#02040A", vin=.55, bokeh="#FFC23F", seed=31)
        if td < 1e8 and t > td - .1:
            a = aparece(t - td + .1, .3)
            with capa(c, modo=skia.BlendMode.kPlus):
                for k in range(16):
                    an = k * math.pi / 8 + t * .25
                    p = skia.Path(); p.moveTo(CX, 690); p.lineTo(CX + 900 * math.cos(an - .06), 690 + 900 * math.sin(an - .06)); p.lineTo(CX + 900 * math.cos(an + .06), 690 + 900 * math.sin(an + .06)); p.close()
                    c.drawPath(p, _p(_rad(CX, 690, 900, ["#FFD86A", "#000000"], None, .22 * a)))
        # ordenadores
        if tp < 1e8 and t > tp - .2:
            for j, xx in enumerate((165, 860)):
                u = resorte(t - tp + .2 - .1 * j, 8, 10)
                _rack(c, xx + (1 - u) * (-260 if j == 0 else 260), 700, .9, t, aparece(t - tp + .2, .15) * (1 - .55 * aparece(t - tv, .3) if tv < 1e8 else 1), 40 + j)
            _pill(self, c, s.get("pcs_txt"), CX, 1040, S, _fade(t, tp, tv, .15, .25), fondo="#1A2A66", grande=False)
        if ta_ < 1e8:
            _pill(self, c, s.get("ano_txt"), CX, 310 - 20 * (1 - resorte(t - ta_, 9, 12)), S, aparece(t - ta_, .15), fondo="#3A2A00")
        # cubo: llega con brillo en «bueno», se mezcla en «mezclado» y sube cuando entra el 20
        mvs = mezcla(41, 12); tiempos = [tm - .1 + .13 * i for i in range(len(mvs))] if tm < 1e8 else [1e9] * len(mvs)
        k, par = plan(t, tiempos, .11)
        est = estado("dios", e0(), mvs, k)
        giro = (mvs[par[0]][0], mvs[par[0]][1], mvs[par[0]][2] * math.pi / 2 * _io(par[1])) if par else None
        uv = _io((t - tv + .2) / .5) if tv < 1e8 else 0
        bri = .35 * max(0, 1 - (t - tb) / .4) if tb < 1e8 and t > tb else 0
        self.cubo3d(c, CX, 620 - 250 * uv, (96 - 40 * uv), est, giro, -.62 + .35 * math.sin(t * .6), .5, a=aparece(dt0, .15), brillo_=bri)
        if tv < 1e8 and t > tv - .15:
            a = aparece(t - tv + .15, .15); sc = .85 + .15 * resorte(t - tv + .15, 9, 11)
            _glow(c, CX, 700, 300, "#FFB020", .5 * a)
            c.save(); c.translate(CX, 700); c.scale(sc, sc)
            odometro(c, "20", 0, 0, 300, t, tv - .15, .5, "#FFD23F", a)
            c.restore()
            texto(c, s.get("veinte_txt", ""), CX, 900, F(800, 48), "#FFFFFF", alfa=aparece(t - tv - .3, .2))
        if td < 1e8:
            _pill(self, c, s.get("dios_txt"), CX, 1010 - 20 * (1 - resorte(t - td, 9, 12)), S, aparece(t - td, .15), fondo="#6A4A00")
        _franja(c)

    def e_camino(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]
        tc, tt_, tdz, tvu = (_tw(self, e, k) for k in ("camino_word", "tantea_word", "deshace_word", "vuelta_word"))
        fondo(c, t, "#3A2416", "#20120A", "#0A0503", vin=.6, bokeh="#FFB45C", seed=51)
        rng = np.random.default_rng(52)
        nodos = [(120 + 820 * rng.random(), 220 + 820 * rng.random()) for _ in range(150)]
        for k, (x, y) in enumerate(nodos):
            c.drawCircle(x + 3 * math.sin(t + k), y, 4 + 2 * math.sin(t * 2 + k), relleno("#FFE0C0", .25 + .15 * math.sin(t * 1.3 + k)))
        A = (210, 960); B = (850, 330)
        # camino corto: 20 pasos casi rectos
        pts = []
        for i in range(21):
            u = i / 20; pts.append((A[0] + (B[0] - A[0]) * u + 26 * math.sin(i * 1.7), A[1] + (B[1] - A[1]) * u + 22 * math.cos(i * 2.3)))
        if tc < 1e8 and t > tc - .1:
            m = min(20, int(20 * TI.clamp((t - tc + .1) / 1.0)))
            fantasma = TI.clamp((t - tc - 1.4) / .4)
            col_a = 1 - .75 * fantasma
            p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:m + 1]]
            if fantasma > 0:
                pe = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=color("#FFD23F", .45), PathEffect=skia.DashPathEffect.Make([14, 14], t * 20))
                c.drawPath(p, pe)
            else:
                c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=26, Color=color("#FFB020", .35), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
                c.drawPath(p, trazo("#FFD23F", 9))
            for i in range(1, m + 1): c.drawCircle(*pts[i], 9, relleno("#FFD23F", col_a))
            _pill(self, c, s.get("corto_txt"), 560, 560, S, _fade(t, tc + .6, tc + 1.6, .15, .3), fondo="#6A4A00", grande=False)
            if fantasma > 0: texto(c, "?", 560, 640, F(900, 120), "#FFD23F", alfa=.6 * fantasma * (1 - aparece(t - tt_, .2) if tt_ < 1e8 else 1))
        # tanteo
        if tt_ < 1e8 and t > tt_ - .1:
            wr = np.random.default_rng(53); x, y = A; tr = [A]; ang = -.9
            for i in range(60):
                ang += (wr.random() - .5) * 1.6; x = min(930, max(110, x + 36 * math.cos(ang))); y = min(1060, max(220, y + 36 * math.sin(ang))); tr.append((x, y))
            n_ = int(60 * TI.clamp((t - tt_ + .1) / 1.2))
            if tdz < 1e8 and t > tdz: n_ = int(60 * (1 - TI.clamp((t - tdz) / .9)))
            if tvu < 1e8 and t > tvu: n_ = 0
            if n_ > 0:
                p = skia.Path(); p.moveTo(*tr[0]); [p.lineTo(*q) for q in tr[1:n_ + 1]]
                c.drawPath(p, trazo("#FF4A3A", 7, .9)); c.drawCircle(*tr[n_], 13, relleno("#FF4A3A"))
            if tvu < 1e8 and t > tvu:
                u = TI.clamp((t - tvu) / .6)
                c.drawCircle(*A, 60 + 120 * u, trazo("#FF4A3A", 8 * (1 - u), 1 - u))
                _comic(c, "↺", A[0] + 120, A[1] - 120, 110, 0, .8 + .2 * resorte(t - tvu, 10, 13), _fade(t, tvu, 1e9, .1), "#FF6A5A")
        # extremos
        cubo_iso(c, A[0], A[1], 52, cols_azar(77), aparece(dt0, .15)); cubo_iso(c, B[0], B[1], 52, RES_ISO, aparece(dt0 - .1, .15))
        _glow(c, B[0], B[1], 120, "#FFC23F", .3 + .1 * math.sin(t * 3))
        texto(c, s.get("ini_txt", ""), A[0], A[1] + 95, F(800, 34), "#FFFFFF", alfa=aparece(dt0 - .1, .2))
        texto(c, s.get("fin_txt", ""), B[0] - 10, B[1] - 100, F(800, 34), "#FFD23F", alfa=aparece(dt0 - .2, .2))
        _franja(c)

    def e_capas(self, c, e, t, S):
        s = e["spec"]; dt0 = t - e["t0"]
        tmt, tcp, tci, tsi = (_tw(self, e, k) for k in ("metodo_word", "capa_word", "cien_word", "siempre_word"))
        fondo(c, t, "#2453D6", "#163FB0", "#081E60", vin=.5, bokeh="#FFFFFF", seed=61)
        base = estado("cap0", RESUELTO, mezcla(62, 16), 16)
        mvs = inversa(mezcla(62, 16)); t1 = tcp - .1 if tcp < 1e8 else e["t0"] + .5; t2 = (tsi - .5) if tsi < 1e8 else t1 + 4
        tiempos = [t1 + (t2 - t1) * i / len(mvs) for i in range(len(mvs))]
        k, par = plan(t, tiempos, .2)
        est = estado("cap", base, mvs, k)
        giro = (mvs[par[0]][0], mvs[par[0]][1], mvs[par[0]][2] * math.pi / 2 * _io(par[1])) if par else None
        listo = tsi < 1e8 and t > tsi - .1
        self.cubo3d(c, 380, 600, 92, est, giro, -.62 + .25 * math.sin(t * .7), .5, brillo_=.3 * max(0, 1 - (t - tsi) / .5) if listo else 0)
        # lista de capas
        caps = s.get("capas_txt", [])
        for j, txt in enumerate(caps):
            tj = t1 + (t2 - t1) * j / 3; tok = t1 + (t2 - t1) * (j + 1) / 3
            if t < tj - .1: continue
            a = aparece(t - tj + .1, .15); u = resorte(t - tj + .1, 9, 12); y = 420 + 130 * j; x = 800 + 40 * (1 - u)
            ok = t > tok
            c.drawRRect(rrc(x, y, 250, 92, 24), relleno("#FFFFFF" if ok else "#0B1430", a * (.95 if ok else .8)))
            texto(c, txt, x - 22, y, F(800, 36), "#0B1430" if ok else "#FFFFFF", alfa=a)
            if ok:
                uo = resorte(t - tok, 10, 12); cx_ = x + 92
                c.drawCircle(cx_, y, 26 * uo, relleno("#17A84B", a))
                p = skia.Path(); p.moveTo(cx_ - 11, y); p.lineTo(cx_ - 3, y + 9); p.lineTo(cx_ + 12, y - 9)
                c.drawPath(p, trazo("#FFFFFF", 6, a * aparece(t - tok, .1)))
        # contador de movimientos
        if t > t1 - .2:
            nmov = int(round(s.get("valor", 100) * TI.clamp((t - t1) / max(.1, t2 + .2 - t1))))
            a = aparece(t - t1 + .2, .2)
            texto(c, str(nmov), 380, 930, F(900, 120), "#FFFFFF", alfa=a, tnum=True)
            texto(c, s.get("mov_txt", ""), 380, 1020, F(800, 36), "#FFE15A", alfa=a)
        if tci < 1e8: _pill(self, c, s.get("pill"), 800, 860, S, aparece(t - tci, .15), fondo="#0B1430")
        if listo:
            _comic(c, s.get("ok_txt"), 760, 990, 64, -.06, .7 + .3 * resorte(t - tsi + .1, 10, 13), aparece(t - tsi + .1, .1), "#5CFF8A")
        _franja(c)

    # ---------------------------------------------------------------- efectos
    def efectos_rubik(self, e, pon, libre):
        s = e["spec"]; tp = s["tipo"]; Tw = lambda w: self.ta(w, e)
        sf = lambda tt, n, v: self.sfx(TI.f_de_t(max(0, tt)), n, v)
        g = lambda k: Tw(s[k]) if s.get(k) else None
        def giros(tiempos, dur, vol, cada=1, hasta=1e9):
            for i, t0 in enumerate(tiempos):
                if i % cada == 0 and t0 < hasta: sf(t0 + dur * .4, "giro", vol)
        if tp == "rubik":
            if s.get("modo") == "gancho":
                tn = g("nunca_word") or 1e9; tiempos = []; tt = e["t0"] - .02
                fin = e.get("t1", e["t0"] + 6)
                while tt < fin: tiempos.append(tt); tt += .52 if tt < tn - .1 else .34
                giros(tiempos, .26, .8, 1, fin - .2)
                if g("nunca_word") is not None: sf(g("nunca_word") - .05, "whoosh", .5)
                if g("seis_word") is not None:
                    for j in range(6): sf(g("seis_word") - .1 + .07 * j, "pop", .55)
            else:
                if g("mezcla_word") is not None: giros([g("mezcla_word") - .1 + .115 * i for i in range(len(S0))], .1, .6, 2)
                if g("veinte_word") is not None:
                    for j in range(0, 20, 2): sf(g("veinte_word") - .1 + .05 * j, "paso_cam", .6)
                    sf(g("veinte_word") + .1, "destello", .5)
                if g("cuales_word") is not None: sf(g("cuales_word") - .05, "pop", .6); sf(g("cuales_word") + .3, "boing", .45)
        if tp == "cifra_cubo":
            sf(e["t0"] + .02, "whoosh", .5)
            if g("word") is not None: self.rodillo(g("word") - .1, 1.75)
            if g("pill_word") is not None: sf(g("pill_word") - .15, "pop", .6)
        if tp == "mar_cubos":
            sf(e["t0"] + .05, "barrido", .5)
            if g("una_word") is not None: sf(g("una_word") - .1, "destello", .7); sf(g("una_word") + .05, "ding", .45)
            if g("resuelta_word") is not None: sf(g("resuelta_word") - .1, "pop", .6)
        if tp == "segundo":
            for i in range(0, 14, 2): sf(e["t0"] + .2 + .5 * i + .1, "giro", .5)
            if g("seg_word") is not None:
                for i in range(6): sf(g("seg_word") - .3 + .5 * i, "tic", .5)
            if g("dormir_word") is not None: sf(g("dormir_word"), "zzz", .5)
            if g("anos_word") is not None: self.rodillo(g("anos_word") - .2, 1.6); sf(g("anos_word") + .85, "pop", .6)
        if tp == "universos":
            sf(e["t0"] + .05, "galaxia", .7)
            if g("cien_word") is not None:
                for k in range(8): sf(g("cien_word") + .3 + 1.3 * (k / 8) ** .8, "tic", .55)
                sf(g("cien_word") + 1.65, "clac", .7)
            if g("universo_word") is not None: sf(g("universo_word") - .15, "pop", .5)
            if g("vidas_word") is not None: sf(g("vidas_word") - .2, "plaf", .6)
        if tp == "dios":
            if g("bueno_word") is not None: sf(g("bueno_word") - .1, "destello2", .6)
            if g("ano_word") is not None: sf(g("ano_word") - .15, "pop", .55)
            if g("pcs_word") is not None: sf(g("pcs_word") - .25, "desliz", .6); sf(g("pcs_word") + .1, "datos", .4)
            if g("mezcla_word") is not None: giros([g("mezcla_word") - .1 + .13 * i for i in range(12)], .11, .55, 2)
            if g("veinte_word") is not None: self.rodillo(g("veinte_word") - .15, .5); sf(g("veinte_word") + .4, "golpe", .5)
            if g("dios_word") is not None: sf(g("dios_word") - .15, "coro", .8)
        if tp == "camino":
            if g("camino_word") is not None:
                for i in range(0, 20, 2): sf(g("camino_word") - .1 + .05 * i, "paso_cam", .55)
                sf(g("camino_word") + 1.4, "bajada", .4)
            if g("tantea_word") is not None:
                for i in range(5): sf(g("tantea_word") - .05 + .24 * i, "toc", .45)
            if g("deshace_word") is not None: sf(g("deshace_word") - .1, "rebobina" if "rebobina" in AU.SFX else "whoosh", .5)
            if g("vuelta_word") is not None: sf(g("vuelta_word") - .05, "boing", .55)
        if tp == "capas":
            t1 = g("capa_word"); t2 = g("siempre_word")
            if t1 is not None and t2 is not None:
                t1 -= .1; t2 -= .5; n = 16
                for i in range(0, n, 2): sf(t1 + (t2 - t1) * i / n + .08, "giro", .55)
                for j in range(3): sf(t1 + (t2 - t1) * (j + 1) / 3, "palomita", .55)
            if g("metodo_word") is not None: sf(g("metodo_word") - .2, "desliz", .5)
            if g("cien_word") is not None: sf(g("cien_word") - .15, "pop", .55)
            if g("siempre_word") is not None: sf(g("siempre_word") - .1, "ding", .6)

    V.cubo3d = cubo3d; V.cubo_iso = staticmethod(cubo_iso)
    for k, fn in (("rubik", e_rubik), ("cifra_cubo", e_cifra_cubo), ("mar_cubos", e_mar_cubos), ("segundo", e_segundo), ("universos", e_universos),
                  ("dios", e_dios), ("camino", e_camino), ("capas", e_capas)):
        setattr(V, "e_" + k, fn); setattr(V, "efectos_" + k, efectos_rubik)
