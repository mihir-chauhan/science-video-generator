"""2:16-2:30  The pixel in cross-section (pinned photodiode), absorption depths, and the bucket.

Depths are sampled from the exponential law with the 1/e depths in physics.ABS_DEPTH_UM,
so blue stops shallow and red deep, with a real spread.
"""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import s08_junction as s08
import physics as P

S0 = 136.0
SX, SW = 560, 600            # slab x, width
TOP = 240                    # silicon surface (light enters here)
UM = 122.0                   # px per micrometre of depth
DEPTH = 5.0                  # micrometres of silicon drawn
WELL = (640, 268, 440, 215)  # n-type collecting region
V_PH = 560.0                 # px/s
COLS = {450: 1420, 550: 1510, 650: 1600}
T_BUCKET = 10.5


def _events():
    r = rnd(5)
    ev = []
    t = 0.7
    order = [450, 650, 550]
    n = 0
    while t < 13.0:
        nm = order[n % 3] if n < 6 else int(r.choice([450, 550, 650]))
        x = float(r.uniform(SX + 50, SX + SW - 50))
        d = float(r.exponential(P.ABS_DEPTH_UM[nm]))
        ev.append((t, nm, x, d))
        t += float(r.exponential(0.30)) + 0.08
        n += 1
    return ev


EV = _events()


def slot(n):
    """Where the n-th collected electron sits in the well."""
    per = 11
    x = WELL[0] + 26 + (n % per) * 38.8
    y = WELL[1] + WELL[3] - 22 - (n // per) * 34
    return x, y


def t_abs_of(e):
    """Time the photon is absorbed (or leaves the bottom)."""
    t0, nm, x, d = e
    return t0 + (TOP + 140 + min(d, DEPTH + 0.3) * UM) / V_PH


def collected(t):
    return sum(1 for e in EV if e[3] <= DEPTH and t_abs_of(e) + 0.7 <= t)


def draw_pixel(g, t, a_slab=1.0, a_plot=1.0, bucket=0.0, labels=True, frame_only=False):
    bot = TOP + DEPTH * UM
    with g.fade(a_slab):
        g.rect(SX, TOP, SW, DEPTH * UM, fill=mix("bg", "acceptor", 0.10), stroke="si_edge", sw=3, r=4)
        g.rect(SX, TOP, SW, 16, fill=mix("bg", "acceptor", 0.42))
        # depth axis
        for k in range(0, 6):
            y = TOP + k * UM
            g.line(SX - 22, y, SX - 6, y, "dim", 3)
            g.text(("%d µm" % k) if k else "0", SX - 34, y + 11, 30, "dim", align="r")
        g.text("depth", SX - 34, TOP - 34, 30, "dim", align="r")
        if labels:
            g.text("p", SX + SW - 46, bot - 30, 40, "acceptor", a=0.8, kind="b")
            g.text("silicon", SX + 24, bot - 30, 32, "dim", align="l")
    if frame_only:
        return 0
    x, y, w, h = WELL
    wa = a_slab * (1 - bucket)
    g.rect(x, y, w, h, fill=mix("bg", "donor", 0.16), r=16, a=max(wa, 0.0))
    g.rect(x, y, w, h, stroke="donor", sw=3, r=16, a=wa, dash=[10, 8])
    if labels:
        g.text("n", x + w - 34, y + 46, 40, "donor", a=wa * 0.9, kind="b")
    if bucket > 0:
        g.path(kit.bucket_path(x - 22, y - 18, w + 44, h + 30, 0.05), stroke="fg", sw=7, a=bucket)
    # photons, electrons, holes
    n_in = 0
    for e in EV:
        t0, nm, px, d = e
        if t0 > t:
            break
        ta = t_abs_of(e)
        absorbed = d <= DEPTH
        yd = TOP + d * UM
        if t < ta:
            yy = -140 + (t - t0) * V_PH
            k = clamp((ta - t) / 0.1) if absorbed else 1.0
            fade_out = 1.0 if absorbed else clamp((bot + 40 - yy) / 80)
            if bucket > 0 and yy > WELL[1] + WELL[3] - 30:
                k *= 1 - bucket
            kit.photon(g, px, yy, nm, 90, k * fade_out * clamp((yy - 215) / 50), s=0.8)
            continue
        if not absorbed:
            continue
        idx = n_in
        n_in += 1
        dt = t - ta
        if dt < 0.5:
            g.circle(px, yd, 22 + 26 * ease_out(dt / 0.5), stroke=kit.photon_color(nm), sw=3, a=(1 - dt / 0.5) * a_slab)
        # where it was absorbed: one tick per photon in the depth plot
        g.line(COLS[nm] - 26, yd, COLS[nm] + 26, yd, kit.photon_color(nm), 4, a_plot * clamp(dt / 0.2) * 0.9)
        # hole leaves towards the p side and is gone
        if dt < 0.9:
            kit.hole(g, px + 16 * dt, yd + 70 * dt, 8, (1 - dt / 0.9) * a_slab)
        # electron is collected in the n region
        sx, sy = slot(idx)
        k = ramp(dt, 0.0, 0.7, ease)
        kit.electron(g, lerp(px, sx, k), lerp(yd, sy, k), 9)
    return n_in


def draw(g, t):
    out = 1 - ramp(t, 0.0, 0.7)
    if out > 0.003:
        with g.fade(out):
            s08.draw(g, 14.0 + t)
    a = ramp(t, 0.5, 1.3)
    if a <= 0.003:
        kit.lower_third(g, "Fossum & Hondongwa (2014)", "IEEE J. Electron Devices Society 2(3), 33–43", t, 0.3, 10.3)
        return
    bk = ramp(t, T_BUCKET, T_BUCKET + 1.0)
    with g.fade(a):
        heading(g, "One pixel, seen from the side", t, 0.8, T_BUCKET - 0.1, x=SX + SW / 2, y=150, size=48)
        heading(g, "Each pixel is a bucket for electrons", t, T_BUCKET + 0.1, 99, y=150)
        g.text("light", SX + SW / 2, 214, 30, "dim", a=0.0)
        pk = ramp(t, T_BUCKET - 1.0, T_BUCKET - 0.3)
        n = draw_pixel(g, t, a_slab=1 - 0.75 * bk, a_plot=1 - pk, bucket=bk)
        # the one label
        la = span(t, 1.6, T_BUCKET, 0.5, 0.5)
        g.line(350, 312, WELL[0] - 8, 312, "fg", 3, la)
        g.text("pinned", 336, 302, 40, "fg", a=la, align="r", kind="b")
        g.text("photodiode", 336, 348, 40, "fg", a=la, align="r", kind="b")
        # depth plot header
        pa = ramp(t, 1.2, 2.0) * (1 - pk)
        if pa > 0:
            g.text("where each photon stopped", 1510, 150, 30, "dim", a=pa)
            for nm, x in COLS.items():
                kit.photon(g, x, 200, nm, 90, pa, s=0.5, glow=False)
                g.line(x, TOP, x, TOP + DEPTH * UM, "line", 2, pa)
        # counter
        ca = ramp(t, T_BUCKET + 0.3, T_BUCKET + 0.9)
        g.text(str(collected(t)), 1510, 420, 150, "electron", a=ca, kind="b")
        g.text("electrons", 1510, 480, 40, "fg", a=ca)
    kit.lower_third(g, "Fossum & Hondongwa (2014)", "IEEE J. Electron Devices Society 2(3), 33–43", t, 0.3, 10.3)
