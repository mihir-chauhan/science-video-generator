"""1:51-2:02  Recombination, then doping: phosphorus gives a spare electron (n), boron leaves a hole (p)."""
from scivid.core import *
from . import vocab as kit
from .common import *
from .lattice import Lat, wander, flash
from . import s06_lattice as s06
import physics as P

S0 = 111.0
LAT = s06.LAT
SPLIT = 70
PS, BS = (2, 2), (8, 2)                      # dopant sites (left and right block)
B_BOND = ((8, 2), (9, 2))                    # the bond boron cannot fill
HOP1 = ((9, 1), (9, 2))
HOP2 = ((9, 1), (10, 1))
T_H1, T_H2 = 9.7, 10.45
NOTE = "real chips: about 1 impurity per million atoms (exaggerated here)"


def split_offset(k):
    def f(i, j):
        if i < 5:
            return (-SPLIT * k, 0, 1.0)
        if i > 5:
            return (SPLIT * k, 0, 1.0)
        return (0, 0, 1 - k)
    return f


def spare_electron(t):
    px, py = LAT.pos(*PS)
    sx, sy = px + 44, py - 44
    wx, wy = wander(8, t, px + 100, py - 80, 210, 150, 1.6)
    k = ramp(t, 6.3, 7.6)
    return lerp(sx, wx, k), lerp(sy, wy, k)


def state(t):
    """Everything s08 needs to pick up where this scene stops."""
    k = ramp(t, 2.6, 4.0)
    LAT.offset = split_offset(k)
    dop = {}
    if t > 3.0:
        dop[PS] = ("P", ramp(t, 6.5, 7.2), ramp(t, 3.0, 3.8))
    if t > 8.1:
        dop[BS] = ("B", ramp(t, T_H1, T_H1 + 0.4), ramp(t, 8.1, 8.8))
    missing = set()
    hole_at = None
    hops = []
    if t >= 8.9:
        if t < T_H1 + 0.4:
            missing.add((B_BOND, 0)); hole_at = LAT.slot(B_BOND, 0)
        if T_H1 <= t:
            missing.add((HOP1, 1))
            if t < T_H1 + 0.4:
                hops.append((LAT.slot(HOP1, 1), LAT.slot(B_BOND, 0), ramp(t, T_H1, T_H1 + 0.4)))
            elif t < T_H2 + 0.4:
                hole_at = LAT.slot(HOP1, 1)
        if T_H2 <= t:
            missing.add((HOP2, 0))
            if t < T_H2 + 0.4:
                hops.append((LAT.slot(HOP2, 0), LAT.slot(HOP1, 1), ramp(t, T_H2, T_H2 + 0.4)))
            else:
                missing.discard((HOP1, 1))
                hole_at = LAT.slot(HOP2, 0)
        if t >= T_H1 + 0.4:
            missing.discard((B_BOND, 0))
    return dop, missing, hole_at, hops


def draw_blocks(g, t, a=1.0):
    dop, missing, hole_at, hops = state(t)
    if t < s06.T_RECOMB - S0 + 90.0:
        pass
    with g.fade(a):
        LAT.draw(g, 1.0, dop=dop, missing=missing)
        if t > 3.0:
            ex, ey = spare_electron(t)
            kit.electron(g, ex, ey, 13, ramp(t, 3.2, 3.8))
            g.label("spare electron", ex, ey - 34, 32, "electron", a=span(t, 6.0, 8.3, 0.3, 0.4))
        for (p0, p1, k) in hops:
            x, y = lerp2(p0, p1, k)
            kit.electron(g, x, y, 9, 1.0, bound=False)
            kit.hole(g, p0[0], p0[1], 12, k)
            kit.hole(g, p1[0], p1[1], 12, 1 - k)
        if hole_at and not hops:
            kit.hole(g, hole_at[0], hole_at[1], 12, ramp(t, 8.9, 9.3))
        if hole_at and t > 9.0:
            g.label("hole", hole_at[0] + 14, hole_at[1] - 34, 32, "hole", a=ramp(t, 9.1, 9.5), align="l")
    LAT.offset = None


def titles(g, t, a=1.0):
    with g.fade(a):
        g.text("n-type silicon", 440, 198, 46, "fg", a=ramp(t, 6.2, 6.8), kind="b")
        g.text("p-type silicon", 1480, 198, 46, "fg", a=ramp(t, 9.0, 9.6), kind="b")
        g.text(NOTE, 960, 1042, 30, "dim", a=ramp(t, 3.6, 4.3))


def draw(g, t):
    t6 = t + S0 - s06.S0
    heading(g, "Left alone, the pair snaps back together", t, 0.2, 2.9, y=150)
    heading(g, "So add a few impurity atoms", t, 3.0, 6.0, y=150)
    hx, hy = LAT.slot(s06.HIT, 0)
    if t6 < s06.T_RECOMB:
        LAT.draw(g, 1.0, missing={(s06.HIT, 0)})
        kit.hole(g, hx, hy, 12)
        ex, ey = s06.free_electron(t6)
        kit.electron(g, ex, ey, 13)
    else:
        draw_blocks(g, t)
        flash(g, hx, hy, t6, s06.T_RECOMB, "fg", 70)
    titles(g, t)
