# الطباعة العربية · Arabic typography rules

The reel lives or dies on this page. Every rule here was learned by looking at a rendered
frame and finding the mistake.

---

## 1 · The faces

| Role | Face | Why | Never |
|---|---|---|---|
| Display (200px+) | **Almarai ExtraBold** | heavy enough to hold a 225px frame, joins stay clean | no Kufi at display size — the joins collapse into blocks |
| Body (44–78px) | **Cairo** weight 600 | readable at small size, same skeleton as Almarai | no Amiri — naskh at this size reads as a document |
| Latin caps | **Inter**, uppercase, tracked 0.06em | the "system" voice under the Arabic | no condensed faces |

Both are bundled in `fonts/` (SIL Open Font License — see `LICENSES.md`). Do not download
random fonts at render time: a face that lacks the Arabic presentation forms produces
disconnected letters, and you will not notice at 25% zoom.

## 2 · The shaping engine

Arabic must be shaped by a real engine (HarfBuzz via Pillow's libraqm), not by manually
joining presentation forms. The engine does this by passing `direction="rtl"` to Pillow.

**If Pillow has no raqm**, every word renders as isolated letters — the classic broken-Arabic
look. The engine refuses to render rather than ship that. Fix:

```bash
python3 -m pip install --upgrade --force-reinstall pillow
```

Verify: `python3 -c "from PIL import features; print(features.check('raqm'))"` must print `True`.

## 3 · Reveal order

- **Always right-to-left**, because Arabic reads right-to-left. A left-to-right wipe on Arabic
  looks like the word is being erased.
- Implement as a **clip** of the fully-shaped word (the engine does this), never as per-glyph
  animation: per-glyph breaks the joins mid-animation.
- Duration: 0.45–0.5s per word at display size. Faster reads as a glitch.

## 4 · Numbers — the rule that broke once

- Phone numbers, prices, dates: **Latin digits, own text object, `direction="ltr"`**.
- **Never** inside an Arabic string. A font that lacks Arabic-Indic digits will silently
  substitute a Latin glyph of a different width and break the number's spacing.
- Never `٠١٠٠٠٠٢٥١٦٨`. Never a number split across two lines. Never letter-spaced digits
  beyond 0.06em — beyond that the groups stop reading as a phone number.
- Format for humans: `0100 002 5168` in body copy; the raw `01000025168` only when it must be
  dialled/tapped.

## 5 · Punctuation and marks

- Arabic comma `،` not `,`. Arabic question mark `؟`.
- The full stop at the end of a line: **keep it**. It is the period that makes a line sound
  finished. Do not add `!` — it cheapens every line.
- No tatweel padding (`ـ`) to justify a word. Ever.
- Diacritics: only if the word is ambiguous without them. At display size they clutter.

## 6 · Sizing law

| Element | Size at 1080×1920 | Line |
|---|---|---|
| Manifesto word | 200–230px | one word per line |
| Turn line | 80–90px | max 4 words per line |
| Card name | 96–110px | — |
| Section Arabic name | 66–78px (auto-fit to 720px) | max 3 words |
| Opening line | 72–80px | max 5 words |
| Body / role | 44–56px | — |
| Latin caps | 22–24px, tracked | uppercase |

If a section name does not fit 720px at 74px, the engine steps it down 4px at a time.
If it lands under 60px, the name is too long — rewrite it, do not shrink further.

## 7 · The check — do this on the rendered frame

1. Render stills: `--still 3.2,8.6,17.6`
2. Open each PNG. Read every Arabic word **as a word**, left join and right join.
3. Look for: a letter detached from its neighbour, a final form in the middle of a word,
   a tail clipped by the frame edge, a number with uneven spacing.
4. Zoom to 100% on the smallest text (the Latin caps and the role line) — those fail first.
5. Only then render the video.

A wrong letter on a public reel is worse than a late reel. This step is the product.
