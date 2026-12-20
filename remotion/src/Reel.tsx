import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Easing,
} from "remotion";
import type { Element, Section, Storyboard } from "./types";
import { FONT, num } from "./types";

/* ------------------------------------------------------------------ type */

const useF = () => {
  const { fps } = useVideoConfig();
  return (t: number) => Math.round(t * fps);
};

const easeOut = Easing.bezier(0.22, 1, 0.36, 1);
const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

const p = (frame: number, a: number, b: number) =>
  b <= a ? (frame >= b ? 1 : 0) : Math.min(1, Math.max(0, (frame - a) / (b - a)));

/** RTL clip reveal: opens from the right edge leftwards, exactly like the Pillow path. */
const Reveal: React.FC<{ progress: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  progress,
  children,
  style,
}) => (
  <div
    dir="rtl"
    style={{
      clipPath: `inset(0 0 0 ${(1 - progress) * 100}%)`,
      WebkitClipPath: `inset(0 0 0 ${(1 - progress) * 100}%)`,
      ...style,
    }}
  >
    {children}
  </div>
);

const GoldDot: React.FC<{ size?: number; opacity?: number }> = ({ size = 9, opacity = 1 }) => (
  <div
    style={{
      width: size * 2,
      height: size * 2,
      borderRadius: "50%",
      background: "var(--gold)",
      boxShadow: "0 0 14px rgba(198,160,58,.85)",
      opacity,
    }}
  />
);

const Grain: React.FC<{ seed?: number }> = ({ seed = 1 }) => (
  <AbsoluteFill
    style={{
      opacity: 0.05,
      mixBlendMode: "overlay",
      backgroundImage:
        "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' seed='" +
        seed +
        "'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23n)'/%3E%3C/svg%3E\")",
      pointerEvents: "none",
    }}
  />
);

const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.62 }) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 38%, rgba(0,0,0,${strength}) 100%)`,
      pointerEvents: "none",
    }}
  />
);

/* ------------------------------------------------------------------ fonts */

export const FontLoader: React.FC = () => (
  <style>{`
    @font-face { font-family: 'Almarai'; src: url('${staticFile("fonts/Almarai-ExtraBold.ttf")}') format('truetype'); font-weight: 800; font-display: block; }
    @font-face { font-family: 'Cairo'; src: url('${staticFile("fonts/Cairo.ttf")}') format('truetype'); font-weight: 400 700; font-display: block; }
    @font-face { font-family: 'Inter'; src: url('${staticFile("fonts/Inter.ttf")}') format('truetype'); font-weight: 100 900; font-display: block; }
    * { -webkit-font-smoothing: antialiased; }
  `}</style>
);

/* ------------------------------------------------------------------ opening */

const Opening: React.FC<{ sb: Storyboard }> = ({ sb }) => {
  const f = useCurrentFrame();
  const F = useF();
  const b = sb.opening;
  const total = F(b.end - b.start);
  const ruleP = p(f, F(0.2), F(0.75));
  const ruleFade = 1 - p(f, total - F(0.45), total - F(0.05));
  const span = (b.end - b.start - 0.4) / b.lines.length;

  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, #0e0e10 0%, #060607 100%)` }}>
      <div
        style={{
          position: "absolute",
          top: num(b.rule_y, 880) - 1,
          left: "50%",
          width: num(b.rule_width, 520) * ruleP,
          height: 2,
          transform: "translateX(-50%)",
          background: "var(--gold)",
          opacity: 0.86 * ruleFade,
        }}
      />
      {b.lines.map((line, i) => {
        const a0 = F(0.7 + i * span);
        const a1 = a0 + F(0.28);
        const out0 = a1 + F(span * 0.55);
        const alpha = p(f, a0, a1) * (1 - p(f, out0, out0 + F(0.26)));
        const rise = 14 * interpolate(p(f, a0, a1), [0, 1], [0, 1], { easing: easeOut });
        return (
          <div
            key={i}
            dir="rtl"
            style={{
              position: "absolute",
              top: num(b.text_y, 990) - rise,
              width: "100%",
              textAlign: "center",
              fontFamily: FONT.body,
              fontWeight: 600,
              fontSize: num(b.size, 78),
              color: "var(--cream)",
              opacity: alpha,
              transform: "translateY(-50%)",
            }}
          >
            {line}
          </div>
        );
      })}
      <Grain seed={1} />
      <Vignette strength={0.5} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ manifesto */

