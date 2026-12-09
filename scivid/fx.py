"""Finishes. A scene is drawn once; the style decides what happens around it.

  flat     the drawing on a plain dark background (render.py does this itself)
  motion   frame_motion: a lit backdrop with out-of-focus dust at several depths, a slow floating
           camera with parallax, a soft shadow, bloom on bright elements, a vignette and film grain
  hybrid   frame_hybrid: pre-rendered 3D frames (Blender or anything else) for parts of the timeline,
           with a 2D overlay for labels, and the motion finish everywhere else

Nothing here adds or removes information. Settings a project can put in its timeline.py:

  TINTS  = {chapter: "#rrggbb"}      backdrop colour per chapter (cross-fades at chapter changes)
  CAMERA_STILL_FROM = seconds        the floating camera settles from here on (credits)
  HYBRID = dict(frames="out/3d", ranges=[(fade_in_start, fade_in_end, fade_out_start, fade_out_end)],
                overlay="scenes.c_overlay")
and per scene module:  BLOOM = 0..1  (turn the bloom down for scenes with a large bright image)
"""
import math, os, json, importlib
import numpy as np
import skia
from . import project as PR
from .project import T
from .core import *
from . import kit

_DEFAULT_TINTS = ["#3b5bdb", "#6b5cff", "#2bb5a8", "#4fbf6b", "#e0a030", "#d9577a", "#4aa3df"]
_TINTS = getattr(T, "TINTS", {})
_STILL_FROM = getattr(T, "CAMERA_STILL_FROM", None)
_cache = {}


def _chapter(t):
    for s in T.SCENES:
        if s[2] <= t < s[3]:
            return s[4]
    return None


def _tint_of(ch):
    if ch in _TINTS:
        return _TINTS[ch]
    return _DEFAULT_TINTS[(ch or 0) % len(_DEFAULT_TINTS)]


def tint(t):
    """Backdrop colour follows the chapter and cross-fades over 1.5 s at chapter changes."""
    a, b = _tint_of(_chapter(t - 0.75)), _tint_of(_chapter(t + 0.75))
    if a == b:
        return rgb(a)
    # find the boundary between t-0.75 and t+0.75
    for s in T.SCENES:
        if t - 0.75 < s[2] <= t + 0.75:
            return mix(a, b, clamp((t + 0.75 - s[2]) / 1.5))
    return rgb(a)


def camera(t):
    """Slow continuous drift (no cuts, so scene cross-fades stay seamless)."""
    k = 1.0 if _STILL_FROM is None else 1 - ramp(t, _STILL_FROM - 2.0, _STILL_FROM + 0.5)
    z = 1.0 + k * (0.016 + 0.012 * math.sin(2 * math.pi * t / 23.0))
    dx = k * 12 * math.sin(2 * math.pi * t / 31.0 + 0.6)
    dy = k * 7 * math.sin(2 * math.pi * t / 19.0 + 1.9)
    return z, dx, dy


def _dust():
    if "dust" not in _cache:
        r = rnd(2026)
        layers = []
        for depth, n, size, blur, alpha in ((0.25, 46, (3, 9), 2.0, 0.20), (0.55, 22, (10, 26), 7.0, 0.11), (1.9, 7, (60, 130), 30.0, 0.05)):
            pts = [(float(r.uniform(-0.1, 1.1)), float(r.uniform(-0.1, 1.1)), float(r.uniform(*size)),
                    float(r.uniform(0, 6.28)), float(r.uniform(0.5, 1.0))) for _ in range(n)]
            layers.append((depth, blur, alpha, pts))
        _cache["dust"] = layers
    return _cache["dust"]


def _dust_layer(canvas, t, layer, col3, dx, dy):
    depth, blur, alpha, pts = layer
    p = skia.Paint(AntiAlias=True)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    p.setBlendMode(skia.BlendMode.kPlus)
    for (u, v, size, ph, w) in pts:
        x = ((u + 0.004 * depth * t + 0.01 * math.sin(t * 0.21 + ph)) % 1.2 - 0.1) * W - dx * depth * 3
        y = ((v - 0.0025 * depth * t + 0.012 * math.cos(t * 0.17 + ph)) % 1.2 - 0.1) * H - dy * depth * 3
        # keep the middle of the frame clean: dust lives toward the edges
        edge = clamp((math.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2)) - 0.45) / 0.5)
        a = alpha * w * (0.35 + 0.65 * edge) * (0.75 + 0.25 * math.sin(t * 0.6 + ph * 3))
        p.setColor4f(skia.Color4f(col3[0], col3[1], col3[2], a))
        canvas.drawCircle(x, y, size, p)


