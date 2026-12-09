"""Bits of layout shared by several scenes."""
import math
from scivid.core import *
from . import vocab as kit
import physics as P

RC_X = 1240          # left edge of the right-hand text column used with the experiment rig


def heading(g, text, t, t_in, t_out, x=W / 2, y=150, size=54, align="c", c="fg"):
    a = span(t, t_in, t_out, 0.45, 0.35)
    if a > 0.003:
        g.text(text, x, y - 10 * (1 - ramp(t, t_in, t_in + 0.45, ease_out)), size, c, a=a, align=align, kind="b")


def spectrum_slider(g, x, y, w, nm, a=1.0):
    """Colour control: a 400-700 nm bar with a marker at the lamp's wavelength."""
    g.text("color", x, y - 26, 30, "dim", a=a, align="l")
    n = 60
    for i in range(n):
        lam = 400 + 300 * (i + 0.5) / n
        g.rect(x + w * i / n, y - 6, w / n + 1, 12, fill=P.wavelength_rgb(lam), a=a * 0.85)
    mx = x + w * (nm - 400) / 300
    g.circle(mx, y, 15, fill=P.wavelength_rgb(nm), stroke="fg", sw=3, a=a)
    g.text(f"{nm:.0f} nm", x + w, y - 26, 30, "fg", a=a, align="r")


def controls(g, rig, t_abs, a=1.0):
    b = rig.bright(t_abs)
    kit.slider(g, 620, 205, 420, b, "brightness", a, vtext=("dim" if b < 0.3 else ("bright" if b > 0.8 else "")))
    spectrum_slider(g, 620, 305, 420, rig.nm(t_abs), a)


def numbered(g, n, title, sub, x, y, a=1.0, hi=1.0):
    """List item: number in a ring, bold title, dim second line."""
    if a <= 0.003:
        return
    g.circle(x + 26, y - 15, 27, stroke="fg", sw=3, a=a * (0.55 + 0.45 * hi))
    g.text(str(n), x + 26, y - 2, 36, "fg", a=a * (0.55 + 0.45 * hi), kind="b")
    g.text(title, x + 76, y, 44, "fg", a=a * (0.55 + 0.45 * hi), align="l", kind="b")
    if sub:
        g.text(sub, x + 76, y + 44, 30, "dim", a=a, align="l")


def hbar(g, x, y, w, v, label, a=1.0, c="fg", vtext=None, h=18):
    g.text(label, x, y - 20, 30, "dim", a=a, align="l")
    g.rect(x, y, w, h, fill="line", r=h / 2, a=a)
    if v > 0.005:
        g.rect(x, y, max(h, w * clamp(v)), h, fill=c, r=h / 2, a=a)
    if vtext:
        g.text(vtext, x + w, y - 20, 30, "fg", a=a, align="r")
