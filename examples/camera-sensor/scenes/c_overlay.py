"""Version C: the 2D layer drawn over the Blender frames (headings, labels, counts, citation).

Same words and the same timing as versions A and B. Positions come from the 3D scene:
c3d.py projects named points into pixel coordinates and writes them next to every frame.
"""
import math
from scivid.core import *
from . import vocab as kit
from .common import *
from . import s07_doping as s07
import physics as P


def chapter(t, s):
    """The pull-back from the pixel runs into chapter 3 before the 3D shot ends."""
    return (3, "Seeing color") if t >= 150.0 else (s[4], s[5])


def _lab(g, an, key, text, dx, dy, size, c, a, align="c", kind="s"):
    if key in an and a > 0.003:
        x, y = an[key]
        g.label(text, x + dx, y + dy, size, c, a=a, align=align, kind=kind)


def hill(g, t, an):
    """The field as a hill, under the lattice (s08). Low on the n side, high on the p side."""
    ha = ramp(t, 130.3, 131.1) * (1 - ramp(t, 135.4, 136.0))
    if ha <= 0.003:
        return
    x0, x1 = 330, 1590
    ylo, yhi = 960, 840

    def hy(x):
        u = clamp((x - 700) / 520)
        return lerp(ylo, yhi, ease(u))
    with g.fade(ha):
        pts = [(x, hy(x)) for x in range(x0, x1 + 1, 8)]
        g.poly(pts + [(x1, 1010), (x0, 1010)], fill="fg", a=0.05, close=True)
        g.poly(pts, stroke="fg", sw=5)
        g.text("the field, drawn as a hill", x0, 800, 34, "dim", align="l")
        T_HIT = 131.5
        if t >= T_HIT:
            ke = ramp(t, T_HIT + 0.3, T_HIT + 1.6, ease)
            bx = lerp(960, 430, ke)
            kit.electron(g, bx, hy(bx) - 15, 13)
            qx = lerp(960, 1480, ke)
            kit.hole(g, qx, hy(qx) + 17, 13)
            g.text("electron rolls to the n side", x0, 1040, 34, "electron", a=ramp(t, T_HIT + 0.8, T_HIT + 1.3), align="l", kind="b")
            g.text("hole rises to the p side", x1, 800, 34, "hole", a=ramp(t, T_HIT + 1.2, T_HIT + 1.7), align="r", kind="b")


