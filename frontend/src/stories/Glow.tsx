// Phase 34b → Phase 141 (REQ-14101/14109): a story used to have two big soft lights drifting over it. A story page is now
// a plain page: no lights, no decorative animation. Kept as a component so the story page's layout is unchanged.
import React from "react";

export const Glow = React.memo(function Glow(_: { colors: readonly [string, string]; id: string; rest: boolean }) {
  return null;
});
