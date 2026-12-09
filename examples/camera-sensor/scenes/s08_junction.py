"""2:02-2:16  The p-n junction: carriers cross and cancel, fixed ions remain, their field sweeps a new pair apart.

Rules drawn here:
  * every dopant is a fixed square; the n side has + squares, the p side has - squares
  * the depletion zone holds only fixed ions (no mobile carriers) once the pairs have cancelled
  * the field points from the + (n) side to the - (p) side
  * the electron of a new pair goes to the n side, the hole to the p side
"""
from scivid.core import *
from . import vocab as kit
from .common import *
from .lattice import Lat, wander, flash
from . import s07_doping as s07
import physics as P

S0 = 122.0
LAT = Lat(180, 330, 104, 16, 4, r=19, labels=False)
N_BULK = [(0, 1), (2, 3), (3, 0), (4, 2)]
P_BULK = [(11, 1), (12, 3), (13, 0), (15, 2)]
DZ_P = [(6, 0), (7, 1), (6, 2), (7, 3)]            # donors that end up bare (+)
DZ_B = [(9, 0), (8, 1), (9, 2), (8, 3)]            # acceptors that end up bare (-)
T_MEET = [3.0, 3.7, 4.3, 4.9]
DOP = {**{s: ("P", 1.0) for s in N_BULK + DZ_P}, **{s: ("B", 1.0) for s in P_BULK + DZ_B}}
XL, XR = LAT.x0 + LAT.p * 5.5, LAT.x0 + LAT.p * 9.5     # depletion zone edges
HIT = ((7, 2), (8, 2))
T_HIT = 9.5
HILL_Y0, HILL_Y1 = 950, 800


def hill_y(x):
    k = clamp((x - XL) / (XR - XL))
    return lerp(HILL_Y0, HILL_Y1, k * k * (3 - 2 * k))


def bulk_electron(n, t):
    i, j = N_BULK[n]
    x, y = LAT.pos(i, j)
    cx = min(x + 52, XL - 190)
    return wander(20 + n, t, cx, LAT.y0 + LAT.p * 1.5, 150, 170, 1.3)


def bulk_hole(n, t):
    i, j = P_BULK[n]
    x, y = LAT.pos(i, j)
    cx = max(x - 52, XR + 190)
    return wander(40 + n, t, cx, LAT.y0 + LAT.p * 1.5, 150, 170, 1.0)


def legend(g, a):
    y = 168
    items = [("e", "electron"), ("h", "hole"), ("P", "phosphorus, fixed +"), ("B", "boron, fixed −")]
    widths = [g.measure(s, 30) + 62 for _, s in items]
    x = 960 - (sum(widths) + 50 * 3) / 2
    for (k, s), w in zip(items, widths):
        if k == "e":
            kit.electron(g, x + 14, y - 10, 11, a)
        elif k == "h":
            kit.hole(g, x + 14, y - 10, 11, a)
        else:
            kit.ion(g, x + 14, y - 10, k, 16, a, 1.0, False)
        g.text(s, x + 44, y, 30, "dim", a=a, align="l")
        x += w + 50


