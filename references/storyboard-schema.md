# عقد الستوري بورد · storyboard schema

The engine reads exactly this. Unknown keys are ignored; missing optional keys fall back to
the defaults below. All times are seconds, floats. All paths are relative to the folder that
holds `storyboard.json`.

```jsonc
{
  "meta": {
    "slug": "client-name",        // output filename
    "size": [1080, 1920],         // fixed for vertical; the engine assumes 9:16
    "fps": 30,
    "duration": 30.0,             // must equal card.end
    "brief": "one sentence",      // not rendered — for the human reading the file
    "author": "Name",
    "language": "ar",
    "preset": "medium",           // x264 preset; "veryfast" while iterating
    "crf": 19
  },

  "palette": { "ink": "#0b0b0c", "cream": "#f2e8d5", "gold": "#c6a03a", "gold_light": "#e6cb84" },

  "opening": {
    "start": 0.0, "end": 3.0,
    "lines": ["السطر الأول.", "السطر التاني."],   // 1–3 lines; each gets its own slot
    "size": 78,                    // optional
    "rule_y": 880, "text_y": 990   // optional: the gold hairline and the text baseline
  },

  "manifesto": {
    "start": 3.0, "end": 7.0,
    "words": ["أفكر", "أحلل", "أصمم"],   // 2–4 words, one per beat
    "ys": [600, 850, 1100],              // optional; else y0 + i*gap
    "size": 225,
    "x": 984,                            // right edge (RTL)
    "line": "الجملة الصغيرة تحت",         // optional thesis line
    "line_size": 56,
    "dim": 0.18                          // opacity of the already-said words
  },

  "portrait": {
    "start": 7.0, "end": 10.0,
    "image": "assets/portrait.jpg",
    "card": [820, 1025],                 // card size; the image is graded + vignetted
    "y": 760,                            // card centre
    "name": "محمد صادق",
    "name_y": 1450,
    "name_size": 96,
    "role": "مصمم ويب وواجهات",
    "role_size": 48,
    "caps": "MOHAMED SADEK   /   WEB & UI DESIGNER",
    "caps_size": 23
  },

  "sections": [
    {
      "n": "01",
      "ar": "الويب وواجهات المستخدم",
      "en": "WEB & UI-UX",
      "ground": "dark",              // "dark" | "cream"
      "start": 10.0, "end": 13.0,
      "zoom": 1.30,                  // stage scale inside the frame
      "shift": 140,                  // px the stage is pushed down
      "ar_size": 74, "en_size": 22, "n_size": 150,
      "elements": [
        {"type": "browser", "image": "assets/site.jpg", "w": 700, "rot": -2.2, "x": 500, "y": 800},
        {"type": "phone",   "image": "assets/menu.jpg", "w": 300, "rot": 4.5,  "x": 830, "y": 1120}
      ]
    }
  ],

  "turn": {
    "start": 22.0, "end": 24.0,
    "image": "assets/scene.jpg",
    "zoom": 1.35,                    // optional crop-in
    "focus": [0.5, 0.45],            // optional crop centre, fractions of the source
    "lines": ["ده مش شغل.", "ده طريقة بشوف بيها."],
    "ys": [1500, 1620],
    "size": 88,
    "dot_y": 1420
  },

  "card": {
    "start": 24.0, "end": 30.0,
    "name": "محمد صادق", "name_size": 100,
    "role": "مصمم ويب وواجهات", "role_size": 44,
    "lines": ["01000025168", "01062264302"],
    "number_size": 58, "numbers_y": 1090
  },

  "audio": {
    "bpm": 120,
    "drop": 7.0,                                  // must equal portrait.start
    "chords": [["D3","F3","A3"], ["Bb2","D3","F3"], ["F2","A2","C3"], ["C3","E3","G3"]],
    "bass":   ["D2", "Bb1", "F2", "C2"]           // one per chord, any octave
  }
}
```

---

## Element types

| type | Keys | Renders as |
|---|---|---|
| `browser` | `w`, `chrome`, `radius` | a window: chrome bar, three dots (one gold), gold hairline |
| `phone` | `w`, `bezel`, `radius` | a 9:19.5 device, cover-cropped, gold hairline |
| `sheet` | `h` | a board/print at height `h`, hairline edge |
| `frame` | `w`, `h`, `radius` | a video still, cover-cropped |
| `plain` | `w`, `h` | a raw image, no chrome |

All elements accept: `x`, `y` (centre), `rot` (degrees), `shadow` (bool), `blur`,
`shadow_opacity`, `shadow_offset` ([dx, dy]).

Placement is in the 1080×1920 frame **before** the section `zoom` is applied, so a small
change in `zoom` moves everything proportionally. Keep element centres between y 600 and
y 1300 or they leave the frame once zoomed.

---

## Timeline rules the engine enforces

- `opening.end == manifesto.start`, `manifesto.end == portrait.start`,
  `portrait.end == sections[0].start`, `sections[i].end == sections[i+1].start`,
  last section end == `turn.start`, `turn.end == card.start`, `card.end == meta.duration`.
- The audio puts a whoosh at each section start (minus 0.3s) and an impact on it.
- `audio.drop` should equal `portrait.start`; if it does not, the cut and the drop disagree.

---

## Validate before rendering

```bash
python3 scripts/validate.py examples/mohamed-sadek/storyboard.json
```

It checks the tiling above, that every asset exists, and that the numbers are renderable.
