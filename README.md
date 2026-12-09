<div align="center">

# science-video-generator

**Explainer videos rendered entirely from code, with a workflow that keeps them accurate.**

A small Python animation engine (`scivid`), an agent skill that runs the whole production
from brief to verified video, and a complete 4½-minute example.

<img src="docs/img/hero.gif" width="800" alt="Photons drawn as arcade tokens hit a sodium plate; only the blue ones free electrons">

<sub>From the example video, <i>How a Camera Sensor Works</i>. Every frame is drawn by the code in this repo.</sub>

</div>

---

## What this is

Three things that work together:

| | |
|---|---|
| **`scivid/`** | A 2D animation engine on Skia. A scene is a function `draw(g, t)`; the engine turns a folder of scenes and a timeline into stills, contact sheets, per-scene clips and a finished 1080p60 video. About 1,300 lines. |
| **`skill/`** | A skill for coding agents: how to go from a brief and research notes to a script, beat sheet, scenes, an independent accuracy audit and deliverables. |
| **`examples/camera-sensor/`** | A full production made this way: 17 scenes, 638 words of narration, three visual styles, with its script, design notes and physics audit. |

No image or video generators, no stock footage, no downloaded graphics. If a frame is wrong you fix a
line of Python and re-render that scene.

## One timeline, three styles

The same scenes and the same timing, finished three ways. This is one frame, 2:11 into the example.

<table>
<tr>
<td width="33%"><img src="docs/img/style_flat.jpg" alt="flat style"></td>
<td width="33%"><img src="docs/img/style_motion.jpg" alt="motion style"></td>
<td width="33%"><img src="docs/img/style_hybrid.jpg" alt="hybrid style"></td>
</tr>
<tr>
<td valign="top"><b><code>flat</code></b><br>The drawing on a dark background, nothing else. The safe choice for a dim projector.</td>
<td valign="top"><b><code>motion</code></b><br>Lit backdrop tinted per chapter, slow camera drift with parallax, bloom, vignette, grain. No information added or removed.</td>
<td valign="top"><b><code>hybrid</code></b><br>Pre-rendered 3D shots (here, Blender) for chosen time ranges, with the 2D labels pinned to points in the 3D scene.</td>
</tr>
</table>

## Quick start

