"""3:20-3:39.5  Reading one pixel: reset, sample, transfer, sample, subtract.

The voltage trace obeys: drop = (number of electrons) x (a fixed step per electron). More electrons, larger drop.
The reset level is given a different small offset on each read; the difference of the two samples is not affected.
"""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import s12_demosaic as s12
import physics as P

S0 = 200.0
N_E = 40                 # electrons in the pixel being read
N_E2 = 70                # the brighter pixel used for comparison
STEP = 0.010             # trace units per electron (same for every pixel)
V_REF = 0.86
PLOT = (1060, 300, 720, 440)
T_A, T_B = 3.4, 13.2     # local time span mapped onto the plot's time axis
T_RESET, T_S1, T_TX, T_S2 = 4.0, 6.6, 9.2, 12.0
PD = (130, 440, 300, 210)
FD = (500, 500, 140, 150)
STEPS = [("reset", 4.0), ("read", 5.8), ("move", 8.6), ("read again", 11.3), ("subtract", 16.1)]


def v_trace(tt, n_e=N_E, off=0.0, v0=0.5):
    """Capacitor voltage at local time tt."""
    v = v0
    if tt >= T_RESET:
        k = 1 - math.exp(-(tt - T_RESET) / 0.12)
        v = v0 + (V_REF + off - v0) * k
    if tt >= T_TX:
        k = ramp(tt, T_TX, T_TX + 1.3, ease)
        v -= n_e * STEP * k
    return v


def pxy(tt, v):
    x, y, w, h = PLOT
    return x + (tt - T_A) / (T_B - T_A) * w, y + h * (1 - v)


def trace(g, t, n_e, off, a, w=5, c="fg", dash=None, v0=0.5):
    te = min(t, T_B)
    if te <= T_A:
        return
    n = int((te - T_A) / 0.04) + 2
    pts = [pxy(T_A + (te - T_A) * i / (n - 1), v_trace(T_A + (te - T_A) * i / (n - 1), n_e, off, v0)) for i in range(n)]
    g.poly(pts, stroke=c, sw=w, a=a, dash=dash)


