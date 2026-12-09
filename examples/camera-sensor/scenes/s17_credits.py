"""4:20-4:35  Rolling credits: team, the two cited papers, every source from the research documents."""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import s16_conclusion as s16
import sources as SRC

S0 = 260.0
CHIP = False
DUR = 15.0


def layout(g):
    """-> list of (y, draw_fn) and total height. y measured from the top of the roll."""
    items = []
    y = 0

    def add(text, size, c="fg", kind="s", x=960, align="c", dy=None):
        nonlocal y
        items.append((y, text, size, c, kind, x, align))
        y += dy if dy is not None else size * 1.5

    add("How a camera sensor works", 76, kind="b", dy=96)
    add("COM 217 group video", 36, "dim", dy=110)
    for role, name in SRC.TEAM:
        items.append((y, role, 32, "dim", "s", 940, "r"))
        items.append((y, name, 36, "fg", "b", 980, "l"))
        y += 58
    y += 50
    add("Every frame was rendered from code written for this video.", 30, "dim", dy=44)
    add("No stock footage or online graphics.", 30, "dim", dy=120)
    add("Cited in the video", 40, kind="b", dy=64)
    for c in SRC.CITED:
        # wrap to two lines
        words = c.split(" ")
        line = ""
        lines = []
        for w in words:
            if g.measure(line + " " + w, 28) > 1500:
                lines.append(line); line = w
            else:
                line = (line + " " + w).strip()
        lines.append(line)
        for ln in lines:
            add(ln, 28, "fg", dy=40)
        y += 16
    y += 70
    add("Sources", 40, kind="b", dy=70)
    half = (len(SRC.SOURCES) + 1) // 2
    y0 = y
    for n, (short, full) in enumerate(SRC.SOURCES):
        col = n // half
        yy = y0 + (n % half) * 46
        items.append((yy, short, 27, "fg", "s", 60 + col * 920, "l"))
    y = y0 + half * 46 + 80
    add("Thanks for watching.", 36, "dim", dy=60)
    return items, y


_cache = {}


def draw(g, t):
    out = 1 - ramp(t, 0.0, 0.7)
    if out > 0.003:
        with g.fade(out):
            s16.draw(g, 17.0 + t)
    g.min_text = 0           # the source list is long; it is in SOURCES.md at full size
    if "L" not in _cache:
        _cache["L"] = layout(g)
    items, total = _cache["L"]
    # constant speed: the roll enters at the bottom at t=0.3 and its end reaches mid-screen at t=DUR
    speed = (total + H * 0.42) / (DUR - 0.3)
    top = H - (t - 0.3) * speed
    for (y, text, size, c, kind, x, align) in items:
        yy = top + y
        if -60 < yy < H + 60:
            edge = clamp(yy / 90) * clamp((H - yy + 40) / 90)
            g.text(text, x, yy, size, c, a=edge, align=align, kind=kind)
