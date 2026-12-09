"""Small immediate-mode animation layer on top of Skia.

A scene is a pure function draw(g, t): given the time, paint the frame. That makes any
frame reproducible on its own (stills, contact sheets, parallel rendering, handles).
"""
import math, os, contextlib
import numpy as np
import skia

W, H, FPS = 1920, 1080, 60

# ------------------------------------------------------------------ palette
PAL = dict(
    bg="#0d0f14", bg2="#161a22", panel="#1a1f29", line="#323a48", edge="#77839a",
    fg="#efe9dc", dim="#9aa1ad", faint="#5d6573",
    good="#efe9dc", bad="#ff7a6b",
)
# A project adds the colours of its own vocabulary with PAL.update(...) (see examples/*/scenes/vocab.py),
# or replaces any of the above with PALETTE = {...} in its timeline.py.


def hex_rgb(hx):
    hx = hx.lstrip("#")
    return tuple(int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4))


def col(c, a=1.0):
    """Accepts '#rrggbb', palette key or (r,g,b) floats -> skia.Color4f."""
    if isinstance(c, str):
        c = hex_rgb(PAL.get(c, c))
    return skia.Color4f(c[0], c[1], c[2], max(0.0, min(1.0, a)))


def rgb(c):
    if isinstance(c, str):
        return hex_rgb(PAL.get(c, c))
    return tuple(c[:3])


def mix(c1, c2, k):
    a, b = rgb(c1), rgb(c2)
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


# ------------------------------------------------------------------ easing
def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def ease(x):          # smooth in-out (cubic)
    x = clamp(x)
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp(x)
    return x ** 3


def back_out(x, s=1.4):
    x = clamp(x) - 1
    return x * x * ((s + 1) * x + s) + 1


def lin(x):
    return clamp(x)


def ramp(t, a, b, f=ease):
    """0 before a, 1 after b, eased in between."""
    if b <= a:
        return 1.0 if t >= a else 0.0
    return f((t - a) / (b - a))


def span(t, a, b, fin=0.35, fout=0.35):
    """Visibility envelope: fades in at a, out at b."""
    return min(ramp(t, a, a + fin), 1 - ramp(t, b - fout, b))


def lerp(a, b, k):
    return a + (b - a) * k


