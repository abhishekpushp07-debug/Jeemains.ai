// Rapid Fire sounds (pocket m): the owner's own sfx from the old app, played softer than there. Haptics on phones only.
import { createAudioPlayer, setAudioModeAsync } from "expo-audio";
import * as Haptics from "expo-haptics";
import { Platform } from "react-native";

import { storage } from "@/src/utils/storage";

const FILES = {
  correct: require("@/assets/sfx/correct.m4a"),
  wrong: require("@/assets/sfx/wrong.m4a"),
  win: require("@/assets/sfx/win.m4a"),
  combo: require("@/assets/sfx/combo.m4a"),
  levelup: require("@/assets/sfx/levelup.m4a"),
};
// Softened: the old app played these at 0.8 / 0.6.
const VOLUME = { correct: 0.4, wrong: 0.32, timeout: 0.24, win: 0.35, combo: 0.3, levelup: 0.32, cheer: 0.26 };
// The app's own sound switch (arena): off = no sound at all, celebrations included (REQ-277).
let muted = true; // silent until the saved switch is read: a cold-opened sprint never plays before it knows
let touched = false;
const loaded = storage.getItem<boolean>("witcards.sound", true).then((v) => { if (!touched) muted = v === false; }).catch(() => { if (!touched) muted = false; });
export const setMuted = (m: boolean) => { touched = true; muted = m; };
export const isMuted = () => muted;
type Name = keyof typeof FILES;
const players: Partial<Record<Name, ReturnType<typeof createAudioPlayer>>> = {};
let ready = false;

function player(name: Name) {
  if (!ready) { ready = true; void setAudioModeAsync({ playsInSilentMode: false }).catch(() => {}); }
  return (players[name] ||= createAudioPlayer(FILES[name]));
}

export function playSfx(name: Name | "timeout" | "cheer") {
  void loaded.then(() => play(name));
}

function play(name: Name | "timeout" | "cheer") {
  if (muted) return;
  try {
    const p = player(name === "timeout" ? "wrong" : name === "cheer" ? "win" : name); // the soft crowd cheer: the owner's win sting, low
    p.volume = VOLUME[name];
    void p.seekTo(0);
    p.play();
  } catch { /* sound is a nicety */ }
}

export function buzz(kind: "success" | "error" | "warning") {
  if (Platform.OS === "web") return;
  const t = kind === "success" ? Haptics.NotificationFeedbackType.Success : kind === "error" ? Haptics.NotificationFeedbackType.Error : Haptics.NotificationFeedbackType.Warning;
  void Haptics.notificationAsync(t).catch(() => {});
}
