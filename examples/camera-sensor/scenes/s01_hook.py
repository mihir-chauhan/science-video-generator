"""0:00-0:25  Hook: the quiz, the answer, the phone, the road map."""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import rig
import physics as P
import timeline as T

S0 = 0.0
CHIP = False
OPTS = [("(a)", "Relativity"), ("(b)", None), ("(c)", "Black holes"), ("(d)", "The photoelectric effect")]
CARD = [(170, 400), (980, 400), (170, 560), (980, 560)]
CW, CH = 770, 124

HOOK = rig.Rig((640, 360), (900, 800), (560, 800, 800, 70), 9.0, 30.0,
               rig.pw([(0, 450), (99, 450)]), rig.pw([(0, 0.75), (99, 0.75)]), [(10.5, 99.0)], seed=3, forced=(10.5,))


def card(g, n, t):
    x, y = CARD[n]
    tag, txt = OPTS[n]
    a = ramp(t, 4.6 + 0.12 * n, 5.1 + 0.12 * n)
    if a <= 0.003:
        return
    hi = 0.0
    if n == 0:
        hi = span(t, 5.0, 6.4, 0.2, 0.3)
    if n == 1:
        hi = span(t, 6.3, 8.2, 0.2, 0.3)
    wrong = ramp(t, 8.3 + 0.15 * n, 8.7 + 0.15 * n) if n < 3 else 0.0
    win = ramp(t, 9.6, 10.1) if n == 3 else 0.0
    gone = ramp(t, 10.3, 10.9)
    a *= (1 - gone)
    if n == 3:
        # the right answer slides up to become the title
        k = ramp(t, 10.2, 11.0)
        a = ramp(t, 4.6 + 0.12 * n, 5.1 + 0.12 * n) * (1 - k)
    dim = 1 - 0.65 * wrong
    g.rect(x, y, CW, CH, fill=mix("panel", "fg", 0.10 * hi + 0.16 * win), stroke=mix("line", "fg", max(hi, win)), sw=3 + 2 * max(hi, win), r=20, a=a * dim)
    g.text(tag, x + 34, y + 80, 44, "dim", a=a * dim, align="l")
    if txt:
        g.text(txt, x + 124, y + 80, 46, "fg", a=a * dim, align="l", kind="b")
    else:
        g.text([I("E"), R(" = "), I("mc"), SUP("2")], x + 124, y + 82, 58, "fg", a=a * dim, align="l")
    if wrong > 0:
        g.line(x + 110, y + 64, x + 110 + (CW - 330) * wrong, y + 64, "bad", 5, a)
    if win > 0:
        g.check(x + CW - 60, y + 60, 36, "fg", a, 7, grow=win)


def phone(g, t, a):
    with g.fade(a):
        x, y, w, h = 330, 300, 330, 620
        g.rect(x, y, w, h, fill="panel", stroke="si_edge", sw=4, r=46)
        g.rect(x + 28, y + 28, 150, 150, fill="bg2", stroke="si_edge", sw=3, r=34)
        for (cx, cy) in ((x + 70, y + 70), (x + 136, y + 136)):
            g.circle(cx, cy, 30, fill="bg", stroke="metal", sw=4)
            g.circle(cx, cy, 13, fill="si")
        g.circle(x + 138, y + 68, 9, fill="metal_dk")
        lx, ly = x + 70, y + 70
        # zoom lines to the sensor inset
        gx, gy, c = 900, 380, 110
        ia = ramp(t, 16.4, 17.2)
        g.line(lx + 22, ly - 22, gx, gy, "dim", 2.5, ia)
        g.line(lx + 22, ly + 22, gx, gy + 4 * c, "dim", 2.5, ia)
        with g.fade(ia):
            g.text("the sensor behind the lens", gx + 3.5 * c, gy - 28, 34, "dim")
            counts = {}
            r = rnd(12)
            evs = []
            tt = 17.0
            while tt < 40:
                evs.append((tt, int(r.integers(0, 7)), int(r.integers(0, 4)), int(r.choice([450, 550, 650])), float(r.uniform(-28, 28)), float(r.uniform(-20, 28))))
                tt += float(r.exponential(0.11)) + 0.03
            for j in range(4):
                for i in range(7):
                    g.rect(gx + i * c + 4, gy + j * c + 4, c - 8, c - 8, fill="bg2", stroke="si_edge", sw=2.5, r=10)
            for (t0, i, j, nm, dx, dy) in evs:
                if t0 > t:
                    break
                cx, cy = gx + (i + 0.5) * c + dx, gy + (j + 0.5) * c + dy
                dt = t - t0
                if dt < 0.45:
                    kit.photon(g, cx, cy - 150 * (1 - dt / 0.45) - 20, nm, 90, clamp(dt * 8) * clamp((0.45 - dt) * 12), s=0.6, glow=False)
                else:
                    kit.electron(g, cx, cy, 8, clamp((dt - 0.45) * 6), glow=dt < 1.2)