def lerp2(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def rnd(seed):
    return np.random.default_rng(seed)


# ------------------------------------------------------------------ fonts
FONTS = dict(sans="Avenir Next", mono="Menlo", serif="Times New Roman")   # timeline.FONTS overrides
_fm = skia.FontMgr()
_tf_cache = {}


def _lm_dir():
    """Latin Modern (from TeX) for equations, if it is installed. SCIVID_MATH_FONTS overrides."""
    import glob
    cands = [os.environ.get("SCIVID_MATH_FONTS", "")] + sorted(glob.glob("/usr/local/texlive/*/texmf-dist/fonts/opentype/public/lm/"), reverse=True) \
        + ["/usr/share/texmf/fonts/opentype/public/lm/", "/usr/share/texlive/texmf-dist/fonts/opentype/public/lm/"]
    for d in cands:
        if d and os.path.exists(os.path.join(d, "lmroman10-regular.otf")):
            return d if d.endswith("/") else d + "/"
    return None


def _typeface(kind):
    if kind in _tf_cache:
        return _tf_cache[kind]
    U = skia.FontStyle.kUpright_Slant
    lm = _lm_dir()
    serif = lambda slant: _fm.matchFamilyStyle(FONTS["serif"], skia.FontStyle(400, 5, slant))
    if kind in ("s", "b", "l"):
        tf = _fm.matchFamilyStyle(FONTS["sans"], skia.FontStyle({"s": 500, "b": 600, "l": 400}[kind], 5, U))
    elif kind == "m":
        tf = _fm.matchFamilyStyle(FONTS["mono"], skia.FontStyle(400, 5, U))
    elif kind == "i":
        tf = skia.Typeface.MakeFromFile(lm + "lmroman10-italic.otf") if lm else serif(skia.FontStyle.kItalic_Slant)
    elif kind == "r":
        tf = skia.Typeface.MakeFromFile(lm + "lmroman10-regular.otf") if lm else serif(U)
    elif kind == "M":
        p = lm.replace("/lm/", "/lm-math/") + "latinmodern-math.otf" if lm else ""
        tf = skia.Typeface.MakeFromFile(p) if os.path.exists(p) else serif(U)
    else:
        raise KeyError(kind)
    if tf is None:
        tf = _fm.legacyMakeTypeface("", skia.FontStyle(600 if kind == "b" else 400, 5, U))
    _tf_cache[kind] = tf
    return tf


_font_cache = {}
_GREEK = {"\u03c6": "\U0001D711", "\u03bb": "\U0001D706", "\u03bd": "\U0001D708"}


def font(kind, size):
    key = (kind, round(size * 4) / 4)
    f = _font_cache.get(key)
    if f is None:
        f = skia.Font(_typeface(kind), key[1])
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        f.setLinearMetrics(True)
        f.setHinting(skia.FontHinting.kNone)
        _font_cache[key] = f
    return f


# rich-text spans: (text, kind, colour|None, script) where script in 0, -1 (sub), +1 (sup)
def S(text, kind="s", c=None, script=0):
    return (text, kind, c, script)


def I(text, c=None):   # math italic
    return (text, "i", c, 0)


def R(text, c=None):   # math roman
    return (text, "r", c, 0)


def SUB(text, c=None, kind="r"):
    return (text, kind, c, -1)


def SUP(text, c=None, kind="r"):
    return (text, kind, c, 1)


class G:
    """Graphics context for one frame."""

    MIN_TEXT = 36            # nothing that carries meaning is drawn smaller (readable from the back row)

    def _floor(self, size, spans=None):
        return size if getattr(self, "min_text", self.MIN_TEXT) == 0 else max(size, getattr(self, "min_text", self.MIN_TEXT))

    def __init__(self, canvas, style="flat", t_abs=0.0):
        self.c = canvas
        self.style = style
        self.rich = style == "motion"      # vocabulary functions may add highlights in the motion finish
        self.t_abs = t_abs
        self.A = 1.0  # alpha multiplier stack

    # -------------------------------------------------------------- state
    @contextlib.contextmanager
    def fade(self, a):
        old = self.A
        self.A = old * clamp(a)
        try:
            yield
        finally:
            self.A = old

    @contextlib.contextmanager
    def at(self, x=0, y=0, s=1.0, rot=0.0, sx=None, sy=None):
        self.c.save()
        self.c.translate(x, y)
        if rot:
            self.c.rotate(rot)
        if sx is not None or sy is not None:
            self.c.scale(sx if sx is not None else s, sy if sy is not None else s)
        elif s != 1.0:
            self.c.scale(s, s)
        try:
            yield
        finally:
            self.c.restore()

    @contextlib.contextmanager
    def zoom(self, cx, cy, s, tx=0, ty=0):
        """Scale about a point (camera-style zoom)."""
        self.c.save()
        self.c.translate(cx + tx, cy + ty)
        self.c.scale(s, s)
        self.c.translate(-cx, -cy)
        try:
            yield
        finally:
            self.c.restore()

    @contextlib.contextmanager
    def clip(self, x, y, w, h, r=0):
        self.c.save()
        if r:
            self.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), True)
        else:
            self.c.clipRect(skia.Rect.MakeXYWH(x, y, w, h), True)
        try:
            yield
        finally:
            self.c.restore()

    @contextlib.contextmanager
    def layer(self, alpha=1.0, blur=0.0):
        """Group opacity / blur (used for soft wipes and depth of field)."""
        p = skia.Paint()
        p.setAlphaf(clamp(alpha) * 1.0)
        if blur > 0.05:
            p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
        self.c.saveLayer(None, p)
        try:
            yield
        finally:
            self.c.restore()

    # -------------------------------------------------------------- paints
    def _fill(self, c, a=1.0):
        p = skia.Paint(AntiAlias=True)
        p.setColor4f(col(c, a * self.A))
        return p

    def _stroke(self, c, w, a=1.0, cap="round", dash=None, phase=0.0):
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w)
        p.setColor4f(col(c, a * self.A))
        p.setStrokeCap({"round": skia.Paint.kRound_Cap, "butt": skia.Paint.kButt_Cap, "square": skia.Paint.kSquare_Cap}[cap])
        p.setStrokeJoin(skia.Paint.kRound_Join)
        if dash:
            p.setPathEffect(skia.DashPathEffect.Make(list(dash), phase))
        return p

    # -------------------------------------------------------------- shapes
    def bg(self, c="bg"):
        self.c.clear(col(c))

    def rect(self, x, y, w, h, fill=None, stroke=None, sw=3, r=0, a=1.0, dash=None):
        rc = skia.Rect.MakeXYWH(x, y, w, h)
        for paint in ([self._fill(fill, a)] if fill is not None else []) + ([self._stroke(stroke, sw, a, dash=dash)] if stroke is not None else []):
            if r:
                self.c.drawRRect(skia.RRect.MakeRectXY(rc, r, r), paint)
            else:
                self.c.drawRect(rc, paint)

    def circle(self, x, y, r, fill=None, stroke=None, sw=3, a=1.0, dash=None):
        if r <= 0:
            return
        if fill is not None:
            self.c.drawCircle(x, y, r, self._fill(fill, a))
        if stroke is not None:
            self.c.drawCircle(x, y, r, self._stroke(stroke, sw, a, dash=dash))

    def line(self, x0, y0, x1, y1, c="fg", w=3, a=1.0, dash=None, cap="round", phase=0.0):
        self.c.drawLine(x0, y0, x1, y1, self._stroke(c, w, a, cap, dash, phase))

    def poly(self, pts, fill=None, stroke=None, sw=3, a=1.0, close=False, dash=None, cap="round"):
        if len(pts) < 2:
            return
        path = skia.Path()
        path.moveTo(*pts[0])
        for p in pts[1:]:
            path.lineTo(*p)
        if close:
            path.close()
        if fill is not None:
            self.c.drawPath(path, self._fill(fill, a))
        if stroke is not None:
            self.c.drawPath(path, self._stroke(stroke, sw, a, cap, dash))

    def path(self, path, fill=None, stroke=None, sw=3, a=1.0, dash=None):
        if fill is not None:
            self.c.drawPath(path, self._fill(fill, a))
        if stroke is not None:
            self.c.drawPath(path, self._stroke(stroke, sw, a, dash=dash))

    def arrow(self, x0, y0, x1, y1, c="fg", w=4, a=1.0, head=16, grow=1.0, dash=None):
        """Straight arrow; grow<1 draws only the first part (for draw-on)."""
        if grow <= 0.001:
            return
        x1, y1 = x0 + (x1 - x0) * grow, y0 + (y1 - y0) * grow
        d = math.hypot(x1 - x0, y1 - y0)
        if d < 1:
            return
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        hd = min(head, d * 0.6)
        bx, by = x1 - ux * hd * 0.9, y1 - uy * hd * 0.9
        self.line(x0, y0, bx, by, c, w, a, dash=dash, cap="butt" if dash else "round")
        px, py = -uy, ux
        self.poly([(x1, y1), (x1 - ux * hd + px * hd * 0.5, y1 - uy * hd + py * hd * 0.5),
                   (x1 - ux * hd - px * hd * 0.5, y1 - uy * hd - py * hd * 0.5)], fill=c, a=a, close=True)

    def glow(self, x, y, r, c, a=0.5):
        """Soft additive halo."""
        if r <= 0 or a * self.A <= 0.003:
            return
        p = skia.Paint(AntiAlias=True)
        cc = rgb(c)
        k = a * self.A
        p.setShader(skia.GradientShader.MakeRadial(
            skia.Point(x, y), r,
            [skia.Color4f(cc[0], cc[1], cc[2], k), skia.Color4f(cc[0], cc[1], cc[2], k * 0.35), skia.Color4f(cc[0], cc[1], cc[2], 0)],
            [0.0, 0.4, 1.0]))
        p.setBlendMode(skia.BlendMode.kPlus)
        self.c.drawCircle(x, y, r, p)

    def vgrad(self, x, y, w, h, c0, c1, a0=1.0, a1=1.0, r=0):
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear(
            [skia.Point(x, y), skia.Point(x, y + h)], [col(c0, a0 * self.A), col(c1, a1 * self.A)]))
        rc = skia.Rect.MakeXYWH(x, y, w, h)
        if r:
            self.c.drawRRect(skia.RRect.MakeRectXY(rc, r, r), p)
        else:
            self.c.drawRect(rc, p)

    def hgrad(self, x, y, w, h, c0, c1, a0=1.0, a1=1.0):
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear(
            [skia.Point(x, y), skia.Point(x + w, y)], [col(c0, a0 * self.A), col(c1, a1 * self.A)]))
        self.c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)

    def image(self, img, x, y, w=None, h=None, a=1.0, smooth=True):
        w = w or img.width()
        h = h or img.height()
        p = skia.Paint()
        p.setAlphaf(clamp(a * self.A))
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear) if smooth else skia.SamplingOptions(skia.FilterMode.kNearest)
        self.c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, w, h), samp, p)

    # -------------------------------------------------------------- text
    def measure(self, spans, size):
        size = self._floor(size, spans)
        spans = self._norm(spans)
        w = 0.0
        for text, kind, c, script in spans:
            sz = size * (0.68 if script else 1.0)
            w += font(kind, sz).measureText(text)
        return w

    @staticmethod
    def _norm(spans, kind="s"):
        if isinstance(spans, str):
            return [(spans, kind, None, 0)]
        out = []
        for sp in spans:
            sp = sp if isinstance(sp, tuple) else (sp, kind, None, 0)
            if sp[1] == "i" and any(ch in _GREEK for ch in sp[0]):
                # Greek letters: math-italic glyphs from Latin Modern Math
                sp = ("".join(_GREEK.get(ch, ch) for ch in sp[0]), "M", sp[2], sp[3])
            out.append(sp)
        return out

    def text(self, spans, x, y, size=40, c="fg", a=1.0, align="c", kind="s", rev=1.0, valign="base", track=0.0):
        """Draw plain or rich text. y is the baseline (or the visual middle with valign='mid').
        rev<1 writes the text on from the left with a soft edge."""
        if a * self.A <= 0.003 or rev <= 0.0:
            return 0.0
        spans = self._norm(spans, kind)
        w = self.measure(spans, size)
        if align == "c":
            x0 = x - w / 2
        elif align == "r":
            x0 = x - w
        else:
            x0 = x
        if valign == "mid":
            y = y + size * 0.35
        soft = rev < 0.999
        if soft:
            edge = max(30.0, size * 1.2)
            cut = x0 - edge + (w + 2 * edge) * rev
            self.c.saveLayer(skia.Rect.MakeLTRB(x0 - 10, y - size * 1.3, x0 + w + 10, y + size * 0.7), None)
        cx = x0
        for text, k, cc, script in spans:
            sz = size * (0.68 if script else 1.0)
            dy = size * 0.20 if script < 0 else (-size * 0.42 if script > 0 else 0)
            f = font(k, sz)
            self.c.drawString(text, cx, y + dy, f, self._fill(cc if cc is not None else c, a))
            cx += f.measureText(text)
        if soft:
            p = skia.Paint()
            p.setBlendMode(skia.BlendMode.kDstIn)
            p.setShader(skia.GradientShader.MakeLinear(
                [skia.Point(cut - edge, 0), skia.Point(cut, 0)],
                [skia.Color4f(0, 0, 0, 1), skia.Color4f(0, 0, 0, 0)]))
            self.c.drawRect(skia.Rect.MakeLTRB(x0 - 10, y - size * 1.3, x0 + w + 10, y + size * 0.7), p)
            self.c.restore()
        return w

    def label(self, spans, x, y, size=34, c="fg", a=1.0, align="c", pad=12, bgc="bg", bga=0.82, kind="s"):
        """Text on a soft dark plate, for labels that sit over busy drawings."""
        if a * self.A <= 0.003:
            return
        w = self.measure(self._norm(spans, kind), size)
        x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
        self.rect(x0 - pad, y - size * 0.95 - pad * 0.4, w + 2 * pad, size * 1.25 + pad * 0.8, fill=bgc, a=a * bga, r=10)
        self.text(spans, x, y, size, c, a, align, kind)

    # -------------------------------------------------------------- marks
    def check(self, x, y, s=28, c="fg", a=1.0, w=6, grow=1.0):
        pts = [(x - s * 0.5, y), (x - s * 0.12, y + s * 0.38), (x + s * 0.55, y - s * 0.42)]
        if grow < 1:
            k = grow * 2
            if k <= 1:
                pts = [pts[0], lerp2(pts[0], pts[1], k)]
            else:
                pts = [pts[0], pts[1], lerp2(pts[1], pts[2], k - 1)]
        self.poly(pts, stroke=c, sw=w, a=a)

    def cross(self, x, y, s=24, c="bad", a=1.0, w=6, grow=1.0):
        k1, k2 = clamp(grow * 2), clamp(grow * 2 - 1)
        if k1 > 0:
            self.line(x - s / 2, y - s / 2, x - s / 2 + s * k1, y - s / 2 + s * k1, c, w, a)
        if k2 > 0:
            self.line(x + s / 2, y - s / 2, x + s / 2 - s * k2, y - s / 2 + s * k2, c, w, a)


def new_surface(w=W, h=H):
    return skia.Surface(w, h)


def surface_to_rgb_bytes(surface):
    img = surface.makeImageSnapshot()
    arr = img.toarray(colorType=skia.kRGBA_8888_ColorType)
    return arr[:, :, :3].tobytes()


def np_to_image(arr):
    """HxWx3 or HxWx4 uint8 -> skia.Image (copy)."""
    if arr.shape[2] == 3:
        arr = np.concatenate([arr, np.full(arr.shape[:2] + (1,), 255, np.uint8)], axis=2)
    arr = np.ascontiguousarray(arr)
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType, copy=True)
