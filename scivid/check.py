"""Timing and structure check. Run it before rendering and again before sending anything.

It reads the timeline and reports: total length against the target, gaps or overlaps between scenes,
narration lines that overlap or fall outside their scene, speaking rate per scene, scenes whose module
is missing, cues without a beat, and (if videos have been rendered) whether each file is as long as
the timeline says. Exit status is 1 if anything is wrong.
"""
import os, subprocess, importlib
from . import project as PR
from .project import T

MAX_WPM = 185          # faster than this and a narrator cannot keep up without rushing


def _dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def main():
    bad, warn = [], []
    tc = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
    print(f"{PR.TITLE}   {len(T.SCENES)} scenes, {tc(PR.TOTAL)} ({PR.TOTAL:.1f} s), {PR.words()} words of narration")
    if PR.TARGET and not (PR.TARGET[0] <= PR.TOTAL <= PR.TARGET[1]):
        bad.append(f"total length {PR.TOTAL:.1f} s is outside the target {PR.TARGET[0]}–{PR.TARGET[1]} s")
    prev = T.SCENES[0][2]
    if prev != 0:
        bad.append(f"first scene starts at {prev}, not 0")
    for s in T.SCENES:
        sid, name, a, b = s[:4]
        if abs(a - prev) > 1e-6:
            bad.append(f"{sid}: starts at {a} but the previous scene ends at {prev}")
        prev = b
        try:
            m = importlib.import_module(f"scenes.{sid}_{name}")
            if not hasattr(m, "draw"):
                bad.append(f"{sid}: scenes/{sid}_{name}.py has no draw(g, t)")
        except ImportError as e:
            bad.append(f"{sid}: cannot import scenes/{sid}_{name}.py ({e})")
        cs = [c for c in T.CUES if a <= c[0] < b]
        w = PR.words(cs)
        spoken = sum(c[1] - c[0] for c in cs)
        wpm = w / spoken * 60 if spoken else 0
        flag = ""
        if wpm > MAX_WPM:
            flag = "  <- too fast"
            warn.append(f"{sid}: {wpm:.0f} words per minute while speaking")
        print(f"  {sid} {name:12s} {tc(a):>7}–{tc(b):<7} {b - a:5.1f} s  {w:3d} words  {wpm:4.0f} wpm{flag}")
        for c in cs:
            if c[1] > b + 1e-6:
                bad.append(f"{sid}: the line starting at {c[0]} runs past the end of the scene ({c[1]} > {b})")
    for p, q in zip(T.CUES, T.CUES[1:]):
        if q[0] < p[1] - 1e-6:
            bad.append(f"narration overlaps: the line at {p[0]} ends at {p[1]}, the next starts at {q[0]}")
    for c in T.CUES:
        if not any(s[2] <= c[0] < s[3] for s in T.SCENES):
            bad.append(f"the line at {c[0]} is not inside any scene")
    try:
        import beats as B
        miss = [c[0] for c in T.CUES if c[0] not in B.BEATS]
        if miss:
            warn.append(f"cues without a beat in beats.py: {miss}")
    except ImportError:
        pass
    # rendered files, if any
    for style in PR.STYLES:
        d = os.path.join(PR.DIR, "out", style)
        master = os.path.join(d, f"{PR.SLUG}_{style}_master.mp4")
        if os.path.exists(master):
            dur = _dur(master)
            ok = abs(dur - PR.TOTAL) <= 0.05
            print(f"  {style}: master is {dur:.3f} s" + ("" if ok else f"  <- timeline says {PR.TOTAL:.3f}"))
            if not ok:
                bad.append(f"{style}: master is {dur:.3f} s, timeline says {PR.TOTAL:.3f} s")
            for s in T.SCENES:
                clip = os.path.join(d, "clips", f"{style}_{s[0]}_{s[1]}_handles{PR.HANDLE:g}s.mp4")
                if os.path.exists(clip):
                    want = s[3] - s[2] + 2 * PR.HANDLE
                    if abs(_dur(clip) - want) > 0.5:
                        bad.append(f"{style}: clip {s[0]} is {_dur(clip):.2f} s, expected {want:.2f} s")
                else:
                    warn.append(f"{style}: no clip for {s[0]}")
    for w in warn:
        print("warning:", w)
    for b in bad:
        print("PROBLEM:", b)
    print("check:", "FAILED" if bad else "ok")
    return 1 if bad else 0
