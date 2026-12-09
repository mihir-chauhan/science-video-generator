"""This video's visual vocabulary: one drawing function per kind of thing, used by every scene,
so a thing looks the same wherever it appears. Colours carry meaning and never change role."""
import math
from scivid.core import *
from scivid.kit import *

PAL.update(short="#ffd84d", long="#39c5bb", rod="#77839a")

G_ACC = 9.81            # m/s^2
PX_PER_M = 430.0
THETA0 = math.radians(14)


def period(length_m):
    """Small-angle period of a pendulum, T = 2*pi*sqrt(L/g)."""
    return 2 * math.pi * math.sqrt(length_m / G_ACC)


def angle(length_m, t):
    """Angle at time t after release from THETA0 (t <= 0: held at THETA0)."""
    return THETA0 * math.cos(2 * math.pi * max(t, 0.0) / period(length_m))


def swings(length_m, t):
    return int(max(t, 0.0) / period(length_m))


def pendulum(g, x, y, length_m, theta, colour, bob=26, a=1.0):
    """Pivot at (x, y); returns the bob position."""
    L = length_m * PX_PER_M
    bx, by = x + L * math.sin(theta), y + L * math.cos(theta)
    g.line(x - 70, y, x + 70, y, "rod", 6, a)
    g.line(x, y, bx, by, "rod", 4, a)
    g.glow(bx, by, bob * 2.6, colour, 0.25 * a)
    g.circle(bx, by, bob, fill=colour, a=a)
    return bx, by
