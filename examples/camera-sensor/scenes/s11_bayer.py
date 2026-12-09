"""2:44-3:05.5  Colour filters: the stack (side view), pass/absorb, the RGGB tile, why green is doubled."""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import s10_array as s10, photo
import physics as P
import skia

S0 = 164.0
NPIX, PWID, PX0 = 4, 270, 420
ROW = [650, 550, 650, 550]                 # one sensor row: R G R G
Y_IR, Y_LENS, Y_F0, Y_F1, Y_SI1, Y_W1 = 312, 480, 480, 550, 820, 888
FILTER_NM = {"R": 650, "G": 550, "B": 450}


def fcol(k):
    return kit.photon_color(FILTER_NM[k] if isinstance(k, str) else k)


def _events():
    r = rnd(21)
    ev = []
    for p in range(NPIX):
        order = [650, 550, 450]
        r.shuffle(order)
        for n in range(6):
            nm = order[n % 3]
            ev.append((7.2 + 0.25 * p + n * 0.55 + float(r.uniform(0, 0.2)), p, nm, float(r.uniform(-80, 80)), float(r.uniform(610, 750))))
    ev.append((8.6, 1, 900, 30.0, 0.0))    # one near-infrared photon, stopped by the IR-cut filter
    ev.append((9.9, 2, 900, -50.0, 0.0))
    return sorted(ev)


EV = _events()
V = 520.0