def draw(g, t):
    # cross-fade from the two blocks of s07
    out = 1 - ramp(t, 0.0, 0.7)
    if out > 0.003:
        s07.draw_blocks(g, 11.0 + t, out)
        s07.titles(g, 11.0 + t, out)
    a = ramp(t, 0.4, 1.2)
    if a <= 0.003:
        return
    g.text(s07.NOTE, 960, 1042, 30, "dim", a=1 - out if t < 1 else 1.0)
    with g.fade(a):
        legend(g, 1.0)
        g.text("n side", LAT.x0 + LAT.p * 2.5, 252, 40, "fg", kind="b")
        g.text("p side", LAT.x0 + LAT.p * 12.5, 252, 40, "fg", kind="b")
        # depletion zone
        dz = ramp(t, 5.3, 6.1)
        if dz > 0:
            g.rect(XL, 284, XR - XL, 404, fill="fg", a=0.055 * dz, r=10)
            g.rect(XL, 284, XR - XL, 404, stroke="dim", sw=2.5, a=0.8 * dz, r=10, dash=[10, 9])
            g.text("depletion zone", 960, 252, 40, "fg", a=dz, kind="b")
        LAT.draw(g, 1.0, dop=DOP, missing={(HIT, 0)} if T_HIT <= t < T_HIT + 0.7 else set())
        # field arrows, + side to - side
        for n, yy in enumerate((382, 486, 590)):
            k = ramp(t, 6.3 + 0.2 * n, 7.2 + 0.2 * n)
            g.arrow(LAT.x0 + LAT.p * 6.5, yy, LAT.x0 + LAT.p * 8.5, yy, "fg", 6, 0.95 * (1 if t < T_HIT else 0.55), head=24, grow=k)
        # mobile carriers in the bulk
        for n in range(4):
            x, y = bulk_electron(n, t)
            kit.electron(g, x, y, 11)
            x, y = bulk_hole(n, t)
            kit.hole(g, x, y, 11)
        # carriers near the boundary cross and cancel
        for n in range(4):
            tm = T_MEET[n]
            if t > tm + 0.6:
                continue
            px, py = LAT.pos(*DZ_P[n])
            bx, by = LAT.pos(*DZ_B[n])
            ex, ey = wander(60 + n, t, px - 20, py + 52, 60, 26, 1.7)
            hx, hy = wander(70 + n, t, bx + 20, by + 52, 60, 26, 1.2)
            mx, my = (px + bx) / 2, (py + by) / 2 + 52
            k = ramp(t, tm - 1.3, tm, ease)
            if t <= tm:
                kit.hole(g, lerp(hx, mx, k), lerp(hy, my, k), 11)
                kit.electron(g, lerp(ex, mx, k), lerp(ey, my, k), 11)
            flash(g, mx, my, t, tm, "fg", 46, 0.5)
        cap_y = 760
        g.text("Electrons and holes cross and cancel", 960, cap_y, 42, "fg", a=span(t, 1.6, 5.4, 0.4, 0.3), kind="b")
        g.text("What's left: fixed charges and an electric field", 960, cap_y, 42, "fg", a=span(t, 5.6, 8.3, 0.4, 0.3), kind="b")
        g.text("electric field", 960, 728, 34, "fg", a=ramp(t, 8.4, 8.9))

        # ---- a new pair made inside the field
        sx, sy = LAT.slot(HIT, 0)
        if 8.4 < t < T_HIT + 0.2:
            k = 1 - ramp(t, T_HIT - 0.08, T_HIT + 0.14)
            y = sy - 34 - max(0.0, T_HIT - t) * 380
            kit.photon(g, sx, y, P.NM_GREEN, 90, ramp(t, 8.4, 8.7) * k * clamp((y - 285) / 40), squash=0.35 + 0.65 * k)
        flash(g, sx, sy, t, T_HIT, kit.photon_color(P.NM_GREEN), 70)
        ke = ramp(t, T_HIT + 0.15, T_HIT + 1.9, ease)
        ex_end = LAT.x0 + LAT.p * 4.5
        hx_end = LAT.x0 + LAT.p * 10.5
        if t >= T_HIT:
            wx, wy = wander(90, t, ex_end - 60, 486, 70, 60, 1.2)
            ex, ey = lerp(sx, lerp(ex_end, wx, ramp(t, T_HIT + 1.9, T_HIT + 3.0)), ke), lerp(sy, lerp(486, wy, ramp(t, T_HIT + 1.9, T_HIT + 3.0)), ke)
            wx, wy = wander(91, t, hx_end + 60, 590, 70, 60, 1.0)
            hx, hy = lerp(sx, lerp(hx_end, wx, ramp(t, T_HIT + 1.9, T_HIT + 3.0)), ke), lerp(sy, lerp(590, wy, ramp(t, T_HIT + 1.9, T_HIT + 3.0)), ke)
            kit.hole(g, hx, hy, 12)
            kit.electron(g, ex, ey, 12)
        # ---- the same thing as a hill
        ha = ramp(t, 8.3, 9.1)
        if ha > 0:
            pts = [(x, hill_y(x)) for x in range(int(LAT.x0 - 60), int(LAT.x0 + LAT.p * 15 + 61), 8)]
            g.poly(pts + [(pts[-1][0], 1000), (pts[0][0], 1000)], fill="fg", a=0.05 * ha, close=True)
            g.poly(pts, stroke="fg", sw=5, a=ha)
            g.text("the field, drawn as a hill", LAT.x0 - 60, 770, 34, "dim", a=ha, align="l")
            if t >= T_HIT:
                bx = lerp(sx, ex_end - 60, ke)
                kit.electron(g, bx, hill_y(bx) - 15, 13)
                qx = lerp(sx, hx_end + 60, ke)
                kit.hole(g, qx, hill_y(qx) + 17, 13)
                g.text("electron rolls to the n side", LAT.x0 - 60, 905, 34, "electron", a=ramp(t, T_HIT + 0.8, T_HIT + 1.3), align="l", kind="b")
                g.text("hole rises to the p side", 1800, 770, 34, "hole", a=ramp(t, T_HIT + 1.2, T_HIT + 1.7), align="r", kind="b")
