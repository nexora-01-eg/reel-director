# قواعد الإيقاع · shot grammar & pacing

The reel is 30 seconds. That is not a lot of time, so every second is doing one job.
This file is the timing law. Deviate only with a reason you can say out loud.

---

## 1 · The beat map

| Time | Beat | What it must do | What it must not do |
|---|---|---|---|
| 0–3s | opening | one idea, split into two lines, both dying | no logo, no name, no music sting |
| 3–7s | manifesto | three words, one per beat, then the thesis line | no fourth word, no explanation |
| 7–10s | portrait | a face, a name, a role | no biography, no list |
| 10–22s | sections | four proofs, numbered, alternating ground | no captions longer than 4 words |
| 22–24s | turn | work → person, one sentence | no summary, no "thank you" |
| 24–30s | card | name, line, contact | no CTA, no QR, no logo soup |

Compressed versions: 26s (sections 2.5s each), 24s (three sections). Never shorter than 22s —
below that the turn has nowhere to land.

---

## 2 · How long a beat lives

- **A line of Arabic needs 1.1s minimum to be read at 56px, 0.8s at 78px.** Below that you
  are showing type, not saying something.
- **A display word (200px+) needs 0.45s to land** plus 0.5s of hold. That is why three words
  take 3s, not 1.5s.
- **A section needs 2.5s**: 0.5s to stage, 2s to be looked at. At 2s it flickers.
- **The card needs 3s of stillness** at the end. The silence is the point.

## 3 · The cut is the punctuation

- **Hard cut** = a new argument. Use it at 3s (dark → cream), 7s (cream → black, on the drop),
  10s / 13s / 16s / 19s (section to section).
- **No dissolve anywhere.** A dissolve says "these two things are related"; a hard cut says
  "this is the next thing". You want the second.
- **One exception**: the push-in from 6.2s to 7.0s — a slow 4% zoom that hands the eye to the
  cut. That is the only "transition" in the film.

## 4 · Where the drop goes

The drop lands at the first portrait frame, exactly. Before it: no drums, one riser, one
drone. After it: kick on the beat, bass, hats. At the turn: drums out. At the card: one pad.

The audio engine already does this from `audio.drop`. Your only job is to make the visual cut
happen on that same frame. If the drop and the cut disagree by more than 2 frames, it reads
as a mistake.

## 5 · The mute test

Someone scrolling has sound off. Watch the first 3 seconds silent:

- Do the two opening lines make **one** thought? (Not two statements.)
- Is the type big enough to read at 250px wide? If not, raise the size, cut words.
- Does the cream cut at 3s feel like relief? It should — that contrast is the hook.

If it fails silent, it fails.

## 6 · Density rules

- **One idea per frame.** Two competing texts on screen = zero texts read.
- **Never more than 7 words on screen at once**, at any size.
- **Air is a material.** The opening and the card are 80% empty. That is deliberate: it is
  what makes the section screens feel dense and expensive.
- **The gold dot appears 4–5 times** in the whole film, never twice in the same beat. It is a
  heartbeat, not a decoration.

## 7 · What makes it look cheap (avoid all of these)

1. Flat screenshot centred on a flat background.
2. Two mockups at the same rotation.
3. Type that fades in word by word.
4. A drop that lands one beat after the visual cut.
5. A card with a logo, a QR, three phone numbers and a tagline.
6. A section that shows four pieces at once.
7. Grain so strong it reads as compression.