def draw(g, t, info):
    """t is absolute time in the video."""
    an = info.get("anchors", {})
    vals = info.get("vals", {})

    # ---- hook: phone, lens, sensor
    heading(g, "Every photo starts with light freeing electrons", t, 16.0, 20.8, y=150)

    # ---- s06: the lattice
    u = t - 90.0
    heading(g, "Same trick, inside a silicon crystal", u, 0.8, 4.75, y=150)
    heading(g, "Four bonds per atom, two electrons each", u, 4.95, 8.5, y=150)
    heading(g, "One photon breaks one bond", u, 8.8, 16.1, y=150)
    heading(g, "Infrared past 1,100 nm passes straight through", u, 16.3, 20.8, y=150)
    for n in range(4):
        key = "cb%d" % n
        a = span(u, 5.4 + 0.55 * n, 8.4, 0.25, 0.3)
        if key in an and a > 0.003:
            x, y = an[key]
            g.circle(x, y, 24, fill="fg", a=a)
            g.text(str(n + 1), x, y + 13, 36, "bg", a=a, kind="b")
    ea = span(u, 9.6, 16.0, 0.4, 0.3)
    if ea > 0.003:
        g.label([S("photon "), S("%.2f eV" % P.photon_eV(550), "b", kit.photon_color(550)), S("     bond needs "), S("%.2f eV" % P.EG_SI, "b")],
                960, 238, 40, "fg", a=ea)
    ia = span(u, 16.8, 20.7, 0.3, 0.3)
    if ia > 0.003:
        g.label([S("infrared  %s nm     " % f"{P.NM_IR:,.0f}"), S("%.2f eV" % P.photon_eV(P.NM_IR), "b"), S("     bond needs "), S("%.2f eV" % P.EG_SI, "b")],
                960, 238, 40, "fg", a=ia)
    _lab(g, an, "e1", "free electron", 34, 12, 36, "electron", span(u, 12.0, 20.9, 0.4, 0.4), align="l")
    _lab(g, an, "h1", "hole", 0, 62, 36, "hole", span(u, 13.2, 20.9, 0.4, 0.4))

    # ---- s07: recombination, then doping
    u = t - 111.0
    heading(g, "Left alone, the pair snaps back together", u, 0.2, 2.9, y=150)
    heading(g, "So add a few impurity atoms", u, 3.0, 6.0, y=150)
    _lab(g, an, "P", "phosphorus", 0, 74, 36, "donor", span(u, 3.4, 10.8, 0.4, 0.3), kind="b")
    _lab(g, an, "e2", "spare electron", 30, 12, 36, "electron", span(u, 4.2, 8.0, 0.3, 0.3), align="l")
    _lab(g, an, "B", "boron", 0, 74, 36, "acceptor", span(u, 8.3, 10.8, 0.4, 0.3), kind="b")
    _lab(g, an, "h2", "hole", 30, 12, 36, "hole", span(u, 9.1, 10.8, 0.3, 0.3), align="l")
    g.text("n-type silicon", 520, 150, 48, "fg", a=span(u, 6.2, 10.8, 0.5, 0.3), kind="b")
    g.text("p-type silicon", 1400, 150, 48, "fg", a=span(u, 9.0, 10.8, 0.5, 0.3), kind="b")
    na = ramp(t, 114.6, 115.3) * (1 - ramp(t, 135.4, 136.0))
    if na > 0.003 and not (130.3 < t):
        g.text(s07.NOTE, 960, 1042, 30, "dim", a=na)

    # ---- s08: the junction
    u = t - 122.0
    ja = ramp(u, 0.9, 1.6) * (1 - ramp(u, 13.4, 14.0))
    _lab(g, an, "nside", "n side", 0, 190, 40, "fg", ja, kind="b")
    _lab(g, an, "pside", "p side", 0, 190, 40, "fg", ja, kind="b")
    _lab(g, an, "zone", "depletion zone", 0, 20, 40, "fg", ramp(u, 5.3, 6.0) * (1 - ramp(u, 13.4, 14.0)), kind="b")
    if "latbot" in an:
        x, y = an["latbot"]
        g.label("Electrons and holes cross and cancel", 960, y + 70, 42, "fg", a=span(u, 1.6, 5.4, 0.4, 0.3), kind="b")
        g.label("What's left: fixed charges and an electric field", 960, y + 70, 42, "fg", a=span(u, 5.6, 8.2, 0.4, 0.3), kind="b")
    hill(g, t, an)

    # ---- s09: one pixel from the side
    u = t - 136.0
    heading(g, "One pixel, seen from the side", u, 2.2, 10.4, y=110)
    heading(g, "Each pixel is a bucket for electrons", u, 10.6, 14.0, y=110)
    da = ramp(u, 2.4, 3.2) * (1 - ramp(u, 13.6, 14.2))
    if da > 0.003:
        for k in range(6):
            key = "d%d" % k
            if key in an:
                x, y = an[key]
                g.line(x - 16, y, x, y, "dim", 3, da)
                g.text(("%d µm" % k) if k else "0", x - 28, y + 11, 32, "dim", a=da, align="r")
        if "d0" in an:
            g.text("depth", an["d0"][0] - 28, an["d0"][1] - 40, 32, "dim", a=da, align="r")
        _lab(g, an, "ntag", "n", 0, 0, 44, "donor", da, kind="b")
        _lab(g, an, "ptag", "p", 0, 0, 44, "acceptor", da, kind="b")
        if "well" in an:
            x, y = an["well"]
            la = ramp(u, 3.4, 4.0) * (1 - ramp(u, 10.2, 10.6))
            g.label("pinned photodiode", x + 250, y - 8, 40, "fg", a=la, align="l", kind="b")
    if "count" in vals:
        ca = ramp(u, 4.2, 4.9) * (1 - ramp(u, 13.6, 14.2))
        g.text(str(int(vals["count"])), 1560, 600, 150, "electron", a=ca, kind="b")
        g.text("electrons", 1560, 660, 40, "fg", a=ca)
    kit.lower_third(g, "Fossum & Hondongwa (2014)", "IEEE J. Electron Devices Society 2(3), 33–43", u, 0.3, 10.3)

    # ---- pull back to the whole array (start of s10)
    heading(g, "Millions of buckets in a grid", t - 150.0, 1.0, 5.3, y=150)
