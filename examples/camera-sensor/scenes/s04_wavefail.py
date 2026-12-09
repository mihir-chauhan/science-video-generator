"""0:54-1:03.5  Why the prediction fails: its predictions next to what the experiment shows."""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import rig, s03_surprises as s03
import physics as P

S0 = 54.0
M = rig.MAIN


def row(g, y, claim, result, t, t_in, t_x):
    a = ramp(t, t_in, t_in + 0.5)
    if a <= 0.003:
        return
    g.text("prediction", RC_X, y, 28, "dim", a=a, align="l")
    w = g.text(claim, RC_X, y + 48, 42, mix("fg", "dim", ramp(t, t_x, t_x + 0.4) * 0.6), a=a, align="l", kind="b")
    g.line(RC_X - 6, y + 34, RC_X - 6 + (w + 12) * ramp(t, t_x, t_x + 0.45), y + 34, "bad", 5, a)
    b = ramp(t, t_x + 0.25, t_x + 0.7)
    g.text("experiment", RC_X, y + 106, 28, "dim", a=b, align="l")
    g.text(result, RC_X, y + 154, 42, "fg", a=b, align="l", kind="b")


def draw(g, t):
    ta = t + S0
    s03.rig_layer(g, ta)
    # the list of surprises hands over to the comparison
    s03.surprise_list(g, 99.0, 1 - ramp(t, 1.7, 2.2))
    s03.meters(g, ta, 1 - ramp(t, 1.7, 2.2))
    red = 1 - ramp(ta, 60.0, 60.3)
    if red > 0.003:
        g.cross(770, 690, 54, "bad", red, 9)
        g.text("no electrons", 770, 780, 40, "fg", a=red, kind="b")
    g.text("What a wave predicts", RC_X, 235, 46, "fg", a=ramp(t, 2.2, 2.8), align="l", kind="b")
    # bigger wave = more energy
    am = span(t, 2.0, 6.3, 0.4, 0.4)
    if am > 0.003:
        b = M.bright(ta)
        x, y, h = 1085, 420, 300
        g.rect(x - 14, y, 28, h, fill="line", r=14, a=am)
        g.rect(x - 14, y + h * (1 - b), 28, h * b, fill=kit.photon_color(650), r=14, a=am)
        g.text("wave", x, y + h + 44, 30, "dim", a=am)
        g.text("energy", x, y + h + 80, 30, "dim", a=am)
    row(g, 330, "bright red light works", "no electrons", t, 4.4, 5.6)
    row(g, 590, "dim light needs time", "instant", t, 6.2, 7.9)
    # dim blue switched on again: instant
    arr = rig.T_ON_2 + M.Tt
    a1 = ramp(ta, 60.6, 61.0)
    if a1 > 0.003:
        kit.stopwatch(g, 1085, 600, 62, 0.0, a1)
        g.text("delay", 1085, 705, 30, "dim", a=a1)
        g.text("0.00 s", 1085, 750, 40, "fg", a=a1 * ramp(ta, arr - 0.05, arr + 0.2), kind="b")
