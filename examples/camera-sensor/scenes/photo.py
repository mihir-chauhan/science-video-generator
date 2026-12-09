"""The sample picture used in the colour and readout scenes.

Drawn by this file (no stock image, no generator): hot-air balloons over green hills under a
blue sky, chosen so that red, green and blue areas are all large. Everything shown later
(grayscale view, Bayer mosaic, demosaiced picture, the grid of numbers) is computed from it.
"""
import math, os
import numpy as np
import skia
from scivid.core import rnd, np_to_image

PW, PH = 1440, 960      # master size, 3:2
_cache = {}


def _balloon(c, x, y, s, cols, rs):
    """Striped balloon with basket; s = scale."""
    path = skia.Path()
    path.moveTo(x, y - 150 * s)
    path.cubicTo(x + 150 * s, y - 150 * s, x + 135 * s, y + 40 * s, x + 28 * s, y + 120 * s)
    path.lineTo(x - 28 * s, y + 120 * s)
    path.cubicTo(x - 135 * s, y + 40 * s, x - 150 * s, y - 150 * s, x, y - 150 * s)
    path.close()
    c.save()
    c.clipPath(path, True)
    n = len(cols) * 2
    for i in range(n):
        p = skia.Paint(AntiAlias=True, Color=cols[i % len(cols)])
        u0 = -1 + 2 * i / n
        u1 = -1 + 2 * (i + 1) / n
        gore = skia.Path()
        gore.moveTo(x, y - 160 * s)
        gore.cubicTo(x + u0 * 260 * s, y - 120 * s, x + u0 * 200 * s, y + 40 * s, x + u0 * 30 * s, y + 125 * s)
        gore.lineTo(x + u1 * 30 * s, y + 125 * s)
        gore.cubicTo(x + u1 * 200 * s, y + 40 * s, x + u1 * 260 * s, y - 120 * s, x, y - 160 * s)
        c.drawPath(gore, p)
    # soft shading: light from the upper left
    sh = skia.Paint(AntiAlias=True)
    sh.setShader(skia.GradientShader.MakeRadial(skia.Point(x - 55 * s, y - 80 * s), 300 * s,
                                                [0x30FFFFFF, 0x00000000, 0x70000000], [0.0, 0.45, 1.0]))
    c.drawRect(skia.Rect.MakeXYWH(x - 200 * s, y - 200 * s, 400 * s, 400 * s), sh)
    c.restore()
    rope = skia.Paint(AntiAlias=True, Color=0xFF3B2F2A, StrokeWidth=max(1.5, 2.2 * s), Style=skia.Paint.kStroke_Style)
    c.drawLine(x - 26 * s, y + 120 * s, x - 15 * s, y + 160 * s, rope)
    c.drawLine(x + 26 * s, y + 120 * s, x + 15 * s, y + 160 * s, rope)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 17 * s, y + 158 * s, 34 * s, 26 * s), 4 * s, 4 * s),
                skia.Paint(AntiAlias=True, Color=0xFF7A4A28))


def _hill(c, r, y0, amp, col0, col1, seed, trees=0, tree_col=0xFF1F5A2A):
    f = r.uniform(0.6, 1.6, 3)
    ph = r.uniform(0, 6.28, 3)

    def h(x):
        u = x / PW
        return y0 + amp * (0.6 * math.sin(f[0] * 3.1 * u + ph[0]) + 0.3 * math.sin(f[1] * 7.3 * u + ph[1]) + 0.1 * math.sin(f[2] * 17 * u + ph[2]))
    path = skia.Path()
    path.moveTo(0, PH)
    for x in range(0, PW + 9, 8):
        path.lineTo(x, h(x))
    path.lineTo(PW, PH)
    path.close()
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, y0 - amp), skia.Point(0, PH)], [col0, col1]))
    c.drawPath(path, p)
    for _ in range(trees):
        x = float(r.uniform(0, PW))
        y = h(x) + float(r.uniform(4, 60))
        s = float(r.uniform(0.7, 1.5)) * (0.5 + (y - y0 + amp) / 500)
        tp = skia.Paint(AntiAlias=True, Color=tree_col)
        c.drawOval(skia.Rect.MakeXYWH(x - 13 * s, y - 44 * s, 26 * s, 40 * s), tp)
        c.drawRect(skia.Rect.MakeXYWH(x - 2 * s, y - 8 * s, 4 * s, 12 * s), skia.Paint(Color=0xFF4A3524))


