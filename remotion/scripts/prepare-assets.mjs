#!/usr/bin/env node
/**
 * prepare-assets.mjs — stage one example so Remotion can render it.
 *
 *   node scripts/prepare-assets.mjs ../examples/proof/storyboard.json
 *
 * Copies every image the storyboard names into public/assets/ (keeping the relative
 * paths), copies the fonts into public/fonts/, and generates music.wav with the same
 * Python synth the ffmpeg path uses — so both paths play the identical track.
 */
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const remotionDir = resolve(here, "..");
const repoRoot = resolve(remotionDir, "..");
const publicDir = join(remotionDir, "public");

const sbPath = process.argv[2];
if (!sbPath) {
  console.error("usage: node scripts/prepare-assets.mjs <storyboard.json>");
  process.exit(2);
}
const abs = resolve(process.cwd(), sbPath);
const sb = JSON.parse(readFileSync(abs, "utf8"));
const sbDir = dirname(abs);

const images = new Set();
if (sb.portrait?.image) images.add(sb.portrait.image);
if (sb.turn?.image) images.add(sb.turn.image);
for (const sec of sb.sections ?? []) for (const el of sec.elements ?? []) if (el.image) images.add(el.image);

mkdirSync(join(publicDir, "assets"), { recursive: true });
mkdirSync(join(publicDir, "fonts"), { recursive: true });

for (const rel of images) {
  const from = resolve(sbDir, rel);
  const to = join(publicDir, rel);
  if (!existsSync(from)) {
    console.error("missing asset:", from);
    process.exit(1);
  }
  mkdirSync(dirname(to), { recursive: true });
  copyFileSync(from, to);
}
console.log(`staged ${images.size} image(s)`);

for (const f of ["Almarai-ExtraBold.ttf", "Cairo.ttf", "Inter.ttf"]) {
  copyFileSync(join(repoRoot, "fonts", f), join(publicDir, "fonts", f));
}

// music: same synth as the ffmpeg path
const music = join(publicDir, "music.wav");
execFileSync("python3", [join(repoRoot, "scripts", "make_audio.py"), "--storyboard", abs, "--out", music], {
  stdio: "inherit",
});

// the props Remotion renders from = the storyboard itself
writeFileSync(join(remotionDir, "storyboard.props.json"), JSON.stringify(sb, null, 2));
console.log("ready: public/ staged, music.wav generated, storyboard.props.json written");
