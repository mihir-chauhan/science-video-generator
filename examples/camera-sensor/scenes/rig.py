"""The photoelectric experiment: lamp, beam, metal plate, electrons.

One simulation runs on absolute time across scenes s02-s05, so cuts between those scenes are
seamless. Physics rules enforced here (not drawn by hand):
  * an electron leaves only if hf > phi (sodium, 2.46 eV)  -> threshold 504 nm
  * it leaves at the instant its photon arrives (no build-up)
  * its speed depends only on the photon energy: v ~ sqrt(hf - phi)
  * brightness only changes how many photons per second are sent
"""
import math
import numpy as np
from scivid.core import *
from . import vocab as kit
import physics as P

V_LIGHT = 700.0      # px/s, screen speed of light in this diagram
RATE_MAX = 9.0      # photons per second at brightness 1
V_E_PER_SQRT_EV = 420.0 / math.sqrt(P.kmax_eV(450))   # electron screen speed: 420 px/s for blue on sodium
E_LIFE_PX = 470.0


def pw(points):
    """Piecewise-linear function of time from [(t, v), ...]."""
    ts = [p[0] for p in points]
    vs = [p[1] for p in points]

    def f(t):
        return float(np.interp(t, ts, vs))
    return f


class Rig:
    def __init__(self, lamp, target, plate, t0, t1, nm, bright, on_spans, seed=7, forced=()):
        self.lamp, self.target, self.plate = lamp, target, plate
        self.nm, self.bright, self.on_spans = nm, bright, on_spans
        dx, dy = target[0] - lamp[0], target[1] - lamp[1]
        self.D = math.hypot(dx, dy)
        self.ang = math.degrees(math.atan2(dy, dx))
        self.ux, self.uy = dx / self.D, dy / self.D
        self.Tt = self.D / V_LIGHT
        r = rnd(seed)
        # candidate emission times, thinned by brightness (inhomogeneous Poisson)
        n = int((t1 - t0) * RATE_MAX * 1.6) + 20
        te = t0 + np.cumsum(r.exponential(1 / RATE_MAX, n))
        u = r.random(n)
        lat = r.uniform(-1, 1, n)
        dirs = r.uniform(8, 58, n)
        ev = []
        for i in range(n):
            if te[i] > t1:
                break
            if self.is_on(te[i]) and u[i] < self.bright(te[i]):
                ev.append((float(te[i]), float(lat[i]), float(dirs[i])))
        for k, tf in enumerate(forced):   # first photon exactly at switch-on
            ev.append((tf, 0.1 * (-1) ** k, 30.0))
        ev.sort()
        self.events = ev
        # carrier phase table so the wave stays continuous while the colour changes
        self._pt = np.arange(t0 - 5, t1 + 5, 0.01)
        inv = np.array([1.0 / (self.nm(x) * self.pxnm()) for x in self._pt])
        self._ph = np.cumsum(inv) * 0.01 * V_LIGHT * 2 * math.pi

    @staticmethod
    def pxnm():
        return 0.22      # beam wave: px per nm (to scale between colours)

    def is_on(self, t):
        return any(a <= t < b for a, b in self.on_spans)

    def phase(self, te):
        return float(np.interp(te, self._pt, self._ph))

    def emits(self, nm):
        return P.kmax_eV(nm) > 0

    # ------------------------------------------------------------------ drawing
    def draw_plate(self, g, a=1.0, label="sodium plate"):
        x, y, w, h = self.plate
        kit.metal_plate(g, x, y, w, h, a, label)

    def draw_lamp(self, g, t, a=1.0):
        on = 1.0 if self.is_on(t) else 0.0
        kit.lamp(g, self.lamp[0], self.lamp[1], self.ang, self.nm(t), a, on * (0.35 + 0.65 * self.bright(t)))

    def draw_beam(self, g, t, wave_a=1.0, packet_a=0.0, token=0.0, a=1.0, band=True):
        lx, ly = self.lamp
        px, py, pw_, ph = self.plate
        g.c.save()
        g.c.clipRect(skia_rect(0, 0, W, py), True)
        # --- continuous wave, sampled by emission time so switch-ons travel as a front
        step = 4.0
        n = int(self.D / step) + 14
        seg = []
        cur = None
        for i in range(n + 1):
            s = i * step
            te = t - s / V_LIGHT
            if not self.is_on(te):
                if cur:
                    seg.append(cur)
                    cur = None
                continue
            b = self.bright(te)
            nm = self.nm(te)
            amp = 34.0 * math.sqrt(max(b, 0.0))
            y = amp * math.sin(self.phase(te))
            key = round(nm / 10)
            if cur is None or cur[0] != key:
                if cur:
                    cur[2].append((s, y))
                    seg.append(cur)
                cur = [key, nm, [(s, y)], b]
            else:
                cur[2].append((s, y))
        if cur:
            seg.append(cur)
        with g.at(lx, ly, rot=self.ang):
            for key, nm, pts, b in seg:
                c = kit.photon_color(nm)
                if band and len(pts) > 1:
                    x0, x1 = pts[0][0], pts[-1][0]
                    g.rect(x0, -62, x1 - x0, 124, fill=c, a=a * (0.035 + 0.075 * b) * max(wave_a, packet_a * 0.6))
                if wave_a > 0.003:
                    g.poly(pts, stroke=c, sw=4.5, a=a * wave_a)
        # --- photons
        if packet_a > 0.003:
            for te, lat, _ in self.events:
                s = (t - te) * V_LIGHT
                if s < -10 or s > self.D + 400:
                    continue
                nm = self.nm(te)
                if s <= self.D:
                    x = lx + self.ux * s - self.uy * lat * 58
                    y = ly + self.uy * s + self.ux * lat * 58
                    k = clamp(s / 60) * clamp((self.D - s) / 26 + 0.25)
                    kit.photon(g, x, y, nm, self.ang, a * packet_a * k, token=token, phase=-s * 0.05)
                elif not self.emits(nm):
                    # below threshold: the photon is turned away (reflected), no electron
                    s2 = s - self.D
                    hx = lx + self.ux * self.D - self.uy * lat * 58
                    hy = ly + self.uy * self.D + self.ux * lat * 58
                    x = hx + self.ux * s2
                    y = hy - self.uy * s2
                    kit.photon(g, x, y, nm, -self.ang, a * packet_a * clamp(1 - s2 / 330), token=token)
        g.c.restore()

    def electrons(self, t):
        """Positions of electrons in flight at time t: list of (x, y, alpha)."""
        out = []
        lx, ly = self.lamp
        for te, lat, d in self.events:
            ta = te + self.Tt
            if ta > t:
                break
            nm = self.nm(te)
            k = P.kmax_eV(nm)
            if k <= 0:
                continue
            v = V_E_PER_SQRT_EV * math.sqrt(k)
            dist = (t - ta) * v
            if dist > E_LIFE_PX:
                continue
            hx = self.target[0] - self.uy * lat * 46 / max(0.3, self.uy)
            hy = self.plate[1]
            an = math.radians(d)
            x = hx + math.sin(an) * dist
            y = hy - math.cos(an) * dist
            out.append((x, y, clamp(dist / 14) * clamp((E_LIFE_PX - dist) / 150)))
        return out

    def draw_electrons(self, g, t, a=1.0, r=11):
        for x, y, al in self.electrons(t):
            kit.electron(g, x, y, r, a * al)

    def rate(self, t, win=1.0):
        """Electrons leaving per second, averaged over the last `win` seconds."""
        n = 0
        for te, lat, d in self.events:
            ta = te + self.Tt
            if t - win < ta <= t and self.emits(self.nm(te)):
                n += 1
        return n / win

    def arrival_after(self, t_on):
        return t_on + self.Tt


def skia_rect(x, y, w, h):
    import skia
    return skia.Rect.MakeXYWH(x, y, w, h)


# ------------------------------------------------------------------ main experiment, absolute time
LAMP = (250, 290)
TARGET = (560, 830)
PLATE = (200, 830, 760, 74)

_nm = pw([(0, 450), (51.2, 450), (51.21, 650), (60.2, 650), (60.21, 450), (85.2, 450), (85.21, 650), (87.3, 650), (87.31, 450), (400, 450)])
_br = pw([(0, 0.5), (37.4, 0.5), (37.41, 0.15), (44.0, 0.15), (46.0, 1.0), (55.0, 1.0), (55.7, 0.25), (56.3, 0.25), (58.3, 1.0),
          (60.2, 1.0), (60.21, 0.15), (63.6, 0.15), (64.6, 0.5), (85.2, 0.5), (85.21, 1.0), (400, 1.0)])
_on = [(33.2, 37.4), (39.6, 60.2), (61.0, 400.0)]

MAIN = Rig(LAMP, TARGET, PLATE, 33.0, 100.0, _nm, _br, _on, seed=11, forced=(39.6, 61.0, 33.2))
T_ON_1 = 39.6
T_ON_2 = 61.0