def backdrop(canvas, t, dx, dy):
    c3 = tint(t)
    base = rgb("bg")
    canvas.clear(col("bg"))
    # soft key light from the upper left, a weaker fill from the lower right
    for (cx, cy, rad, k) in ((0.22 * W - dx * 2, 0.10 * H - dy * 2, 1500, 0.16), (0.92 * W - dx * 2, 1.05 * H - dy * 2, 1100, 0.08)):
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial(skia.Point(cx, cy), rad,
                    [skia.Color4f(c3[0], c3[1], c3[2], k), skia.Color4f(c3[0], c3[1], c3[2], 0.0)], [0.0, 1.0]))
        p.setBlendMode(skia.BlendMode.kPlus)
        canvas.drawPaint(p)
    lite = mix(rgb("fg"), c3, 0.6)
    for layer in _dust()[:2]:
        _dust_layer(canvas, t, layer, lite, dx, dy)


def _surfaces():
    if "scene" not in _cache:
        _cache["scene"] = skia.Surface(W, H)
        _cache["small"] = skia.Surface(W // 4, H // 4)
    return _cache["scene"], _cache["small"]


def _grain(i):
    if "grain" not in _cache:
        r = rnd(99)
        imgs = []
        for _ in range(12):
            n = r.normal(128, 26, (H // 2, W // 2)).clip(0, 255).astype(np.uint8)
            imgs.append(np_to_image(np.dstack([n, n, n])))
        _cache["grain"] = imgs
    return _cache["grain"][i % 12]


BLOOM_MATRIX = [1.9, 0, 0, 0, -0.62,
                0, 1.9, 0, 0, -0.62,
                0, 0, 1.9, 0, -0.62,
                0, 0, 0, 1, 0]


def frame_motion(g, mod, t, s):
    canvas = g.c
    tt = g.t_abs
    z, dx, dy = camera(tt)
    backdrop(canvas, tt, dx, dy)

    # the scene itself, drawn as vectors under the camera transform (stays sharp)
    surf, small = _surfaces()
    c2 = surf.getCanvas()
    c2.restoreToCount(1)
    c2.resetMatrix()
    c2.clear(skia.ColorTRANSPARENT)
    c2.save()
    c2.translate(W / 2 + dx, H / 2 + dy)
    c2.scale(z, z)
    c2.translate(-W / 2, -H / 2)
    g2 = G(c2, "motion", tt)
    mod.draw(g2, t)
    c2.restore()
    if getattr(mod, "CHIP", True):
        # the chapter tag sits on the "glass", outside the camera, so it parallaxes against the scene
        i = T.SCENES.index(s)
        first = i == 0 or T.SCENES[i - 1][4] != s[4]
        kit.chapter_chip(G(c2, "motion", tt), s[4], s[5], ramp(t, 0.2, 0.9) if first else 1.0)
    img = surf.makeImageSnapshot()

    # soft contact shadow under the scene layer lifts it off the backdrop
    sh = skia.Paint()
    sh.setImageFilter(skia.ImageFilters.Blur(14, 14))
    sh.setColorFilter(skia.ColorFilters.Matrix([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.35, 0]))
    canvas.drawImage(img, 5 - dx * 0.3, 9 - dy * 0.3, skia.SamplingOptions(), sh)
    canvas.drawImage(img, 0, 0)

    # bloom: bright parts only, blurred at quarter resolution, added back twice (tight + wide)
    sc = small.getCanvas()
    sc.clear(skia.ColorTRANSPARENT)
    bp = skia.Paint()
    bp.setColorFilter(skia.ColorFilters.Matrix(BLOOM_MATRIX))
    sc.drawImageRect(img, skia.Rect.MakeWH(W / 4, H / 4), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), bp)
    bright = small.makeImageSnapshot()
    bk = getattr(mod, "BLOOM", 1.0)          # scenes with a large bright photo turn the bloom down
    i = T.SCENES.index(s)
    if t < 1.0 and i > 0:                    # the previous scene is still fading out underneath
        pm = PR.scene_mod(T.SCENES[i - 1])
        bk = min(bk, getattr(pm, "BLOOM", 1.0))
    for sigma, alpha in ((3.5, 0.34 * bk), (11.0, 0.22 * bk)):
        pp = skia.Paint()
        pp.setImageFilter(skia.ImageFilters.Blur(sigma * 4, sigma * 4))
        pp.setBlendMode(skia.BlendMode.kPlus)
        pp.setAlphaf(alpha)
        canvas.save()
        canvas.scale(4, 4)
        pp.setImageFilter(skia.ImageFilters.Blur(sigma, sigma))
        canvas.drawImage(bright, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), pp)
        canvas.restore()

    # foreground dust, far out of focus, moving against the camera
    _dust_layer(canvas, tt, _dust()[2], mix(rgb("fg"), tint(tt), 0.5), dx, dy)

    # vignette
    vp = skia.Paint(AntiAlias=True)
    vp.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1250,
                 [skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0.55)], [0.0, 0.55, 1.0]))
    canvas.drawPaint(vp)

    # grain
    gp = skia.Paint()
    gp.setBlendMode(skia.BlendMode.kOverlay)
    gp.setAlphaf(0.10)
    canvas.drawImageRect(_grain(int(round(tt * FPS))), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kNearest), gp)


