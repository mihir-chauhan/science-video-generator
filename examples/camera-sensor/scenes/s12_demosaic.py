"""3:05.5-3:20  Raw mosaic (one number per pixel) -> demosaicing -> full colour.

Everything is computed: the mosaic is the sample picture seen through an RGGB array, the worked
example uses the actual neighbouring values, and the colour picture is the bilinear demosaic.
"""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import s11_bayer as s11, s10_array as s10, photo
import physics as P

S0 = 185.5
GW, GH = 96, 64
IMG = s10.IMG
PX0, PY0 = 35, 20              # top-left of the magnified 5x5 patch (centre is a green pixel in a red row)
PC, PXX, PYY = 112, 1200, 262  # patch cell size and position
_c = {}


BLOOM = 0.3            # version B/C: less bloom, the photo is already bright

def data():
    if _c:
        return _c
    raw, ch = photo.raw_mosaic(GW, GH)
    fc = np.array([kit.photon_color(n) for n in (650, 550, 450)], np.float32)
    enc = photo.to_srgb(raw)
    _c["raw"], _c["ch"] = raw, ch
    _c["mosaic"] = photo.img_rgb(enc[:, :, None] * fc[ch])
    dem = photo.demosaic_bilinear(raw, ch)
    _c["dem_lin"] = dem
    _c["dem"] = photo.img_rgb(photo.to_srgb(dem))
    raw2, ch2 = photo.raw_mosaic(480, 320)
    _c["dem_hi"] = photo.img_rgb(photo.to_srgb(photo.demosaic_bilinear(raw2, ch2)))
    _c["num"] = np.rint(raw * 255).astype(int)
    return _c


def patch(g, t, a):
    d = data()
    num, ch = d["num"], d["ch"]
    cx, cy = PX0 + 2, PY0 + 2
    with g.fade(a):
        for j in range(5):
            for i in range(5):
                x, y = PX0 + i, PY0 + j
                c = int(ch[y, x])
                v = float(photo.to_srgb(d["raw"][y, x]))
                base = kit.photon_color((650, 550, 450)[c])
                fill = tuple(u * (0.18 + 0.82 * v) for u in base)
                sx, sy = PXX + i * PC, PYY + j * PC
                k = ramp(t, 0.9 + 0.04 * (i + j), 1.4 + 0.04 * (i + j))
                centre = (x == cx and y == cy)
                if centre and t > 8.0:
                    lin = d["dem_lin"][y, x]
                    full = tuple(float(u) for u in photo.to_srgb(lin))
                    fill = mix(fill, full, ramp(t, 8.0, 8.8))
                g.rect(sx + 3, sy + 3, PC - 6, PC - 6, fill=fill, r=8, a=k)
                lum = 0.3 * fill[0] + 0.6 * fill[1] + 0.1 * fill[2]
                na = k * (1 - (ramp(t, 8.0, 8.6) if centre else 0))
                g.text(str(num[y, x]), sx + PC / 2, sy + PC / 2 + 14, 40, "bg" if lum > 0.42 else "fg", a=na, kind="b")
        # worked example at the centre pixel
        ccx, ccy = PXX + 2.5 * PC, PYY + 2.5 * PC
        g.rect(PXX + 2 * PC, PYY + 2 * PC, PC, PC, stroke="fg", sw=6, r=10, a=ramp(t, 4.6, 5.0))
        rl, rr = num[cy, cx - 1], num[cy, cx + 1]
        bu, bd = num[cy - 1, cx], num[cy + 1, cx]
        ra = ramp(t, 4.9, 5.4)
        ba = ramp(t, 6.4, 6.9)
        for sgn in (-1, 1):
            g.arrow(ccx + sgn * PC * 0.95, ccy - 30, ccx + sgn * PC * 0.42, ccy - 30, "fg", 6, ra, head=20, grow=ramp(t, 4.9, 5.5))
            g.arrow(ccx + 30, ccy + sgn * PC * 0.95, ccx + 30, ccy + sgn * PC * 0.42, "fg", 6, ba, head=20, grow=ramp(t, 6.4, 7.0))
        fy = PYY + 5 * PC + 62
        rc, bc, gc = kit.photon_color(650), kit.photon_color(450), kit.photon_color(550)
        g.text([S("red", "b", rc), S(" here  =  (%d + %d) / 2  =  " % (rl, rr)), S("%d" % round((rl + rr) / 2), "b", rc)],
               PXX, fy, 38, "fg", a=ra, align="l")
        g.text([S("blue", "b", bc), S(" here  =  (%d + %d) / 2  =  " % (bu, bd)), S("%d" % round((bu + bd) / 2), "b", bc)],
               PXX, fy + 56, 38, "fg", a=ba, align="l")
        # result chips in the centre cell
        ka = ramp(t, 8.2, 8.9)
        if ka > 0:
            vals = [(round((rl + rr) / 2), rc), (num[cy, cx], gc), (round((bu + bd) / 2), bc)]
            for n, (v, c) in enumerate(vals):
                g.text(str(v), ccx, ccy - 22 + n * 32, 30, "bg" if True else c, a=ka, kind="b")


def draw(g, t):
    d = data()
    out = 1 - ramp(t, 0.0, 0.6)
    if out > 0.003:
        with g.fade(out):
            s11.draw(g, 21.5 + t)
    a = ramp(t, 0.4, 1.1)
    if a <= 0.003:
        return
    heading(g, "The sensor records one number per pixel", t, 0.5, 4.6, y=150)
    heading(g, "Demosaicing fills in colors from neighbors", t, 4.8, 99, y=150)
    x, y, w, h = IMG
    with g.fade(a):
        g.image(d["mosaic"], x, y, w, h, smooth=False)
        wipe = ramp(t, 9.6, 12.0, ease)
        if wipe > 0:
            with g.clip(x, y, w * wipe, h):
                g.image(d["dem"], x, y, w, h, smooth=False)
                hi = ramp(t, 12.3, 13.5)
                if hi > 0:
                    g.image(d["dem_hi"], x, y, w, h, a=hi)
            if wipe < 1:
                g.line(x + w * wipe, y, x + w * wipe, y + h, "fg", 4)
        g.rect(x, y, w, h, stroke="si_edge", sw=3)
        # where the magnified patch sits
        mk = ramp(t, 0.9, 1.5) * (1 - ramp(t, 9.4, 9.8))
        cs = w / GW
        g.rect(x + PX0 * cs - 3, y + PY0 * cs - 3, 5 * cs + 6, 5 * cs + 6, stroke="fg", sw=4, a=mk)
        g.line(x + (PX0 + 5) * cs + 3, y + PY0 * cs - 3, PXX, PYY, "fg", 2, mk * 0.6)
        g.line(x + (PX0 + 5) * cs + 3, y + (PY0 + 5) * cs + 3, PXX, PYY + 5 * PC, "fg", 2, mk * 0.6)
        g.text("raw mosaic", x + w / 2, 945, 34, "dim", a=1 - ramp(t, 9.6, 10.2))
        g.text("after demosaicing", x + w / 2, 945, 34, "dim", a=ramp(t, 11.6, 12.2))
    patch(g, t, a)
