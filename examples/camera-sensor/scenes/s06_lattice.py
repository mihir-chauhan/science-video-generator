"""1:30-1:51  Inside silicon: four bonds per atom; a visible photon breaks one bond; infrared passes."""
from scivid.core import *
from . import vocab as kit
from .common import *
from .lattice import Lat, wander, flash
import physics as P

S0 = 90.0
LAT = Lat(210, 300, 150, 11, 5)
C = (5, 2)                                   # the atom whose four bonds we count
HIT = ((6, 1), (7, 1))                       # the bond the green photon breaks
T_HIT = 10.5                                 # local time of absorption
T_RECOMB = 111.0 + 2.3 - S0                  # local time the pair recombines (in s07)
IR_X = 585


def free_electron(t):
    """Position of the freed electron at local time t (continues into s07)."""
    sx, sy = LAT.slot(HIT, 0)
    wx, wy = wander(3, t, 1335, 372, 150, 46, 1.5)
    k = ramp(t, T_HIT, T_HIT + 1.6)
    x, y = lerp(sx, wx, k), lerp(sy - 30 * math.sin(math.pi * k), wy, k)
    back = ramp(t, T_RECOMB - 1.9, T_RECOMB, ease)
    return lerp(x, sx, back), lerp(y, sy, back)


def chip(g, a, s=1.0):
    with g.at(960, 560, s=s):
        g.rect(-300, -230, 600, 460, fill="panel", stroke="si_edge", sw=3, r=18, a=a)
        g.rect(-215, -160, 430, 320, fill="si", r=4, a=a)
        for i in range(1, 16):
            g.line(-215 + 430 * i / 16, -160, -215 + 430 * i / 16, 160, "bg", 1.5, a * 0.6, cap="butt")
        for j in range(1, 12):
            g.line(-215, -160 + 320 * j / 12, 215, -160 + 320 * j / 12, "bg", 1.5, a * 0.6, cap="butt")
        for i in range(14):
            for sy in (-205, 205):
                g.rect(-268 + i * 39.5, sy - 9, 22, 18, fill="metal", r=3, a=a * 0.8)


def draw(g, t):
    # hand-over from the experiment
    out = 1 - ramp(t, 0.0, 0.7)
    if out > 0.003:
        from . import s05_photons as s05
        with g.fade(out):
            s05.draw(g, 26.5 + t)
    zk = ramp(t, 2.3, 4.2, ease)
    ca = ramp(t, 0.6, 1.3) * (1 - ramp(t, 2.9, 3.7))
    if ca > 0.003:
        chip(g, ca, 1 + 13 * zk * zk)
        g.text("a camera sensor is a silicon chip", 960, 880, 40, "fg", a=ca * (1 - ramp(t, 2.2, 2.6)), kind="b")
    la = ramp(t, 3.0, 4.2)
    if la <= 0.003:
        return
    heading(g, "Same trick, inside a silicon crystal", t, 3.6, 4.75, y=150)
    heading(g, "Four bonds per atom, two electrons each", t, 4.95, 8.5, y=150)
    heading(g, "One photon breaks one bond", t, 8.8, 16.1, y=150)
    heading(g, "Infrared past 1,100 nm passes straight through", t, 16.3, 99, y=150)

    hi = {}
    bond_hi = {}
    cb = [((4, 2), (5, 2)), ((5, 1), (5, 2)), ((5, 2), (6, 2)), ((5, 2), (5, 3))]
    hk = span(t, 4.9, 8.5, 0.4, 0.5)
    if hk > 0:
        hi[C] = hk
        for n, b in enumerate(cb):
            bond_hi[b] = hk * ramp(t, 5.2 + 0.5 * n, 5.5 + 0.5 * n)
    broken = t >= T_HIT and t < T_RECOMB
    missing = {(HIT, 0)} if broken else set()
    zz = 1 + 0.35 * span(t, 8.6, 20.9, 1.0, 1.0)      # move in on the bond for the key event
    with g.zoom(1150, 120, zz):
        with g.zoom(960, 600, lerp(0.22, 1.0, zk)):
            LAT.draw(g, la, missing=missing, hi=hi, bond_hi=bond_hi)
            # bond count
            if hk > 0:
                offs = [(0, -44), (44, 0), (0, 46), (-44, 0)]
                for n, b in enumerate(cb):
                    (x0, y0), (x1, y1) = LAT.pos(*b[0]), LAT.pos(*b[1])
                    k = ramp(t, 5.2 + 0.5 * n, 5.5 + 0.5 * n, back_out)
                    mx, my = (x0 + x1) / 2 + offs[n][0], (y0 + y1) / 2 + offs[n][1]
                    g.circle(mx, my, 23 * k, fill="fg", a=hk)
                    g.text(str(n + 1), mx, my + 12, 34 * k, "bg", a=hk, kind="b")
        # green photon comes down onto the bond
        hx, hy = LAT.slot(HIT, 0)
        if 8.8 < t < T_HIT + 0.2:
            y = hy - 34 - (T_HIT - t) * 330
            k = 1 - ramp(t, T_HIT - 0.08, T_HIT + 0.14)
            kit.photon(g, hx, y if t < T_HIT else hy - 34, P.NM_GREEN, 90, ramp(t, 8.8, 9.2) * k * (clamp((y - 215) / 50) if t < T_HIT else 1), squash=0.35 + 0.65 * k)
        flash(g, hx, hy, t, T_HIT, kit.photon_color(P.NM_GREEN), 90)
        ea = span(t, 9.3, 16.0, 0.4, 0.4)
        ux, uy = (960 - 1150) / zz + 1150, (238 - 120) / zz + 120      # a fixed spot under the heading, whatever the zoom
        g.text([S("photon "), S("%.2f eV" % P.photon_eV(550), "b", kit.photon_color(550)), S("     bond needs "), S("%.2f eV" % P.EG_SI, "b")],
               ux, uy, 40 / zz, "fg", a=ea)
        if broken:
            kit.hole(g, hx, hy, 12, ramp(t, T_HIT, T_HIT + 0.3))
            ex, ey = free_electron(t)
            kit.electron(g, ex, ey, 13, ramp(t, T_HIT, T_HIT + 0.2))
            g.label("free electron", ex + 30, ey + 12, 34, "electron", a=span(t, 12.0, 20.9, 0.4, 0.4), align="l")
            g.label("hole", hx - 6, hy + 62, 34, "hole", a=span(t, 13.2, 20.9, 0.4, 0.4))
        # infrared photon goes straight through
        if t > 16.3:
            y = -140 + (t - 16.5) * 345
            kit.photon(g, IR_X, y, P.NM_IR, 90, clamp((y - 215) / 50))
            ya = clamp(y, 250, 900)
            g.text([S("infrared  %s nm     " % f"{P.NM_IR:,.0f}"), S("%.2f eV" % P.photon_eV(P.NM_IR), "b"), S("     bond needs "), S("%.2f eV" % P.EG_SI, "b")],
                   ux, uy, 40 / zz, "fg", a=span(t, 16.8, 20.7, 0.3, 0.3))
