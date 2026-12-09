# The hybrid style: 3D shots with 2D labels

For chosen time ranges the engine shows pre-rendered frames instead of the 2D drawing, cross-fading at
the edges, and draws a 2D overlay on top so labels and headings keep the same typography and wording
as the rest of the video. Outside those ranges it is the motion style.

Use it when depth or scale is the idea itself. In the example, one continuous camera move goes from a
phone to the sensor chip, into one pixel and down to the silicon lattice, which is something a flat
diagram cannot show. Diagrams, graphs and circuits read better flat; leave them alone.

## The contract

In `timeline.py`:

```python
HYBRID = dict(
    frames="out/3d",                  # folder of frames, relative to the project
    overlay="scenes.c_overlay",       # module with draw(g, t_abs, info); optional
    ranges=[(15.5, 16.1, 20.7, 21.2)],  # fade-in start, fade-in end, fade-out start, fade-out end
)
```

The 3D renderer (Blender, or anything else) writes, for every frame in every range:

- `f%06d.png`, 1920×1080, where the number is `round(t * 60)`
- `f%06d.json` beside it: `{"anchors": {"name": [x, y], ...}, "vals": {"count": 8, ...}}`

Anchors are named 3D points projected to pixel coordinates. The overlay pins labels to them, so a label
follows its object as the camera moves. `vals` carries any numbers the overlay should print (a counter).
Render a little past each range on both sides so the cross-fades have frames.

The overlay module:

```python
def draw(g, t, info):                  # t is absolute video time
    an = info.get("anchors", {})
    if "atom" in an:
        x, y = an["atom"]
        g.label("silicon atom", x, y + 60, 36, "fg", a=span(t, 91.0, 95.0))

def chapter(t, s):                     # optional: chapter tag while a 3D shot crosses a scene boundary
    return s[4], s[5]
```

## Writing the 3D side

`examples/camera-sensor/blender/c3d.py` is a full working script (Blender 5, EEVEE, headless). What to
copy from it:

- **Frames are a pure function of time**, the same rule as 2D: an `update(t)` that places everything,
  then render. That makes it restartable and lets several Blender processes share the work
  (`range t0 t1 outdir k n` renders frames where `frame % n == k` and skips files that exist).
- **Same vocabulary.** Reuse the 2D palette and shapes for the same things, and import the same facts
  module so numbers agree.
- **Project anchors with `world_to_camera_view`** after `view_layer.update()`.
- **A long zoom is done by scaling the world about the point of interest**, level by level, so the
  camera never cuts and floating-point range is not a problem.
- **Costs.** Dithered transparency is fast, blended transparency on many objects is very slow. Frames
  where two scales are on screen at once are several times heavier; lower the samples there, they move
  fast. Two Blender workers fit in 16 GB. Do not run the 2D video render at the same time.

## Verifying

Label positions come from anchors, so they can be wrong in ways 2D labels cannot: off screen, on top of
each other, or over the object they name. Render contact sheets for the hybrid ranges and look at every
one before rendering the video, and have the accuracy reviewer check the 3D shots separately. The 3D
scene is a second implementation of the same facts and can disagree with the 2D one.
