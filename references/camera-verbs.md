# أفعال الكاميرا · the camera-decision vocabulary

A shot is a decision, and a decision needs a verb. If you cannot name the verb, the shot is
decoration and it will read as a template.

Sixteen verbs. Each one maps to a concrete choice in the storyboard. Write the verb in the
section comment before you write the numbers.

---

## الحركة · motion

| الفعل | Verb | What it means on screen | In the storyboard |
|---|---|---|---|
| **قرّب** | push in | the frame tightens on one thing; attention is being forced | `zoom` 1.25 → 1.35, or the 4% drift inside a section |
| **ابعد** | pull out | the frame opens; you are showing scale or loneliness | `zoom` 1.05, `shift` down |
| **انزل** | descend | the camera drops to the detail: from the board to the logo, from the site to the menu | `y` +180 on the detail element, wide above it |
| **اطلع** | rise | the reverse: detail first, then the whole thing | detail `y` +200, wide `y` -60 |
| **الف** | turn | the plane rotates; it says "this is an object, not a page" | `rot` ±2–5°, never 0 on both elements |
| **استنى** | hold | nothing moves, longer than comfortable — tension | a beat with no entrance, a still full-bleed frame |

## القطع · cutting

| الفعل | Verb | What it means | In the storyboard |
|---|---|---|---|
| **اقطع** | cut | a new argument starts now | a section boundary; the audio puts an impact there |
| **اقع** | fall | the cut goes to black or to a hard new ground on the drop | `opening.end` = `manifesto.start` = `audio.drop` |
| **ارجع** | return | come back to something already seen, changed | reuse an asset in a later section, different crop |
| **غطّي** | cover | one element is laid over another | phone over browser, sheet over sheet |
| **افتح** | open | reveal by clipping, in reading order | the RTL clip reveal on every display word |

## الحضور · presence

| الفعل | Verb | What it means | In the storyboard |
|---|---|---|---|
| **انت** | you | direct address: the frame speaks to the viewer | the turn line, or an opening line in second person |
| **خاف** | fear | the uncomfortable hold: a claim with no decoration | the dark opening, the full-bleed turn frame |
| **شوف** | look | show the proof, no words over it | a section with a clean stage and no caption |
| **قول** | say | the words carry it, the image steps back | the manifesto, the card |
| **اسكت** | shut up | remove sound and motion; let it end | drums out at the turn, silence at the card |

---

## The five decisions every reel needs

Write these five sentences before the JSON. They are the reel.

1. **الزاوية** — the angle (one of the eight in SKILL.md).
2. **أول فعل** — what the camera does first: usually *اقع* (fall to black) or *خاف* (hold dark).
3. **فعل القسم** — per section: one *قرّب* + one *انزل*, or one *غطّي* + one *الف*.
4. **فعل التحوّل** — at 22s: *انت* over *شوف* — the person over the work.
5. **آخر فعل** — *اسكت*: the card, still, then out.

---

## Worked example — the shipped reel

| Beat | Verb | Concrete |
|---|---|---|
| opening | خاف | dark ground, one hairline, two lines, nothing else |
| manifesto | افتح | three words revealed right-to-left, the earlier ones dimming |
| portrait | انت | the face, the name typed on, the role under it |
| 01 web | غطّي | phone over browser, opposed rotations |
| 02 identity | الف | two boards tilted apart, one over the other |
| 03 motion | انزل | three frames staggered, the middle one closest |
| 04 apps | اطلع | two windows stacked, the front one lower and larger |
| turn | انت | full-bleed colour, one sentence, no motion but a slow settle |
| card | اسكت | name, line, numbers, held, then black |
