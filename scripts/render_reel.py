#!/usr/bin/env python3
"""
render_reel.py - one command: storyboard JSON + assets -> a finished vertical reel.

    python3 scripts/render_reel.py --storyboard examples/mohamed-sadek/storyboard.json --out out/reel.mp4

Options:
    --out PATH        output mp4 (default: ./out/<slug>.mp4)
    --still 8.6       write a single PNG frame instead of the video (repeatable, comma ok)
    --poster 8.6      also write a poster JPG from that second
    --no-audio        video only
    --root DIR        project root holding fonts/ (default: parent of scripts/)

Exit code is non-zero and the message is explicit if ffmpeg, Pillow+raqm or numpy
is missing, or if an asset the storyboard names does not exist.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from reel_engine import Reel  # noqa: E402
from make_audio import render_audio  # noqa: E402


def die(msg):
    print("error: " + msg, file=sys.stderr)
    raise SystemExit(2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--still", default=None)
    ap.add_argument("--poster", default=None)
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--root", default=os.path.dirname(HERE))
    ap.add_argument("--from-frame", type=int, default=0)
    ap.add_argument("--to-frame", type=int, default=0, help="exclusive; 0 = end")
    ap.add_argument("--preset", default=None)
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        die("ffmpeg not found. macOS: brew install ffmpeg - Ubuntu: sudo apt install ffmpeg")

    with open(args.storyboard, encoding="utf-8") as f:
        sb = json.load(f)

    root = args.root
    sb_dir = os.path.dirname(os.path.abspath(args.storyboard))
    reel = Reel(sb, root, assets_root=sb_dir)

    W, H = reel.W, reel.H
    fps = reel.fps
    dur = sb["meta"]["duration"]
    total = int(round(dur * fps))
    first = max(0, args.from_frame)
    last = min(total, args.to_frame or total)
    partial = (first, last) != (0, total)

    out = args.out or os.path.join("out", "%s.mp4" % sb["meta"].get("slug", "reel"))
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)

    if args.still:
        os.makedirs("out", exist_ok=True)
        for s in str(args.still).split(","):
            t = float(s)
            p = os.path.join("out", "still_%s.png" % str(s).replace(".", "_"))
            reel.frame(t).save(p)
            print("still ->", p)

    if args.poster:
        reel.frame(float(args.poster)).save(os.path.join("out", "poster.jpg"), quality=92)
        print("poster -> out/poster.jpg")

    if args.still or args.poster:
        if not args.out:
            return

    audio = None
    if not args.no_audio and not partial and sb.get("audio"):
        audio = os.path.join(tempfile.gettempdir(), "%s-audio.wav" % sb["meta"].get("slug", "reel"))
        spec = dict(sb["audio"])
        spec.setdefault("duration", dur)
        spec["turn"] = [sb["turn"]["start"], sb["turn"]["end"]]
        spec["cuts"] = [s["start"] for s in sb["sections"][1:]] + [sb["turn"]["start"]]
        render_audio(spec, audio)
        print("audio ->", audio)

    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(fps), "-i", "-"]
    if audio:
        cmd += ["-i", audio]
    cmd += ["-c:v", "libx264", "-preset", args.preset or sb["meta"].get("preset", "medium"), "-crf", str(sb["meta"].get("crf", 19)),
            "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]
    cmd += [out]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(first, last):
        proc.stdin.write(reel.frame(i / fps).tobytes())
        if i % 150 == 0:
            print("  frame %d/%d" % (i, last), flush=True)
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        die("ffmpeg failed")
    print("done ->", out)


if __name__ == "__main__":
    main()
