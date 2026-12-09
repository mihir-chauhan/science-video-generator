"""0:36-0:54  Three surprises. Light is still drawn as a wave here: photons come later."""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import rig
import physics as P

S0 = 36.0
M = rig.MAIN


def meters(g, ta, a):
    """Electrons per second and speed of each electron (from the simulation's own rule)."""
    te = ta - M.Tt
    emitting = M.is_on(te) and M.emits(M.nm(te))
    # the readouts follow the electrons on screen: they drop to zero only once the last ones have left
    emitting = emitting or (M.is_on(te - 0.8) and M.emits(M.nm(te - 0.8)))
    rate = M.bright(te) if emitting else 0.0
    k = P.kmax_eV(M.nm(te))
    if k <= 0:
        k = P.kmax_eV(M.nm(te - 0.8))
    vmax = math.sqrt(P.kmax_eV(P.NM_UV))
    sp = math.sqrt(k) / vmax if emitting and k > 0 else 0.0
    hbar(g, RC_X, 760, 560, rate, "electrons per second", a, c="electron")
    hbar(g, RC_X, 880, 560, sp, "speed of each electron", a, c="electron", vtext=("" if emitting else "none"))


def rig_layer(g, ta, ctrl_a=1.0):
    M.draw_beam(g, ta)
    M.draw_plate(g)
    M.draw_lamp(g, ta)
    M.draw_electrons(g, ta)
    if ctrl_a > 0.003:
        controls(g, M, ta, ctrl_a)


def surprise_list(g, t, a=1.0):
    """t is local to s03."""
    with g.fade(a):
        g.text("Three surprises", RC_X, 235, 50, "fg", a=ramp(t, 0.3, 0.9), align="l", kind="b")
        cur = 1 if t < 7.3 else (2 if t < 12.0 else 3)
        numbered(g, 1, "Instant", "even in dim light", RC_X, 345, ramp(t, 3.0, 3.6), 1.0 if cur == 1 else 0.0)
        numbered(g, 2, "More, not faster", "brighter light, same speed", RC_X, 475, ramp(t, 7.5, 8.1), 1.0 if cur == 2 else 0.0)
        numbered(g, 3, "Color matters", "bright red still frees none", RC_X, 605, ramp(t, 12.2, 12.8), 1.0 if cur == 3 else 0.0)


def draw(g, t):
    ta = t + S0
    rig_layer(g, ta, ramp(t, 0.3, 1.0))
    surprise_list(g, t)
    # 1: stopwatch that never leaves zero
    a1 = span(t, 3.2, 7.3, 0.4, 0.4)
    if a1 > 0.003:
        arr = rig.T_ON_1 + M.Tt
        kit.stopwatch(g, 1085, 600, 62, 0.0, a1)
        g.text("delay", 1085, 705, 30, "dim", a=a1)
        g.text("0.00 s", 1085, 750, 40, "fg", a=a1 * ramp(ta, arr - 0.05, arr + 0.2), kind="b")
        fl = span(ta, arr - 0.02, arr + 0.7, 0.05, 0.6)
        g.circle(M.target[0], M.plate[1], 20 + 60 * ramp(ta, arr, arr + 0.7, ease_out), stroke="fg", sw=4, a=fl * a1)
    # 2 and 3: meters
    meters(g, ta, ramp(t, 7.3, 8.0))
    # 3: verdict near the plate while the light is red
    te = ta - M.Tt
    red = ramp(ta, 53.0, 53.5)
    if red > 0.003:
        g.cross(770, 690, 54, "bad", red, 9, grow=ramp(ta, 53.0, 53.5))
        g.text("no electrons", 770, 780, 40, "fg", a=red, kind="b")
