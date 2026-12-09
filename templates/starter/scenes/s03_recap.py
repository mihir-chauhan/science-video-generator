"""0:17-0:22  The takeaway, with the formula as a tag."""
from scivid.core import *
from . import vocab as V

CHIP = False


def draw(g, t):
    a = ramp(t, 0.2, 0.9)
    g.text("Length sets the beat", 960, 470, 96, "fg", a=a, kind="b")
    g.text("T = 2π √(L / g)", 960, 620, 64, "dim", a=ramp(t, 1.2, 1.9))
    V.lower_third(g, "Small-angle approximation", "good to about 1% below 20° of swing", t, 1.8, 4.8)
