"""Escenas del ANUNCIO de Spyrex (30-nov-2026): el vídeo se anuncia a sí mismo («este vídeo no lo ha editado nadie»).
Estética del producto (azul tinta + oro de subtítulo). Reproduce vídeos reales del canal dentro de móviles (`clips/*.mp4` del proyecto).

editor     sala de edición con la línea de tiempo REAL de este vídeo: monitor con un clip, tira de fotogramas que corre, onda de la voz
           (sale de voz.wav) y palabras en su sitio, cabezal fijo. modo "gancho": cero_word → píldora «EDITADO A MANO · 0 CORTES».
           modo "cierre": misma composición; la tira y el monitor acaban exactamente como en el fotograma 0 (bucle).
           clips: ["clips/a.mp4", ...] (monitor y miniaturas).
prompt     ventana de chat (modo "gancho"/"cierre": visible desde el fotograma 0; el cierre no tiene eventos y acaba igual que el 0): enviado_txt (burbuja que sale en enviado_word), escribe_txt (se teclea en la caja entre escribe_word y
           fin_word, sincronizado con la voz), temas [...] (al acabar, «lo que quieras» va cambiando por temas reales).
pasos      lista de pasos que se encienden: items [{word, txt, ico: lupa/doc/mic/play/onda}].
muro       tres móviles con vídeos reales que entran en su palabra: clips [{src, word, txt}]. El último en entrar queda delante.
           modo "gancho"/"cierre": los tres ya reproducen desde el fotograma 0 (word opcional = cuál pasa delante); el cierre acaba como el 0.
ceros      contadores que caen a 0: items [{word, txt, ico: cam/pc/tijera}].
viral      móvil con un vídeo y su barra de reproducción: final_word (la barra llega al final y salen personas alrededor),
           gancho_word (marca del primer segundo), bucle_word (flecha circular: vuelve a empezar). clip: "clips/x.mp4".
producto   logo + nombre (logo_word), portátil (kit_word) donde se instala el logo (instala_word), píldora «KIT PARA CLAUDE»,
           burbuja de mensaje (msg_word). Sin precio (decisión del usuario).
perfil     tarjeta de perfil (handle, bio, avatar = ruta a la foto de perfil, p. ej. "../../marca/poreso-perfil-1080.png") con el enlace (enlace_word: pulso + toque), avión de papel que vuela a «ese amigo»
           (comparte_word, amigo_word). link_txt.
"""
import math
from pathlib import Path

import numpy as np
import skia


