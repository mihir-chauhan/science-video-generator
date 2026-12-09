"""4:03-4:20  Conclusion: thesis restated, three-part recap, solar cell in one line, the quiz answer returns."""
from scivid.core import *
from . import vocab as kit
from .common import *
from .lattice import Lat
from . import s15_rows as s15, s12_demosaic as s12, s11_bayer as s11, photo
import physics as P

S0 = 243.0
CHIP = False
NB = 12
BX0, BW, BY = 240, 120, 610


def _rain():
    r = rnd(77)
    ev = []
    t = 0.2
    while t < 12:
        ev.append((t, int(r.integers(0, NB)), int(r.choice([450, 550, 650])), float(r.uniform(-30, 30))))
        t += float(r.exponential(0.07)) + 0.02
    return ev


RAIN = _rain()
MINI = Lat(0, 0, 92, 3, 3, r=17, labels=False)


def detectors(g, t, a):
    with g.fade(a):
        counts = [0] * NB
        for (t0, b, nm, dx) in RAIN:
            if t0 > t:
                break
            x = BX0 + b * BW + BW / 2 + dx
            y = 420 + (t - t0) * 520
            ys = BY + 70
            if y < ys:
                kit.photon(g, x, y, nm, 90, clamp((y - 440) / 40), s=0.6, glow=False)
            else:
                n = counts[b]
                counts[b] += 1
                if n < 28:
                    kit.electron(g, BX0 + b * BW + 24 + (n % 7) * 12, BY + 108 - (n // 7) * 12, 4.5, glow=False)
        for b in range(NB):
            g.path(kit.bucket_path(BX0 + b * BW + 10, BY, BW - 20, 120, 0.06), stroke="fg", sw=4)


def panel(g, n, x, t, t0, title):
    a = ramp(t, t0, t0 + 0.6)
    if a <= 0.003:
        return
    with g.fade(a):
        y0 = 300 + 16 * (1 - ramp(t, t0, t0 + 0.6, ease_out))
        g.rect(x - 250, y0, 500, 470, fill="panel", r=22, a=0.75)
        cy = y0 + 190
        if n == 0:
            with g.at(x - 92, cy - 92):
                MINI.draw(g, 1.0, missing={(((1, 0), (1, 1)), 0)}, stubs=False)
                hx, hy = MINI.slot(((1, 0), (1, 1)), 0)
                kit.hole(g, hx, hy, 9)
                kit.electron(g, hx + 56, hy - 40, 11)
            kit.photon(g, x - 150, cy - 120, 550, 40, s=0.8)
        elif n == 1:
            c = 62
            for j in range(4):
                for i in range(4):
                    g.rect(x - 2 * c + i * c + 3, cy - 2 * c + j * c + 3, c - 6, c - 6, fill=s11.fcol(photo.BAYER[j % 2][i % 2]), r=7, a=0.9)
        else:
            c = 82
            for j in range(3):
                for i in range(4):
                    g.rect(x - 2 * c + i * c + 3, cy - 1.5 * c + j * c + 3, c - 6, c - 6, stroke="line", sw=2.5, r=7)
                    g.text(str(s15.NUM[j + 1, i + 1]), x - 2 * c + (i + 0.5) * c, cy - 1.5 * c + (j + 0.5) * c + 11, 30, "fg", kind="m")
        g.text(title, x, y0 + 420, 40, "fg", kind="b")


def solar(g, t, a):
    with g.fade(a):
        x, y, w = 520, 520, 720
        g.rect(x, y, w, 70, fill=mix("bg", "donor", 0.32), stroke="donor", sw=3)
        g.rect(x, y + 70, w, 110, fill=mix("bg", "acceptor", 0.22), stroke="acceptor", sw=3)
        g.text("n", x + 30, y + 48, 36, "donor", kind="b")
        g.text("p", x + 30, y + 140, 36, "acceptor", kind="b")
        # sunlight
        r = rnd(5)
        for k in range(9):
            px = x + 70 + k * 72 + float(r.uniform(-12, 12))
            ph = (t * 0.9 + k * 0.37) % 1.0
            kit.photon(g, px, 250 + ph * 260, (450, 550, 650)[k % 3], 90, clamp(ph * 5) * clamp((1 - ph) * 6), s=0.65, glow=False)
        # external circuit: electrons leave the n side, pass the lamp, return to the p side
        path = [(x + w, y + 35), (1480, y + 35), (1480, y + 125), (x + w, y + 125)]
        g.poly(path, stroke="dim", sw=5)
        segs = [(path[i], path[i + 1]) for i in range(3)]
        L = [math.hypot(b[0] - a_[0], b[1] - a_[1]) for a_, b in segs]
        tot = sum(L)
        for k in range(7):
            d = ((t * 150 + k * tot / 7) % tot)
            for (p, q), ln in zip(segs, L):
                if d <= ln:
                    kit.electron(g, lerp(p[0], q[0], d / ln), lerp(p[1], q[1], d / ln), 8)
                    break
                d -= ln
        g.circle(1480, y + 80, 34, fill="bg", stroke="fg", sw=4)
        g.glow(1480, y + 80, 110, "electron", 0.35 + 0.1 * math.sin(t * 6))
        g.circle(1480, y + 80, 15, fill="electron")
        g.text("Solar panels use the same junction for power", 960, 810, 44, "fg", kind="b")


def draw(g, t):
    out = 1 - ramp(t, 0.0, 0.6)
    if out > 0.003:
        with g.fade(out):
            s15.draw(g, 10.5 + t)
            kit.chapter_chip(g, 4, "Reading the numbers")
    # thesis
    k = ramp(t, 4.2, 5.0)                  # thesis shrinks into a heading
    ta = ramp(t, 0.5, 1.1) * (1 - ramp(t, 10.4, 10.8))
    if ta > 0.003:
        g.text("A camera sensor is", 960, lerp(300, 120, k), lerp(52, 40, k), "dim", a=ta * (1 - k))
        g.text("millions of tiny photoelectric detectors", 960, lerp(400, 170, k), lerp(78, 56, k), "fg", a=ta, kind="b", rev=ramp(t, 0.7, 2.2))
    da = ramp(t, 1.0, 1.7) * (1 - ramp(t, 4.1, 4.6))
    if da > 0.003:
        detectors(g, t, da)
    # recap
    pa = 1 - ramp(t, 10.3, 10.8)
    if t > 4.4 and pa > 0.003:
        with g.fade(pa):
            panel(g, 0, 380, t, 4.7, "light into electrons")
            panel(g, 1, 960, t, 6.5, "filters sort the color")
            panel(g, 2, 1540, t, 8.3, "electrons into numbers")
    sa = span(t, 10.7, 13.2, 0.5, 0.45)
    if sa > 0.003:
        solar(g, t, sa)
    # the quiz answer comes back
    qa = ramp(t, 13.3, 14.0)
    if qa > 0.003:
        with g.fade(qa):
            g.text("What did Einstein win his Nobel Prize for?", 960, 300, 54, "dim")
            g.rect(380, 400, 1160, 150, fill="panel", stroke="fg", sw=5, r=24)
            g.text("(d)  The photoelectric effect", 920, 495, 64, "fg", kind="b")
            g.check(1460, 474, 44, "fg", 1.0, 8, grow=ramp(t, 14.0, 14.5))
            g.text("Nobel Prize in Physics, 1921", 960, 650, 44, "fg", a=ramp(t, 14.4, 15.0))
            g.text("not for relativity", 960, 715, 36, "dim", a=ramp(t, 15.0, 15.6))
