"""KIT 2.0 (PROVISIONAL, 29-nov-2026) — el aspecto de la «plantilla» de los competidores, ENCIMA del motor vertical (kit 1).

No toca el kit 1: importa `variantes/vertical/motor.py`, hereda la clase `Vertical` (todas sus escenas, voz eleven_v4, gancho escrito desde el
fotograma 0, final en bucle, QA, efectos de sonido, outro) y solo cambia lo VISUAL (referencias en `referencias/kit2/`):

  1. Subtítulos ARRIBA, palabra a palabra: las dichas en blanco apagado, la actual en blanco y negrita; la clave de la frase (`key`) dentro de un
     rectángulo azul de selección con dos tiradores redondos (esquina superior izquierda e inferior derecha). Máximo 2 filas.
  2. Escena a pantalla completa y más grande: el dibujo del kit 1 (franja de gráficos) se amplía ×1,10 y baja a la zona libre; detrás, la misma
     escena muy desenfocada y oscurecida rellena todo el encuadre (profundidad de campo / bokeh), con bordes fundidos.
  3. Acabado: brillo suave en las luces (bloom), viñeta y grano de película animado.
  4. Transiciones suaves (fundido con leve zoom y desenfoque, 0,5 s) en vez de barridos/tarjetas.
  5. Gancho escrito con el mismo lenguaje (texto grande con selección azul), más abajo para no chocar con los subtítulos.

Uso (igual que el kit 1):
  PY variantes/kit2/motor.py <proyecto> prueba 0.5 3.2 8.1   → revision/prueba.jpg
  PY variantes/kit2/motor.py <proyecto> render [--procesos 4] → final/<proyecto>.mp4
"""
import importlib.util, math, sys
from pathlib import Path

import numpy as np
import skia

_V = Path(__file__).resolve().parents[1] / "vertical"
sys.path.insert(0, str(_V))
_spec = importlib.util.spec_from_file_location("vertical_motor", _V / "motor.py")
V1 = importlib.util.module_from_spec(_spec); sys.modules["vertical_motor"] = V1; _spec.loader.exec_module(V1)

TI, ES, TX = V1.TI, V1.ES, V1.TX
fuente, texto, ancho, color, relleno, trazo, rrc = V1.fuente, V1.texto, V1.ancho, V1.color, V1.relleno, V1.trazo, V1.rrc
resorte, aparece, ease_io_expo = V1.resorte, V1.aparece, V1.ease_io_expo
W, H, FPS, CX, CY = V1.W, V1.H, V1.FPS, V1.CX, V1.CY
from nucleo.lienzo import Lienzo  # noqa: E402

ESC = 1.10                 # ampliación de la franja de gráficos del kit 1
Y_TOP = 270                # dónde cae el borde superior de esa franja
SRC_H = 1200               # alto de la franja del kit 1 que se usa (lo de debajo era la zona de subtítulos)
SUB_Y = 238                # línea base de la 1.ª fila de subtítulos
SUB_DY = 74                # separación entre filas
SUB_W = 820                # ancho máximo de una fila
AZUL = "#3D7BFF"
TD = .50                   # duración de la transición


def _img(arr):
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


