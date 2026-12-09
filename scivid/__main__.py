"""python -m scivid <command> [-p PROJECT] ...

  new    DIR                      start a project from the starter template
  check                           timing, speaking rate, structure; also checks rendered files
  docs                            write docs/SCRIPT.md, BEAT-SHEET.md, narration.srt
  still  STYLE T [OUT.png]        one frame at T seconds
  frames STYLE                    first / middle / last frame of every scene
  sheets STYLE [T0 [T1]]          contact sheets, 2 frames per second, with timecodes
  video  STYLE [s02,s03]          master, review copy and per-scene clips; optionally only some scenes
  all    STYLE                    frames, sheets and video

STYLE is flat, motion or hybrid. PROJECT is the folder with timeline.py (default: the current folder).
WORKERS=n sets the number of render processes (default 7).
"""
import os, sys, shutil


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "-p" in argv:
        i = argv.index("-p")
        os.environ["SCIVID_PROJECT"] = os.path.abspath(argv[i + 1])
        del argv[i:i + 2]
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]
    if cmd == "new":
        src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates", "starter")
        if os.path.exists(args[0]):
            raise SystemExit(f"scivid: {args[0]} already exists")
        shutil.copytree(src, args[0], ignore=shutil.ignore_patterns("__pycache__", "out"))
        print(f"new project in {args[0]}\n  python -m scivid still flat 3 -p {args[0]}")
        return 0
    if cmd == "check":
        from . import check
        return check.main()
    if cmd == "docs":
        from . import docs
        return docs.main()
    from . import project as PR, render
    if cmd not in ("still", "stills", "frames", "sheets", "video", "all"):
        raise SystemExit(f"scivid: unknown command '{cmd}'\n{__doc__}")
    style = PR.style(args[0])
    if cmd == "still":
        print(render.still(style, float(args[1]), args[2] if len(args) > 2 else None))
    elif cmd == "stills":
        for tt in args[1].split(","):
            print(render.still(style, float(tt)))
    elif cmd == "frames":
        render.frames(style)
    elif cmd == "sheets":
        render.sheets(style, float(args[1]) if len(args) > 1 else 0.0, float(args[2]) if len(args) > 2 else None)
    elif cmd == "video":
        render.video(style, set(args[1].split(",")) if len(args) > 1 else None)
    elif cmd == "all":
        render.frames(style); render.sheets(style); render.video(style)
    return 0


if __name__ == "__main__":
    sys.exit(main())
