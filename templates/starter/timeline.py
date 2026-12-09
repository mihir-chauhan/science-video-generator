"""Single source of truth for timing and narration. Every style reads scene boundaries and cue
times from here, so the cuts stay frame-compatible. Times are absolute seconds from 0:00."""

TITLE = "Why a Long Pendulum Swings Slowly"
SLUG = "pendulum"            # file name stem for the rendered videos
TARGET = (15, 30)            # allowed length of the whole video in seconds; `check` enforces it
HANDLE = 2.0                 # extra seconds rendered before and after each scene clip, for the editor

# (id, name, start, end, chapter number, chapter title)   ->  scenes/<id>_<name>.py
# Chapter 0 with an empty title means no chapter tag on screen.
SCENES = [
    ("s01", "title",    0.0,  5.0,  0, ""),
    ("s02", "pendulum", 5.0,  17.0, 1, "The experiment"),
    ("s03", "recap",    17.0, 22.0, 0, ""),
]

# Narration: (start, end, text). About 150 words a minute is comfortable to read aloud.
CUES = [
    (0.5,  4.5,  "Two pendulums, one short and one long. Which swings faster?"),
    (5.3,  9.8,  "The short one. A pendulum four times longer takes twice as long per swing."),
    (10.2, 16.6, "Mass doesn't matter. Swap the weight for a heavier one and the timing stays exactly the same."),
    (17.3, 21.5, "Length sets the beat. That's why a grandfather clock is tall."),
]

# Optional settings (all have defaults):
# PALETTE = {"bg": "#0d0f14"}                 override or add colours
# FONTS = {"sans": "Avenir Next"}             typefaces
# TINTS = {0: "#3b5bdb", 1: "#2bb5a8"}        motion style: backdrop colour per chapter
# CAMERA_STILL_FROM = 20.0                    motion style: hold the camera still from here (credits)
# HYBRID = dict(frames="out/3d", overlay="scenes.overlay", ranges=[(5.0, 5.6, 16.4, 17.0)])
