---
name: reel-director
description: يخرّج ريل عمودي ٣٠ ثانية (1080×1920) من بريف بجملة واحدة + فولدر صور. Use when someone wants a vertical reel, a portfolio film, a brand/launch reel, or asks to "make a reel" from a set of images or screenshots. Produces a real MP4, a poster frame and a storyboard JSON — not a storyboard document.
---

# مخرج الريل · reel-director

**You are not an editor. You are the director.** An editor lays a track under footage.
A director decides what the piece argues, in what order, and what it refuses to do.

This skill turns:

```
brief: one sentence + a folder of images
```

into:

```
storyboard.json  ->  out/reel.mp4 (1080×1920, 30fps, sound, no CTA)
```

The engine is deterministic. Same storyboard, same film, every time. Your job is the
decisions inside the storyboard, and the review of what comes out.

---

## 0 · قبل ما تبدأ · before you start

Read in this order, and only what you need:

| File | Why |
|---|---|
| `references/shot-grammar.md` | the pacing rules: how long a beat lives, where the drop goes |
| `references/camera-verbs.md` | the decision vocabulary — every choice maps to a verb |
| `references/arabic-typography.md` | which faces render, how numbers survive, RTL reveal |
| `references/palette.md` | black / cream / gold, the gold dot, the type scale |
| `references/storyboard-schema.md` | the exact JSON contract the engine reads |

If the brief is missing a load-bearing fact (who is this for, which pieces, what must not
appear, phone/contact details), ask **once**, in one message, then build. Do not stall.

---

## 1 · اقرأ البريف · read the brief

A brief has three things. If one is missing, it is not a brief yet:

1. **Who is this for** — a person, a studio, a product.
2. **What must be believed after watching** — the one claim the reel argues.
3. **What may be shown** — the pieces, and the pieces that must not appear.

Write the claim as one Arabic sentence before touching JSON. If you cannot, the reel
will be a slideshow. Example claims:

- «الراجل ده بيشوف اللي قبل الشكل.» (a designer)
- «المطعم ده مش بيتصور، فمش هيتاكل.» (a restaurant)
- «الاستوديو ده بينفّذ، مش بيرسم موك أب.» (a studio)

---

## 2 · اختار الزاوية · choose the dramatic angle

One angle only. The eight angles that work in 30 seconds:

| Angle | The claim it carries | Opening line shape |
|---|---|---|
| **الملاحظة** | "everyone sees X, I see what makes X" | «الناس بتشوف …» / «أنا بشوف …» |
| **النفي** | "this is not what you think it is" | «ده مش …» |
| **السؤال** | a question the work answers | «إيه اللي …؟» |
| **الوعد** | a promise, then the proof | «هتشوف …» |
| **الأرقام** | scale as authority | «٤ سنين. ٦٠ مشروع.» |
| **الاعتراف** | a confession that buys trust | «غلطت في …» |
| **المقارنة** | before / after, hard cut | «قبل. بعد.» |
| **الاسم** | the name carries it | the name, held, then the work |

Pick one. Two angles in 30 seconds reads as neither.

---

## 3 · قسّم · split into beats

The engine's skeleton is fixed because it is the shape that survives a mute feed:

```
0–3s    opening      a dark ground, one line, then a second line, then it dies
3–7s    manifesto    hard cut to cream, huge type, one word per beat, then the small line
7–10s   portrait     the face, the name typed on with a cursor, the role, the caps line
10–22s  sections     four numbered sections, alternating grounds, real work staged
22–24s  the turn     one full-colour frame, one line that moves work -> person
24–30s  the card     name, one line, contact. held, then out
```

You may compress (26s, 24s) but keep the order. The order is the argument:
**tension → thesis → person → proof → turn → quiet close.**

Section count: 3 or 4. Each 2.5–3s. Never 5 — at 2s each nothing is read.

---

## 4 · قرّر الكاميرا · camera decisions

Every staging choice is a verb from `references/camera-verbs.md`. Write the verb in the
storyboard comment before the numbers. If you cannot name the verb, the shot is decoration.

Minimum per section: one **wide** (browser window / board) + one **detail** (phone frame /
second sheet), overlapped, opposite rotations, so the eye has depth. Never two pieces at
the same rotation. Never a flat screenshot on a flat background — that is a file, not a shot.

