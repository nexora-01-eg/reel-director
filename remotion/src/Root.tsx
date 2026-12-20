import React from "react";
import { Composition } from "remotion";
import { Reel } from "./Reel";
import type { Storyboard } from "./types";
import fallback from "../../examples/mohamed-sadek/storyboard.json";

/**
 * The composition takes the storyboard JSON as its props, so both render paths read
 * the exact same file:
 *
 *   npx remotion render src/index.ts Reel out/reel.mp4 --props=../examples/proof/storyboard.json
 */
const sb = fallback as unknown as Storyboard;

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Reel"
    component={Reel}
    durationInFrames={Math.round(sb.meta.duration * sb.meta.fps)}
    fps={sb.meta.fps}
    width={sb.meta.size[0]}
    height={sb.meta.size[1]}
    defaultProps={sb}
    calculateMetadata={({ props }) => {
      const p = props as unknown as Storyboard;
      return {
        durationInFrames: Math.round(p.meta.duration * p.meta.fps),
        fps: p.meta.fps,
        width: p.meta.size[0],
        height: p.meta.size[1],
      };
    }}
  />
);
