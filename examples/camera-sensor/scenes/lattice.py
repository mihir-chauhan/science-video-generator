"""Flat (2D) silicon lattice: every atom has four bonds, every bond is two shared electrons.

Real silicon is a 3D diamond lattice; flattening it keeps the one fact that matters here
(four bonds per atom) visible for every atom at once.
"""
import math
from scivid.core import *
from . import vocab as kit


class Lat:
    def __init__(self, x0, y0, pitch, cols, rows, r=None, labels=True):
        self.x0, self.y0, self.p, self.cols, self.rows = x0, y0, pitch, cols, rows
        self.r = r if r is not None else pitch * 0.175
        self.labels = labels
        self.offset = None          # optional fn(i, j) -> (dx, dy, alpha)

    def pos(self, i, j):
        x, y = self.x0 + self.p * i, self.y0 + self.p * j
        if self.offset:
            dx, dy, _ = self.offset(i, j)
            x, y = x + dx, y + dy
        return x, y

    def alpha(self, i, j):
        return self.offset(i, j)[2] if self.offset else 1.0

    def bonds(self):
        for j in range(self.rows):
            for i in range(self.cols):
                if i + 1 < self.cols:
                    yield ((i, j), (i + 1, j))
                if j + 1 < self.rows:
                    yield ((i, j), (i, j + 1))

    def slot(self, bond, k):
        """Position of shared electron k (0 or 1) on a bond."""
        (x0, y0), (x1, y1) = self.pos(*bond[0]), self.pos(*bond[1])
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        d = math.hypot(x1 - x0, y1 - y0) or 1
        px, py = -(y1 - y0) / d, (x1 - x0) / d
        o = self.p * 0.088 * (1 if k else -1)
        return mx + px * o, my + py * o

    def bond_alpha(self, bond):
        (x0, y0), (x1, y1) = self.pos(*bond[0]), self.pos(*bond[1])
        stretch = abs(math.hypot(x1 - x0, y1 - y0) - self.p) / self.p
        return min(self.alpha(*bond[0]), self.alpha(*bond[1])) * clamp(1 - stretch * 4)

    def draw(self, g, a=1.0, dop=None, missing=(), hi=None, bond_hi=None, stubs=True, dot_r=None, bonds=True):
        dop = dop or {}
        hi = hi or {}
        bond_hi = bond_hi or {}
        dr = dot_r if dot_r is not None else max(4.0, self.p * 0.042)
        if stubs:
            for j in range(self.rows):
                for i in range(self.cols):
                    al = a * self.alpha(i, j) * 0.5
                    x, y = self.pos(i, j)
                    L = self.p * 0.5
                    for (di, dj) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ni, nj = i + di, j + dj
                        outside = not (0 <= ni < self.cols and 0 <= nj < self.rows)
                        gap = (not outside) and self.bond_alpha(((min(i, ni), min(j, nj)), (max(i, ni), max(j, nj)))) < 0.02
                        if outside or gap:
                            g.line(x + di * self.r, y + dj * self.r, x + di * L, y + dj * L, "si_edge", 3, al * 0.55, dash=[5, 7], cap="butt")
        if bonds:
            for b in self.bonds():
                al = a * self.bond_alpha(b)
                if al <= 0.003:
                    continue
                (x0, y0), (x1, y1) = self.pos(*b[0]), self.pos(*b[1])
                h = bond_hi.get(b, 0.0)
                g.line(x0, y0, x1, y1, mix("si_edge", "fg", h), 3 + 3 * h, al * (0.45 + 0.55 * h), cap="butt")
                for k in (0, 1):
                    if (b, k) in missing:
                        continue
                    sx, sy = self.slot(b, k)
                    kit.electron(g, sx, sy, dr * (1 + 0.35 * h), al * (1 + 0.5 * h), bound=True)
        for j in range(self.rows):
            for i in range(self.cols):
                al = a * self.alpha(i, j)
                if al <= 0.003:
                    continue
                x, y = self.pos(i, j)
                d = dop.get((i, j))
                k = d[2] if d and len(d) > 2 else 1.0          # 0..1 morph from Si to dopant
                if d is None or k < 1.0:
                    kit.si_atom(g, x, y, self.r, al * (1 - (k if d else 0)), hi.get((i, j), 0.0), self.labels)
                if d is not None and k > 0:
                    kit.ion(g, x, y, d[0], self.r, al * k, d[1], self.labels)


def wander(seed, t, cx, cy, rx, ry, speed=1.0):
    """Smooth, deterministic meander around (cx, cy)."""
    r = rnd(seed)
    f = r.uniform(0.25, 0.8, 6) * speed
    ph = r.uniform(0, 2 * math.pi, 6)
    x = cx + rx * (0.6 * math.sin(f[0] * t + ph[0]) + 0.3 * math.sin(f[1] * 1.7 * t + ph[1]) + 0.1 * math.sin(f[2] * 3.1 * t + ph[2]))
    y = cy + ry * (0.6 * math.sin(f[3] * t + ph[3]) + 0.3 * math.sin(f[4] * 1.7 * t + ph[4]) + 0.1 * math.sin(f[5] * 3.1 * t + ph[5]))
    return x, y


def flash(g, x, y, t, t0, c="fg", r=70, dur=0.55):
    k = (t - t0) / dur
    if 0 <= k <= 1:
        g.circle(x, y, 8 + r * ease_out(k), stroke=c, sw=5 * (1 - k) + 1, a=(1 - k))
        g.glow(x, y, r * 1.2, c, 0.5 * (1 - k))
