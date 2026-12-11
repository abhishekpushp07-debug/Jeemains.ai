// Witcircle part 3: keeps the app painted in the exam it shows (useExam: the student's NEET only while the owner has
// NEET on and safe mode off). When that changes — the student chose another exam, or the owner turned NEET or safe mode —
// the new exam's colour washes over the screen (0.6 s; at once in Smooth Mode), the paint is kept for the next start
// (./paint.ts) and the app restarts, so every screen is drawn in it from the first frame.
// Waits for the owner's switches from our server and the kept type (until then, and offline, the app stays as it
// started), and for a running test, Rapid Fire sprint, daily or match to finish. Never in the browser arena.
import React, { useEffect, useState, useSyncExternalStore } from "react";
import { StyleSheet } from "react-native";
import { useSegments } from "expo-router";
import Animated, { useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";
import { reloadAppAsync } from "expo";
import { appSwitches, onAppSwitches } from "@/src/api/client";
import { ARENA } from "@/src/arenaMode";
import { FULL, useShineLevel } from "@/src/analysis/smooth";
import { wc } from "@/src/theme";
import { useExam } from "./exam";
import { loadType } from "./type";
import { keepPaint, PAINT, type Paint } from "./paint";

const BUSY_RAPID = ["session", "daily", "duel", "room"];
const busy = (s: string[]) => s[0] === "attempt" || (s[0] === "rapid" && BUSY_RAPID.includes(s[1])) || (s[0] === "offline" && s[1] === "rapid");

function restart() {
  reloadAppAsync("Witcircle: the exam's colours").catch(() => {
    if (typeof window !== "undefined") window.location?.reload();
  });
}

export function Painter() {
  const exam = useExam();
  const known = useSyncExternalStore(onAppSwitches, appSwitches, appSwitches) !== null;
  const segments = useSegments() as string[];
  const playing = busy(segments);
  const moves = useShineLevel() === FULL;
  const [typeRead, setTypeRead] = useState(false);
  const [to, setTo] = useState<Paint | null>(null);
  const wash = useSharedValue(0);
  useEffect(() => { void loadType().finally(() => setTypeRead(true)); }, []);

  useEffect(() => {
    if (ARENA || !known || !typeRead || playing || to || exam === PAINT) return;
    let gone = false;
    void keepPaint(exam).then(kept => {
      // Not kept (no room, no storage): stay as started, rather than restart into the same colours again and again.
      if (gone || !kept) return;
      const ms = moves ? 600 : 0;
      setTo(exam);
      wash.set(withTiming(1, { duration: ms }));
      setTimeout(restart, ms + 50);
    });
    return () => { gone = true; };
  }, [exam, known, typeRead, playing, to, moves, wash]);

  const style = useAnimatedStyle(() => ({ opacity: wash.value }));
  if (!to) return null;
  return <Animated.View testID="wc-paint-wash" style={[StyleSheet.absoluteFill, { backgroundColor: to === "NEET" ? wc.neet : wc.jee }, style]} />;
}