def side_view(g, t, a):
    with g.fade(a):
        # IR-cut filter over the whole sensor
        g.rect(PX0 - 40, Y_IR, NPIX * PWID + 80, 22, fill="#9fc7d8", a=0.30, r=5)
        g.rect(PX0 - 40, Y_IR, NPIX * PWID + 80, 22, stroke="#9fc7d8", sw=2.5, a=0.9, r=5)
        for p in range(NPIX):
            x = PX0 + p * PWID
            # silicon with its collecting well, wiring behind
            g.rect(x, Y_F1, PWID, Y_SI1 - Y_F1, fill=mix("bg", "acceptor", 0.10), stroke="si_edge", sw=2.5)
            g.rect(x + 40, Y_F1 + 36, PWID - 80, 190, fill=mix("bg", "donor", 0.16), r=12)
            g.rect(x + 40, Y_F1 + 36, PWID - 80, 190, stroke="donor", sw=2.5, r=12, dash=[9, 7])
            g.rect(x, Y_SI1, PWID, Y_W1 - Y_SI1, fill="panel", stroke="si_edge", sw=2.5)
            for k in range(3):
                g.rect(x + 30 + k * 76, Y_SI1 + 16 + (k % 2) * 22, 58, 12, fill="metal", r=3, a=0.8)
            # microlens
            lens = skia.Path()
            lens.moveTo(x + 6, Y_LENS)
            lens.cubicTo(x + 6, Y_LENS - 78, x + PWID - 6, Y_LENS - 78, x + PWID - 6, Y_LENS)
            lens.close()
            g.path(lens, fill="#cfe6ee", a=0.16)
            g.path(lens, stroke="#cfe6ee", sw=2.5, a=0.85)
            # colour filter drops in
            k = ramp(t, 1.3 + 0.45 * p, 2.0 + 0.45 * p, ease_out)
            c = kit.photon_color(ROW[p])
            if k > 0:
                # slot is empty until the filter lands
                g.rect(x + 3, Y_F0 + 3 - 150 * (1 - k) * 0, PWID - 6, Y_F1 - Y_F0 - 6, fill=c, a=0.78 * k, r=5)
                g.rect(x + 3, Y_F0 + 3, PWID - 6, Y_F1 - Y_F0 - 6, stroke=c, sw=3, a=k, r=5)
            else:
                g.rect(x + 3, Y_F0 + 3, PWID - 6, Y_F1 - Y_F0 - 6, stroke="si_edge", sw=2, a=0.6, r=5, dash=[8, 8])
        # labels
        lx = PX0 - 70
        labs = [("color filter", (Y_F0 + Y_F1) / 2, 2.0, True), ("IR-cut filter", Y_IR + 4, 5.8, False), ("microlens", Y_LENS - 40, 3.2, False),
                ("silicon", (Y_F1 + Y_SI1) / 2, 4.0, False), ("wiring behind", (Y_SI1 + Y_W1) / 2, 4.8, False)]
        for s, y, t0, bold in labs:
            la = ramp(t, t0, t0 + 0.5)
            g.text(s, lx, y + 12, 36, "fg", a=la, align="r", kind="b" if bold else "s")
            g.line(lx + 14, y, PX0 - (44 if "IR" in s else 6), y, "dim", 2.5, la)
        g.text("over the whole sensor", 1562, Y_IR + 12, 28, "dim", a=ramp(t, 6.2, 6.8), align="l")
        # photons
        counts = [0] * NPIX
        for (t0, p, nm, dx, depth) in EV:
            if t < t0:
                continue
            x = PX0 + p * PWID + PWID / 2 + dx
            y = 60 + (t - t0) * V
            if nm > 700:        # infrared: stopped at the IR-cut filter
                ys = Y_IR
                if y < ys:
                    kit.photon(g, x, y, 900, 90, clamp((y - 200) / 50), s=0.75)
                else:
                    k = (y - ys) / V / 0.35
                    if k < 1:
                        g.circle(x, ys + 10, 8 + 26 * k, stroke=kit.photon_color(900), sw=3, a=1 - k)
                continue
            passes = (nm == ROW[p])
            y_stop = depth if passes else (Y_F0 + Y_F1) / 2
            if y < y_stop:
                kit.photon(g, x, y, nm, 90, clamp((y - 200) / 50), s=0.75)
            else:
                dt = (y - y_stop) / V
                if not passes:
                    if dt < 0.35:
                        g.circle(x, y_stop, 20 + 14 * dt / 0.35, stroke=kit.photon_color(nm), sw=3, a=1 - dt / 0.35)
                else:
                    n = counts[p]
                    counts[p] += 1
                    sx = PX0 + p * PWID + 66 + (n % 6) * 28
                    sy = Y_F1 + 36 + 190 - 22 - (n // 6) * 28
                    k = ramp(dt, 0, 0.6)
                    kit.electron(g, lerp(x, sx, k), lerp(y_stop, sy, k), 9)
                    if dt < 0.4:
                        g.circle(x, y_stop, 20 + 16 * dt / 0.4, stroke=kit.photon_color(nm), sw=3, a=1 - dt / 0.4)


GC, GX, GY, GN, GM = 96, 576, 300, 8, 6


def top_view(g, t, a, shift=0.0):
    with g.fade(a):
        x0 = GX - shift
        for j in range(GM):
            for i in range(GN):
                first = i < 2 and j < 2
                d = math.hypot(i // 2, j // 2)
                k = ramp(t, 11.4 + 0.2 * (i + 2 * j), 11.9 + 0.2 * (i + 2 * j), back_out) if first else ramp(t, 13.0 + 0.32 * d, 13.5 + 0.32 * d, ease_out)
                if k <= 0:
                    continue
                key = photo.BAYER[j % 2][i % 2]
                c = fcol(key)
                cx, cy = x0 + (i + 0.5) * GC, GY + (j + 0.5) * GC
                s = GC * 0.46 * min(k, 1.05)
                g.rect(cx - s, cy - s, 2 * s, 2 * s, fill=c, a=0.85 * min(1, k), r=8)
                if first:
                    g.text(key, cx, cy + 17, 50, "bg", a=min(1, k), kind="b")
        ta = span(t, 12.3, 16.8, 0.4, 0.4)
        g.rect(x0 - 5, GY - 5, 2 * GC + 10, 2 * GC + 10, stroke="fg", sw=5, r=12, a=ramp(t, 12.3, 12.7))
        # shares
        for n, (key, name, pct) in enumerate((("R", "red", 25), ("G", "green", 50), ("B", "blue", 25))):
            pa = span(t, 15.0 + 0.25 * n, 16.9, 0.4, 0.4)
            y = 440 + n * 110
            g.rect(1430, y - 34, 44, 44, fill=fcol(key), r=8, a=pa)
            g.text(f"{name}  {pct}%", 1496, y, 46, "fg", a=pa, align="l", kind="b")


def eye_plot(g, t, a):
    x0, y0, w, h = 1130, 780, 660, 400
    with g.fade(a):
        g.line(x0, y0, x0 + w, y0, "dim", 3)
        fx = lambda nm: x0 + (nm - 400) / 300 * w
        pts = [(fx(nm), y0 - h * P.luminous_efficiency(nm)) for nm in range(400, 701, 4)]
        k = ramp(t, 17.5, 18.9)
        n = max(2, int(len(pts) * k))
        g.poly(pts[:n], stroke="fg", sw=5)
        for nm in (450, 550, 650):
            pa = ramp(t, 18.6, 19.2)
            c = kit.photon_color(nm)
            yv = y0 - h * P.luminous_efficiency(nm)
            g.line(fx(nm), y0, fx(nm), yv, c, 4, pa, dash=[8, 7], cap="butt")
            g.circle(fx(nm), yv, 11, fill=c, a=pa)
            g.text(f"{nm}", fx(nm), y0 + 44, 32, c, a=pa, kind="b")
        g.text("nm", x0 + w + 14, y0 + 44, 28, "dim", align="l")
        g.text("how bright each color looks to the eye", x0 + w / 2, y0 - h - 60, 34, "fg", kind="b")
        g.text("peak near 555 nm", fx(555) - 60, y0 - h + 8, 30, "dim", a=ramp(t, 19.0, 19.5), align="r")


def draw(g, t):
    out = 1 - ramp(t, 0.0, 0.7)
    if out > 0.003:
        with g.fade(out):
            s10.draw(g, 14.0 + t)
    heading(g, "A mosaic of color filters, one per pixel", t, 0.5, 7.0, y=150)
    heading(g, "Each filter lets its own color through", t, 7.2, 11.0, y=150)
    heading(g, "The Bayer pattern: 1 red, 2 green, 1 blue", t, 11.3, 17.0, y=150)
    heading(g, "Green gets double because eyes see it best", t, 17.2, 99, y=150)
    sa = ramp(t, 0.5, 1.2) * (1 - ramp(t, 10.8, 11.4))
    if sa > 0.003:
        side_view(g, t, sa)
    ta = ramp(t, 11.2, 11.5)
    if ta > 0.003:
        top_view(g, t, ta, shift=440 * ramp(t, 16.8, 17.7))
    ea = ramp(t, 17.3, 18.0)
    if ea > 0.003:
        eye_plot(g, t, ea)
