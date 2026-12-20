#!/usr/bin/env python3
"""validate.py - check a storyboard before you spend a render on it.

    python3 scripts/validate.py examples/proof/storyboard.json

Checks: the timeline tiles with no gaps/overlaps, the audio drop matches the portrait cut,
every asset exists, every element has a type the engine knows, and the type sizes are sane.
Exit code 1 if anything is wrong.
"""
import json
import os
import sys

KNOWN = {"browser", "phone", "sheet", "frame", "plain"}


def main():
    if len(sys.argv) < 2:
        print("usage: validate.py <storyboard.json>")
        return 2
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        sb = json.load(f)
    root = os.path.dirname(os.path.abspath(path))
    errs = []
    warns = []

    def need(obj, key, where):
        if key not in obj:
            errs.append("%s: missing '%s'" % (where, key))
            return None
        return obj[key]

    meta = need(sb, "meta", "root") or {}
    dur = meta.get("duration")
    if not dur:
        errs.append("meta.duration missing")

    for k in ("palette", "opening", "manifesto", "portrait", "sections", "turn", "card", "audio"):
        need(sb, k, "root")

    # timeline tiling
    try:
        chain = [
            ("opening", sb["opening"]["start"], sb["opening"]["end"]),
            ("manifesto", sb["manifesto"]["start"], sb["manifesto"]["end"]),
            ("portrait", sb["portrait"]["start"], sb["portrait"]["end"]),
        ]
        for i, s in enumerate(sb["sections"]):
            chain.append(("section %s" % s.get("n", i + 1), s["start"], s["end"]))
        chain.append(("turn", sb["turn"]["start"], sb["turn"]["end"]))
        chain.append(("card", sb["card"]["start"], sb["card"]["end"]))
        for a, b in zip(chain, chain[1:]):
            if abs(a[2] - b[1]) > 1e-6:
                errs.append("%s ends at %s but %s starts at %s" % (a[0], a[2], b[0], b[1]))
        if dur and abs(chain[-1][2] - dur) > 1e-6:
            errs.append("card ends at %s but meta.duration is %s" % (chain[-1][2], dur))
        if chain[0][1] != 0:
            warns.append("opening starts at %s, not 0" % chain[0][1])
    except (KeyError, TypeError) as e:
        errs.append("timeline incomplete: %s" % e)

    # audio drop
    try:
        if abs(sb["audio"]["drop"] - sb["portrait"]["start"]) > 0.05:
            errs.append("audio.drop (%s) must equal portrait.start (%s)"
                        % (sb["audio"]["drop"], sb["portrait"]["start"]))
    except KeyError:
        pass

    # assets
    def check_asset(rel, where):
        p = rel if os.path.isabs(rel) else os.path.join(root, rel)
        if not os.path.exists(p):
            errs.append("%s: asset not found: %s" % (where, rel))

    if sb.get("portrait", {}).get("image"):
        check_asset(sb["portrait"]["image"], "portrait")
    if sb.get("turn", {}).get("image"):
        check_asset(sb["turn"]["image"], "turn")
    for i, sec in enumerate(sb.get("sections", [])):
        where = "section %s" % sec.get("n", i + 1)
        if not sec.get("ar"):
            errs.append("%s: missing Arabic name" % where)
        els = sec.get("elements") or []
        if not els:
            errs.append("%s: no elements" % where)
        if len(els) == 1:
            warns.append("%s: one element only - a section wants a wide and a detail" % where)
        rots = [e.get("rot", 0) for e in els]
        if len(els) > 1 and len(set(rots)) == 1:
            warns.append("%s: every element has the same rotation" % where)
        for e in els:
            if e.get("type", "plain") not in KNOWN:
                errs.append("%s: unknown element type %r" % (where, e.get("type")))
            if "image" not in e:
                errs.append("%s: element without image" % where)
            else:
                check_asset(e["image"], where)
            if not (560 <= e.get("y", 900) <= 1340):
                warns.append("%s: element y=%s is near the frame edge once zoomed"
                             % (where, e.get("y")))

    # typography sanity
    for name, obj in (("manifesto", sb.get("manifesto", {})), ("turn", sb.get("turn", {})),
                      ("card", sb.get("card", {})), ("portrait", sb.get("portrait", {}))):
        for k in ("size", "name_size", "line_size"):
            v = obj.get(k)
            if isinstance(v, (int, float)) and not (36 <= v <= 260):
                warns.append("%s.%s = %s is outside the usable type scale" % (name, k, v))
    for i, line in enumerate(sb.get("card", {}).get("lines", [])):
        if any(c in str(line) for c in "٠١٢٣٤٥٦٧٨٩"):
            errs.append("card.lines[%d] uses Arabic-Indic digits - use Latin digits" % i)

    for w in warns:
        print("warn: " + w)
    for e in errs:
        print("error: " + e)
    if errs:
        print("\n%d error(s) - fix before rendering." % len(errs))
        return 1
    print("ok: %s is valid (%d section(s), %ss)" % (os.path.basename(path), len(sb.get("sections", [])), dur))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
