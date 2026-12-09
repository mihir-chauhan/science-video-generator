"""3:39.5-3:52.5  One converter per column: a shared climbing reference and a counter per column.

Each counter stops when the reference reaches that column's pixel voltage, so count = round(255 x signal).
All six columns convert during the same climb.
"""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import s13_readout as s13, photo
import physics as P

S0 = 219.5
NC, NR = 6, 4
CW, CH, AX, AY = 150, 84, 510, 220
RAW12 = photo.raw_mosaic(12, 8)[0]            # the 12 x 8 raw values reused in s15
VALS = RAW12[:NR, :NC]
BOX_Y, G_Y0, G_Y1 = 610, 990, 740
T_R0, T_R1 = 4.4, 12.2
ROW = 1


def ref(t):
    return clamp((t - T_R0) / (T_R1 - T_R0))


def count(t, v):
    return int(round(255 * min(ref(t), float(v))))


def cell(g, x, y, v, a=1.0, hi=0.0):
    g.rect(x + 6, y + 6, CW - 12, CH - 12, fill="panel", stroke=mix("line", "fg", hi), sw=2.5 + 2 * hi, r=8, a=a)
    w, h = CW - 60, CH - 30
    lv = clamp(float(v))
    g.rect(x + 30 + 4, y + 14 + h * (1 - lv), w - 8, h * lv, fill="electron", a=a * (0.45 + 0.4 * hi))
    g.path(kit.bucket_path(x + 30, y + 14, w, h, 0.06), stroke="fg", sw=3, a=a * (0.7 + 0.3 * hi))


def array(g, t, a, row_hi=0.0, row=0, vals=VALS):
    with g.fade(a):
        for r in range(NR):
            for c in range(NC):
                cell(g, AX + c * CW, AY + r * CH, vals[r, c], hi=row_hi if r == row else 0.0)
        for c in range(NC):
            x = AX + (c + 0.5) * CW
            g.line(x, AY + NR * CH - 4, x, BOX_Y, mix("dim", "fg", row_hi * 0.7), 4)


def draw(g, t):
    out = 1 - ramp(t, 0.0, 0.7)
    if out > 0.003:
        with g.fade(out):
            s13.draw(g, 19.5 + t)
    a = ramp(t, 0.5, 1.3)
    if a <= 0.003:
        return
    heading(g, "One converter at the end of every column", t, 0.6, 3.6, y=150)
    heading(g, "Count until the ramp reaches the pixel's signal", t, 3.8, 99, y=150)
    rh = ramp(t, 2.6, 3.2)
    array(g, t, a, rh, row=ROW)
    with g.fade(a):
        g.text("this row", AX - 30, AY + ROW * CH + CH / 2 + 12, 34, "fg", a=rh, align="r", kind="b")
        g.text("converter", AX - 30, BOX_Y + 40, 34, "fg", a=ramp(t, 1.4, 2.0), align="r", kind="b")
        g.text("(ADC)", AX - 30, BOX_Y + 78, 28, "dim", a=ramp(t, 1.4, 2.0), align="r")
        ga = ramp(t, 3.6, 4.3)
        yr = lerp(G_Y0, G_Y1, ref(t))
        for c in range(NC):
            x = AX + c * CW
            v = float(VALS[ROW, c])
            stopped = ref(t) >= v and t > T_R0
            ba = ramp(t, 1.2 + 0.08 * c, 1.7 + 0.08 * c)
            g.rect(x + 10, BOX_Y, CW - 20, 84, fill="panel", stroke="electron" if stopped else "si_edge", sw=5 if stopped else 3, r=10, a=ba)
            g.text("%d" % count(t, v), x + CW / 2, BOX_Y + 58, 46, "electron" if stopped else "fg", a=ba * ramp(t, 3.4, 4.0), kind="m")
            # gauge
            g.rect(x + 22, G_Y1, CW - 44, G_Y0 - G_Y1, fill="panel", a=ga * 0.7, r=6)
            yv = lerp(G_Y0, G_Y1, v)
            g.line(x + 22, yv, x + CW - 22, yv, "electron", 6, ga, cap="butt")
            if stopped:
                tc = T_R0 + v * (T_R1 - T_R0)
                k = (t - tc) / 0.5
                if 0 <= k <= 1:
                    g.circle(x + CW / 2, yv, 10 + 40 * ease_out(k), stroke="electron", sw=4, a=1 - k)
        # the shared reference, climbing in every column at once
        g.line(AX + 10, yr, AX + NC * CW - 10, yr, "fg", 5, ga)
        g.text("ramp", AX - 30, yr - 6, 32, "fg", a=ga, align="r", kind="b")
        g.text("climbing", AX - 30, yr + 30, 28, "dim", a=ga, align="r")
        lx = AX + NC * CW + 30
        yv = lerp(G_Y0, G_Y1, float(VALS[ROW, NC - 1]))
        g.line(lx - 44, yv, lx - 4, yv, "electron", 3, ga)
        g.text("pixel's signal", lx + 4, yv + 11, 32, "electron", a=ga, align="l", kind="b")
        g.text("counter", lx + 4, BOX_Y + 54, 32, "fg", a=ramp(t, 3.4, 4.0), align="l", kind="b")
        g.line(lx - 34, BOX_Y + 43, lx - 4, BOX_Y + 43, "fg", 3, ramp(t, 3.4, 4.0))