const Manifesto: React.FC<{ sb: Storyboard }> = ({ sb }) => {
  const f = useCurrentFrame();
  const F = useF();
  const b = sb.manifesto;
  const start = 0;
  const end = F(b.end - b.start);
  const step = (b.end - b.start - (b.line ? 0.9 : 0.2)) / b.words.length;
  const ys = b.ys ?? b.words.map((_, i) => num(b.y0, 600) + i * num(b.gap, 250));
  const lt = end - F(0.95);
  const lineA = p(f, lt, lt + F(0.3));

  return (
    <AbsoluteFill style={{ background: "var(--cream)" }}>
      {b.words.map((w, i) => {
        const t0 = start + F(0.05 + i * step);
        if (f < t0 - 1) return null;
        const prog = easeOut(p(f, t0, t0 + F(0.5)));
        const next = i + 1 < b.words.length ? start + F(0.05 + (i + 1) * step) : Infinity;
        const alpha = i + 1 === b.words.length || f < next ? 1 : num(b.dim, 0.18);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              top: ys[i],
              right: 1080 - num(b.x, 984),
              transform: "translateY(-50%)",
            }}
          >
            <Reveal progress={prog} style={{ opacity: alpha }}>
              <div
                style={{
                  fontFamily: FONT.display,
                  fontWeight: 800,
                  fontSize: num(b.size, 225),
                  lineHeight: 1,
                  color: "var(--ink)",
                  whiteSpace: "nowrap",
                }}
              >
                {w}
              </div>
            </Reveal>
          </div>
        );
      })}
      {b.line ? (
        <div
          style={{
            position: "absolute",
            top: ys[ys.length - 1] + 230,
            right: 1080 - num(b.x, 984),
            transform: "translateY(-50%)",
            opacity: lineA,
            display: "flex",
            alignItems: "center",
            gap: 18,
          }}
        >
          <GoldDot size={9} opacity={lineA} />
        </div>
      ) : null}
      {b.line ? (
        <div
          dir="rtl"
          style={{
            position: "absolute",
            top: ys[ys.length - 1] + 310,
            right: 1080 - num(b.x, 984),
            transform: "translateY(-50%)",
            fontFamily: FONT.body,
            fontWeight: 600,
            fontSize: num(b.line_size, 56),
            color: "var(--ink)",
            opacity: lineA,
          }}
        >
          {b.line}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ portrait */

const Portrait: React.FC<{ sb: Storyboard }> = ({ sb }) => {
  const f = useCurrentFrame();
  const F = useF();
  const b = sb.portrait;
  const [cw, ch] = b.card ?? [820, 1025];
  const cy = num(b.y, 760);
  const cardIn = easeOut(p(f, 0, F(0.45)));
  const typeP = easeInOut(p(f, F(0.5), F(1.3)));
  const roleA = p(f, F(1.42), F(1.78));
  const capsA = p(f, F(1.95), F(2.35));
  const ny = num(b.name_y, 1450);
  const cursorOn = typeP < 1 || (f / 15) % 1 < 0.5;

  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, #0e0e10 0%, #060607 100%)` }}>
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse 60% 40% at 50% 36%, rgba(198,160,58,.22) 0%, rgba(198,160,58,0) 70%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: cy,
          left: "50%",
          width: cw,
          height: ch,
          transform: `translate(-50%, -50%) scale(${1 + 0.03 * (1 - cardIn)})`,
          opacity: cardIn,
          borderRadius: 4,
          overflow: "hidden",
          boxShadow: "0 40px 90px rgba(0,0,0,.7)",
          border: "1px solid rgba(230,203,132,.45)",
        }}
      >
        <Img
          src={staticFile(b.image)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            filter: "contrast(1.18) brightness(.82) saturate(.86)",
          }}
        />
        {/* crush the backdrop: dark ring outside the subject, gold rim inside the edge */}
        <AbsoluteFill
          style={{
            background:
              "radial-gradient(ellipse 46% 44% at 50% 48%, rgba(0,0,0,0) 42%, rgba(6,6,7,.94) 78%)",
          }}
        />
        <AbsoluteFill
          style={{
            background:
              "radial-gradient(ellipse 52% 50% at 50% 48%, rgba(198,160,58,.16) 52%, rgba(198,160,58,0) 62%)",
          }}
        />
        <AbsoluteFill
          style={{
            background: "linear-gradient(180deg, rgba(6,6,7,.55) 0%, rgba(6,6,7,0) 30%, rgba(6,6,7,.35) 100%)",
          }}
        />
      </div>

      <div
        style={{
          position: "absolute",
          top: ny,
          left: 0,
          right: 0,
          transform: "translateY(-50%)",
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          gap: 10,
        }}
      >
        <Reveal progress={typeP}>
          <div
            style={{
              fontFamily: FONT.display,
              fontWeight: 800,
              fontSize: num(b.name_size, 96),
              color: "var(--cream)",
              whiteSpace: "nowrap",
            }}
          >
            {b.name}
          </div>
        </Reveal>
        <div
          style={{
            width: 6,
            height: num(b.name_size, 96) * 0.86,
            background: "var(--gold)",
            opacity: cursorOn ? 1 : 0,
            marginRight: 4,
          }}
        />
      </div>

      {b.role ? (
        <div
          dir="rtl"
          style={{
            position: "absolute",
            top: ny + 100,
            width: "100%",
            textAlign: "center",
            transform: "translateY(-50%)",
            fontFamily: FONT.body,
            fontWeight: 600,
            fontSize: num(b.role_size, 48),
            color: "var(--gold-light)",
            opacity: roleA,
          }}
        >
          {b.role}
        </div>
      ) : null}

      {b.caps ? (
        <div
          dir="ltr"
          style={{
            position: "absolute",
            top: ny + 180,
            width: "100%",
            textAlign: "center",
            transform: "translateY(-50%)",
            fontFamily: FONT.latin,
            fontWeight: 400,
            fontSize: num(b.caps_size, 23),
            letterSpacing: "0.06em",
            color: "var(--cream)",
            opacity: 0.62 * capsA,
          }}
        >
          {b.caps}
        </div>
      ) : null}
      <Grain seed={2} />
      <Vignette strength={0.55} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ sections */

