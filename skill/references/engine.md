# The scivid engine

A 1920×1080, 60 fps canvas drawn with Skia. Coordinates are pixels, origin top-left. Times are seconds.

## Project layout

```
my-video/
  timeline.py          scenes, narration cues, optional settings   (required)
  beats.py             what is on screen for each cue, and why     (optional, feeds the beat sheet)
  physics.py           constants, formulas, numbers shown on screen
  scenes/
    __init__.py
    vocab.py           this video's drawing vocabulary and palette
    s01_title.py       one module per row of timeline.SCENES: scenes/<id>_<name>.py
  docs/                generated script, beat sheet, captions; design notes, audit
  out/<style>/         rendered stills, frames, sheets, clips, master and review video
```

`timeline.py`:

```python
TITLE, SLUG = "How a Camera Sensor Works", "camera-sensor"
TARGET = (240, 300)          # allowed total length in seconds
HANDLE = 3.0                 # seconds rendered before and after each scene clip
SCENES = [("s01", "hook", 0.0, 25.0, 0, ""),                  # id, name, start, end, chapter, chapter title
          ("s02", "wave", 25.0, 36.0, 1, "The puzzle")]
CUES = [(0.5, 4.5, "Quick quiz: what did Einstein win his Nobel Prize for?")]   # start, end, text
```

Scenes must be contiguous from 0. Chapter 0 with an empty title shows no chapter tag.

## A scene

```python
from scivid.core import *
from . import vocab as V

CHIP = True      # show the chapter tag (default True)
BLOOM = 1.0      # motion style only: scale the bloom for this scene

def draw(g, t):                      # t = seconds since this scene started
    V.heading(g, "One photon breaks one bond", t, 0.8, 6.0)
    a = span(t, 1.0, 6.0)            # visible from 1.0 to 6.0 with soft edges
    x = lerp(400, 900, ramp(t, 2.0, 3.5))
    g.circle(x, 540, 12, fill="electron", a=a)
```

`draw` is called with `t` outside `[0, duration]` when clip handles are rendered, so clamp what needs
clamping (the helpers below already do). Nothing may depend on a previous frame. For randomness use
`rnd(seed)` so every frame sees the same numbers. Cache anything expensive in a module-level dict.

## Timing helpers (`scivid.core`)

| | |
|---|---|
| `ramp(t, a, b, f=ease)` | 0 before `a`, 1 after `b`, eased between. The basic building block. |
| `span(t, a, b, fin=0.35, fout=0.35)` | 1 between `a` and `b`, fading in and out. Use as an alpha. |
| `ease`, `ease_in`, `ease_out`, `back_out`, `lin` | easing functions, usable as `f` in `ramp` |
| `lerp(a, b, k)`, `lerp2(p, q, k)`, `clamp(x)` | interpolation |
| `mix(c1, c2, k)` | blend two colours |

## Drawing (`g`)

Colours are palette keys (`"fg"`, `"dim"`, `"bg"`, `"panel"`, `"line"`, `"edge"`, `"bad"`, plus whatever
`vocab.py` adds), `"#rrggbb"`, or an `(r, g, b)` tuple. Every call takes `a=` for opacity.

| | |
|---|---|
| `g.rect(x, y, w, h, fill=, stroke=, sw=, r=)` | rectangle, `r` = corner radius |
| `g.circle(x, y, r, fill=, stroke=, sw=)` | |
| `g.line(x0, y0, x1, y1, c, w, a, dash=)` | |
| `g.arrow(x0, y0, x1, y1, c, w, a, head=, grow=)` | `grow` 0..1 draws it on |
| `g.poly(pts, fill=, stroke=, sw=, close=)` | polyline or polygon |
| `g.path(skia_path, ...)` | any Skia path |
| `g.glow(x, y, r, c, a)` | soft radial light |
| `g.vgrad(...)`, `g.hgrad(...)` | gradient rectangles |
| `g.image(img, x, y, w, h)` | a `skia.Image` (build from numpy with `np_to_image`) |
| `g.text(text, x, y, size, c, a=, align="c", kind="s", rev=1.0)` | `y` is the baseline. `kind`: `s` regular, `b` bold, `l` light, `m` mono. `rev` 0..1 writes the text on. |
| `g.label(text, x, y, size, c, ...)` | text on a dark pad, for labels over busy drawings |
| `g.measure(text, size)` | width in pixels |
| `g.check(...)`, `g.cross(...)` | tick and cross marks |

Rich text is a list of spans: `[I("E"), R(" = "), I("hf")]` for math italic and roman, `SUB("max")`,
`SUP("2")`, and `S("2.46 eV", "b", "electron")` for a styled, coloured run. Equations use Latin Modern
if TeX is installed and fall back to a serif otherwise.

Context managers:

```python
with g.fade(a): ...                      # multiply the opacity of everything inside
with g.at(x, y, s=1.0, rot=0.0): ...     # translate, scale, rotate
with g.zoom(cx, cy, s): ...              # scale about a point
with g.clip(x, y, w, h, r=0): ...
with g.layer(alpha=1.0, blur=0.0): ...   # group opacity or blur
```

`g.style` is `"flat"`, `"motion"` or `"hybrid"`; `g.rich` is true in the motion finish, for vocabulary
functions that want to add a highlight. `g.t_abs` is the absolute video time.

## Widgets (`scivid.kit`)

`heading`, `chapter_chip` (drawn for you), `lower_third` (citation strip), `slider`, `stopwatch`,
`brace_h`, `bucket_path`. `vocab.py` does `from scivid.kit import *` and adds the subject's own things.

## Styles

- **flat**: `draw` on the background colour.
- **motion**: `draw` goes onto a layer under a slowly drifting camera; backdrop tinted per chapter
  (`TINTS = {chapter: "#rrggbb"}` in the timeline), dust, shadow, bloom, vignette, grain.
  `CAMERA_STILL_FROM = seconds` settles the camera for credits.
- **hybrid**: see `hybrid-3d.md`.

## Output

`video` renders each scene as three segments (handle, body, handle), each piped into ffmpeg, then joins
them without re-encoding:

- `out/<style>/<slug>_<style>_master.mp4`: H.264, CRF 10. For the edit.
- `out/<style>/<slug>_<style>_review.mp4`: CRF 20. For sharing.
- `out/<style>/clips/<style>_<id>_<name>_handles<N>s.mp4`: the scene starts `HANDLE` seconds in.
- `out/<style>/sheets/`: contact sheets, 36 frames each, two per second, timecode and scene on each.
- `out/<style>/frames/`: first, middle and last frame of every scene.
