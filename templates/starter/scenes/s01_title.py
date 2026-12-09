"""0:00-0:05  The question, over two pendulums at rest."""
from scivid.core import *
from . import vocab as V

CHIP = False          # no chapter tag on this scene


def draw(g, t):
    # t is seconds from the start of this scene. Everything is a function of t: no state between frames.
    out = 1 - ramp(t, 4.5, 5.0)
    with g.fade(out):
        g.text("Which swings faster?", 960, 200, 92, "fg", kind="b", rev=ramp(t, 0.3, 1.6))
    # the pendulums stay on screen into the next scene, so they do not fade
    a = ramp(t, 1.2, 2.0)
    V.pendulum(g, 700, 330, 0.25, V.THETA0, "short", a=a)
    V.pendulum(g, 1220, 330, 1.0, V.THETA0, "long", a=a)