class Kit2(V1.Vertical):
    NOMBRE = "documental-kit2"

    def preparar(self):
        super().preparar()
        self.F.update(sub=fuente("Inter", 700, 54), subb=fuente("Inter", 800, 54))
        self._L3 = Lienzo()
        self._peq = Lienzo(270, 480); self._peq2 = Lienzo(270, 480)
        rng = np.random.default_rng(7)
        self._grano = [rng.normal(0, 6.5, (H // 2, W // 2, 1)).astype(np.int16) for _ in range(6)]
        # máscara de fundido de la franja ampliada (arriba y abajo)
        self._masc = skia.GradientShader.MakeLinear(
            [(0, Y_TOP), (0, Y_TOP + SRC_H * ESC)],
            [color("#000000", 0), color("#000000", 1), color("#000000", 1), color("#000000", 0)],
            [0, 150 / (SRC_H * ESC), 1 - 110 / (SRC_H * ESC), 1])
        self._vin = skia.GradientShader.MakeRadial((CX, H * .52), H * .70,
                                                   [color("#000000", 0), color("#000000", 0), color("#000000", .62)], [0, .55, 1])

    # ------------------------------------------------------------------ cuadro
    def dibujar(self, L, f):
        t = f / FPS; c = L.canvas
        k = max(i for i, e in enumerate(self.escenas) if e["t0"] <= t or i == 0)
        e = self.escenas[k]
        if k > 0 and t < e["t0"] + TD:
            self.transicion(self._L3, self.escenas[k - 1], e, t, ease_io_expo((t - e["t0"]) / TD), e["trans"])
        else:
            self.escena_completa(self._L3, e, t)
        img = _img(self._L3.arr.copy())
        self.componer(c, img)
        self.acabado(L, c, f)
        self.tipografia(c, t, e)
        self.gancho_pantalla(c, t)

    def componer(self, c, img):
        lin = skia.SamplingOptions(skia.FilterMode.kLinear)
        # fondo: la misma escena, muy desenfocada, ampliada y oscurecida (en pequeño: barato)
        p = self._peq.canvas; p.clear(skia.ColorBLACK); p.save(); p.scale(270 / W, 480 / H)
        p.translate(CX, H * .45); p.scale(1.55, 1.55); p.translate(-CX, -H * .40)
        p.drawImage(img, 0, 0, lin, skia.Paint(ImageFilter=skia.ImageFilters.Blur(30, 30))); p.restore()
        c.clear(skia.ColorBLACK); c.save(); c.scale(W / 270, H / 480)
        c.drawImage(_img(self._peq.arr.copy()), 0, 0, lin, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(
            [.62, 0, 0, 0, 0, 0, .62, 0, 0, 0, 0, 0, .66, 0, 0, 0, 0, 0, 1, 0])))
        c.restore()
        # franja del kit 1 ampliada, con bordes fundidos
        c.saveLayer(skia.Rect(0, Y_TOP, W, Y_TOP + SRC_H * ESC + 2))
        c.save(); c.translate(CX, Y_TOP); c.scale(ESC, ESC); c.translate(-CX, 0)
        c.drawImageRect(img, skia.Rect(0, 0, W, SRC_H), skia.Rect(0, 0, W, SRC_H), lin)
        c.restore()
        c.drawRect(skia.Rect(0, Y_TOP, W, Y_TOP + SRC_H * ESC + 2), skia.Paint(Shader=self._masc, BlendMode=skia.BlendMode.kDstIn))
        c.restore()

    def acabado(self, L, c, f):
        lin = skia.SamplingOptions(skia.FilterMode.kLinear)
        # bloom: luces altas desenfocadas y sumadas (en pequeño)
        src = _img(L.arr.copy()); p = self._peq2.canvas; p.clear(skia.ColorBLACK); p.save(); p.scale(270 / W, 480 / H)
        p.drawImage(src, 0, 0, lin, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(
            [1.9, 0, 0, 0, -.95, 0, 1.9, 0, 0, -.95, 0, 0, 1.9, 0, -.95, 0, 0, 0, 1, 0]))); p.restore()
        blur = _img(self._peq2.arr.copy())
        c.save(); c.scale(W / 270, H / 480)
        c.drawImage(blur, 0, 0, lin, skia.Paint(ImageFilter=skia.ImageFilters.Blur(7, 7), BlendMode=skia.BlendMode.kPlus, Alphaf=.30))
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=self._vin))
        # grano animado (a media resolución, cambia cada 2 cuadros)
        g = self._grano[(f // 2) % len(self._grano)]
        g = np.repeat(np.repeat(g, 2, 0), 2, 1)
        a = L.arr[..., :3].astype(np.int16); a += g; np.clip(a, 0, 255, out=a); L.arr[..., :3] = a.astype(np.uint8)

    # ------------------------------------------------------------------ transición suave
    def transicion(self, L, a, b, t, u, tipo):
        A = self.capa_escena(a, t); B = self.capa_escena(b, t); c = L.canvas
        lin = skia.SamplingOptions(skia.FilterMode.kLinear); bl = 7 * math.sin(math.pi * u) + .01
        c.clear(skia.ColorBLACK)
        c.save(); s = 1 + .05 * u; c.translate(CX, CY); c.scale(s, s); c.translate(-CX, -CY)
        c.drawImage(A, 0, 0, lin, skia.Paint(ImageFilter=skia.ImageFilters.Blur(bl, bl))); c.restore()
        c.save(); s = 1.06 - .06 * u; c.translate(CX, CY); c.scale(s, s); c.translate(-CX, -CY)
        c.drawImage(B, 0, 0, lin, skia.Paint(Alphaf=u, ImageFilter=skia.ImageFilters.Blur(bl, bl))); c.restore()
        L.arr[..., 3] = 255

    # ------------------------------------------------------------------ subtítulos arriba
    def _seleccion(self, c, x0, x1, yb, fnt, a, dt):
        h = fnt.px * 1.12; k = .85 + .15 * resorte(dt, 14, 14)          # y = centro de la altura de mayúscula (como texto())
        cx, cy = (x0 + x1) / 2, yb + fnt.px * .05; w = (x1 - x0 + 20) * k; h *= k
        r = skia.Rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        c.drawRect(r, relleno("#0A1A3A", .55 * a)); c.drawRect(r, trazo(AZUL, 2.6, a))
        for (x, y) in ((r.left(), r.top()), (r.right(), r.bottom())):
            c.drawCircle(x, y, 6.5, relleno("#FFFFFF", a)); c.drawCircle(x, y, 6.5, trazo(AZUL, 2.2, a))

    def tipografia(self, c, t, e):
        pal = self.palabras
        for n, ln in enumerate(self.lineas, 1):
            ids = self.idx_linea.get(n)
            if not ids or ln.get("cap", True) is False: continue
            s0 = pal[ids[0]]["s"] - .05
            nxt = next((self.idx_linea[m] for m in range(n + 1, len(self.lineas) + 1) if m in self.idx_linea), None)
            fin = (pal[nxt[0]]["s"] - 3 / FPS - .05) if nxt else self.fin_s + 1
            if ln.get("cap_dur"): fin = min(fin, s0 + .05 + float(ln["cap_dur"]))
            if not (s0 <= t < fin): continue
            salida = TI.clamp((fin - t) / .12)
            fc, fb = self.F["sub"], self.F["subb"]; esp = ancho(" ", fc)
            words = [pal[i]["w"] for i in ids]
            kw = [TI.norm(w) for w in ln.get("key", "").lstrip("*").split()]; nk = len(kw)
            kpos = next((i for i in reversed(range(len(words) - nk + 1)) if nk and [TI.norm(w) for w in words[i:i + nk]] == kw), None)
            clave = set(range(kpos, kpos + nk)) if kpos is not None and nk <= 3 else set()   # la referencia resalta 1–3 palabras
            filas = TX.partir_lineas(words, fc, SUB_W, esp)
            vis = [j for j in range(len(ids)) if pal[ids[j]]["s"] - .02 <= t]
            if not vis: continue
            cur = vis[-1]
            fcur = next(fi for fi, fila in enumerate(filas) if cur in fila)
            f0 = max(0, fcur - 1)                                   # ventana de 2 filas que avanza con la voz
            for fi in range(f0, fcur + 1):
                fila = filas[fi]
                tot = sum(ancho(words[j], fc) for j in fila) + esp * max(0, len(fila) - 1)
                x = CX - tot / 2; yb = SUB_Y + SUB_DY * (fi - f0)
                pos = {}
                for j in fila:
                    pos[j] = (x, x + ancho(words[j], fc)); x += ancho(words[j], fc) + esp
                sel = [j for j in fila if j in clave and j <= cur]
                if sel:
                    dt = t - pal[ids[sel[0]]]["s"] + .02
                    self._seleccion(c, pos[sel[0]][0], pos[sel[-1]][1], yb, fc, aparece(dt) * salida, dt)
                for j in fila:
                    if j > cur: break
                    dt = t - pal[ids[j]]["s"] + .02; a = aparece(dt) * salida
                    if a <= 0: continue
                    yy = yb + 10 * (1 - resorte(dt, 12, 14)); x0, x1 = pos[j]
                    activa = j == cur or j in clave
                    if activa:
                        texto(c, words[j], (x0 + x1) / 2, yy, fb, "#FFFFFF", alfa=a, sombra=(2, 10, .55))
                    else:
                        texto(c, words[j], x0, yy, fc, "#FFFFFF", alinear="i", alfa=.58 * a, sombra=(2, 10, .45))

    # ------------------------------------------------------------------ gancho escrito (fotograma 0)
    def gancho_pantalla(self, c, t):
        gp = self.guion.get("gancho_pantalla")
        if not gp: return
        gp = {"txt": gp} if isinstance(gp, str) else gp
        hasta = float(gp.get("hasta", 2.6))
        if t >= hasta: return
        a = TI.clamp((hasta - t) / .15)
        if "gancho2" not in self.F:                                     # 1 línea si cabe a ≥ 66 px; si no, 2 líneas equilibradas
            pal = gp["txt"].split(); mejor = None
            for px in (82, 76, 70, 66):
                f_ = fuente("Inter", 800, px)
                if ancho(gp["txt"], f_) <= 840: mejor = (f_, [gp["txt"]]); break
            if not mejor:
                cortes = [(" ".join(pal[:i]), " ".join(pal[i:])) for i in range(1, len(pal))]
                l1, l2 = min(cortes, key=lambda c_: abs(len(c_[0]) - len(c_[1])))
                for px in (82, 76, 70, 64, 58):
                    f_ = fuente("Inter", 800, px)
                    if max(ancho(l1, f_), ancho(l2, f_)) <= 840: break
                mejor = (f_, [l1, l2])
            self.F["gancho2"], self._g_lineas = mejor
        fg, lineas = self.F["gancho2"], self._g_lineas
        dy = fg.px * 1.18; y0 = float(gp.get("y_kit2", 600)) - dy * (len(lineas) - 1) / 2 - 8 * (1 - resorte(t + .25, 9, 12))
        w = max(ancho(l, fg) for l in lineas); x0 = CX - w / 2
        k = .85 + .15 * resorte(t + .25, 14, 14); pad = 26
        r = skia.Rect(CX - (w / 2 + pad) * k, y0 - fg.px * .62 - pad * .5, CX + (w / 2 + pad) * k, y0 + dy * (len(lineas) - 1) + fg.px * .72 + pad * .5)
        c.drawRect(r, relleno("#06102A", .78 * a)); c.drawRect(r, trazo(AZUL, 3, a))
        for (x, y) in ((r.left(), r.top()), (r.right(), r.bottom())):
            c.drawCircle(x, y, 8, relleno("#FFFFFF", a)); c.drawCircle(x, y, 8, trazo(AZUL, 2.6, a))
        for i, l in enumerate(lineas):
            texto(c, l, CX, y0 + dy * i, fg, "#FFFFFF", alfa=a, sombra=(3, 12, .5))

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "escenas":
        V1.escenas(Kit2(sys.argv[1])); sys.exit()
    ES.principal(Kit2, Path(__file__).resolve())