def pd_slot(n):
    return PD[0] + 34 + (n % 9) * 29, PD[1] + PD[3] - 22 - (n // 9) * 29


def fd_slot(n):
    return FD[0] + 22 + (n % 5) * 24, FD[1] + FD[3] - 18 - (n // 5) * 15.0


def circuit(g, t, a):
    with g.fade(a):
        # rails and wires
        g.line(470, 330, 760, 330, "dim", 4)
        g.text("reset level", 615, 308, 30, "dim")
        closed = span(t, T_RESET - 0.15, T_RESET + 1.3, 0.15, 0.25)
        fx = FD[0] + FD[2] / 2
        g.line(fx, 330, fx, 372, "dim", 4)
        g.line(fx, 440, fx, FD[1], "dim", 4)
        g.line(fx, 440, fx + 44 * (1 - closed), 376 + 8 * (1 - closed), "fg", 5)
        g.circle(fx, 440, 6, fill="fg"); g.circle(fx, 372, 6, fill="fg")
        g.text("reset", fx + 62, 418, 34, "fg", align="l", kind="b", a=0.55 + 0.45 * closed)
        # buckets
        g.path(kit.bucket_path(*PD, 0.05), stroke="fg", sw=6)
        g.path(kit.bucket_path(*FD, 0.07), stroke="fg", sw=6)
        g.text("pixel's bucket", PD[0] + PD[2] / 2, PD[1] + PD[3] + 52, 34, "fg")
        g.text("capacitor", FD[0] + FD[2] / 2, FD[1] + FD[3] + 52, 34, "fg", kind="b")
        # transfer gate
        op = span(t, T_TX - 0.3, T_TX + 1.8, 0.3, 0.3)
        gx = 465
        g.rect(gx - 9, 400 - 130 * op, 18, 250, fill="metal", r=5)
        g.text("gate", gx, 384 - 130 * op, 34, "fg", kind="b", a=0.55 + 0.45 * op)
        # amplifier and column wire
        g.line(FD[0] + FD[2] - 6, 580, 720, 580, "dim", 4)
        g.poly([(720, 540), (720, 620), (790, 580)], fill="panel", stroke="fg", sw=4, close=True)
        g.line(790, 580, 900, 580, "dim", 4)
        g.line(900, 300, 900, 830, "dim", 5)
        g.text("amplifier", 755, 672, 30, "dim")
        g.text("column wire", 900, 868, 30, "dim")
        g.arrow(900, 700, 900, 800, "fg", 5, head=20, a=0.8)
        # leftover charge cleared by reset
        for n in range(6):
            x, y = fd_slot(n)
            k = ramp(t, T_RESET + 0.05 * n, T_RESET + 0.5 + 0.05 * n)
            if k < 1:
                kit.electron(g, lerp(x, fx, k), lerp(y, 350, k), 8, 1 - k)
        # the pixel's electrons, moved across by the gate
        for n in range(N_E):
            x0, y0 = pd_slot(n)
            x1, y1 = fd_slot(n)
            t0 = T_TX + 0.02 * (N_E - n)
            k = ramp(t, t0, t0 + 0.75, ease)
            arc = math.sin(math.pi * k) * 70
            kit.electron(g, lerp(x0, x1, k), lerp(y0, y1, k) - arc, lerp(9, 6.5, k), glow=(0 < k < 1))


def plot(g, t, a):
    x, y, w, h = PLOT
    with g.fade(a):
        g.line(x, y - 10, x, y + h, "dim", 3)
        g.line(x, y + h, x + w + 10, y + h, "dim", 3)
        g.text("capacitor voltage", x - 6, y - 30, 30, "dim", align="l")
        g.text("time", x + w + 10, y + h + 40, 30, "dim", align="r")
        # ghost reads with different reset offsets (same electrons, same drop)
        ga = ramp(t, 16.6, 17.3)
        if ga > 0:
            for off in (0.07, -0.06):
                trace(g, 99, N_E, off, 0.38 * ga, 3)
        # brighter pixel
        ba = span(t, 13.7, 16.2, 0.4, 0.4)
        if ba > 0:
            n = int(40 * ramp(t, 13.8, 14.8)) + 2
            pts = [pxy(T_TX - 0.2 + (T_B - T_TX + 0.2) * i / 41, v_trace(T_TX - 0.2 + (T_B - T_TX + 0.2) * i / 41, N_E2)) for i in range(n)]
            g.poly(pts, stroke="fg", sw=4, a=ba * 0.9, dash=[12, 9])
            ex, ey = pxy(T_B, v_trace(T_B, N_E2))
            g.text("%d electrons" % N_E2, ex - 10, ey + 44, 34, "fg", a=ba * ramp(t, 14.6, 15.0), align="r", kind="b")
            ex, ey = pxy(T_B, v_trace(T_B, N_E))
            g.text("%d electrons" % N_E, ex - 10, ey - 30, 34, "fg", a=ba * ramp(t, 14.6, 15.0), align="r", kind="b")
        trace(g, t, N_E, 0.0, 1.0)
        # samples
        for (ts, name, dy) in ((T_S1, "read 1", -62), (T_S2, "read 2", 54)):
            sa = ramp(t, ts, ts + 0.3)
            if sa > 0:
                sx, sy = pxy(ts, v_trace(ts))
                g.circle(sx, sy, 12 + 20 * (1 - ramp(t, ts, ts + 0.5, ease_out)), stroke="fg", sw=4, a=sa)
                g.circle(sx, sy, 9, fill="fg", a=sa)
                g.text(name, sx, sy + dy, 34, "fg", a=sa * (1 - 0.0), kind="b")
        # subtraction
        da = ramp(t, 16.1, 16.8)
        if da > 0:
            _, y1 = pxy(T_S1, v_trace(T_S1))
            _, y2 = pxy(T_S2, v_trace(T_S2))
            bx = x + w + 46
            g.line(bx, y1, bx, y1 + (y2 - y1) * ramp(t, 16.1, 16.9), "fg", 6, da)
            g.line(bx - 14, y1, bx + 14, y1, "fg", 6, da)
            g.line(bx - 14, y2, bx + 14, y2, "fg", 6, da * ramp(t, 16.7, 16.9))
        g.text([S("signal", "b"), S("  =  read 1  −  read 2")], x + w / 2, y + h + 110, 42, "fg", a=ramp(t, 16.3, 17.0))
        g.text("The reset offset cancels out.", x + w / 2, y + h + 166, 36, "dim", a=ramp(t, 17.2, 17.9))


def steps(g, t, a):
    cur = -1
    for n, (name, ts) in enumerate(STEPS):
        if t >= ts:
            cur = n
    x = 110
    for n, (name, ts) in enumerate(STEPS):
        w = g.measure(name, 32) + 76
        on = 1.0 if n == cur else 0.0
        vis = a * ramp(t, 3.3 + 0.08 * n, 3.8 + 0.08 * n)
        g.rect(x, 930, w, 58, fill="fg" if on else "panel", r=29, a=vis * (1.0 if on else 0.9))
        g.text(f"{n+1}", x + 28, 970, 30, "bg" if on else "dim", a=vis, kind="b")
        g.text(name, x + 52, 970, 32, "bg" if on else ("fg" if n < cur else "dim"), a=vis, align="l", kind="b" if on else "s")
        x += w + 16


def draw(g, t):
    out = 1 - ramp(t, 0.0, 0.6)
    if out > 0.003:
        with g.fade(out):
            s12.draw(g, 14.5 + t)
    # chapter card
    ca = span(t, 0.4, 2.9, 0.5, 0.45)
    if ca > 0.003:
        g.circle(960 - 420, 470, 62, stroke="fg", sw=5, a=ca)
        g.text("4", 960 - 420, 500, 86, "fg", a=ca, kind="b")
        g.text("Reading the numbers", 960 - 320, 502, 92, "fg", a=ca, align="l", kind="b", rev=ramp(t, 0.4, 1.4))
        words = ["charge", "voltage", "number"]
        xs = [640, 960, 1280]
        for n, (wd, x) in enumerate(zip(words, xs)):
            wa = ca * ramp(t, 1.0 + 0.3 * n, 1.4 + 0.3 * n)
            g.text(wd, x, 640, 50, "dim", a=wa)
            if n < 2:
                g.arrow(x + 110, 624, x + 210, 624, "dim", 4, wa, head=18)
    a = ramp(t, 3.0, 3.6)
    if a <= 0.003:
        return
    heading(g, "Each pixel has a small capacitor", t, 3.1, 8.3, y=150)
    heading(g, "Move the electrons over and the voltage drops", t, 8.5, 13.6, y=150)
    heading(g, "More electrons, bigger drop", t, 13.8, 16.0, y=150)
    heading(g, "Subtract the two readings", t, 16.2, 99, y=150)
    circuit(g, t, a)
    plot(g, t, a)
    steps(g, t, a)
