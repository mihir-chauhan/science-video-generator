"""Rendering: stills, scene frames, contact sheets, video. Use it through `python -m scivid`.

Every frame is a pure function of (style, time), so frames can be rendered in any order and in
parallel. Video is rendered per scene in three segments (handle, body, handle), each piped straight
into ffmpeg, then joined without re-encoding.
"""
import os, sys, subprocess, math, time
from multiprocessing import Pool

import skia
import numpy as np
from . import project as PR
from .project import T, scene_at, out_dir
from .core import G, new_surface, W, H, FPS, ramp
from . import kit

X264_MASTER = ["-c:v", "libx264", "-preset", "medium", "-crf", "10", "-g", "30", "-bf", "2", "-pix_fmt", "yuv420p",
               "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-threads", "3"]


def draw_frame(surface, version, s, t_abs):
    """Paint scene `s` at absolute time t_abs (may lie outside the scene, for handles).
    `version` is the style: flat, motion or hybrid."""
    sid, name, a, b, ch, title = s
    canvas = surface.getCanvas()
    canvas.restoreToCount(1)
    canvas.resetMatrix()
    g = G(canvas, version, t_abs)
    g.bg()
    mod = PR.scene_mod(s)
    if version == "motion":
        from . import fx
        fx.frame_motion(g, mod, t_abs - a, s)
    elif version == "hybrid":
        from . import fx
        fx.frame_hybrid(g, mod, t_abs - a, s)
    else:
        mod.draw(g, t_abs - a)
        if getattr(mod, "CHIP", True):
            # chapter tag: fades in when a chapter starts, otherwise steady
            i = T.SCENES.index(s)
            first = i == 0 or T.SCENES[i - 1][4] != ch
            kit.chapter_chip(g, ch, title, ramp(t_abs - a, 0.2, 0.9) if first else 1.0)
    return surface


def frame_bytes(surface):
    img = surface.makeImageSnapshot()
    return img.toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3].tobytes()


def still(version, t, path=None, scene=None):
    surf = new_surface()
    s = scene or scene_at(t)
    draw_frame(surf, version, s, t)
    path = path or os.path.join(out_dir(version, "stills"), f"t{t:07.2f}.png")
    surf.makeImageSnapshot().save(path, skia.kPNG)
    return path


def frames(version):
    d = out_dir(version, "frames")
    for s in T.SCENES:
        sid, name, a, b = s[:4]
        for tag, t in (("1first", a), ("2mid", (a + b) / 2), ("3last", b - 1 / FPS)):
            still(version, t, os.path.join(d, f"{sid}_{name}_{tag}.png"), s)
    print("frames ->", d)


def _sheet_job(args):
    version, idx, times, cols, rows, tw, th = args
    surf = new_surface()
    sheet = skia.Surface(cols * tw, rows * th)
    sc = sheet.getCanvas()
    sc.clear(skia.ColorBLACK)
    f = skia.Font(skia.FontMgr().matchFamilyStyle("Menlo", skia.FontStyle()), 14)
    for k, t in enumerate(times):
        s = scene_at(t)
        draw_frame(surf, version, s, t)
        x, y = (k % cols) * tw, (k // cols) * th
        sc.drawImageRect(surf.makeImageSnapshot(), skia.Rect.MakeXYWH(x, y, tw, th),
                         skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint())
        p = skia.Paint(Color=skia.ColorBLACK)
        sc.drawRect(skia.Rect.MakeXYWH(x, y + th - 20, 120, 20), p)
        sc.drawString(f"{int(t//60)}:{t%60:04.1f} {s[0]}", x + 4, y + th - 5, f, skia.Paint(Color=skia.ColorWHITE))
        sc.drawRect(skia.Rect.MakeXYWH(x, y, tw, th), skia.Paint(Color=0xFF333333, Style=skia.Paint.kStroke_Style))
    path = os.path.join(out_dir(version, "sheets"), f"sheet_{idx:02d}.png")
    sheet.makeImageSnapshot().save(path, skia.kPNG)
    return path


def sheets(version, t0=0.0, t1=None, cols=6, rows=6, tw=400, th=225):
    t1 = PR.TOTAL if t1 is None else t1
    times = list(np.arange(t0, t1, 0.5))
    per = cols * rows
    jobs = [(version, i + 1, times[i * per:(i + 1) * per], cols, rows, tw, th) for i in range(math.ceil(len(times) / per))]
    with Pool(min(8, len(jobs))) as p:
        paths = p.map(_sheet_job, jobs)
    print("sheets ->", os.path.dirname(paths[0]), len(paths))


def _seg_job(args):
    version, sid, part, t0, n, path = args
    s = PR.scene(sid)
    surf = new_surface()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", *X264_MASTER, path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        draw_frame(surf, version, s, t0 + i / FPS)
        proc.stdin.write(frame_bytes(surf))
    proc.stdin.close()
    proc.wait()
    return path


def _concat(paths, out, extra=()):
    lst = out + ".txt"
    with open(lst, "w") as f:
        for p in paths:
            f.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", *extra, out], check=True)
    os.remove(lst)


def video(version, only=None, workers=int(os.environ.get("WORKERS", "7"))):
    seg = out_dir(version, "segments")
    clips = out_dir(version, "clips")
    jobs = []
    for sid, name, a, b, ch, title in T.SCENES:
        if only and sid not in only:
            continue
        hn = int(round(PR.HANDLE * FPS))
        jobs.append((version, sid, "pre", a - PR.HANDLE, hn, os.path.join(seg, f"{sid}_pre.mp4")))
        jobs.append((version, sid, "body", a, int(round((b - a) * FPS)), os.path.join(seg, f"{sid}_body.mp4")))
        jobs.append((version, sid, "post", b, hn, os.path.join(seg, f"{sid}_post.mp4")))
    jobs.sort(key=lambda j: -j[4])
    t0 = time.time()
    with Pool(workers) as p:
        for i, path in enumerate(p.imap_unordered(_seg_job, jobs)):
            print(f"  [{i+1}/{len(jobs)}] {os.path.basename(path)}  {time.time()-t0:.0f}s", flush=True)
    for sid, name, a, b, ch, title in T.SCENES:
        if only and sid not in only:
            continue
        _concat([os.path.join(seg, f"{sid}_{p}.mp4") for p in ("pre", "body", "post")],
                os.path.join(clips, f"{version}_{sid}_{name}_handles{PR.HANDLE:g}s.mp4"))
    bodies = [os.path.join(seg, f"{s[0]}_body.mp4") for s in T.SCENES]
    if all(os.path.exists(p) for p in bodies):
        master = os.path.join(out_dir(version), f"{PR.SLUG}_{version}_master.mp4")
        _concat(bodies, master, ["-movflags", "+faststart"])
        review = os.path.join(out_dir(version), f"{PR.SLUG}_{version}_review.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-c:v", "libx264", "-preset", "slow", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", review], check=True)
        print("master ->", master)
        print("review ->", review)
    print(f"video done in {time.time()-t0:.0f}s")
