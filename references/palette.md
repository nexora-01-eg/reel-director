# الهوية اللونية · palette & motif

Three colours, one dot. That is the whole system, and its discipline is what makes it read
as authored rather than assembled.

---

## 1 · The three

| Token | Hex | Use |
|---|---|---|
| `ink` | `#0b0b0c` | the dark ground. Never pure black — pure black clips the grain and looks like a dead file |
| `cream` | `#f2e8d5` | the light ground, and the primary type colour on dark |
| `gold` | `#c6a03a` | the accent: rules, the dot, section numbers, the cursor |
| `gold_light` | `#e6cb84` | gold for small text on dark (the role line) — `gold` at 44px is too dim |

Derived values the engine computes itself:

- **gold on cream** = `#96741e` (the raw gold vibrates on cream; step it down).
- **cream at 62%** for the Latin caps — never 100%, it competes with the name.

## 2 · The grounds alternate

```
opening  dark
manifesto cream   <- the relief cut
portrait dark
01 dark
02 cream
03 dark
04 cream
turn     full colour (the only image-led frame)
card     dark
```

Alternating is not decoration: it is how the viewer knows a section started without a label.
Never two cream sections in a row, never three darks.

## 3 · The gold dot

The motif. A 7–9px gold circle, appears **4–5 times in the whole film**:

1. after the manifesto thesis line
2. above the turn line
3. above the name on the card

Never twice in the same beat, never as a bullet in a list, never animated with a bounce.
It is a heartbeat: it should feel like it was always there.

## 4 · Contrast law

- Cream on ink: yes. Ink on cream: yes. Gold on ink: only above 40px or as a 1px rule.
- Gold on cream: only the stepped-down `#96741e`, and only for numbers/rules.
- **Never** gold text on an image. If a line sits on a photo, it is cream, with the image
  darkened to at least 55% under it (the engine's turn beat does this with a gradient).

## 5 · Texture

- **Grain**: 16/255 alpha, regenerated every 8 frames, dark grounds only. It stops flat
  colour fields from banding on phone screens.
- **Vignette**: 50% at the corners on dark beats, none on cream. Cream stays clean.
- **Shadows**: blur 24–40, opacity 110–170, offset (0, 14–24). One light source, always above.

## 6 · What breaks the palette

1. A brand's own colour leaking into the frame at full strength (a red logo, a blue button).
   Stage it inside a device frame so the frame — not the screen — carries the colour.
2. Gold gradients. Gold is flat. A gradient reads as 2010.
3. Two accent colours. There is one accent. If the work has a strong colour, that colour is
   the exception and it lives inside the mockup, not in the type.
4. Cream at 100% for everything: then nothing is the accent. Caps at 62%, body at 100%,
   role in `gold_light`.

## 7 · Per-client override

The palette is a parameter (`palette` in the storyboard). Swap the three values and the whole
film re-skins — but keep the **relationship**: one dark, one light, one accent that appears
five times. A reel with four colours has no identity.
