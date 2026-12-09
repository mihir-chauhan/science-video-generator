"""2:30-2:44  One bucket -> millions; a bucket only counts; the chip sees brightness only.

Counts under even light are Poisson samples (shot noise), not hand-picked numbers.
"""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import s09_bucket as s09, photo
import physics as P

S0 = 150.0
GW, GH = 96, 64
IMG = (100, 250, 960, 640)
I0, J0 = 48, 24
N0 = s09.collected(14.0)
COUNTS = rnd(9).poisson(N0, (GH, GW))
COUNTS[J0, I0] = N0
C0 = (s09.WELL[0] + s09.WELL[2] / 2, s09.WELL[1] + s09.WELL[3] / 2 + 4)
SIZE0 = 520.0
FULL = N0 * 1.9
_img = {}


BLOOM = 0.4            # version B/C: less bloom, the photo is already bright

def images():
    if not _img:
        _img["noise"] = photo.img_gray(np.clip(COUNTS / FULL, 0, 1) ** 2.2 * 0.9)
        _img["gray"] = photo.img_gray(photo.gray_sensor(GW, GH, full_well=120))
    return _img


def cam(t):
    """Cell size on screen and the screen position of cell (I0, J0)'s centre."""
    k1 = ramp(t, 0.3, 1.7)
    k2 = ramp(t, 2.7, 4.6)
    size = math.exp(lerp(lerp(math.log(SIZE0), math.log(190), k1), math.log(10), k2))
    kp = (SIZE0 - size) / (SIZE0 - 10)
    end = (IMG[0] + (I0 + 0.5) * 10, IMG[1] + (J0 + 0.5) * 10)
    return size, lerp(C0[0], end[0], kp), lerp(C0[1], end[1], kp)


def bucket_cell(g, cx, cy, size, n, a=1.0, hero=False, number=1.0, extra=0):
    """One bucket drawn at a given cell size, holding n electrons."""
    s = size / SIZE0
    w, h = (s09.WELL[2] + 44) * s, (s09.WELL[3] + 30) * s
    x, y = cx - w / 2, cy - h / 2 - 4 * s
    if size >= 150:
        for k in range(n + extra):
            sx, sy = s09.slot(k)
            kit.electron(g, cx + (sx - C0[0]) * s, cy + (sy - C0[1]) * s, max(2.5, 9 * s), a)
    else:
        lv = clamp(n / 70)
        g.rect(x + w * 0.08, y + h * (1 - lv), w * 0.84, h * lv, fill="electron", a=a * 0.55)
    g.path(kit.bucket_path(x, y, w, h, 0.05), stroke="fg", sw=max(2.0, 7 * s), a=a)
    if number > 0 and size >= 110:
        g.text(str(n + extra), cx, y + h + size * 0.17, size * 0.15, "fg", a=a * number, kind="b")


def draw_grid(g, t):
    size, px, py = cam(t)
    im = images()
    x0, y0 = px - (I0 + 0.5) * size, py - (J0 + 0.5) * size
    a_img = clamp((34 - size) / 18)
    a_cells = 1 - a_img
    if a_cells > 0.003:
        i_lo, i_hi = max(0, int((-x0) // size)), min(GW - 1, int((W - x0) // size))
        j_lo, j_hi = max(0, int((-y0) // size)), min(GH - 1, int((H - y0) // size))
        na = ramp(t, 0.15, 0.9)
        for j in range(j_lo, j_hi + 1):
            for i in range(i_lo, i_hi + 1):
                cx, cy = x0 + (i + 0.5) * size, y0 + (j + 0.5) * size
                hero = (i == I0 and j == J0)
                if size >= 60:
                    bucket_cell(g, cx, cy, size, int(COUNTS[j, i]), a_cells * (1.0 if hero else na), hero,
                                number=ramp(t, 1.2, 1.8) * (1 - ramp(t, 2.7, 3.1)))
                else:
                    v = clamp(COUNTS[j, i] / FULL) ** (1 / 1.0)
                    g.rect(cx - size * 0.44, cy - size * 0.44, size * 0.88, size * 0.88, fill=mix("bg", "fg", v * 0.9), a=a_cells, r=size * 0.12)
    if a_img > 0.003:
        w, h = GW * size, GH * size
        g.image(im["noise"], x0, y0, w, h, a=a_img, smooth=False)
    return size, x0, y0


TRIO = [(20, 30), (21, 30), (22, 30)]
TRIO_X = [1290, 1500, 1710]
DROPS = [(650, 8.9), (550, 9.5), (450, 10.1)]


def draw(g, t):
    # leftovers of s09
    f = 1 - ramp(t, 0.0, 0.6)
    if f > 0.003:
        s09.draw_pixel(g, 14.0, a_slab=0.25 * f, a_plot=0, bucket=1, frame_only=True)
        g.text("Each pixel is a bucket for electrons", W / 2, 140, 54, "fg", a=f, kind="b")
        g.text(str(N0), 1510, 420, 150, "electron", a=f, kind="b")
        g.text("electrons", 1510, 480, 40, "fg", a=f)
    size, x0, y0 = draw_grid(g, t)
    sc = span(t, 0.3, 4.9, 0.5, 0.5)
    if sc > 0:      # keep the heading readable while buckets slide under it
        g.vgrad(0, 0, W, 190, "bg", "bg", sc, sc)
        g.vgrad(0, 190, W, 70, "bg", "bg", sc, 0.0)
    heading(g, "Millions of buckets in a grid", t, 1.0, 5.3, y=150)
    heading(g, "A bucket only counts electrons", t, 5.5, 7.9, y=150)
    heading(g, "The electron doesn't know the color", t, 8.1, 10.6, y=150)
    heading(g, "So the chip sees in grayscale", t, 10.8, 99, y=150)
    done = ramp(t, 4.4, 5.0)
    if done > 0:
        im = images()
        ga = ramp(t, 8.0, 9.6)
        if ga > 0:
            g.image(im["gray"], *IMG, a=ga, smooth=False)
        g.rect(*IMG, stroke="si_edge", sw=3, a=done)
        g.text("a phone sensor has about 12 million", IMG[0] + IMG[2] / 2, 945, 34, "dim", a=done * (1 - ramp(t, 7.8, 8.2)))
        g.text("what the chip records", IMG[0] + IMG[2] / 2, 945, 34, "dim", a=ramp(t, 8.6, 9.2))
    # three buckets up close
    pa = ramp(t, 5.3, 6.0)
    if pa > 0:
        for n, ((i, j), x) in enumerate(zip(TRIO, TRIO_X)):
            nm, td = DROPS[n]
            extra = 1 if t >= td else 0
            bucket_cell(g, x, 520, 185, int(COUNTS[j, i]), pa, extra=extra)
            if 8.0 < t < td + 0.15:
                yy = 520 - 40 - (td - t) * 420
                kit.photon(g, x, yy, nm, 90, clamp((yy - 190) / 50) * clamp((td + 0.15 - t) / 0.15), s=0.8)
            if td <= t < td + 0.5:
                g.circle(x, 500, 10 + 50 * ease_out((t - td) / 0.5), stroke="electron", sw=3, a=1 - (t - td) / 0.5)
        g.text("same light, slightly different counts", 1500, 700, 36, "dim", a=span(t, 5.7, 7.9, 0.4, 0.3))
        g.text("red, green or blue photon in,", 1500, 690, 36, "dim", a=ramp(t, 9.0, 9.5))
        g.text("one more electron out", 1500, 738, 36, "dim", a=ramp(t, 9.0, 9.5))