# ------------------------------------------------------------------ hybrid
# Pre-rendered frames for parts of the timeline, the motion finish elsewhere. The 3D renderer writes
# fNNNNNN.png (frame = round(t * FPS)) and fNNNNNN.json next to it: {"anchors": {name: [x, y]}, "vals": {...}}.
# Anchors are named 3D points projected to pixels, so the overlay can pin labels to things in the shot.
_HY = getattr(T, "HYBRID", None) or {}
HY_FRAMES = os.path.join(PR.DIR, _HY.get("frames", "out/3d"))
HY_RANGES = tuple(tuple(r) for r in _HY.get("ranges", ()))


def w3d(t):
    """How much of the frame is 3D at time t (0..1); ramps make the cross-fades."""
    return max((ramp(t, a, b) * (1 - ramp(t, c, d)) for (a, b, c, d) in HY_RANGES), default=0.0)


def _finish(canvas, img, tt, bloom=(0.30, 0.18)):
    surf, small = _surfaces()
    sc = small.getCanvas()
    sc.clear(skia.ColorTRANSPARENT)
    bp = skia.Paint()
    bp.setColorFilter(skia.ColorFilters.Matrix(BLOOM_MATRIX))
    sc.drawImageRect(img, skia.Rect.MakeWH(W / 4, H / 4), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), bp)
    bright = small.makeImageSnapshot()
    for sigma, alpha in ((3.5, bloom[0]), (11.0, bloom[1])):
        pp = skia.Paint()
        pp.setBlendMode(skia.BlendMode.kPlus)
        pp.setAlphaf(alpha)
        pp.setImageFilter(skia.ImageFilters.Blur(sigma, sigma))
        canvas.save()
        canvas.scale(4, 4)
        canvas.drawImage(bright, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), pp)
        canvas.restore()


def frame_hybrid(g, mod, t, s):
    canvas = g.c
    tt = g.t_abs
    w = w3d(tt)
    if w < 0.999:
        frame_motion(g, mod, t, s)
    if w <= 0.001:
        return
    overlay = importlib.import_module(_HY["overlay"]) if _HY.get("overlay") else None
    f = int(round(tt * FPS))
    path = os.path.join(HY_FRAMES, "f%06d.png" % f)
    if not os.path.exists(path):
        raise SystemExit(f"scivid: 3D frame missing: {path}. Render the 3D ranges first (see the project's HYBRID setting).")
    img3 = skia.Image.open(path)
    info = {}
    if os.path.exists(path[:-4] + ".json"):
        with open(path[:-4] + ".json") as fh:
            info = json.load(fh)
    if "c" not in _cache:
        _cache["c"] = skia.Surface(W, H)
    cs = _cache["c"]
    cc = cs.getCanvas()
    cc.restoreToCount(1)
    cc.resetMatrix()
    cc.drawImage(img3, 0, 0)
    _finish(cc, img3, tt)
    # 2D layer: headings, labels, counts
    surf, small = _surfaces()
    c2 = surf.getCanvas()
    c2.restoreToCount(1)
    c2.resetMatrix()
    c2.clear(skia.ColorTRANSPARENT)
    g2 = G(c2, "hybrid", tt)
    ch, title = s[4], s[5]
    if overlay is not None:
        overlay.draw(g2, tt, info)
        if hasattr(overlay, "chapter"):          # a 3D shot may run past a scene boundary
            ch, title = overlay.chapter(tt, s)
    if ch:
        kit.chapter_chip(g2, ch, title, 1.0)
    lay = surf.makeImageSnapshot()
    cc.drawImage(lay, 0, 0)
    _finish(cc, lay, tt, (0.22, 0.12))
    vp = skia.Paint(AntiAlias=True)
    vp.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1250,
                 [skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0.55)], [0.0, 0.55, 1.0]))
    cc.drawPaint(vp)
    gp = skia.Paint()
    gp.setBlendMode(skia.BlendMode.kOverlay)
    gp.setAlphaf(0.10)
    cc.drawImageRect(_grain(f), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kNearest), gp)
    p = skia.Paint()
    p.setAlphaf(w)
    canvas.drawImage(cs.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), p)
