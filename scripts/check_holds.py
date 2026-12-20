#!/usr/bin/env python3
"""judge a render instead of arguing about it.

reads a storyboard and reports the numbers the four rules care about:
  - every frame's length, the longest hold, and every cut under the minimum
  - whether the film ends on a hold with nothing on it
  - every Arabic string, and whether any of them is set with tracking
    (tracking breaks the joins; that is a defect, not a taste)
  - optionally, the same facts measured from the rendered file itself

usage:
  python3 scripts/check_holds.py examples/mohamed-sadek/storyboard-v2.json
  python3 scripts/check_holds.py sb.json --video out/reel.mp4
exit 0 = clean, 1 = something to fix.
"""
import argparse
import json
import os
import re
import subprocess
import sys

AR = re.compile(r"[\u0600-\u06FF]")
MIN_HOLD = 2.0


def shots_of(sb):
    """one list of (start, end, label, text) for either storyboard shape."""
    out = []
    if sb.get("shots"):
        for s in sb["shots"]:
            out.append((s["start"], s["end"], os.path.basename(s["image"]), s.get("text")))
        return out
    o = sb["opening"]
    out.append((o.get("start", 0.0), o["end"], "opening", " / ".join(o.get("lines", []))))
    m = sb["manifesto"]
    out.append((m["start"], m["end"], "manifesto", " ".join(m.get("words", []))))
    p = sb["portrait"]
    out.append((p["start"], p["end"], "portrait", p.get("line")))
    for sec in sb["sections"]:
        out.append((sec["start"], sec["end"], "section:" + str(sec.get("index", "")), sec.get("caption")))
    t = sb["turn"]
    out.append((t["start"], t["end"], "turn", None))
    c = sb["card"]
    out.append((c["start"], c["end"], "card", " / ".join(c.get("lines", []))))
    return out


def walk_strings(node, path="sb"):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("tracking", "letter_spacing", "letter-spacing") and v not in (0, 0.0, None):
                yield (path + "." + k, str(v), True)
            yield from walk_strings(v, path + "." + k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_strings(v, "%s[%d]" % (path, i))
    elif isinstance(node, str):
        yield (path, node, False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard")
    ap.add_argument("--video", default=None, help="also measure the rendered file")
    ap.add_argument("--min", type=float, default=MIN_HOLD)
    a = ap.parse_args()
    sb = json.load(open(a.storyboard, encoding="utf-8"))
    dur = float(sb["meta"]["duration"])
    shots = shots_of(sb)
    bad = 0

    print("film: %.1fs, %d frames" % (dur, len(shots)))
    print("\n  start    end   hold   frame")
    for s, e, lab, txt in shots:
        print("  %5.1f  %5.1f  %5.1f   %s%s" % (s, e, e - s, lab, "  [text]" if txt else ""))

    longest = max(shots, key=lambda x: x[1] - x[0])
    short = [x for x in shots if (x[1] - x[0]) < a.min - 1e-6]
    holds = sorted((x[1] - x[0] for x in shots), reverse=True)
    print("\nlongest hold: %.1fs (%s)" % (longest[1] - longest[0], longest[2]))
    print("median hold:  %.1fs" % holds[len(holds) // 2])
    print("cuts under %.1fs: %d" % (a.min, len(short)))
    for s, e, lab, _ in short:
        print("   ! %s is %.1fs" % (lab, e - s))
        bad += 1

    # rule 1: the last frame holds with nothing on it
    last = shots[-1]
    if last[3]:
        print("   ! the last frame carries text (%s); it must hold with nothing on it" % last[3])
        bad += 1
    else:
        print("last frame: holds %.1fs with nothing on it" % (last[1] - last[0]))

    # rule: Arabic must be shaped, never tracked
    print("\narabic strings:")
    n_ar = 0
    for path, s, is_track in walk_strings(sb):
        if is_track:
            print("   ! %s = %s (tracking set: breaks the joins)" % (path, s))
            bad += 1
        elif AR.search(s):
            n_ar += 1
            print("   %s: %s" % (path, s))
    if not n_ar:
        print("   none")

    if a.video and os.path.exists(a.video):
        try:
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                      "-of", "default=nw=1:nk=1", a.video],
                                     capture_output=True, text=True).stdout.strip())
            print("\nrendered file: %.2fs (storyboard says %.2fs)" % (d, dur))
            if abs(d - dur) > 0.4:
                print("   ! length does not match the storyboard")
                bad += 1
            sc = subprocess.run(["ffmpeg", "-i", a.video, "-vf", "select='gt(scene,0.35)',showinfo",
                                 "-f", "null", "-"], capture_output=True, text=True).stderr
            cuts = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", sc)]
            print("hard cuts detected in the file: %d" % len(cuts))
            if cuts:
                gaps = [b - a2 for a2, b in zip([0.0] + cuts, cuts + [d])]
                print("shortest shot in the file: %.1fs" % min(gaps))
        except FileNotFoundError:
            print("\n(ffprobe/ffmpeg not found; skipped the file check)")

    print("\n%s" % ("clean" if not bad else "%d thing(s) to fix" % bad))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
