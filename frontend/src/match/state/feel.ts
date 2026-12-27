// Phase 113 (REQ-11306/11307): Match feel. A light haptic on a match / mismatch (native only, the app's Match setting on top
// of the phone's own haptics setting), and optional sounds: OFF by default, three tiny local files (correct 5.6 KB, wrong
// 5.1 KB, win 16.4 KB = 27 KB), never in silent mode. The web has neither.
import { createAudioPlayer, setAudioModeAsync } from "expo-audio";
import * as Haptics from "expo-haptics";
import { useEffect, useState } from "react";
import { Platform } from "react-native";

import { storage } from "@/src/utils/storage";

export const HAPTICS_KEY = "match.feel.haptics.v1"; // default on
export const SOUNDS_KEY = "match.feel.sounds.v1"; // default OFF
const FILES = { match: require("@/assets/sfx/correct.m4a"), mismatch: require("@/assets/sfx/wrong.m4a"), end: require("@/assets/sfx/win.m4a") };
const VOLUME = { match: 0.3, mismatch: 0.26, end: 0.3 };
type Cue = keyof typeof FILES;

const prefs = { haptics: true, sounds: false };
const listeners = new Set<() => void>();
const loaded = Promise.all([storage.getItem<boolean>(HAPTICS_KEY, true), storage.getItem<boolean>(SOUNDS_KEY, false)])
  .then(([h, s]) => { prefs.haptics = h !== false; prefs.sounds = s === true; listeners.forEach((f) => f()); }).catch(() => {});
const players: Partial<Record<Cue, ReturnType<typeof createAudioPlayer>>> = {};
let audioReady = false;

export function setFeel(k: "haptics" | "sounds", on: boolean) {
  prefs[k] = on;
  void storage.setItem(k === "haptics" ? HAPTICS_KEY : SOUNDS_KEY, on);
  listeners.forEach((f) => f());
}

export function useFeel() {
  const [v, setV] = useState({ ...prefs });
  useEffect(() => { const f = () => setV({ ...prefs }); listeners.add(f); void loaded.then(f); return () => { listeners.delete(f); }; }, []);
  return v;
}

/** one cue: never throws, never blocks the board (fire and forget) */
export function feel(cue: Cue) {
  if (Platform.OS === "web") return;
  if (prefs.haptics && cue !== "end") void Haptics.impactAsync(cue === "match" ? Haptics.ImpactFeedbackStyle.Light : Haptics.ImpactFeedbackStyle.Soft).catch(() => {});
  if (!prefs.sounds) return;
  try {
    if (!audioReady) { audioReady = true; void setAudioModeAsync({ playsInSilentMode: false }).catch(() => {}); }
    const p = (players[cue] ||= createAudioPlayer(FILES[cue]));
    p.volume = VOLUME[cue];
    void p.seekTo(0).then(() => p.play()).catch(() => {});
  } catch { /* a sound never breaks a round */ }
}
