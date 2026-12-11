// Which arena panel is open (Arena, Trophy, Gang, Store): shared by the arena screen and its bar.
import { useSyncExternalStore } from "react";

export type ArenaTab = "arena" | "trophy" | "gang" | "store";
let tab: ArenaTab = "arena";
const listeners = new Set<() => void>();
export const setArenaTab = (next: ArenaTab) => { tab = next; listeners.forEach((f) => f()); };
export const useArenaTab = () => useSyncExternalStore((f) => { listeners.add(f); return () => { listeners.delete(f); }; }, () => tab, () => tab);