def draw(g, t):
    # the question
    k = ramp(t, 4.2, 5.0)
    qa = ramp(t, 0.0, 0.25) * (1 - ramp(t, 10.3, 10.9))
    if qa > 0.003:
        if k < 1:
            k0 = ramp(t, 4.2, 4.55)
            g.text("What did Einstein win", 960, lerp(470, 430, k0), 92, "fg", a=qa * (1 - k0), kind="b", rev=ramp(t, 0.1, 1.7))
            g.text("his Nobel Prize for?", 960, lerp(590, 550, k0), 92, "fg", a=qa * (1 - k0), kind="b", rev=ramp(t, 1.5, 3.1))
        g.text("What did Einstein win his Nobel Prize for?", 960, 280 + 20 * (1 - ramp(t, 4.5, 5.0, ease_out)), 62, "fg", a=qa * ramp(t, 4.5, 5.0), kind="b")
    for n in range(4):
        card(g, n, t)
    # the answer becomes the title, with the effect itself underneath
    ta = ramp(t, 10.8, 11.4) * (1 - ramp(t, 15.3, 15.9))
    if ta > 0.003:
        with g.fade(ta):
            g.text("The photoelectric effect", 960, 170, 84, "fg", kind="b")
            g.text("Nobel Prize in Physics, 1921", 960, 240, 40, "dim", a=ramp(t, 11.2, 11.8))
            HOOK.draw_beam(g, t)
            HOOK.draw_plate(g, label="sodium plate")
            HOOK.draw_lamp(g, t)
            HOOK.draw_electrons(g, t)
            g.text("light in", 500, 600, 40, "fg", a=ramp(t, 11.6, 12.1), align="r")
            g.text("electrons out", 1330, 600, 40, "electron", a=ramp(t, 12.4, 12.9), align="l", kind="b")
    # the phone
    pa = ramp(t, 15.7, 16.4) * (1 - ramp(t, 20.7, 21.1))
    if pa > 0.003:
        heading(g, "Every photo starts with light freeing electrons", t, 16.0, 20.8, y=180)
        phone(g, t, pa)
    # road map
    ra = ramp(t, 21.0, 21.6)
    if ra > 0.003:
        with g.fade(ra):
            g.text("How a camera sensor works", 960, 330, 84, "fg", kind="b", rev=ramp(t, 21.3, 22.3))
            chapters = []
            for s in T.SCENES:
                if s[4] and (s[4], s[5]) not in chapters:
                    chapters.append((s[4], s[5]))
            for n, (num, title) in enumerate(chapters):
                x = 332 + n * 400
                ka = ramp(t, 22.2 + 0.45 * n, 22.7 + 0.45 * n)
                g.circle(x + 28, 560, 34, stroke="fg", sw=4, a=ka)
                g.text(str(num), x + 28, 576, 44, "fg", a=ka, kind="b")
                g.text(title, x + 28, 660, 38, "fg", a=ka, kind="b")
                if n < 3:
                    g.arrow(x + 150, 560, x + 300, 560, "dim", 4, ka, head=18)
