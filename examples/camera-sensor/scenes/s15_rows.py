"""3:52.5-4:03  Row after row: the picture becomes a grid of numbers (the raw 12 x 8 mosaic values)."""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import s14_adc as s14, s12_demosaic as s12, photo
import physics as P

S0 = 232.5
NC, NR = 12, 8
CS = 64
LX, RX, GY = 110, 1042, 300
RAW = s14.RAW12
NUM = np.rint(RAW * 255).astype(int)
T_ROW = [1.0, 1.9, 2.8, 3.7, 4.2, 4.7, 5.2, 5.7]
BIG = (480, 240, 960, 640)
_c = {}


BLOOM = 0.4            # version B/C: less bloom, the photo is already bright

def imgs():
    if not _c:
        _c["g12"] = photo.img_gray(RAW)
        _c["g96"] = photo.img_gray(photo.raw_mosaic(96, 64)[0])
        _c["g480"] = photo.img_gray(photo.raw_mosaic(480, 320)[0])
    return _c


def draw(g, t):
    out = 1 - ramp(t, 0.0, 0.7)
    if out > 0.003:
        with g.fade(out):
            s14.draw(g, 13.0 + t)
    a = ramp(t, 0.4, 1.1)
    if a <= 0.003:
        return
    heading(g, "A whole row at once, then the next row", t, 0.5, 6.5, y=150)
    heading(g, "The picture is a grid of numbers", t, 6.7, 99, y=150)
    mv = ramp(t, 6.6, 7.8)                       # table moves to the middle and grows
    la = a * (1 - ramp(t, 6.4, 7.0))
    # the chip: buckets, with the row being read lit up
    if la > 0.003:
        with g.fade(la):
            for r in range(NR):
                act = span(t, T_ROW[r] - 0.15, T_ROW[r] + (0.75 if r < 3 else 0.42), 0.12, 0.2)
                for c in range(NC):
                    x, y = LX + c * CS, GY + r * CS
                    v = float(RAW[r, c])
                    g.rect(x + 3, y + 3, CS - 6, CS - 6, fill="panel", stroke=mix("line", "fg", act), sw=2 + 2 * act, r=6)
                    h = (CS - 16) * clamp(v)
                    g.rect(x + 9, y + CS - 8 - h, CS - 18, h, fill="electron", a=0.45 + 0.45 * act, r=3)
            g.text("the chip", LX + NC * CS / 2, GY + NR * CS + 52, 34, "dim")
            g.text("the numbers", RX + NC * CS / 2, GY + NR * CS + 52, 34, "dim")
            for r in range(NR):
                k = span(t, T_ROW[r], T_ROW[r] + 0.5, 0.1, 0.2)
                y = GY + (r + 0.5) * CS
                g.arrow(LX + NC * CS + 14, y, RX - 14, y, "fg", 5, k, head=20, grow=ramp(t, T_ROW[r], T_ROW[r] + 0.3))
    # the table
    x0 = lerp(RX, BIG[0], mv)
    y0 = lerp(GY, BIG[1], mv)
    cs = lerp(CS, BIG[2] / NC, mv)
    shade = ramp(t, 6.6, 7.6)
    im = imgs()
    with g.fade(a):
        if shade > 0:
            g.image(im["g12"], x0, y0, cs * NC, cs * NR, a=shade, smooth=False)
        numa = 1 - ramp(t, 8.4, 8.9)
        for r in range(NR):
            k = ramp(t, T_ROW[r] + 0.1, T_ROW[r] + 0.5)
            if k <= 0:
                continue
            for c in range(NC):
                x, y = x0 + c * cs, y0 + r * cs
                if shade < 1:
                    g.rect(x + 3, y + 3, cs - 6, cs - 6, stroke="line", sw=2, r=6, a=k * (1 - shade))
                v = float(photo.to_srgb(RAW[r, c]))
                col = mix("fg", "bg" if v > 0.5 else "fg", shade)
                g.text(str(NUM[r, c]), x + cs / 2, y + cs / 2 + 10 * cs / CS, 27 * cs / CS, col, a=k * numa, kind="m")
        # more pixels, then colour
        k96 = 0.0
        if k96 > 0:
            g.image(im["g96"], *BIG, a=k96, smooth=False)
        k480 = ramp(t, 8.6, 9.3)
        if k480 > 0:
            g.image(im["g480"], *BIG, a=k480)
        kc = ramp(t, 9.5, 10.3)
        if kc > 0:
            g.image(s12.data()["dem_hi"], *BIG, a=kc)
        if mv > 0:
            g.rect(*BIG, stroke="si_edge", sw=3, a=ramp(t, 7.6, 8.0))
        g.text("12 × 8 pixels", 960, 945, 34, "dim", a=span(t, 7.0, 8.7, 0.3, 0.3))
        g.text("the same, with more pixels", 960, 945, 34, "dim", a=span(t, 8.8, 9.6, 0.25, 0.25))
        g.text("after demosaicing", 960, 945, 34, "dim", a=ramp(t, 9.7, 10.2))