def make():
    """-> float32 array PH x PW x 3 in 0..1 (display-referred)."""
    if "img" in _cache:
        return _cache["img"]
    surf = skia.Surface(PW, PH)
    c = surf.getCanvas()
    r = rnd(2026)
    sky = skia.Paint()
    sky.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, PH * 0.72)],
                                                 [0xFF1F5FD0, 0xFF5FA0EE, 0xFFCFE4F7], [0.0, 0.6, 1.0]))
    c.drawRect(skia.Rect.MakeWH(PW, PH), sky)
    # sun glow
    sun = skia.Paint(AntiAlias=True)
    sun.setShader(skia.GradientShader.MakeRadial(skia.Point(1180, 170), 260, [0xFFFFF6C8, 0x90FFE890, 0x00FFE890], [0.0, 0.22, 1.0]))
    c.drawCircle(1180, 170, 260, sun)
    c.drawCircle(1180, 170, 54, skia.Paint(AntiAlias=True, Color=0xFFFFF8DC))
    # clouds
    cp = skia.Paint(AntiAlias=True, Color=0xF2FFFFFF)
    cp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))
    for (cx, cy, s) in ((300, 190, 1.2), (760, 120, 0.8), (1010, 330, 1.0), (140, 400, 0.7)):
        for k in range(6):
            c.drawOval(skia.Rect.MakeXYWH(cx + (k - 3) * 46 * s + float(r.uniform(-10, 10)), cy + float(r.uniform(-16, 12)) * s, 120 * s, 54 * s), cp)
    # far ridge, hills
    _hill(c, r, 560, 46, 0xFF6C8FC2, 0xFF7FA6C8, 1)
    _hill(c, r, 640, 40, 0xFF4E9A52, 0xFF3F8A45, 2, trees=26, tree_col=0xFF2C6B36)
    _hill(c, r, 740, 46, 0xFF3FA046, 0xFF2E8438, 3, trees=34, tree_col=0xFF1F5A2A)
    _hill(c, r, 850, 36, 0xFF57B84A, 0xFF2F8F36, 4, trees=10, tree_col=0xFF1B4F25)
    # a red barn for a strong red on the ground
    c.drawRect(skia.Rect.MakeXYWH(250, 760, 120, 70), skia.Paint(Color=0xFFC0302A))
    roof = skia.Path(); roof.moveTo(238, 762); roof.lineTo(310, 716); roof.lineTo(382, 762); roof.close()
    c.drawPath(roof, skia.Paint(AntiAlias=True, Color=0xFF7E2320))
    c.drawRect(skia.Rect.MakeXYWH(296, 788, 28, 42), skia.Paint(Color=0xFFF2E9DA))
    # balloons
    _balloon(c, 560, 330, 1.25, [0xFFE23B2E, 0xFFF7F2E6], r)
    _balloon(c, 1010, 520, 0.72, [0xFF2456D8, 0xFFF4C430], r)
    _balloon(c, 240, 560, 0.50, [0xFFF08A1C, 0xFF8E2FB8, 0xFFF7F2E6], r)
    _balloon(c, 1290, 420, 0.34, [0xFF27A35A, 0xFFF7F2E6], r)
    arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3].astype(np.float32) / 255.0
    # a little film-like grain so flat areas are not perfectly flat
    arr = np.clip(arr + r.normal(0, 0.012, arr.shape).astype(np.float32), 0, 1)
    _cache["img"] = arr
    return arr


def resized(w, h):
    """Box-filter the master picture down to w x h (acts as the lens + pixel area)."""
    key = ("rs", w, h)
    if key not in _cache:
        img = make()
        fy, fx = PH // h, PW // w
        crop = img[:h * fy, :w * fx]
        _cache[key] = crop.reshape(h, fy, w, fx, 3).mean(axis=(1, 3))
    return _cache[key]


def to_lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def to_srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


# ---------------------------------------------------------------- sensor model
BAYER = (("R", "G"), ("G", "B"))     # RGGB tile: row 0 = R G, row 1 = G B


def channel(x, y):
    return "RGB".index(BAYER[y % 2][x % 2])


def raw_mosaic(w, h, full_well=None, seed=1):
    """One number per pixel: the scene (linear light) seen through an RGGB filter array.
    With full_well set, photon shot noise (Poisson) is applied. Returns (raw 0..1 linear, channel index map)."""
    key = ("raw", w, h, full_well, seed)
    if key not in _cache:
        lin = to_lin(resized(w, h))
        ys, xs = np.mgrid[0:h, 0:w]
        ch = np.where((ys % 2 == 0) & (xs % 2 == 0), 0, np.where((ys % 2 == 1) & (xs % 2 == 1), 2, 1))
        raw = np.take_along_axis(lin, ch[:, :, None], axis=2)[:, :, 0]
        if full_well:
            raw = rnd(seed).poisson(raw * full_well) / full_well
        _cache[key] = (raw.astype(np.float32), ch)
    return _cache[key]


def demosaic_bilinear(raw, ch):
    """Estimate the two missing colours at every pixel from its nearest neighbours of that colour."""
    h, w = raw.shape
    out = np.zeros((h, w, 3), np.float32)
    k = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], np.float32)
    for c in range(3):
        m = (ch == c).astype(np.float32)
        v = raw * m
        vp = np.pad(v, 1, mode="reflect")
        mp = np.pad(m, 1, mode="reflect")
        num = np.zeros_like(raw)
        den = np.zeros_like(raw)
        for dy in range(3):
            for dx in range(3):
                num += k[dy, dx] * vp[dy:dy + h, dx:dx + w]
                den += k[dy, dx] * mp[dy:dy + h, dx:dx + w]
        est = num / np.maximum(den, 1e-6)
        out[:, :, c] = np.where(m > 0, raw, est)
    return out


def gray_sensor(w, h, full_well=None, seed=2):
    """What a bare (unfiltered) chip records: brightness only. Equal weight to R, G, B light."""
    key = ("gray", w, h, full_well, seed)
    if key not in _cache:
        lin = to_lin(resized(w, h)).mean(axis=2)
        if full_well:
            lin = rnd(seed).poisson(lin * full_well) / full_well
        _cache[key] = lin.astype(np.float32)
    return _cache[key]


def img_rgb(arr_srgb):
    return np_to_image((np.clip(arr_srgb, 0, 1) * 255 + 0.5).astype(np.uint8))


def img_gray(lin):
    s = to_srgb(lin)
    return img_rgb(np.repeat(s[:, :, None], 3, axis=2))


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "photo.png"
    img_rgb(make()).save(out, skia.kPNG)
    raw, ch = raw_mosaic(96, 64)
    print("saved", out, "raw", raw.shape, raw.min(), raw.max())