const ElementView: React.FC<{ el: Element }> = ({ el }) => {
  const kind = el.type ?? "plain";
  const common: React.CSSProperties = {
    position: "absolute",
    left: num(el.x, 540),
    top: num(el.y, 960),
    transform: `translate(-50%, -50%) rotate(${num(el.rot, 0)}deg)`,
    boxShadow: el.shadow === false ? "none" : "0 24px 60px rgba(0,0,0,.55)",
  };

  if (kind === "browser") {
    const w = num(el.w, 700);
    const chrome = num(el.chrome, 44);
    return (
      <div style={{ ...common, width: w, borderRadius: num(el.radius, 20), overflow: "hidden", background: "#171719", border: "1px solid rgba(230,203,132,.32)" }}>
        <div style={{ height: chrome, background: "#171719", position: "relative", borderBottom: "1px solid rgba(198,160,58,.35)" }}>
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: 20 + i * 20,
                top: chrome / 2 - 4,
                width: 8,
                height: 8,
                borderRadius: 4,
                background: i === 2 ? "var(--gold)" : "#46464a",
              }}
            />
          ))}
        </div>
        <Img src={staticFile(el.image)} style={{ width: w, display: "block" }} />
      </div>
    );
  }

  if (kind === "phone") {
    const w = num(el.w, 300);
    const bezel = num(el.bezel, 11);
    const sw = w - bezel * 2;
    const sh = (sw * 19.5) / 9;
    return (
      <div
        style={{
          ...common,
          width: w,
          padding: bezel,
          borderRadius: num(el.radius, 46),
          background: "#0a0a0b",
          border: "1px solid rgba(230,203,132,.45)",
        }}
      >
        <Img
          src={staticFile(el.image)}
          style={{ width: sw, height: sh, objectFit: "cover", borderRadius: num(el.radius, 46) - bezel, display: "block" }}
        />
      </div>
    );
  }

  if (kind === "sheet") {
    const h = num(el.h, 900);
    return (
      <div style={{ ...common, height: h, border: "1px solid rgba(230,203,132,.35)" }}>
        <Img src={staticFile(el.image)} style={{ height: h, display: "block" }} />
      </div>
    );
  }

  if (kind === "frame") {
    const w = num(el.w, 300);
    const h = num(el.h, (w * 16) / 9);
    return (
      <div style={{ ...common, width: w, height: h, borderRadius: num(el.radius, 6), overflow: "hidden" }}>
        <Img src={staticFile(el.image)} style={{ width: w, height: h, objectFit: "cover", display: "block" }} />
      </div>
    );
  }

  const w = num(el.w, 600);
  return (
    <div style={common}>
      <Img src={staticFile(el.image)} style={{ width: w, display: "block" }} />
    </div>
  );
};

