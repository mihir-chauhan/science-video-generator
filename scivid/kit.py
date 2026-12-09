"""Widgets that any explainer needs: chapter tag, citation strip, sliders, a stopwatch, dimension lines.

Anything specific to one subject (particles, atoms, apparatus) belongs in the project, in a
`scenes/vocab.py` that does `from scivid.kit import *` and adds its own drawing functions.
That file is the video's visual vocabulary: one function per kind of thing, used by every scene,
so a thing looks the same wherever it appears.
"""
import math
import skia
from .core import *


def heading(g, text, t, t_in, t_out, x=W / 2, y=150, size=54, align="c", c="fg"):
    """One-line statement of what the viewer is looking at. Fades and settles in at t_in, out at t_out."""
    a = span(t, t_in, t_out, 0.45, 0.35)
    if a > 0.003:
        g.text(text, x, y - 10 * (1 - ramp(t, t_in, t_in + 0.45, ease_out)), size, c, a=a, align=align, kind="b")


def chapter_chip(g, n, title, a=1.0):
    if not title or a <= 0.003:
        return
    x, y = 64, 70
    g.circle(x + 18, y - 10, 21, stroke="dim", sw=2.5, a=a * 0.9)
    g.text(str(n), x + 18, y, 27, "dim", a=a, kind="b")
    g.text(title, x + 54, y, 28, "dim", a=a, align="l", kind="s")


def lower_third(g, line1, line2, t, t_in, t_out):
    """Citation strip, bottom left. Slides in at t_in, leaves at t_out."""
    k = min(ramp(t, t_in, t_in + 0.5, ease_out), 1 - ramp(t, t_out - 0.4, t_out))
    if k <= 0.003:
        return
    w1 = g.measure(line1, 38)
    w2 = g.measure(line2, 30)
    w = max(w1, w2) + 76
    x, y, h = 64, 900, 124
    dx = -40 * (1 - k)
    with g.fade(k):
        g.rect(x + dx, y, w, h, fill="panel", a=0.96, r=10)
        g.rect(x + dx, y, 8, h, fill="fg", r=4)
        g.text(line1, x + dx + 38, y + 48, 38, "fg", align="l", kind="b")
        g.text(line2, x + dx + 38, y + 98, 30, "dim", align="l")


def stopwatch(g, x, y, r, secs, a=1.0, label="delay"):
    g.circle(x, y, r, fill="panel", stroke="edge", sw=4, a=a)
    g.rect(x - 9, y - r - 16, 18, 14, fill="edge", r=3, a=a)
    for i in range(12):
        an = i * math.pi / 6
        g.line(x + math.sin(an) * r * 0.80, y - math.cos(an) * r * 0.80, x + math.sin(an) * r * 0.90, y - math.cos(an) * r * 0.90, "dim", 3, a)
    an = secs * 2 * math.pi
    g.line(x, y, x + math.sin(an) * r * 0.68, y - math.cos(an) * r * 0.68, "fg", 5, a)
    g.circle(x, y, 6, fill="fg", a=a)


def slider(g, x, y, w, v, label, a=1.0, vtext=None):
    g.text(label, x, y - 26, 30, "dim", a=a, align="l")
    g.line(x, y, x + w, y, "line", 8, a)
    g.line(x, y, x + w * v, y, "fg", 8, a * 0.85)
    g.circle(x + w * v, y, 15, fill="fg", a=a)
    if vtext:
        g.text(vtext, x + w, y - 26, 30, "fg", a=a, align="r")


def bucket_path(x, y, w, h, flare=0.14):
    """Open-top bucket outline, (x, y) = top-left of the mouth."""
    p = skia.Path()
    p.moveTo(x, y)
    p.lineTo(x + w * flare, y + h)
    p.lineTo(x + w * (1 - flare), y + h)
    p.lineTo(x + w, y)
    return p


def brace_h(g, x0, x1, y, c="fg", a=1.0, w=3, tick=12):
    """Dimension line with end ticks (for wavelengths)."""
    g.line(x0, y, x1, y, c, w, a, cap="butt")
    g.line(x0, y - tick, x0, y + tick, c, w, a)
    g.line(x1, y - tick, x1, y + tick, c, w, a)