---

## 5 · النوع · the type system

- Display Arabic: **Almarai ExtraBold** (bundled). It holds up at 225px and at 56px.
- Body Arabic: **Cairo** at weight 600 (bundled).
- Latin caps: **Inter**, tracked, small, always uppercase — the "system" voice under the Arabic.
- Reveal: **right to left**, by clipping — never per-glyph, never typewriter, never fade-in-word.
- Numbers: **Latin digits**, never Arabic-Indic, never inside an Arabic string. Render them as
  their own text object so a font can never break them.

Full rules and the failure modes: `references/arabic-typography.md`.

---

## 6 · اكتب الستوري بورد · write the storyboard

Copy `examples/mohamed-sadek/storyboard.json` and change it. That file is the reference
implementation — it is the reel that shipped, so it is the known-good shape.

Rules when editing:

- Every `start`/`end` must tile the timeline with no gaps and no overlaps.
- Section `start`s are your cut list. The audio engine puts a whoosh + impact on each one,
  so visuals land on real onsets — do not add "extra cuts" the sound does not answer.
- `zoom` per section: 1.10–1.16 for dense boards, 1.25–1.35 for airy ones. Above 1.4 the
  mockup edges leave the frame and it reads as a crop, not a composition.
- `shift` moves the stage up (positive) when the header needs air.

---

## 7 · اطبع · render

```bash
python3 -m pip install -r requirements.txt        # pillow, numpy
python3 scripts/render_reel.py --storyboard examples/mohamed-sadek/storyboard.json --out out/reel.mp4
```

Options that matter:

```bash
--still 3.2,8.6,17.6     # PNG frames only — check the type before you spend 90s on a render
--poster 8.6             # poster JPG from that second
--from-frame 0 --to-frame 400 --preset veryfast   # half a render, for long reels
```

Requirements: `ffmpeg` on PATH, and Pillow built with **libraqm** (the script says so loudly
if it is missing — Arabic without raqm renders disconnected letters).

---

## 8 · راجع · review — this step is not optional

Rendering is not delivery. Open the stills and look at them:

1. **Arabic, letter by letter**, on the rendered frame — not in the JSON. Check every word
   for a broken join, a clipped tail, a flipped number. You are looking for the failure the
   font makes, not the failure you typed.
2. **Every section**: is there a wide and a detail? Do the rotations oppose? Is any element
   bleeding off the frame mid-word?
3. **The turn**: does the line read against the image at 250px wide (thumbnail test)?
4. **The card**: name, one line, contacts — all legible, nothing else on screen.
5. **The first 3 seconds on mute**: if the two opening lines do not land as one thought, the
   reel is dead before the type.

Fix, re-render the affected range, look again. Report what you checked.

---

## 9 · قواعد صارمة · hard rules

- **No CTA.** No "اكتب كلمة", no follow prompt, no lead magnet, no "DM me". The reel ends
  quiet — that is the whole point. If a client asks for a CTA, put it in the caption, not the film.
- **No voiceover, no avatar, no lip-sync.** This format is type + real work + sound.
- **Every image is the client's own work.** No stock, no other people's designs, no invented
  projects. If a piece is missing, say so and build around it — do not fabricate.
- **Nothing sent anywhere** until the client has seen the render.
- **The reel is not a template with the name swapped.** The angle, the opening lines and the
  turn line are the work. If you reuse last client's sentences, you have made a slideshow.

---

## 10 · المخرجات · what you hand back

```
out/reel.mp4       1080×1920, h264 + aac, ~30s
out/poster.jpg     the frame that sells it in a feed
storyboard.json    the decisions, editable
```

Plus, in words: the angle you chose and why, the verb list per section, and the two things
you would fix with one more hour.

---

## 11 · مثال كامل · worked examples

| Folder | What it proves |
|---|---|
| `examples/mohamed-sadek/` | the shipped reel: a person, four capabilities, a turn to the person, a card |
| `examples/proof/` | the same engine on a different brief: a studio, different angle, different copy, 26s |

Read `examples/proof/storyboard.json` next to `examples/mohamed-sadek/storyboard.json`.
The delta between those two files *is* the skill: the engine never changed.
