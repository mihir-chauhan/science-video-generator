"""Finds the project being rendered and loads its timeline.

A project is a folder with a `timeline.py` and a `scenes/` package (see templates/starter).
The folder comes from the SCIVID_PROJECT environment variable, which the command line sets from
`-p`; render workers inherit it. Importing this module puts the project on sys.path, so scenes
can `import timeline`, `import physics` and so on.
"""
import os, sys, importlib

DIR = os.path.abspath(os.environ.get("SCIVID_PROJECT", "."))
if not os.path.exists(os.path.join(DIR, "timeline.py")):
    raise SystemExit(f"scivid: no timeline.py in {DIR}. Pass the project folder with -p, or cd into it.")
if DIR not in sys.path:
    sys.path.insert(0, DIR)
import timeline as T
from . import core

# optional settings, with defaults
TITLE = getattr(T, "TITLE", os.path.basename(DIR))
SLUG = getattr(T, "SLUG", os.path.basename(DIR))
HANDLE = getattr(T, "HANDLE", 3.0)
TARGET = getattr(T, "TARGET", None)                  # (min seconds, max seconds) for the whole video
TOTAL = T.SCENES[-1][3]
core.PAL.update(getattr(T, "PALETTE", {}))
core.FONTS.update(getattr(T, "FONTS", {}))

STYLES = ("flat", "motion", "hybrid")
ALIASES = {"A": "flat", "B": "motion", "C": "hybrid", "2d": "flat", "3d": "hybrid"}


def style(name):
    name = ALIASES.get(name, name)
    if name not in STYLES:
        raise SystemExit(f"scivid: unknown style '{name}'. Use one of: {', '.join(STYLES)}")
    return name


def scene(sid):
    for s in T.SCENES:
        if s[0] == sid:
            return s
    raise KeyError(sid)


def scene_at(t):
    for s in T.SCENES:
        if s[2] <= t < s[3]:
            return s
    return T.SCENES[-1] if t >= TOTAL else T.SCENES[0]


_mods = {}


def scene_mod(s):
    """The module for a scene row: scenes/<id>_<name>.py."""
    key = s[0]
    if key not in _mods:
        _mods[key] = importlib.import_module(f"scenes.{s[0]}_{s[1]}")
    return _mods[key]


def out_dir(*parts):
    d = os.path.join(DIR, "out", *parts)
    os.makedirs(d, exist_ok=True)
    return d


def words(cues=None):
    return sum(len(c[2].replace("-", " ").split()) for c in (T.CUES if cues is None else cues))
