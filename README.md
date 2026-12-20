# مخرج الريل · reel-director

A working skill that turns **one sentence + a folder of images** into a directed
**1080×1920 vertical reel**: storyboard JSON in, MP4 out. Arabic-first, black/cream/gold,
ends without a CTA.

Not a document about directing reels. A package an agent loads and runs.

```
brief  ->  storyboard.json  ->  out/reel.mp4  +  out/poster.jpg
```

---

## Install

Works with Claude Code, Codex, OpenCode — anything that loads a `SKILL.md`.

```bash
git clone https://github.com/nexora-01-eg/reel-director.git
# then either drop the folder into your skills directory, or point the agent at SKILL.md
```

Requirements:

```bash
python3 -m pip install -r requirements.txt   # pillow, numpy
ffmpeg -version                              # must be on PATH
python3 -c "from PIL import features; print(features.check('raqm'))"   # must print True
```

If `raqm` prints `False`, Arabic will render with disconnected letters. Fix:
`python3 -m pip install --upgrade --force-reinstall pillow`.

---

## Run it

```bash
# 1. check the storyboard
python3 scripts/validate.py examples/mohamed-sadek/storyboard.json

# 2. look at the type before you spend a render
python3 scripts/render_reel.py --storyboard examples/mohamed-sadek/storyboard.json --still 3.2,8.6,17.6

# 3. render
python3 scripts/render_reel.py --storyboard examples/mohamed-sadek/storyboard.json --out out/reel.mp4 --poster 8.6
```

Long reels on a slow machine — render in halves and join:

```bash
python3 scripts/render_reel.py --storyboard examples/proof/storyboard.json --out out/a.mp4 --from-frame 0   --to-frame 400 --preset veryfast
python3 scripts/render_reel.py --storyboard examples/proof/storyboard.json --out out/b.mp4 --from-frame 400 --to-frame 780 --preset veryfast
```

---

## What's inside

```
SKILL.md                        the instructions an agent loads
references/shot-grammar.md      pacing law: beat map, cut rules, density
references/camera-verbs.md      16 verbs (انزل / اقع / انت / خاف …) -> storyboard keys
references/arabic-typography.md faces, RTL reveal, the number rule, the check
references/palette.md           black/cream/gold, the gold dot, contrast law
references/storyboard-schema.md the JSON contract
brief-template.md               what the client fills in
scripts/reel_engine.py          the renderer: type system, beats, staging
scripts/make_audio.py           the soundtrack, synthesised (no samples, no licensing)
scripts/render_reel.py          the CLI
scripts/validate.py             checks a storyboard before you render it
examples/mohamed-sadek/         the shipped reel + its storyboard + its assets
examples/proof/                 a second, different reel on the same engine (26s, studio)
docs/                           the landing page (GitHub Pages)
fonts/                          Almarai, Cairo, Inter (SIL OFL)
```

---

## The two examples

| | `mohamed-sadek` | `proof` |
|---|---|---|
| Subject | a person | a studio |
| Length | 30s | 26s |
| Opening | «الناس بتشوف الشكل.» | «المطعم اللي مش بيتصور.» |
| Words | أفكر / أحلل / أصمم | نقرأ / نرسم / ننفّذ |
| Sections | web, identity, motion, apps | F&B, e-commerce, identity, platforms |
| Card | name + two numbers | studio + site + one number |

Same engine. Diff the two storyboards — the delta is the craft.

---

## Licence

Code: MIT. Fonts: SIL Open Font License (see `LICENSES.md`).
The work shown in the examples belongs to its author; replace the assets with your own.
