# Example: How a Camera Sensor Works

A 4:35 explainer for a university science-communication course: from Einstein's photoelectric effect
to the pixel, the color filters and the readout of a phone camera. 17 scenes, 638 words of narration.

```
python -m scivid check        -p examples/camera-sensor
python -m scivid still motion 131 -p examples/camera-sensor
python -m scivid all flat     -p examples/camera-sensor      # about 5 minutes on an M3
python -m scivid all motion   -p examples/camera-sensor      # about 15 minutes
./examples/camera-sensor/render_3d.sh && python -m scivid all hybrid -p examples/camera-sensor   # hours; needs Blender 5
```

| File | What |
|---|---|
| `timeline.py` | Scene times and narration. |
| `beats.py` | What is on screen for each line, and why. |
| `physics.py` | Constants and every number shown on screen. Run it to print them. |
| `scenes/vocab.py` | Electron, hole, ion, photon: one function each. |
| `scenes/s01…s17` | One file per scene. `rig.py`, `lattice.py`, `photo.py` are shared pieces (the lamp-and-plate experiment, the silicon lattice, the sample photo). |
| `scenes/c_overlay.py`, `blender/c3d.py` | The hybrid style: 2D labels over the Blender shots. |
| `docs/` | Script, beat sheet, captions, design notes, physics audit, critique, sources. |

Status of the three styles: `flat` and `motion` are finished and were checked frame by frame on contact
sheets. `hybrid` renders, but its label overlay has not been through that pass and has known overlaps
in the pixel scene.

`docs/PHYSICS-AUDIT.md` and `docs/CRITIQUE.md` were written by independent reviewers during production
and are kept as they were. They call the styles A, B and C (flat, motion, hybrid) and refer to files by
their paths at the time (`src/scenes/…` is now `scenes/…`, `src/engine/…` is now `scivid/…`).
