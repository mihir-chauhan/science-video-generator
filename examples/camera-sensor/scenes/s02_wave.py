"""0:25-0:36  Light as a wave; colour = wavelength (to scale); then onto the metal plate."""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import rig
import physics as P

S0 = 25.0
PXNM = 0.5     # px per nm for the three comparison waves (650 -> 325 px, 550 -> 275 px, 450 -> 225 px)
ROWS = [(650, 370, "red"), (550, 560, "green"), (450, 750, "blue")]
X0, X1 = 330, 1640


def draw(g, t):
    ta = t + S0
    heading(g, "Light is a wave", t, 0.25, 3.3)
    heading(g, "Color = wavelength", t, 3.5, 7.9)
    heading(g, "Shine light on metal, electrons pop out", t, 8.2, 10.9, y=150, size=50)

    # one neutral wave, drawn on from the left
    k_split = ramp(t, 3.3, 4.4)
    a_w = (1 - ramp(t, 3.3, 4.0)) * ramp(t, 0.1, 0.5)
    v = 380.0
    if a_w > 0.003:
        kit.wave(g, X0, X1, 560, 550, PXNM, 80, phase=2 * math.pi * v * t / (550 * PXNM), a=a_w, w=5, c="fg",
                 x_end=X0 + 1500 * ramp(t, 0.2, 1.8, ease_out))
    # three colours, wavelengths to scale
    out = 1 - ramp(t, 7.6, 8.2)
    for i, (nm, y, name) in enumerate(ROWS):
        a = ramp(t, 3.3, 4.2) * out
        if a <= 0.003:
            continue
        yy = lerp(560, y, k_split)
        lam = nm * PXNM
        em = 1.0
        if nm == 650:
            em = 1 + 0.5 * span(t, 5.7, 6.7, 0.25, 0.3)
        if nm == 450:
            em = 1 + 0.5 * span(t, 6.6, 7.6, 0.25, 0.3)
        kit.wave(g, X0, X1, yy, nm, PXNM, 58, phase=2 * math.pi * v * t / lam, a=a, w=5 * (0.8 + 0.2 * em))
        la = ramp(t, 4.3 + 0.15 * i, 5.0 + 0.15 * i) * out
        c = kit.photon_color(nm)
        g.text(name, X0 - 40, yy + 12, 40, c, a=la, align="r", kind="b")
        # one wavelength, measured
        bx = 470
        by = yy + 88
        kit.brace_h(g, bx, bx + lam * ramp(t, 4.4 + 0.15 * i, 5.1 + 0.15 * i), by, c, la, w=3 + 1.5 * (em - 1) * 2)
        g.text(f"{nm} nm", bx + lam + 24, by + 13, 38 * (1 + 0.12 * (em - 1) * 2), c, a=la, align="l", kind="b")

    # the experiment
    a_r = ramp(t, 7.9, 8.6)
    if a_r > 0.003:
        with g.fade(a_r):
            rig.MAIN.draw_beam(g, ta)
            rig.MAIN.draw_plate(g)
            rig.MAIN.draw_lamp(g, ta)
            rig.MAIN.draw_electrons(g, ta)
