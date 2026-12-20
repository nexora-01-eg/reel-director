import type { CSSProperties } from "react";

export type Palette = { ink: string; cream: string; gold: string; gold_light?: string };

export type Element = {
  type: "browser" | "phone" | "sheet" | "frame" | "plain";
  image: string;
  w?: number;
  h?: number;
  x?: number;
  y?: number;
  rot?: number;
  radius?: number;
  chrome?: number;
  bezel?: number;
  shadow?: boolean;
  blur?: number;
  shadow_opacity?: number;
};

export type Section = {
  n: string;
  ar: string;
  en?: string;
  ground?: "dark" | "cream";
  start: number;
  end: number;
  zoom?: number;
  shift?: number;
  ar_size?: number;
  en_size?: number;
  n_size?: number;
  elements: Element[];
  counter?: { value: number; suffix?: string; label?: string };
};

export type Storyboard = {
  meta: { slug: string; size: [number, number]; fps: number; duration: number; preset?: string; crf?: number };
  palette: Palette;
  opening: {
    start: number; end: number; lines: string[]; size?: number;
    rule_y?: number; rule_width?: number; text_y?: number;
  };
  manifesto: {
    start: number; end: number; words: string[]; ys?: number[]; y0?: number; gap?: number;
    size?: number; x?: number; line?: string; line_size?: number; dim?: number;
  };
  portrait: {
    start: number; end: number; image: string; card?: [number, number]; y?: number;
    name: string; name_y?: number; name_size?: number;
    role?: string; role_size?: number; caps?: string; caps_size?: number;
  };
  sections: Section[];
  turn: {
    start: number; end: number; image: string; zoom?: number; focus?: [number, number];
    lines: string[]; ys?: number[]; size?: number; dot_y?: number;
  };
  card: {
    start: number; end: number; name: string; name_size?: number;
    role?: string; role_size?: number; lines?: string[]; number_size?: number; numbers_y?: number;
  };
  audio: { bpm: number; drop: number; chords: string[][]; bass: string[] };
};

export const FONT: Record<"display" | "body" | "latin", string> = {
  display: "Almarai",
  body: "Cairo",
  latin: "Inter",
};

export const num = (v: number | undefined, d: number) => (v === undefined ? d : v);

export const hairline = (color: string, alpha = 0.6): CSSProperties => ({
  position: "absolute",
  background: color,
  opacity: alpha,
});
