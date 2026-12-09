"""This video's visual vocabulary. Every scene draws electrons, holes, ions and photons through
these functions, so the colour and shape code is identical everywhere.

  electron  = yellow dot (bright when free, small and dim when sitting in a bond)
  hole      = pink hollow ring
  donor ion = teal square with +   (fixed)      acceptor ion = orange square with -  (fixed)
  photon    = short wave packet, coloured by its wavelength; packet size never changes

The generic widgets (chapter tag, lower third, slider, stopwatch) come from scivid.kit.
"""
import math
import skia
from scivid.core import *
from scivid.kit import *
import physics as P

PAL.update(
    electron="#ffd84d",      # every electron, free or bound, whatever freed it
    hole="#ff6ec7",          # holes: hollow rings
    donor="#39c5bb",         # fixed donor ion (phosphorus, +): squares
    acceptor="#ff9e4a",      # fixed acceptor ion (boron, -): squares
    si="#3a4352", si_edge="#77839a",
    metal="#8d99ab", metal_dk="#4a5363",
)

PX_PER_NM = 0.07          # photon packets: carrier wavelength on screen (to scale between colours)
PACKET_SIGMA = 34.0        # px, same envelope for every photon
PACKET_AMP = 15.0


def photon_color(nm):
    return P.wavelength_rgb(nm)


def photon(g, x, y, nm, ang=90.0, a=1.0, s=1.0, phase=0.0, token=0.0, glow=True, squash=1.0):
    """Wave packet centred at (x, y) travelling along `ang` degrees (90 = down the screen).
    token in 0..1 draws the coin outline of the arcade-token analogy around it."""
    if a * g.A <= 0.003:
        return
    c = photon_color(nm)
    lam = nm * PX_PER_NM * s
    sig = PACKET_SIGMA * s * squash
    amp = PACKET_AMP * s
    n = 56
    L = 2.6 * sig
    pts = []
    for i in range(n + 1):
        u = -L + 2 * L * i / n
        env = math.exp(-0.5 * (u / sig) ** 2)
        pts.append((u, amp * env * math.sin(2 * math.pi * u / lam + phase)))
    if token > 0:
        r = sig * 1.5
        g.circle(x, y, r, fill="bg", a=a * token * 0.55)
        g.circle(x, y, r, stroke=c, sw=4, a=a * token)
        g.circle(x, y, r - 8, stroke=c, sw=1.5, a=a * token * 0.6)
    with g.at(x, y, rot=ang):
        if glow:
            g.glow(0, 0, sig * 2.3, c, 0.20 * a)
        if g.rich:
            g.poly(pts, stroke=c, sw=9 * s, a=a * 0.25)
        g.poly(pts, stroke=c, sw=4.5 * s, a=a)


def wave(g, x0, x1, y, nm, px_per_nm, amp, phase=0.0, a=1.0, w=4.5, c=None, x_end=None, ang=0.0, glow=False):
    """Continuous sine from x0 to x1 (classical wave picture). x_end clips a moving wavefront."""
    if a * g.A <= 0.003:
        return
    c = c if c is not None else photon_color(nm)
    lam = nm * px_per_nm
    xe = x1 if x_end is None else min(x1, x_end)
    if xe <= x0:
        return
    n = max(8, int((xe - x0) / 5))
    pts = [(x0 + (xe - x0) * i / n, y + amp * math.sin(2 * math.pi * (x0 + (xe - x0) * i / n) / lam - phase)) for i in range(n + 1)]
    if glow:
        g.poly(pts, stroke=c, sw=w * 3.2, a=a * 0.12)
    g.poly(pts, stroke=c, sw=w, a=a)


def electron(g, x, y, r=11, a=1.0, bound=False, sign=False, glow=True):
    if a * g.A <= 0.003:
        return
    if bound:
        g.circle(x, y, r, fill="electron", a=a * 0.62)
        return
    if glow:
        g.glow(x, y, r * 3.4, "electron", 0.42 * a)
    g.circle(x, y, r, fill="electron", a=a)
    if g.rich:
        g.circle(x - r * 0.3, y - r * 0.3, r * 0.35, fill="#fff6c8", a=a * 0.9)
    if sign:
        g.line(x - r * 0.45, y, x + r * 0.45, y, "bg", max(2.0, r * 0.22), a)


def hole(g, x, y, r=11, a=1.0, sign=False):
    if a * g.A <= 0.003:
        return
    g.glow(x, y, r * 3.0, "hole", 0.22 * a)
    g.circle(x, y, r, fill="bg", a=a * 0.9)
    g.circle(x, y, r, stroke="hole", sw=max(2.5, r * 0.3), a=a)
    if sign:
        k = r * 0.42
        g.line(x - k, y, x + k, y, "hole", max(2.0, r * 0.2), a)
        g.line(x, y - k, x, y + k, "hole", max(2.0, r * 0.2), a)


def si_atom(g, x, y, r=26, a=1.0, hi=0.0, label=True):
    g.circle(x, y, r, fill=mix("si", "si_edge", 0.35 * hi), a=a)
    g.circle(x, y, r, stroke=mix("si_edge", "fg", hi), sw=2.5 + 1.5 * hi, a=a)
    if label:
        g.text("Si", x, y + r * 0.30, r * 0.78, mix("dim", "fg", hi), a=a * 0.95, kind="b")


def ion(g, x, y, kind, r=26, a=1.0, charged=1.0, label=True):
    """Dopant atom on a lattice site. kind 'P' (donor) or 'B' (acceptor). charged 0..1 shows the sign."""
    c = "donor" if kind == "P" else "acceptor"
    s = r * 0.98
    g.rect(x - s, y - s, 2 * s, 2 * s, fill=mix("bg", c, 0.30), r=r * 0.32, a=a)
    g.rect(x - s, y - s, 2 * s, 2 * s, stroke=c, sw=3.5, r=r * 0.32, a=a)
    if label:
        g.text(kind, x - (r * 0.16 if charged > 0.02 else 0), y + r * 0.33, r * 0.95, "fg", a=a, kind="b")
        if charged > 0.02:
            g.text("+" if kind == "P" else "−", x + r * 0.50, y - r * 0.12, r * 0.80, c, a=a * charged, kind="b")
    else:
        k = r * 0.5
        g.line(x - k, y, x + k, y, c, r * 0.22, a * charged)
        if kind == "P":
            g.line(x, y - k, x, y + k, c, r * 0.22, a * charged)


def metal_plate(g, x, y, w, h, a=1.0, label=None):
    g.vgrad(x, y, w, h, mix("metal", "fg", 0.1), "metal_dk", a, a, r=6)
    g.rect(x, y, w, 5, fill="fg", a=0.35 * a, r=2)
    if label:
        g.text(label, x + w / 2, y + h * 0.5 + 12, 32, "bg", a=a * 0.9, kind="b")


def lamp(g, x, y, ang, nm, a=1.0, on=1.0, s=1.0):
    """Simple lamp housing pointing along ang (deg)."""
    with g.at(x, y, rot=ang, s=s):
        g.rect(-120, -46, 120, 92, fill="panel", stroke="si_edge", sw=3, r=14, a=a)
        g.rect(-8, -34, 16, 68, fill=mix("panel", photon_color(nm), on), r=5, a=a)
        if on > 0:
            g.glow(6, 0, 60, photon_color(nm), 0.35 * on * a)
