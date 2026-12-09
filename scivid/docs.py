"""Writes the script, the beat sheet and the captions from the project's timeline.py and beats.py.

  docs/SCRIPT.md      narration with timecodes, for whoever records it
  docs/BEAT-SHEET.md  one row per narration line: what is on screen and why
  docs/narration.srt  captions, same lines and times

beats.py is optional. If present it has BEATS = {cue start time: (on screen, why)} and, for scenes
without narration, SILENT = {scene id: (on screen, why)}.
"""
import os
from . import project as PR
from .project import T


def tc(t):
    m = int(t // 60)
    return f"{m}:{t - 60 * m:04.1f}"


def srt_tc(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms % 3600000 // 60000:02d}:{ms % 60000 // 1000:02d},{ms % 1000:03d}"


def main():
    try:
        import beats as B
    except ImportError:
        B = None
    beats = getattr(B, "BEATS", {})
    silent = getattr(B, "SILENT", {})
    titles = getattr(T, "SCENE_TITLES", {})
    out = os.path.join(PR.DIR, "docs")
    os.makedirs(out, exist_ok=True)
    name = lambda s: titles.get(s[0], s[1].replace("_", " ").capitalize())

    L = [f"# {PR.TITLE}: narration script", "",
         f"{PR.words()} words, {tc(T.CUES[-1][1])} of narration, video length {tc(PR.TOTAL)}.",
         "Timecodes are where each line starts in the video. `narration.srt` has the same lines with start and end times.", ""]
    for s in T.SCENES:
        sid, _, a, b = s[:4]
        L += [f"## {tc(a)}–{tc(b)}  {name(s)}", ""]
        cs = [c for c in T.CUES if a <= c[0] < b]
        if not cs:
            L.append("_(no narration)_")
        L += [f"**{tc(c[0])}**  {c[2]}  " for c in cs]
        L.append("")
    open(os.path.join(out, "SCRIPT.md"), "w").write("\n".join(L))

    if beats or silent:
        L = ["# Beat sheet", "", "One row per narration line. Every style follows these timings.", ""]
        for s in T.SCENES:
            sid, _, a, b = s[:4]
            L += [f"## {sid.upper()} · {name(s)} · {tc(a)}–{tc(b)} ({b - a:.1f} s)", "",
                  "| Time | Narration | On screen | Why it is shown this way |", "|---|---|---|---|"]
            for c in (c for c in T.CUES if a <= c[0] < b):
                on, why = beats.get(c[0], ("", ""))
                L.append(f"| {tc(c[0])}–{tc(c[1])} | {c[2]} | {on} | {why} |")
            if sid in silent:
                L.append(f"| {tc(a)}–{tc(b)} | (none) | {silent[sid][0]} | {silent[sid][1]} |")
            L.append("")
        open(os.path.join(out, "BEAT-SHEET.md"), "w").write("\n".join(L))

    L = []
    for i, (a, b, text) in enumerate(T.CUES, 1):
        L += [str(i), f"{srt_tc(a)} --> {srt_tc(b)}", text, ""]
    open(os.path.join(out, "narration.srt"), "w").write("\n".join(L))
    missing = [c[0] for c in T.CUES if beats and c[0] not in beats]
    print("docs ->", out, "| cues without a beat:", missing or "none")
