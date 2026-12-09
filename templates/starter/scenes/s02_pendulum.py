"""0:05-0:17  Release both; count swings; then make one heavier and show nothing changes."""
from scivid.core import *
from . import vocab as V

T_GO = 0.4            # release
T_HEAVY = 5.6         # the long pendulum's weight grows


def draw(g, t):
    u = t - T_GO
    V.heading(g, "4× the length, 2× the time per swing", t, 1.0, 5.0, y=170)
    V.heading(g, "Heavier weight, same timing", t, 5.4, 11.6, y=170)
    heavy = ramp(t, T_HEAVY, T_HEAVY + 0.8)
    for x, L, c, bob in ((700, 0.25, "short", 26), (1220, 1.0, "long", lerp(26, 44, heavy))):
        V.pendulum(g, x, 330, L, V.angle(L, u), c, bob=bob)
        la = ramp(t, 0.8, 1.4)
        g.text(f"{L:g} m", x, 300, 40, c, a=la, kind="b")
        g.text(str(V.swings(L, u)), x, 960, 96, c, a=la, kind="b")
        g.text("swings", x, 1010, 36, "dim", a=la)
    g.label("mass ×5", 1400, 560, 40, "fg", a=span(t, T_HEAVY + 0.4, 11.6))