Needs Python 3, `ffmpeg` on the path, and macOS for the default fonts (see [Requirements](#requirements)).

```bash
git clone https://github.com/mihir-chauhan/science-video-generator.git
cd science-video-generator
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

.venv/bin/python -m scivid new my-video              # copy the starter project
.venv/bin/python -m scivid check -p my-video         # timing and speaking rate
.venv/bin/python -m scivid still motion 9 -p my-video    # one frame, about a second
.venv/bin/python -m scivid all motion -p my-video        # frames, contact sheets, video
```

The starter is a 22-second video about pendulums. It renders in about a minute:

<div align="center">
<img src="docs/img/starter.gif" width="560" alt="Two pendulums of different lengths swinging, with swing counters">
</div>

## A scene is a function of time

```python
# my-video/scenes/s02_pendulum.py (shortened)
from scivid.core import *
from . import vocab as V

def draw(g, t):                                   # t = seconds since this scene started
    V.heading(g, "4× the length, 2× the time per swing", t, 1.0, 5.0)
    for x, L, colour in ((700, 0.25, "short"), (1220, 1.0, "long")):
        V.pendulum(g, x, 330, L, V.angle(L, t - 0.4), colour)
        g.text(str(V.swings(L, t - 0.4)), x, 960, 96, colour, a=ramp(t, 0.8, 1.4), kind="b")
```

There is no scene graph and no state between frames. Given a time, the function paints that frame.
That one rule is what makes the rest cheap:

- any frame can be rendered alone, so checking a change takes a second
- scenes render in parallel, each piped straight into `ffmpeg`
- contact sheets and clip handles need no special support
- the timeline can be retimed without touching the drawing code

`timeline.py` is the single source of truth for scene boundaries and narration. The script, the beat
sheet and the `.srt` captions are generated from it, so they cannot drift from the video.

```python
SCENES = [("s01", "title",    0.0,  5.0, 0, ""),
          ("s02", "pendulum", 5.0, 17.0, 1, "The experiment")]
CUES   = [(5.3, 9.8, "The short one. A pendulum four times longer takes twice as long per swing.")]
```

## How a video gets made

```mermaid
flowchart LR
    A[Brief and<br>research] --> B[timeline.py<br>script + timing]
    B --> C[beats.py<br>what is on screen, and why]
    C --> D[vocab.py + facts<br>one look per thing,<br>one source for numbers]
    D --> E[Scenes<br>flat style first]
    E --> F{Verify}
    F -->|contact sheets<br>timing check<br>independent audit| E
    F --> G[Finishes<br>motion, hybrid]
    G --> H[Master, clips,<br>captions, notes]
```

The skill in [`skill/SKILL.md`](skill/SKILL.md) walks
through each step. It is a standard `SKILL.md` with two reference pages. To use it, link the folder
into your coding agent's skills directory:

```bash
ln -s "$PWD/skill" <your-agent-skills-dir>/science-video
```

What it insists on:

- **The picture carries the explanation.** It should work with the sound off.
- **One visual vocabulary.** Each kind of thing has one shape and one colour for the whole video.
- **Show nothing false.** Every number on screen comes from one module of constants and formulas.
  Every simplification is deliberate and goes on a list.
- **Look before sending.** Contact sheets at two frames per second, every sheet opened.
- **Someone else checks the facts.** A reviewer who did not write the scenes audits every claim.

### Verification is part of the tool

`sheets` renders the whole video as timecoded contact sheets. Clipped text, overlapping labels and
flashes at scene boundaries are easy to see here and easy to miss at full speed.

<img src="docs/img/contact-sheet.jpg" alt="Contact sheet: 24 frames, half a second apart, each with timecode and scene id">

`check` reads the timeline and the rendered files:

```
How a Camera Sensor Works   17 scenes, 4:35.0 (275.0 s), 638 words of narration
  s01 hook          0:00.0–0:25.0   25.0 s   61 words   156 wpm
  s02 wave          0:25.0–0:36.0   11.0 s   27 words   159 wpm
  ...
  motion: master is 275.000 s
check: ok
```

## The example

[`examples/camera-sensor/`](examples/camera-sensor) explains how the photoelectric effect lets a phone
camera turn light into a picture, for students who have taken high-school physics.

<img src="docs/img/gallery.jpg" alt="Six frames: three surprises, the token analogy, a photon breaking a bond in silicon, the color filter stack, the raw mosaic, the column converters">

<table>
<tr>
<td><img src="docs/img/bayer.gif" alt="The Bayer color filter mosaic being built"></td>
<td><img src="docs/img/adc.gif" alt="A ramp voltage climbs while counters run, one per column"></td>
</tr>
</table>

What is in the folder, besides the scenes:

| | |
|---|---|
| [`docs/SCRIPT.md`](examples/camera-sensor/docs/SCRIPT.md), [`BEAT-SHEET.md`](examples/camera-sensor/docs/BEAT-SHEET.md), `narration.srt` | Generated from the timeline. |
| [`docs/DESIGN-NOTES.md`](examples/camera-sensor/docs/DESIGN-NOTES.md) | Every design choice, the reason, the communication principle behind it, and 20 deliberate simplifications. |
| [`docs/PHYSICS-AUDIT.md`](examples/camera-sensor/docs/PHYSICS-AUDIT.md) | Independent check of every number and claim, with what was fixed afterwards. |
| [`docs/CRITIQUE.md`](examples/camera-sensor/docs/CRITIQUE.md) | Independent review of wording and visuals. |
| [`blender/c3d.py`](examples/camera-sensor/blender/c3d.py) | The 3D shots: one continuous zoom from a phone to the silicon lattice, at true relative scale. |

Status: `flat` and `motion` are finished and were checked on contact sheets. `hybrid` renders, but its
label overlay has not had that pass and has known overlaps in the pixel scene.

## Commands

```
python -m scivid new    DIR                    start a project from the starter template
python -m scivid check                         timing, speaking rate, structure, rendered lengths
python -m scivid docs                          docs/SCRIPT.md, BEAT-SHEET.md, narration.srt
python -m scivid still  STYLE T [OUT.png]      one frame at T seconds
python -m scivid frames STYLE                  first / middle / last frame of every scene
python -m scivid sheets STYLE [T0 [T1]]        contact sheets, 2 frames per second
python -m scivid video  STYLE [s02,s05]        master, review copy, per-scene clips; or only some scenes
python -m scivid all    STYLE                  frames, sheets and video
```

`STYLE` is `flat`, `motion` or `hybrid`. Add `-p DIR` to point at a project (default: the current
folder). `WORKERS=4` limits the number of render processes.

Outputs go to `<project>/out/<style>/`:

| | |
|---|---|
| `<slug>_<style>_master.mp4` | 1920×1080, 60 fps, H.264 at CRF 10. For the edit. |
| `<slug>_<style>_review.mp4` | Same at CRF 20. For sharing. |
| `clips/` | Each scene on its own, with handles before and after so an editor can slip the cuts. |
| `sheets/`, `frames/`, `stills/` | Contact sheets, scene frames, one-off stills. |

## Repository layout

```
scivid/                      the engine
  core.py                    drawing, text, easing, palette
  kit.py                     widgets: heading, chapter tag, lower third, slider, stopwatch
  fx.py                      the motion and hybrid finishes
  render.py                  stills, sheets, parallel video
  docs.py  check.py          generated documents, timing check
templates/starter/           what `new` copies
examples/camera-sensor/      the full example
skill/
  SKILL.md                   the production workflow
  references/engine.md       engine API on two pages
  references/hybrid-3d.md    the 3D frame contract, and how to write the Blender side
```

## Requirements

- Python 3 (developed on 3.14) with `skia-python` and `numpy` (`requirements.txt`)
- `ffmpeg` and `ffprobe`
- Fonts: Avenir Next and Menlo, which ship with macOS. On other systems set
  `FONTS = {"sans": "...", "mono": "..."}` in the project's `timeline.py`. Equations use Latin Modern
  if TeX is installed and fall back to a serif.
- Blender 5 for the example's hybrid style only

Developed and tested on macOS (Apple M3, 16 GB). On that machine the 4:35 example takes about 5 minutes
in `flat` and 15 in `motion`. The 3D frames for `hybrid` take several hours.

## Limits

- The canvas is fixed at 1920×1080, 60 fps.
- No audio. Narration is recorded against the generated script and captions, and laid in by an editor.
- Not tested on Linux or Windows.
