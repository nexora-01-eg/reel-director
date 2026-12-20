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

## 0.5 · القواعد الأربعة · the four rules — these are the default, not an option

A reel is not a thing that moves. It is a thing that **holds**. Every render this skill
makes follows these four unless the brief says otherwise in writing:

1. **تقف، وتخلص وهي واقفة.** A frame earns at least **two seconds**. The last shot holds
   with **nothing on it** — no card, no logo, no contact block. If the film ends on a card,
   the card is the loudest thing in it, and you spent the ending on furniture.
2. **وري الفكرة، مش النتيجة.** Show the premise, never the conclusion. Delete the line that
   explains what the viewer just saw. If a card says what the image already says, cut the
   card. Numbered section headers and counters are explanation; the work argues for itself.
3. **كل حاجة في الكادر اتعملت للقطعة دي.** One lighting decision and one material decision
   govern every frame. Real material, not type cards pretending to be images. At least one
   beat is full bleed with the work filling the screen.
4. **يا إنسان بيتكلم، يا محدش.** One human voice with nothing under it, or no voice at all —
   and if it is silent, it is **truly silent**: no bed, no beat track, no -15 dB wallpaper.
   Never a voice reading a list of features.

Two consequences that catch people:

- **Vary the holds.** Equal beats are a metronome. The strongest piece gets five seconds, the
  weakest gets two. A film with nine identical cuts has no emphasis and therefore no argument.
- **Silence is a decision, not a missing file.** A silent film with a music bed under it is
  the worst of both: it reads as a slideshow that could not commit.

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

Two paths read the **same** `storyboard.json`. Pick one; the film should be the same film.

**Path A — Pillow + ffmpeg (default, no Node).** Deterministic, no browser, works anywhere.

```bash
python3 -m pip install -r requirements.txt        # pillow, numpy
python3 scripts/render_reel.py --storyboard examples/mohamed-sadek/storyboard-v2.json --out out/reel.mp4
```

**Path B — Remotion (React, when Node 18+ is on the machine).** Real compositions: type
reveals, transitions, the gold dot, counters, camera moves, all as React components driven by
the storyboard's timings. Renders through headless Chrome, so **Arabic shapes correctly**.

```bash
cd remotion && npm install
node scripts/prepare-assets.mjs ../examples/mohamed-sadek/storyboard-v2.json
npx remotion render src/index.ts Reel out/reel.mp4 --props=storyboard.props.json --concurrency=1
```

**Where the Remotion path actually stands.** The compositions are written (`remotion/src/Reel.tsx`:
opening, manifesto, portrait, section beats, counters, the turn, the card, grain, vignette, audio,
all driven by the same storyboard timings) and shaping is proven: a still rendered through headless
Chrome at frame 258 shows the Arabic joined correctly, so the one risk that mattered is cleared.
The **full Remotion video render has not completed** on the machine this was built on (one core,
`--concurrency=1`, slower than the Pillow path for a film that is mostly holds). So the Pillow path
is the default and the Remotion path is the one you verify before you trust.

Choose B when the piece needs motion that is actually animated (a counter counting, a camera
move, a live type reveal) or when you want the storyboard editable in React. Choose A when
there is no Node, when the machine has one core (Remotion wants `--concurrency=1` there and is
still slower than A), or when the piece is holds and stills — which, under rule 1, most of it is.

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

Then **measure it instead of arguing about it**:

```bash
python3 scripts/check_holds.py examples/mohamed-sadek/storyboard-v2.json --video out/reel.mp4
```

It prints every frame's hold, the **longest hold**, how many **cuts are under two seconds**,
whether the last frame is clean, and every Arabic string in the storyboard (flagging any that
carries tracking — tracking breaks the joins and is the defect this skill has already shipped
once). Exit code 1 means something to fix. Quote those numbers in the delivery: a render is
judged, not defended.

---

## 9 · قواعد صارمة · hard rules

- **No CTA.** No "اكتب كلمة", no follow prompt, no lead magnet, no "DM me". The reel ends
  quiet — that is the whole point. If a client asks for a CTA, put it in the caption, not the film.
- **No voiceover, no avatar, no lip-sync.** One human voice or silence — never a machine
  reading a feature list (rule 4).
- **Never end on the contact card.** The numbers belong in the caption. Rule 1 owns the ending.
- **Every image is the client's own work.** No stock, no other people's designs, no invented
  projects. If a piece is missing, say so and build around it — do not fabricate.
- **Nothing sent anywhere** until the client has seen the render.
- **The reel is not a template with the name swapped.** The angle, the opening lines and the
  turn line are the work. If you reuse last client's sentences, you have made a slideshow.

---

## 10 · المخرجات · what you hand back

```
out/reel.mp4       1080×1920, h264 (+ aac only if a human speaks), under 30s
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