def instalar(V, G):
    TI, texto, ancho, fuente, color, relleno, trazo, rrc = (G[k] for k in ("TI", "texto", "ancho", "fuente", "color", "relleno", "trazo", "rrc"))
    resorte, aparece, CX, AU, W = G["resorte"], G["aparece"], G["CX"], G["AU"], G["W"]
    ORO, ORO_T, TINTA, AZUL, PAPEL = "#FFB83D", "#2A1A00", "#0B1024", "#74AEFF", "#F4F1E8"
    for nom, a, b in (("estudio", "#121A3C", "#060A1A"), ("estudio2", "#161236", "#07061A")):
        G["SUP"].setdefault(nom, dict(a=a, b=b, txt="#FFFFFF", sub="#C9D3F2", acc=ORO, tierra="#1A2348", borde="#2D3A70", grid=False))
    FNT = {}
    def F(peso, px, fam="Inter"):
        k = (fam, peso, px)
        if k not in FNT: FNT[k] = fuente(fam, peso, px)
        return FNT[k]
    def tw(self, e, s, k): return self.ta(s[k], e) if s.get(k) else 1e9
    def io(u): u = TI.clamp(u); return u * u * (3 - 2 * u)
    SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone)

    # ---------------------------------------------------------------- vídeos reales (cv2, caché por proceso)
    class Clip:
        def __init__(self, ruta):
            import cv2
            self.cv2 = cv2; self.cap = cv2.VideoCapture(str(ruta)); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
            self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1; self.idx = -9; self.img = None
        def frame(self, t):
            i = int((t * self.fps) % self.n)
            if i == self.idx and self.img is not None: return self.img
            if i != self.idx + 1: self.cap.set(self.cv2.CAP_PROP_POS_FRAMES, i)
            ok, f = self.cap.read()
            if not ok: return self.img
            rgba = np.dstack([f[..., ::-1], np.full(f.shape[:2], 255, np.uint8)]).copy()
            self.img = skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType); self.idx = i
            return self.img
    CLIPS, MINI, ENV = {}, {}, {}
    def avatar(self, rel):
        if not rel: return None
        if not hasattr(self, "_spx_avatar"):
            p = Path(rel) if Path(rel).is_absolute() else (self.proy / rel)
            if not p.exists(): p = Path.cwd() / rel
            self._spx_avatar = skia.Image.open(str(p)) if p.exists() else None
        return self._spx_avatar
    def clip(self, rel):
        p = str(self.proy / rel)
        if p not in CLIPS: CLIPS[p] = Clip(p)
        return CLIPS[p]
    def mini(self, rel, t):
        k = (rel, round(t, 2))
        if k not in MINI:
            import cv2
            cap = cv2.VideoCapture(str(self.proy / rel)); fps = cap.get(cv2.CAP_PROP_FPS) or 30
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps)); ok, f = cap.read(); cap.release()
            if not ok: f = np.zeros((960, 540, 3), np.uint8)
            f = cv2.resize(f, (108, 192), interpolation=cv2.INTER_AREA)
            MINI[k] = skia.Image.fromarray(np.dstack([f[..., ::-1], np.full(f.shape[:2], 255, np.uint8)]).copy(), colorType=skia.kRGBA_8888_ColorType)
        return MINI[k]
    def envolvente(self):
        if "v" not in ENV:
            try:
                import soundfile as sf_
                y, sr = sf_.read(str(self.proy / "voz.wav"), dtype="float32")
                if y.ndim > 1: y = y.mean(1)
                hop = sr // 100; n = len(y) // hop
                env = np.sqrt((y[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-9)
                ENV["v"] = np.clip(env / (np.percentile(env, 98) + 1e-6), 0, 1)
            except Exception:
                rng = np.random.default_rng(7); ENV["v"] = np.clip(.3 + .5 * np.abs(np.sin(np.arange(9000) / 9)) * rng.random(9000), 0, 1)
        return ENV["v"]

    def pantalla(c, img, x, y, w, h, r, a=1.0, oscuro=0.0):
        """Móvil: marco negro, pantalla con la imagen (recortada a esquinas redondas), isla arriba."""
        c.drawRRect(rrc(x, y + 18, w + 10, h + 10, r + 8), skia.Paint(AntiAlias=True, Color=color("#000000", .55 * a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)))
        c.drawRRect(rrc(x, y, w + 16, h + 16, r + 8), relleno("#05070F", a))
        c.drawRRect(rrc(x, y, w + 16, h + 16, r + 8), trazo("#3A4578", 3, a))
        c.save(); c.clipRRect(rrc(x, y, w, h, r), True)
        if img is not None:
            p = skia.Paint(AntiAlias=True); p.setAlphaf(a)
            c.drawImageRect(img, skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), SAMP, p)
        else:
            c.drawRect(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), relleno("#141B38", a))
        if oscuro > 0: c.drawRect(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), relleno("#060A1A", oscuro * a))
        c.restore()
        c.drawRRect(rrc(x, y - h / 2 + 16, w * .3, 16, 8), relleno("#000000", .9 * a))

    def fondo(c, t, a="#121A3C", b="#060A1A", glow=ORO):
        c.drawRect(skia.Rect(-80, -80, W + 80, 2000), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1300)], [color(a), color(b)])))
        g = skia.Paint(AntiAlias=True, Color=color(glow, .10), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 160))
        c.drawCircle(CX + 90 * math.sin(t * .23), 640 + 60 * math.cos(t * .31), 300, g)
        for k in range(14):                                                  # rejilla muy suave
            c.drawLine(40 + 75 * k, 120, 40 + 75 * k, 1220, trazo("#FFFFFF", 1, .025))
        for k in range(15): c.drawLine(-20, 130 + 75 * k, W + 20, 130 + 75 * k, trazo("#FFFFFF", 1, .025))
        rng = np.random.default_rng(3)
        for k in range(26):                                                  # polvo de luz
            x0, y0, v = 40 + rng.random() * 880, rng.random() * 1000, .2 + rng.random() * .5
            y_ = 170 + (y0 - t * 18 * v) % 1000; c.drawCircle(x0, y_, 1.5 + 2 * v, relleno("#FFFFFF", .10 + .25 * v * (.6 + .4 * math.sin(t * 2 + k))))

    def icono(c, ico, x, y, s, col, a=1.0):
        st = trazo(col, 5 * s, a)
        if ico == "lupa":
            c.drawCircle(x - 6 * s, y - 6 * s, 18 * s, st); c.drawLine(x + 7 * s, y + 7 * s, x + 20 * s, y + 20 * s, trazo(col, 7 * s, a))
        elif ico == "doc":
            c.drawRRect(rrc(x, y, 38 * s, 48 * s, 6 * s), st)
            for k in range(3): c.drawLine(x - 10 * s, y - 10 * s + 11 * k * s, x + 10 * s, y - 10 * s + 11 * k * s, trazo(col, 4 * s, a))
        elif ico == "mic":
            c.drawRRect(rrc(x, y - 8 * s, 20 * s, 32 * s, 10 * s), st); c.drawArc(skia.Rect(x - 18 * s, y - 14 * s, x + 18 * s, y + 18 * s), 0, 180, False, st)
            c.drawLine(x, y + 18 * s, x, y + 26 * s, st)
        elif ico == "play":
            c.drawRRect(rrc(x, y, 48 * s, 38 * s, 8 * s), st)
            c.drawPath(skia.Path.Polygon([(x - 6 * s, y - 9 * s), (x - 6 * s, y + 9 * s), (x + 10 * s, y)], True), relleno(col, a))
        elif ico == "onda":
            for k in range(7):
                h_ = (6 + 16 * abs(math.sin(k * 1.3))) * s
                c.drawLine(x - 21 * s + 7 * k * s, y - h_, x - 21 * s + 7 * k * s, y + h_, trazo(col, 4 * s, a))
        elif ico == "cam":
            c.drawRRect(rrc(x - 4 * s, y, 40 * s, 30 * s, 6 * s), st)
            c.drawPath(skia.Path.Polygon([(x + 16 * s, y - 8 * s), (x + 30 * s, y - 15 * s), (x + 30 * s, y + 15 * s), (x + 16 * s, y + 8 * s)], True), relleno(col, a))
        elif ico == "pc":
            c.drawRRect(rrc(x, y - 6 * s, 52 * s, 34 * s, 5 * s), st); c.drawLine(x - 12 * s, y + 20 * s, x + 12 * s, y + 20 * s, st)
            c.drawLine(x, y + 11 * s, x, y + 20 * s, st)
        elif ico == "tijera":
            for sg in (-1, 1):
                c.drawCircle(x - 12 * s, y + sg * 12 * s, 8 * s, st)
                c.drawLine(x - 5 * s, y + sg * 7 * s, x + 22 * s, y - sg * 10 * s, st)

    def check(c, x, y, r, u, a=1.0):
        c.drawCircle(x, y, r, trazo("#3A4578", 4, a))
        if u <= 0: return
        k = resorte(u, 10, 12)
        c.drawCircle(x, y, r * min(1.0, k), relleno(ORO, a))
        p = skia.Path(); p.moveTo(x - r * .42, y + r * .02); p.lineTo(x - r * .1, y + r * .34); p.lineTo(x + r * .45, y - r * .32)
        c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=r * .22, StrokeCap=skia.Paint.kRound_Cap, Color=color(ORO_T, a * TI.clamp(u / .15))))

    def burbuja(c, txt, x, y, fnt, a, fondo_=ORO, col=ORO_T, maxw=640, cola="d"):
        w_ = min(maxw, ancho(txt, fnt) + 56); h_ = fnt.px * 1.0 + 40
        c.drawRRect(rrc(x, y, w_, h_, 26), relleno(fondo_, a))
        tx = x + w_ / 2 - 26 if cola == "d" else x - w_ / 2 + 26
        c.drawPath(skia.Path.Polygon([(tx - 14, y + h_ / 2 - 6), (tx + 10, y + h_ / 2 - 6), (tx + (16 if cola == "d" else -16), y + h_ / 2 + 16)], True), relleno(fondo_, a))
        texto(c, txt, x, y, fnt, col, alfa=a)
        return w_

    # ---------------------------------------------------------------- 1 · sala de edición (gancho / cierre)
    def e_editor(self, c, e, t, S):
        s = e["spec"]; cierre = s.get("modo") == "cierre"
        p = (t - self.fin_s) if cierre else t                     # posición «de la tira»: en el cierre acaba en 0 = fotograma 0
        fondo(c, t)
        clips = s.get("clips", [])
        # monitor arriba (detrás de la portada en el fotograma 0)
        if clips:
            img = clip(self, clips[0]).frame(p + 3.0)
            pantalla(c, img, CX, 360, 196, 348, 22)
            texto(c, "● REC", CX + 170, 220, F(800, 24, "JetBrainsMono"), "#FF5A4D", alfa=.0)
        # panel de la línea de tiempo
        px0, px1, py0, py1 = 90, 945, 600, 1160
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(px0, py0, px1, py1), 26, 26), relleno("#0B1130", .92))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(px0, py0, px1, py1), 26, 26), trazo("#2D3A70", 3))
        lab = F(700, 20, "JetBrainsMono")
        for txt_, yy in (("VÍDEO", 650), ("VOZ", 850), ("PALABRAS", 1010)):
            texto(c, txt_, px0 + 28, yy, lab, "#8C97C8", alinear="i", tracking=.12)
        c.save(); c.clipRect(skia.Rect(px0 + 6, py0 + 6, px1 - 6, py1 - 6))
        # tira de fotogramas (miniaturas reales) que corre
        vel = 130.0; wth = 104
        if clips:
            off = (p * vel) % (wth + 8)
            base = int(math.floor(p * vel / (wth + 8)))
            for k in range(-1, 11):
                x = px0 + 20 + k * (wth + 8) - off
                j = base + k; rel = clips[j % len(clips)]
                im = mini(self, rel, 1.0 + (j * 1.7) % 7)
                c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(x, 672, x + wth, 672 + 120), 10, 10), True)
                c.drawImageRect(im, skia.Rect(x, 672 - 32, x + wth, 672 + 152), SAMP, skia.Paint(AntiAlias=True))
                c.restore()
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 672, x + wth, 792), 10, 10), trazo("#FFFFFF", 2, .18))
        # onda de la voz (real) alrededor del cabezal
        env = envolvente(self); xc = CX; pps = 210.0
        for k in range(-55, 56):
            x = xc + k * 7.5; tt = t + (x - xc) / pps
            v = float(env[int(tt * 100)]) if 0 <= tt * 100 < len(env) else 0.0
            h_ = 6 + 70 * v; pas = x < xc
            c.drawLine(x, 880 - h_, x, 880 + h_, trazo(ORO if pas else "#5B6696", 4.5, .95 if pas else .7))
        # palabras en su sitio
        fw = F(700, 26)
        for w_ in self.palabras:
            if w_["e"] < t - 2.6 or w_["s"] > t + 2.6: continue
            x = xc + (w_["s"] - t) * pps; wd = max(60, (w_["e"] - w_["s"]) * pps)
            act = w_["s"] <= t <= w_["e"] + .05
            rr_ = skia.RRect.MakeRectXY(skia.Rect(x, 985, x + wd - 4, 1035), 10, 10)
            c.drawRRect(rr_, relleno(ORO if act else "#1A2450", .95))
            c.save(); c.clipRRect(rr_, True)
            texto(c, w_["w"].strip("¿?¡!.,;:«»\"…"), x + 10, 1010, fw, ORO_T if act else "#C9D3F2", alinear="i")
            c.restore()
        c.restore()
        # cabezal
        c.drawLine(xc, 640, xc, 1045, trazo(ORO, 3))
        c.drawPath(skia.Path.Polygon([(xc - 16, 628), (xc + 16, 628), (xc, 648)], True), relleno(ORO))
        mm = max(0.0, t); texto(c, f"00:{int(mm):02d}.{int(mm * 10) % 10}", xc, 1068, F(700, 24, "JetBrainsMono"), ORO, tnum=True)
        # píldora del gancho: 0 cortes
        tc = tw(self, e, s, "cero_word")
        if not cierre and t > tc:
            u = aparece(t - tc, .15); k_ = resorte(t - tc, 9, 12)
            self.pildora(c, "EDITADO A MANO · 0 CORTES", CX, 1118 + 14 * (1 - k_), S, u, fnt=F(800, 30), fondo="#FF5A4D", col="#FFFFFF")

    # ---------------------------------------------------------------- 2 · la frase
    def e_prompt(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, "#161236", "#07061A", AZUL); modo = s.get("modo")
        te_, tf_, tenv = tw(self, e, s, "escribe_word"), tw(self, e, s, "fin_word"), tw(self, e, s, "enviado_word")
        if modo == "cierre": te_ = tf_ = tenv = 1e9
        dt0 = t - e["t0"]; u0 = aparece(dt0, .25); k0 = resorte(dt0, 8, 11)
        if modo in ("gancho", "cierre"): u0, k0 = 1.0, 1.0
        c.save(); c.translate(CX, 640); s_ = .92 + .08 * k0; c.scale(s_, s_); c.translate(-CX, -640)
        x0, x1, y0, y1 = 95, 945, 230, 1090
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0 + 20, x1, y1 + 20), 34, 34), skia.Paint(AntiAlias=True, Color=color("#000000", .5 * u0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 34, 34), relleno("#101734", u0))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 34, 34), trazo("#2D3A70", 3, u0))
        for k, cl in enumerate(("#FF5F57", "#FEBC2E", "#28C840")): c.drawCircle(x0 + 44 + 30 * k, y0 + 44, 9, relleno(cl, u0))
        texto(c, "Claude Code · Spyrex", CX, y0 + 44, F(600, 26, "JetBrainsMono"), "#8C97C8", alfa=u0)
        c.drawLine(x0, y0 + 88, x1, y0 + 88, trazo("#2D3A70", 2, u0))
        # burbuja enviada (la frase que hizo este vídeo)
        if t > tenv:
            u = aparece(t - tenv, .15); k = resorte(t - tenv, 9, 12)
            c.save(); c.translate(x1 - 60, 400); c.scale(.85 + .15 * k, .85 + .15 * k)
            w_ = min(700, ancho(s.get("enviado_txt", ""), F(700, 36)) + 56)
            burbuja(c, s.get("enviado_txt", ""), -w_ / 2, 0, F(700, 36), u)
            c.restore()
            # respuesta: trabajando…
            ur = aparece(t - tenv - .45, .2)
            if ur > 0:
                texto(c, "✓ Vídeo listo · 1080×1920", x0 + 50, 500, F(600, 30, "JetBrainsMono"), "#4FD69C", alinear="i", alfa=ur * TI.clamp((t - tenv - .9) / .2))
                for k in range(3):
                    c.drawCircle(x0 + 62 + 26 * k, 500, 7, relleno("#8C97C8", ur * (1 - TI.clamp((t - tenv - .9) / .2)) * (.3 + .7 * ((t * 3 + k * .33) % 1))))
            uf_ = aparece(t - tenv - .95, .2)
            if uf_ > 0:                                                      # el archivo terminado
                kf = resorte(t - tenv - .95, 9, 12); fy = 690
                c.save(); c.translate(CX, fy); c.scale(.85 + .15 * kf, .85 + .15 * kf)
                c.drawRRect(rrc(0, 0, 700, 190, 28), relleno("#18224A", uf_)); c.drawRRect(rrc(0, 0, 700, 190, 28), trazo(ORO, 3, uf_))
                c.drawRRect(rrc(-255, 0, 104, 150, 14), relleno(TINTA, uf_)); c.drawRRect(rrc(-255, 0, 104, 150, 14), trazo("#3A4578", 3, uf_))
                c.drawPath(skia.Path.Polygon([(-270, -22), (-270, 22), (-232, 0)], True), relleno(ORO, uf_))
                texto(c, "anuncio-spyrex.mp4", -170, -36, F(800, 36), PAPEL, alinear="i", alfa=uf_)
                texto(c, f"1080×1920 · 0:{int(self.fin_s):02d} · voz + subtítulos", -170, 22, F(600, 26, "JetBrainsMono"), "#8C97C8", alinear="i", alfa=uf_)
                for q in range(4): c.drawRRect(rrc(-150 + 60 * q, 64, 48, 10, 5), relleno(ORO, .9 * uf_))
                c.restore()
        # caja de texto: se teclea con la voz
        bx0, bx1, by = x0 + 40, x1 - 40, 930
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by - 70, bx1, by + 70), 24, 24), relleno("#0A0F26", u0))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by - 70, bx1, by + 70), 24, 24), trazo(ORO if te_ < t else "#2D3A70", 3, u0))
        full = s.get("escribe_txt", ""); fm = F(600, 38, "JetBrainsMono")
        n = int(len(full) * TI.clamp((t - te_ + .05) / max(.3, tf_ - te_ + .25))) if t > te_ - .05 else 0
        txt_ = full[:n]
        temas = s.get("temas", [])
        if t > tf_ + .35 and temas:
            j = int((t - tf_ - .35) / .42) % len(temas); base_ = full.rsplit(" sobre ", 1)[0] + " sobre "
            txt_ = base_ + temas[j]
        if not txt_: txt_ = ""
        # encaje de ancho: dos líneas si no cabe
        lin = [txt_]
        if ancho(txt_, fm) > bx1 - bx0 - 70 and " sobre " in txt_:
            a_, b_ = txt_.split(" sobre ", 1); lin = [a_ + " sobre", b_]
        yy = by - (len(lin) - 1) * 24
        for k, l in enumerate(lin):
            col = PAPEL
            wl = texto(c, ("› " if k == 0 else "  ") + l, bx0 + 34, yy + 48 * k, fm, col, alinear="i", alfa=u0)
        if (t * 2) % 1 < .55:
            cx_ = bx0 + 34 + ancho(("› " if len(lin) == 1 else "  ") + lin[-1], fm) + 6
            c.drawRect(skia.Rect(cx_, yy + 48 * (len(lin) - 1) - 22, cx_ + 18, yy + 48 * (len(lin) - 1) + 22), relleno(ORO, u0))
        if t > tf_ + .35 and temas:                                           # el tema cambia en oro
            pass
        c.restore()

    # ---------------------------------------------------------------- 3 · los pasos
    def e_pasos(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, "#121A3C", "#060A1A", ORO)
        items = s.get("items", []); n = len(items); y0 = 640 - (n - 1) * 85
        tiempos = [self.ta(it["word"], e) for it in items]
        # línea de progreso
        c.drawLine(CX - 300, y0, CX - 300, y0 + 170 * (n - 1), trazo("#2D3A70", 6))
        hecho = sum(1 for tt in tiempos if t > tt)
        if hecho:
            yl = y0 + 170 * (hecho - 1) + 170 * TI.clamp((t - tiempos[hecho - 1]) / .3) * (0 if hecho == n else 0)
            c.drawLine(CX - 300, y0, CX - 300, y0 + 170 * (hecho - 1), trazo(ORO, 6))
        for k, it in enumerate(items):
            tt = tiempos[k]; y = y0 + 170 * k; on = t > tt; u = aparece(t - e["t0"] - .07 * k, .25)
            k_ = resorte(t - tt, 9, 12) if on else 0
            act = on and (k == n - 1 or t < tiempos[k + 1])
            c.drawRRect(rrc(CX + 40, y, 620, 132, 28), relleno("#18224A" if act else "#0F1634", .96 * u))
            c.drawRRect(rrc(CX + 40, y, 620, 132, 28), trazo(ORO if act else "#2D3A70", 3, u))
            if act:
                c.drawRRect(rrc(CX + 40, y, 620, 132, 28), skia.Paint(AntiAlias=True, Color=color(ORO, .18), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24)))
            c.drawCircle(CX - 300, y, 46, relleno(ORO if on else "#18224A", u)); c.drawCircle(CX - 300, y, 46, trazo(ORO, 3, u))
            icono(c, it.get("ico", "doc"), CX - 300, y, 1.0, ORO_T if on else ORO, u)
            texto(c, it["txt"], CX - 230, y, F(800, 42), PAPEL if on else "#8C97C8", alinear="i", alfa=u)
            check(c, CX + 300, y, 26, (t - tt) if on else 0, u)
            if it.get("ico") == "onda" and on:                               # palabras que encajan en la onda
                for q in range(5):
                    uq = aparece(t - tt - .1 * q, .12)
                    c.drawRRect(rrc(CX - 170 + 86 * q, y + 92, 76, 26, 8), relleno(ORO, .9 * uq))

    # ---------------------------------------------------------------- 4 · el muro de vídeos
    def e_muro(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, "#161236", "#07061A", AZUL)
        cl = s.get("clips", []); xs = [CX - 250, CX + 250, CX]; modo = s.get("modo")
        ts_ = [self.ta(q["word"], e) if q.get("word") and modo != "cierre" else 1e9 for q in cl]
        base_t = (t - self.fin_s) if modo == "cierre" else t
        orden = sorted(range(len(cl)), key=lambda j: (t > ts_[j], ts_[j]))   # el último que entró, delante
        for j in orden:
            q = cl[j]; tj = ts_[j]; on = t > tj or modo in ("gancho", "cierre")
            u = 1.0 if modo in ("gancho", "cierre") else aparece(t - e["t0"] - .1 * j, .3)
            ult = t > tj and all(not (t > ts_[i] and ts_[i] > tj) for i in range(len(cl)))
            k = (resorte(t - tj, 8, 11) if t > tj else 0) if modo not in ("gancho", "cierre") or t > tj else 1.0
            if modo in ("gancho", "cierre") and not ult: k = .9
            sc = (.78 + .22 * k * (1.0 if ult else .82))
            x = xs[j] if not ult else xs[j] + (CX - xs[j]) * io((t - tj) / .45) * (1 if j < 2 else 0)
            y = 680 + 40 * (1 - u)
            c.save(); c.translate(x, y); c.rotate((-7 if j == 0 else 7 if j == 1 else 0) * (1 - (io((t - tj) / .45) if ult else 0))); c.scale(sc, sc)
            img = (clip(self, q["src"]).frame(base_t + .2 + 1.3 * j) if modo in ("gancho", "cierre") else clip(self, q["src"]).frame(max(0.0, t - tj) + .2)) if on else None
            pantalla(c, img, 0, 0, 330, 586, 32, u, oscuro=0 if (ult or (modo in ("gancho", "cierre") and not any(t > x for x in ts_))) else (.55 if on else .0))
            if not on:
                c.drawCircle(0, 0, 46, relleno("#FFFFFF", .12 * u)); c.drawPath(skia.Path.Polygon([(-14, -22), (-14, 22), (24, 0)], True), relleno("#FFFFFF", .5 * u))
            c.restore()
            if ult:
                ua = aparece(t - tj - .15, .15)
                self.pildora(c, q.get("txt", ""), CX, 1030, S, ua, fnt=F(800, 34), fondo=ORO, col=ORO_T)

    # ---------------------------------------------------------------- 5 · ceros
    def e_ceros(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, "#121A3C", "#060A1A", "#FF5A4D")
        for k, it in enumerate(s.get("items", [])):
            tt = self.ta(it["word"], e); y = 330 + 250 * k; u = aparece(t - e["t0"] - .08 * k, .25)
            c.drawRRect(rrc(CX, y, 820, 200, 32), relleno("#0F1634", .95 * u)); c.drawRRect(rrc(CX, y, 820, 200, 32), trazo("#2D3A70", 3, u))
            c.drawCircle(CX - 320, y, 62, relleno("#18224A", u)); icono(c, it.get("ico", "cam"), CX - 320, y, 1.35, PAPEL, u)
            uc = TI.clamp((t - tt) / .25)
            if uc > 0:
                c.drawLine(CX - 368, y + 48, CX - 368 + 96 * uc, y - 48 * (2 * uc - 1), trazo("#FF5A4D", 9, u))
            texto(c, it["txt"], CX - 220, y, F(800, 46), PAPEL, alinear="i", alfa=u, tracking=.04)
            # número que rueda hasta 0
            v = 9 - 9 * io((t - tt + .45) / .45) if t > tt - .45 else 9
            dig = int(round(v)); frac = v - math.floor(v)
            c.save(); c.clipRect(skia.Rect(CX + 230, y - 80, CX + 370, y + 80))
            fz = F(900, 130); yoff = (frac * 140) if 0 < v < 9 else 0
            for dd, yy in ((int(math.floor(v)), y + yoff), (int(math.floor(v)) + 1, y + yoff - 140)):
                if 0 <= dd <= 9: texto(c, str(dd), CX + 300, yy, fz, ORO if v < .5 else PAPEL, alfa=u, tnum=True)
            c.restore()

    # ---------------------------------------------------------------- 6 · por qué se hace viral
    def e_viral(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, "#161236", "#07061A", ORO)
        tf_, tg, tb = (tw(self, e, s, k) for k in ("final_word", "gancho_word", "bucle_word"))
        dt0 = t - e["t0"]; u0 = aparece(dt0, .25)
        # personas alrededor cuando se ve hasta el final
        if t > tf_:
            rng = np.random.default_rng(11)
            for q in range(34):
                an = rng.random() * 2 * math.pi; rr = 330 + rng.random() * 170; d = rng.random() * .9
                uq = resorte(t - tf_ - d, 7, 10) if t > tf_ + d else 0
                if uq <= 0: continue
                x = CX + rr * math.cos(an) * uq; y = 600 + rr * .95 * math.sin(an) * uq
                if not (80 < x < 925 and 190 < y < 1150): continue
                cl = ORO if q % 3 == 0 else "#C9D3F2"
                c.drawCircle(x, y - 14, 11, relleno(cl, .9 * TI.clamp(uq))); c.drawRRect(rrc(x, y + 9, 26, 22, 10), relleno(cl, .9 * TI.clamp(uq)))
        # el móvil con el vídeo
        img = clip(self, s.get("clip", "")).frame(dt0 + .3) if s.get("clip") else None
        k = resorte(dt0, 8, 11)
        c.save(); c.translate(CX, 560); c.scale(.85 + .15 * k, .85 + .15 * k)
        pantalla(c, img, 0, 0, 390, 693, 36, u0)
        # flecha circular del bucle
        if t > tb:
            ub = TI.clamp((t - tb) / .7)
            arc = skia.Path(); arc.addArc(skia.Rect(-260, -370, 260, 370), -90, 340 * io(ub))
            c.drawPath(arc, trazo(ORO, 12))
            an = math.radians(-90 + 340 * io(ub)); ax, ay = 260 * math.cos(an), 370 * math.sin(an)
            c.drawCircle(ax, ay, 16, relleno(ORO))
        c.restore()
        # barra de reproducción
        bx0, bx1, by = CX - 300, CX + 300, 1020
        if tb < t: prog = 1 - io((t - tb) / .6) if t < tb + .6 else ((t - tb - .6) * .25) % 1
        elif tf_ < t: prog = 1.0
        else: prog = TI.clamp(dt0 / max(.5, tf_ - e["t0"]))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by - 8, bx1, by + 8), 8, 8), relleno("#2D3A70", u0))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by - 8, bx0 + (bx1 - bx0) * prog, by + 8), 8, 8), relleno(ORO, u0))
        c.drawCircle(bx0 + (bx1 - bx0) * prog, by, 16, relleno(PAPEL, u0))
        if tf_ < t < tb:
            self.pildora(c, "VISTO HASTA EL FINAL", CX, 1085, S, aparece(t - tf_, .15), fnt=F(800, 32), fondo="#3DDC84", col="#062012")
        if t > tg:                                                            # marca del primer segundo
            ug = aparece(t - tg, .15) * (1 - TI.clamp((t - tb) / .3))
            c.drawLine(bx0 + 20, by - 40, bx0 + 20, by + 8, trazo(ORO, 4, ug))
            self.pildora(c, "⚡ 1.er SEGUNDO", bx0 + 20, by - 72, S, ug, fnt=F(800, 28), fondo=ORO, col=ORO_T)
        if t > tb:
            self.pildora(c, "Y VUELVE A EMPEZAR", CX, 1085, S, aparece(t - tb - .3, .15), fnt=F(800, 32), fondo=ORO, col=ORO_T)

    # ---------------------------------------------------------------- 7 · el producto
    def e_producto(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, "#121A3C", "#060A1A", ORO)
        tl, tk, ti, tm = (tw(self, e, s, k) for k in ("logo_word", "kit_word", "instala_word", "msg_word"))
        dt0 = t - e["t0"]
        # portátil (aparece con «kit»); el logo entra en su pantalla con «ordenador»
        if t > tk:
            u = aparece(t - tk, .2); k = resorte(t - tk, 8, 11)
            c.save(); c.translate(CX, 1000); c.scale(.85 + .15 * k, .85 + .15 * k)
            c.drawRRect(rrc(0, 20, 560, 40, 12), skia.Paint(AntiAlias=True, Color=color("#000000", .5 * u), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24)))
            c.drawRRect(rrc(0, -150, 520, 330, 22), relleno("#05070F", u)); c.drawRRect(rrc(0, -150, 520, 330, 22), trazo("#3A4578", 3, u))
            c.drawRRect(rrc(0, -150, 488, 298, 12), relleno("#121A3C", u))
            c.drawPath(skia.Path.Polygon([(-300, 22), (300, 22), (270, -12), (-270, -12)], True), relleno("#2A3466", u))
            c.drawRRect(rrc(0, 28, 620, 16, 8), relleno("#1A2348", u))
            ui = io((t - ti) / .45) if t > ti else 0
            if ui > 0:
                y_ = -150 - 260 * (1 - ui)
                c.save(); c.clipRRect(rrc(0, -150, 488, 298, 12), True)
                c.drawRRect(rrc(0, y_ - 20, 130, 130, 30), relleno(ORO, u))
                c.drawPath(skia.Path.Polygon([(-18, y_ - 54), (-18, y_ + 14), (38, y_ - 20)], True), relleno(ORO_T, u))
                c.restore()
                uo = aparece(t - ti - .45, .15)
                if uo > 0:
                    c.drawRRect(rrc(0, -40, 260, 48, 24), relleno("#3DDC84", uo)); texto(c, "✓ INSTALADO", 0, -40, F(800, 26), "#062012", alfa=uo)
            c.restore()
            self.pildora(c, "KIT PARA CLAUDE", CX, 1100, S, u * ((1 - aparece(t - tm, .2)) if t > tm else 1.0), fnt=F(800, 32), fondo=ORO, col=ORO_T)
        ul = TI.clamp((t - tl + .25) / .2) if t > tl - .25 else 0; kl = resorte(t - tl + .25, 8, 10) if ul else 0
        if ul:
            c.save(); c.translate(CX, 290); c.scale(.6 + .4 * kl, .6 + .4 * kl); c.rotate(-8 * (1 - kl))
            c.drawRRect(rrc(0, 10, 240, 240, 56), skia.Paint(AntiAlias=True, Color=color(ORO, .45), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 50)))
            c.drawRRect(rrc(0, 0, 240, 240, 56), relleno(ORO))
            c.drawPath(skia.Path.Polygon([(-34, -62), (-34, 62), (70, 0)], True), relleno(ORO_T))
            sh = ((t - tl) * .8) % 2.2 - .6                                    # brillo que cruza
            c.save(); c.clipRRect(rrc(0, 0, 240, 240, 56), True)
            c.drawPath(skia.Path.Polygon([(-200 + 300 * sh, -140), (-140 + 300 * sh, -140), (-260 + 300 * sh, 140), (-320 + 300 * sh, 140)], True), relleno("#FFFFFF", .35))
            c.restore(); c.restore()
            texto(c, "Spyrex", CX, 500, F(800, 110, "Inter"), PAPEL, alfa=ul, tracking=-.02)
        if t > tm:
            u = aparece(t - tm, .2) * TI.clamp((tm + 4 - t) / .3)
            c.save(); c.translate(CX - 120, 1120)
            w_ = burbuja(c, "Hazme un vídeo sobre…", 0, 0, F(700, 34), u, fondo_="#1A2450", col=PAPEL, cola="i")
            c.restore()
            check(c, CX - 120 + w_ / 2 + 50, 1120, 26, t - tm - .4, u)

    # ---------------------------------------------------------------- 8 · perfil y enlace
    def e_perfil(self, c, e, t, S):
        s = e["spec"]; fondo(c, t, "#161236", "#07061A", AZUL)
        te_, tc, ta_ = (tw(self, e, s, k) for k in ("enlace_word", "comparte_word", "amigo_word"))
        dt0 = t - e["t0"]; u0 = aparece(dt0, .25); k0 = resorte(dt0, 8, 11)
        c.save(); c.translate(CX, 500); c.scale(.9 + .1 * k0, .9 + .1 * k0); c.translate(-CX, -500)
        c.drawRRect(rrc(CX, 500, 820, 640, 40), relleno("#101734", u0)); c.drawRRect(rrc(CX, 500, 820, 640, 40), trazo("#2D3A70", 3, u0))
        av = avatar(self, s.get("avatar"))
        if av is not None:                                                   # foto de perfil real del canal (logo), recortada en círculo
            c.save(); pa = skia.Path(); pa.addCircle(CX - 290, 320, 86); c.clipPath(pa, doAntiAlias=True)
            c.drawImageRect(av, skia.Rect.MakeXYWH(CX - 376, 234, 172, 172), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=u0))
            c.restore()
        else:
            c.drawCircle(CX - 290, 320, 86, relleno(ORO, u0))
            c.drawPath(skia.Path.Polygon([(CX - 312, 285), (CX - 312, 355), (CX - 250, 320)], True), relleno(ORO_T, u0))
        texto(c, s.get("handle", "@micanal"), CX - 170, 290, F(800, 46), PAPEL, alinear="i", alfa=u0)
        c.drawRRect(rrc(CX + 30, 352, 400, 50, 14), relleno(AZUL, u0)); texto(c, "Seguir", CX + 30, 352, F(800, 28), TINTA, alfa=u0)
        for k, l in enumerate(s.get("bio", [])):
            texto(c, l, CX - 380, 470 + 50 * k, F(600, 34), "#C9D3F2", alinear="i", alfa=u0)
        # enlace
        ly = 470 + 50 * len(s.get("bio", [])) + 40
        pul = (1 + .06 * math.sin((t - te_) * 9)) if t > te_ else 1.0
        on = t > te_
        c.save(); c.translate(CX, ly); c.scale(pul, pul)
        lt = s.get("link_txt", ""); wl = ancho(lt, F(800, 34)) + 110
        c.drawRRect(rrc(0, 0, wl, 76, 38), relleno(ORO if on else "#1A2450", u0))
        c.drawCircle(-wl / 2 + 40, 0, 12, trazo(ORO_T if on else ORO, 5, u0)); c.drawCircle(-wl / 2 + 54, 0, 12, trazo(ORO_T if on else ORO, 5, u0))
        texto(c, lt, 28, 0, F(800, 34), ORO_T if on else PAPEL, alfa=u0)
        c.restore()
        if on:                                                               # toque con onda
            ut = TI.clamp((t - te_ - .15) / .5)
            c.drawCircle(CX + 120, ly + 10, 30 + 70 * ut, trazo("#FFFFFF", 5, (1 - ut) * .8))
            hx, hy = CX + 150 + 60 * (1 - io((t - te_) / .3)), ly + 40 + 60 * (1 - io((t - te_) / .3))
            c.drawPath(skia.Path.Polygon([(hx - 10, hy - 26), (hx + 40, hy + 26), (hx + 14, hy + 28), (hx + 26, hy + 58), (hx + 12, hy + 64), (hx - 2, hy + 34), (hx - 20, hy + 50)], True), relleno("#FFFFFF", .95))
            c.drawPath(skia.Path.Polygon([(hx - 10, hy - 26), (hx + 40, hy + 26), (hx + 14, hy + 28), (hx + 26, hy + 58), (hx + 12, hy + 64), (hx - 2, hy + 34), (hx - 20, hy + 50)], True), trazo(TINTA, 3, .9))
        c.restore()
        # pásaselo: avión de papel → ese amigo
        if t > tc:
            uf = io((t - tc) / .9)
            ax, ay = CX - 250 + 500 * uf, 860 + 140 * uf - 160 * math.sin(math.pi * uf)
            if uf < 1:
                c.save(); c.translate(ax, ay); c.rotate(-20 + 50 * uf)
                c.drawPath(skia.Path.Polygon([(-34, -20), (40, 0), (-34, 22), (-18, 0)], True), relleno(PAPEL))
                c.restore()
            ua = aparece(t - ta_, .15) if t > ta_ else (aparece(t - tc - .8, .15) if t > tc + .8 else 0)
            if ua > 0:
                ka = resorte(t - max(tc + .8, min(ta_, t)), 9, 12)
                c.save(); c.translate(CX + 250, 1000); c.scale(1.0 + .4 * ka, 1.0 + .4 * ka)
                c.drawCircle(0, 0, 62, relleno("#2A3466", ua)); c.drawCircle(0, -14, 20, relleno(PAPEL, ua)); c.drawRRect(rrc(0, 24, 54, 34, 16), relleno(PAPEL, ua))
                c.drawCircle(44, -44, 18, relleno("#FF5A4D", ua)); texto(c, "1", 44, -44, F(900, 22), "#FFFFFF", alfa=ua)
                c.restore()
                self.pildora(c, "ESE AMIGO", CX + 250, 1135, S, ua, fnt=F(800, 30), fondo="#2A3466", col=PAPEL)

    # ---------------------------------------------------------------- efectos de sonido
    def efectos_spyrex(self, e, pon, libre):
        s = e["spec"]; tp = s["tipo"]; sf = lambda tt, n, v: self.sfx(TI.f_de_t(max(0, tt)), n, v)
        g = lambda k: self.ta(s[k], e) if s.get(k) else None
        if tp == "editor":
            if s.get("modo") != "cierre":
                sf(0.02, "riser", .35)
                if g("cero_word") is not None: sf(g("cero_word") - .05, "sello", .8); sf(g("cero_word") + .05, "impacto", .5)
            else:
                sf(e["t0"] + .05, "zum", .5)
        if tp == "prompt":
            if s.get("modo") == "cierre": sf(e["t0"] + .05, "zum", .5); return
            sf(e["t0"] + .05, "riser" if s.get("modo") == "gancho" else "desliz", .4)
            if g("enviado_word") is not None: sf(g("enviado_word") - .05, "mensaje", .7); sf(g("enviado_word") + .9, "correcto", .5)
            if g("escribe_word") is not None and g("fin_word") is not None:
                t0, t1 = g("escribe_word"), g("fin_word") + .2; k = 0
                while t0 + .16 * k < t1: sf(t0 + .16 * k, "tecleo", .32); k += 1
                for j in range(len(s.get("temas", []))): sf(g("fin_word") + .35 + .42 * j, "clac", .25)
        if tp == "pasos":
            for it in s.get("items", []): sf(self.ta(it["word"], e) - .02, "pop", .55); sf(self.ta(it["word"], e) + .12, "palomita", .4)
        if tp == "muro":
            if s.get("modo") == "gancho": sf(0.02, "riser", .35)
            elif s.get("modo") == "cierre": sf(e["t0"] + .05, "zum", .5)
            else: sf(e["t0"] + .1, "whoosh", .5)
            for q in s.get("clips", []):
                if q.get("word") and s.get("modo") != "cierre": sf(self.ta(q["word"], e) - .12, "desliz", .6); sf(self.ta(q["word"], e) + .05, "pop", .55)
        if tp == "ceros":
            for it in s.get("items", []): sf(self.ta(it["word"], e) - .3, "bajada", .4); sf(self.ta(it["word"], e), "clac", .6)
        if tp == "viral":
            if g("final_word") is not None: sf(g("final_word") - .1, "subida", .5); sf(g("final_word") + .2, "aplauso", .35); sf(g("final_word") + .15, "destello", .4)
            if g("gancho_word") is not None: sf(g("gancho_word"), "electrico", .45)
            if g("bucle_word") is not None: sf(g("bucle_word") - .05, "giro", .6)
        if tp == "producto":
            if g("logo_word") is not None: sf(g("logo_word") - .3, "riser", .45); sf(g("logo_word") - .05, "revelacion", .7)
            if g("kit_word") is not None: sf(g("kit_word") - .1, "desliz", .6); sf(g("kit_word") + .05, "pop", .5)
            if g("instala_word") is not None: sf(g("instala_word"), "whoosh", .5); sf(g("instala_word") + .45, "correcto", .6)
            if g("msg_word") is not None: sf(g("msg_word"), "mensaje", .5); sf(g("msg_word") + .45, "correcto", .45)
        if tp == "perfil":
            sf(e["t0"] + .05, "desliz", .5)
            if g("enlace_word") is not None: sf(g("enlace_word") + .05, "toc", .7); sf(g("enlace_word") + .2, "ding", .45)
            if g("comparte_word") is not None: sf(g("comparte_word"), "whoosh", .6)
            if g("amigo_word") is not None: sf(g("amigo_word"), "noti", .6)

    for k, fn in (("editor", e_editor), ("prompt", e_prompt), ("pasos", e_pasos), ("muro", e_muro), ("ceros", e_ceros),
                  ("viral", e_viral), ("producto", e_producto), ("perfil", e_perfil)):
        setattr(V, "e_" + k, fn); setattr(V, "efectos_" + k, efectos_spyrex)
