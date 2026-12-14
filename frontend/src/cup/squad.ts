// Cheer Squad levels (REQ-404–408). Level 1 (Rookie) ships with the app; levels 2-4 are downloaded from our own server
// the first time they are shown (and then cached), so they never add to the app's size.
import { useEffect, useState } from "react";

import { SquadInfo, Squads } from "@/src/cup/api";
import { rf, Who } from "@/src/rapid/api";
import { Palette } from "@/src/theme";

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";
const ROOKIE_UP = require("@/assets/cheer/squad_up.webp");
const ROOKIE_DOWN = require("@/assets/cheer/squad_down.webp");
export const ROOKIE: SquadInfo = { id: "squad_rookie", level: 1, title: "Rookie Squad" };

export function squadArt(level: number): { up: number | { uri: string }; down: number | { uri: string }; stage: boolean } {
  if (level <= 1) return { up: ROOKIE_UP, down: ROOKIE_DOWN, stage: false };
  return { up: { uri: `${BASE}/api/rf/art/squad${level}_up.webp` }, down: { uri: `${BASE}/api/rf/art/squad${level}_down.webp` }, stage: true };
}

/** Each level's light: beams, bursts and confetti get richer with the level. */
export function squadLook(level: number, colors: Palette) {
  return [
    { tone: colors.sapphire, second: colors.ruby, beams: 0, confetti: 8 },
    { tone: colors.gold, second: colors.gold, beams: 2, confetti: 14 },
    { tone: colors.sapphire, second: colors.silver, beams: 3, confetti: 18 },
    { tone: colors.gold, second: colors.silver, beams: 4, confetti: 24 },
  ][Math.min(4, Math.max(1, level)) - 1];
}

let cached: SquadInfo | null = null;
const listeners = new Set<(s: SquadInfo) => void>();
export function setSquad(s: SquadInfo) { cached = s; listeners.forEach((f) => f(s)); }

/** The squad that dances for this player (equipped, else the best unlocked, else Rookie). */
export function useSquad(who: Who): SquadInfo {
  const [s, setS] = useState<SquadInfo>(cached ?? ROOKIE);
  useEffect(() => {
    listeners.add(setS);
    if (who.token || who.guestId) void rf<Squads>("/squads", who).then((r) => setSquad(r.squad)).catch(() => {});
    return () => { listeners.delete(setS); };
  }, [who.token, who.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  return s;
}
