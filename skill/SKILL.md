---
name: science-video
description: Make an explainer video (science, engineering, math) where every frame is rendered from code with the scivid engine in this repo. Use when asked to animate a concept, build a narrated explainer, produce a "3Blue1Brown-style" or motion-design video from a script or research notes, or revise a scivid project.
---

# Science video

You are making a short explainer video for a real audience, usually to a narration someone else will
record. The output is a set of video files plus the documents a small team needs to finish it: script,
beat sheet, captions, design notes, an accuracy audit.

Everything is drawn by code in a project folder and rendered with `python -m scivid`. No image or
video generators and no downloaded graphics: the person presenting has to be able to say they made
every frame, and to change any of them the night before.

Read `references/engine.md` before writing scenes. Read `references/hybrid-3d.md` only if the video
needs 3D shots. `examples/camera-sensor/` is a complete 4½-minute video made this way; its `docs/`
folder shows what each deliverable looks like when finished.

## What makes these videos good

Hold on to these while making every decision below. They matter more than any step.

- **The picture carries the explanation.** Someone watching with the sound off should follow it. If a
  scene only makes sense with the narration, redraw the scene.
- **One visual vocabulary.** Each kind of thing has one shape and one colour for the whole video, defined
  once in `scenes/vocab.py`. Colour is information and never decoration. Decide what colour must *not*
  mean as well (in the example, an electron never takes the colour of the photon that freed it, because
  the electron keeps no record of it, and that is the point of a later scene).
- **Show nothing false.** Simplify freely, but every simplification is a choice you can defend, and it
  goes on a list in the design notes. Numbers on screen come from one module of constants and formulas,
  never typed into a scene by hand.
- **One change per beat.** The viewer should always know what caused what.
- **See it before the name or the equation.** Notation arrives as a label on something already watched.
- **Text is for the back row.** At 1080p, 40 px and up for anything the viewer must read to follow;
  nothing under 27 px. Few words, plain ones.

## Workflow

Work in this order. Each step produces something the next one depends on, and the early ones are cheap
to change while the late ones are not.

### 1. Read the brief and the source material

Find: the audience and what they already know, the length limits, what must be said or cited, who
records and who edits, the deadline. Where the brief leaves a choice open, make it and write it down;
ask only when a wrong guess would waste the whole render (audience level and length are the usual two).

### 2. Script and timeline

Start a project with `python -m scivid new <folder>` and write `timeline.py`. It is the single source
of truth: scene boundaries, and narration cues as `(start, end, text)`.

- Budget about 150 words a minute and leave air after each line. `python -m scivid check` prints
  words per minute for every scene and fails on overlaps and length.
- Open with something the viewer thinks they already know the answer to. Say why it matters to them
  inside the first 20 seconds. Close by returning to the opening.
- Split the body into 3–5 chapters. The chapter name shows as a tag in the corner, so a viewer who
  drifts can find their place.
- Write for the ear: short sentences, numbers spelled the way they are said.
- Write like a person. Cut filler, hedges and stock phrases ("delve", "it's worth noting", "not just X
  but Y"). Read every line aloud in your head; rewrite what you would not say to a friend.

### 3. Beat sheet

`beats.py` has one entry per cue: what is on screen, and why it is shown that way. Writing the "why"
is where weak scenes show up: if the reason is "it looks nice", the scene is not explaining anything.
Run `python -m scivid docs` to get `docs/SCRIPT.md`, `docs/BEAT-SHEET.md` and `docs/narration.srt`.
The narrator can start recording from these while you animate.

### 4. Facts module and vocabulary

- `physics.py` (or `facts.py`): constants, formulas, every number that appears on screen. Make it
  runnable so it prints the numbers; the audit reads that printout.
- `scenes/vocab.py`: one drawing function per kind of thing, and the palette entries for them.

### 5. Scenes

One file per scene, `scenes/<id>_<name>.py`, with `draw(g, t)` where `t` is seconds from the scene
start. A frame is a pure function of `t`: no state carried between frames. That is what lets any frame
be rendered alone, in parallel, or as part of a contact sheet.

Build the flat style first, start to finish, before any finish or 3D. Look at stills constantly:
`python -m scivid still flat <seconds>` takes about a second. Time on-screen events to the cue that
describes them (a thing should appear as it is named, not after).

### 6. Verify before anyone sees it

Do all of this for every style you send. Rendering without looking is how wrong frames ship.

1. `python -m scivid check`: total length in range, and after rendering, every file as long as the
   timeline says.
2. `python -m scivid sheets <style>`: contact sheets at two frames per second. Open and look at
   every sheet. You are looking for overlapping or clipped text, labels pointing at nothing, things
   that pop instead of fade, a scene boundary that flashes, anything still on screen after the
   narration has moved on.
3. `python -m scivid frames <style>`: first, middle and last frame of every scene at full size.
4. Accuracy audit by a separate reviewer who did not write the scenes (a fresh agent with the facts
   module, the script, the beat sheet and the frames, and no summary of what you think is right). They
   produce a table: claim or number, where it appears, verdict, source. Fix what fails, record what
   changed. Treat the audit as a check on you; do not steer it.
5. A second separate reviewer reads all on-screen text and narration for clarity and for wording that
   sounds machine-written, and critiques the visuals. Apply what holds up.

Fix, re-render only the scenes that changed (`python -m scivid video <style> s06,s07`), and look again
at the sheets that cover them.

### 7. Finishes

Same scenes, same timing, different treatment (see `references/engine.md`):

- `flat`: the drawing on a dark background. The safest choice for a dim projector.
- `motion`: lit backdrop, slow camera drift with parallax, bloom, grain. Nothing informational changes.
- `hybrid`: pre-rendered 3D shots replace the 2D drawing for chosen time ranges, with 2D labels on top.
  Worth it only where depth or scale is the thing being explained (a zoom from a phone to an atom). It
  costs roughly ten times the render time and needs its own verification pass.

If time is short, ship flat and say what was cut.

### 8. Deliver

For each style: master and review video, one clip per scene with handles for the editor, contact
sheets. Once per project: script, beat sheet, captions, `DESIGN-NOTES.md` (each design choice, why, and
the communication principle behind it; then the list of deliberate simplifications), the audit, sources,
and the one-line command that re-renders everything. Report plainly what was verified, what was not,
and what was cut.

## Commands

```
python -m scivid new <folder>                 start from the starter template
python -m scivid check        -p <folder>     timing, speaking rate, structure, rendered lengths
python -m scivid docs         -p <folder>     script, beat sheet, captions
python -m scivid still  <style> <seconds> -p <folder>
python -m scivid frames <style> -p <folder>
python -m scivid sheets <style> -p <folder>
python -m scivid video  <style> [s02,s05] -p <folder>
python -m scivid all    <style> -p <folder>
```

`-p` defaults to the current folder. `WORKERS=4` limits render processes.

## Things that go wrong

- **Memory, not CPU, is the limit.** Each render worker holds several 1080p surfaces. On a 16 GB
  machine keep to 7 workers for flat, 5 for motion, and never run a Blender render and a video render
  at the same time.
- **A stopped render leaves orphans.** After interrupting `video`, look for leftover Python and ffmpeg
  processes and kill them before starting again.
- **Scene cross-fades.** A scene can draw the tail of the previous one (call its `draw` with a late
  `t`) to fade between them. Check the boundary on the contact sheet; a one-frame flash is easy to miss
  at full speed.
- **Bloom on large bright areas** washes them out in the motion style. Set `BLOOM = 0.3` in that
  scene's module.
- **Narration changes after recording has started** have to reach the narrator. Regenerate the docs and
  say which lines changed.