const Counter: React.FC<{ value: number; suffix?: string; label?: string; progress: number }> = ({
  value,
  suffix,
  label,
  progress,
}) => {
  const shown = Math.round(value * progress);
  return (
    <div style={{ display: "flex", alignItems: "baseline", gap: 10, opacity: progress }}>
      <span style={{ fontFamily: FONT.latin, fontWeight: 500, fontSize: 96, color: "var(--gold)", letterSpacing: "-0.02em" }}>
        {shown}
        {suffix ?? ""}
      </span>
      {label ? (
        <span dir="rtl" style={{ fontFamily: FONT.body, fontWeight: 600, fontSize: 34, color: "var(--cream)", opacity: 0.8 }}>
          {label}
        </span>
      ) : null}
    </div>
  );
};

const SectionBeat: React.FC<{ sb: Storyboard; sec: Section }> = ({ sb, sec }) => {
  const f = useCurrentFrame();
  const F = useF();
  const light = (sec.ground ?? "dark") === "cream";
  const ink = light ? sb.palette.ink : sb.palette.cream;
  const gold = light ? "#96741e" : sb.palette.gold;
  const total = F(sec.end - sec.start);

  const nA = easeOut(p(f, 0, F(0.3)));
  const arP = easeOut(p(f, F(0.06), F(0.46)));
  const enA = easeOut(p(f, F(0.18), F(0.52)));
  const ruleA = p(f, F(0.1), F(0.45)) * 0.7;
  const stageP = easeOut(p(f, F(0.1), F(0.55)));
  const zoom = num(sec.zoom, 1.25) * (1 + 0.018 * Math.min(1, Math.max(0, (f / 30 - 0.5) / 2.5)));
  const shift = num(sec.shift, 140);
  const counterP = easeOut(p(f, F(0.4), Math.min(total - 5, F(1.9))));

  return (
    <AbsoluteFill style={{ background: light ? sb.palette.cream : "linear-gradient(180deg,#0e0e10 0%,#060607 100%)" }}>
      <div
        style={{
          position: "absolute",
          left: 96,
          top: 110,
          fontFamily: FONT.latin,
          fontWeight: 300,
          fontSize: num(sec.n_size, 150),
          color: gold,
          opacity: nA,
          letterSpacing: "-0.02em",
        }}
      >
        {sec.n}
      </div>
      <div
        style={{
          position: "absolute",
          right: 1080 - 984,
          top: 140,
          maxWidth: 720,
        }}
      >
        <Reveal progress={arP}>
          <div
            style={{
              fontFamily: FONT.display,
              fontWeight: 800,
              fontSize: num(sec.ar_size, 74),
              color: ink,
              whiteSpace: "nowrap",
            }}
          >
            {sec.ar}
          </div>
        </Reveal>
        {sec.en ? (
          <div
            dir="ltr"
            style={{
              textAlign: "right",
              fontFamily: FONT.latin,
              fontSize: num(sec.en_size, 22),
              letterSpacing: "0.06em",
              color: gold,
              opacity: enA,
              marginTop: 6,
            }}
          >
            {sec.en}
          </div>
        ) : null}
      </div>
      <div style={{ position: "absolute", left: 96, top: 368, width: 984 - 96, height: 1, background: gold, opacity: ruleA }} />

      <div
        style={{
          position: "absolute",
          inset: 0,
          transform: `translateY(${50 * (1 - stageP)}px) scale(${zoom}) translateY(${shift}px)`,
          opacity: stageP,
        }}
      >
        {sec.elements.map((el, i) => (
          <ElementView key={i} el={el} />
        ))}
      </div>

      {sec.counter ? (
        <div style={{ position: "absolute", left: 96, bottom: 150 }}>
          <Counter value={sec.counter.value} suffix={sec.counter.suffix} label={sec.counter.label} progress={counterP} />
        </div>
      ) : null}

      {!light ? <Grain seed={3} /> : null}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ turn */

const Turn: React.FC<{ sb: Storyboard }> = ({ sb }) => {
  const f = useCurrentFrame();
  const F = useF();
  const b = sb.turn;
  const total = F(b.end - b.start);
  const scale = 1.06 - 0.06 * easeOut(p(f, 0, total));
  const ys = b.ys ?? [1500, 1620];
  const [fx, fy] = b.focus ?? [0.5, 0.5];
  const z = b.zoom ?? 1;

  return (
    <AbsoluteFill style={{ background: "#040405", overflow: "hidden" }}>
      <Img
        src={staticFile(b.image)}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale * z})`,
          transformOrigin: `${fx * 100}% ${fy * 100}%`,
          filter: "brightness(.9)",
        }}
      />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,4,5,.25) 0%, rgba(4,4,5,.15) 35%, rgba(4,4,5,.92) 100%)" }} />
      {b.lines.map((line, i) => {
        const a = easeOut(p(f, F(0.22 + i * 0.33), F(0.55 + i * 0.33)));
        return (
          <div
            key={i}
            dir="rtl"
            style={{
              position: "absolute",
              top: ys[i] - 16 * a,
              width: "100%",
              textAlign: "center",
              transform: "translateY(-50%)",
              fontFamily: FONT.display,
              fontWeight: 800,
              fontSize: num(b.size, 88),
              color: "var(--cream)",
              opacity: a,
              textShadow: "0 4px 30px rgba(0,0,0,.65)",
            }}
          >
            {line}
          </div>
        );
      })}
      <div style={{ position: "absolute", top: num(b.dot_y, 1420), left: "50%", transform: "translate(-50%,-50%)" }}>
        <GoldDot size={9} opacity={p(f, F(0.85), F(1.15))} />
      </div>
      <Grain seed={4} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ card */

const Card: React.FC<{ sb: Storyboard }> = ({ sb }) => {
  const f = useCurrentFrame();
  const F = useF();
  const b = sb.card;
  const total = F(b.end - b.start);
  const frameA = easeOut(p(f, 0, F(0.4)));
  const dotA = p(f, F(0.15), F(0.5));
  const nameA = easeOut(p(f, F(0.25), F(0.65)));
  const ruleA = p(f, F(0.45), F(0.75));
  const roleA = p(f, F(0.55), F(0.9));
  const y0 = num(b.numbers_y, 1090);
  const fade = p(f, total - F(1.1), total);

  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg,#0e0e10 0%,#060607 100%)" }}>
      <div
        style={{
          position: "absolute",
          inset: 64,
          border: "1px solid var(--gold)",
          opacity: 0.28 * frameA,
        }}
      />
      <div style={{ position: "absolute", top: 620, left: "50%", transform: "translate(-50%,-50%)" }}>
        <GoldDot size={9} opacity={dotA} />
      </div>
      <div
        dir="rtl"
        style={{
          position: "absolute",
          top: 760,
          width: "100%",
          textAlign: "center",
          transform: "translateY(-50%)",
          fontFamily: FONT.display,
          fontWeight: 800,
          fontSize: num(b.name_size, 100),
          color: "var(--cream)",
          opacity: nameA,
        }}
      >
        {b.name}
      </div>
      <div style={{ position: "absolute", top: 860, left: "50%", transform: "translateX(-50%)", width: 200 * ruleA, height: 1, background: "var(--gold)", opacity: 0.8 }} />
      {b.role ? (
        <div
          dir="rtl"
          style={{
            position: "absolute",
            top: 920,
            width: "100%",
            textAlign: "center",
            transform: "translateY(-50%)",
            fontFamily: FONT.body,
            fontWeight: 600,
            fontSize: num(b.role_size, 44),
            color: "var(--gold-light)",
            opacity: roleA,
          }}
        >
          {b.role}
        </div>
      ) : null}
      {(b.lines ?? []).map((line, i) => (
        <div
          key={i}
          dir="ltr"
          style={{
            position: "absolute",
            top: y0 + i * 90,
            width: "100%",
            textAlign: "center",
            transform: "translateY(-50%)",
            fontFamily: FONT.latin,
            fontWeight: 400,
            fontSize: num(b.number_size, 58),
            letterSpacing: "0.02em",
            color: "var(--cream)",
            opacity: p(f, F(0.7 + i * 0.15), F(1.05 + i * 0.15)),
          }}
        >
          {line}
        </div>
      ))}
      <AbsoluteFill style={{ background: "#000", opacity: fade }} />
      <Grain seed={5} />
      <Vignette strength={0.5} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ composition */

export const Reel: React.FC<Storyboard> = (sb) => {
  const F = useF();
  const css = `
    :root, body { --ink: ${sb.palette.ink}; --cream: ${sb.palette.cream}; --gold: ${sb.palette.gold}; --gold-light: ${sb.palette.gold_light ?? sb.palette.gold}; }
    body { margin: 0; background: ${sb.palette.ink}; }
  `;

  return (
    <AbsoluteFill style={{ backgroundColor: sb.palette.ink }}>
      <style>{css}</style>
      <FontLoader />
      <Audio src={staticFile("music.wav")} />
      <Sequence from={F(sb.opening.start)} durationInFrames={F(sb.opening.end - sb.opening.start)} name="opening">
        <Opening sb={sb} />
      </Sequence>
      <Sequence from={F(sb.manifesto.start)} durationInFrames={F(sb.manifesto.end - sb.manifesto.start)} name="manifesto">
        <Manifesto sb={sb} />
      </Sequence>
      <Sequence from={F(sb.portrait.start)} durationInFrames={F(sb.portrait.end - sb.portrait.start)} name="portrait">
        <Portrait sb={sb} />
      </Sequence>
      {sb.sections.map((sec, i) => (
        <Sequence key={i} from={F(sec.start)} durationInFrames={F(sec.end - sec.start)} name={`section ${sec.n}`}>
          <SectionBeat sb={sb} sec={sec} />
        </Sequence>
      ))}
      <Sequence from={F(sb.turn.start)} durationInFrames={F(sb.turn.end - sb.turn.start)} name="turn">
        <Turn sb={sb} />
      </Sequence>
      <Sequence from={F(sb.card.start)} durationInFrames={F(sb.card.end - sb.card.start)} name="card">
        <Card sb={sb} />
      </Sequence>
    </AbsoluteFill>
  );
};
