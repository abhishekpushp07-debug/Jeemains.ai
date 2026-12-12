// Device choices (pockets l, m, n): the exam (JEE / NEET) and the Look (System / Dark / Light).
// Saved on the device. An unreadable saved exam counts as "not chosen" (the chooser shows again).
// A failed save keeps the choice for this session, silently (REQ-13).
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { usePathname } from "expo-router";
import * as SplashScreen from "expo-splash-screen";
import { Platform, useColorScheme } from "react-native";

import { navy, palettes, Scheme, ThemeContext } from "@/src/theme";
import { storage } from "@/src/utils/storage";

export type Exam = "JEE" | "NEET";
export type Look = "system" | "dark" | "light";

const EXAM_KEY = "witcards.exam";
const LOOK_KEY = "witcards.look";
const OLD_DEPTH_KEY = "witcards.depth"; // Phase 26's depth choice; no longer read (Phase 27b, REQ-701)

const isExam = (v: unknown): v is Exam => v === "JEE" || v === "NEET";
const isLook = (v: unknown): v is Look => v === "system" || v === "dark" || v === "light";
// An old saved dark name (any earlier depth) opens as Dark, which is Royal Navy (REQ-752).
const asLook = (v: unknown): Look => (isLook(v) ? v : v === "maroon" || v === "navy" || v === "graphite" || v === "midnight" ? "dark" : "system");

// No flash of the wrong look at launch (REQ-642). The web reads the saved choice synchronously; phones keep the
// splash screen up for the moment the saved prefs take to load.
const saved = (key: string): unknown => {
  try { return Platform.OS === "web" && typeof localStorage !== "undefined" ? JSON.parse(localStorage.getItem(key) ?? "null") : null; } catch { return null; }
};
if (Platform.OS !== "web") void SplashScreen.preventAutoHideAsync().catch(() => {});

type Prefs = {
  ready: boolean;
  exam: Exam | null;
  look: Look;
  setExam: (e: Exam) => void;
  setLook: (l: Look) => void;
};

const PrefsContext = createContext<Prefs>({ ready: false, exam: null, look: "system", setExam: () => {}, setLook: () => {} });
export const usePrefs = () => useContext(PrefsContext);

export function PrefsProvider({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false);
  const [exam, setExamState] = useState<Exam | null>(null);
  const [look, setLookState] = useState<Look>(() => asLook(saved(LOOK_KEY)));

  useEffect(() => {
    let alive = true;
    Promise.all([storage.getItem(EXAM_KEY, null), storage.getItem(LOOK_KEY, null)]).then(([e, l]) => {
      if (!alive) return;
      setExamState(isExam(e) ? e : null);
      setLookState(asLook(l));
      setReady(true);
      if (Platform.OS !== "web") void SplashScreen.hideAsync().catch(() => {});
    });
    void storage.removeItem(OLD_DEPTH_KEY).catch(() => {}); // any saved "maroon" / "navy" / "graphite" depth simply opens in Royal Navy
    return () => { alive = false; };
  }, []);

  const setExam = useCallback((e: Exam) => { setExamState(e); void storage.setItem(EXAM_KEY, e); }, []);
  const setLook = useCallback((l: Look) => { setLookState(l); void storage.setItem(LOOK_KEY, l); }, []);

  const phone = useColorScheme();
  const home: Scheme = look === "system" ? (phone === "light" ? "light" : "dark") : look;
  // Rank wears the reference app's one fixed black look (Phase 27): the same in light and dark, so the app chrome over it
  // (tab bar, sheets) stays the classic dark, switched in the same render as the tab: no flash.
  const path = usePathname();
  const onRank = path === "/rank" || path.startsWith("/rank/");
  const scheme: Scheme = onRank ? "dark" : home;
  // Dark = Royal Navy (Phase 29b). The Rank tab and Rapid Fire's own screens keep the classic dark palette.
  const classic = onRank || path.startsWith("/rapid") || path === "/quiz";
  const colors = scheme === "light" ? palettes.light : classic ? palettes.dark : navy;
  const theme = useMemo(() => ({ scheme, colors }), [scheme, colors]);
  const value = useMemo(() => ({ ready, exam, look, setExam, setLook }), [ready, exam, look, setExam, setLook]);

  return (
    <PrefsContext.Provider value={value}>
      <ThemeContext.Provider value={theme}>{children}</ThemeContext.Provider>
    </PrefsContext.Provider>
  );
}
