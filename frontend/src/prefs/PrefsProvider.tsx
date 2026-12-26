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

const T_LIGHT = { scheme: "light" as Scheme, colors: palettes.light };
const T_NAVY = { scheme: "dark" as Scheme, colors: navy };
const T_CLASSIC = { scheme: "dark" as Scheme, colors: palettes.dark };
const HomeSchemeContext = createContext<Scheme>("dark");

/** Phase 106 part 2: each tab screen gets its own fixed look, the one the global theme gives on that tab's path. Switching
 *  tabs then changes no context inside the screens (Home → Quiz / Rank used to re-render every themed view of every
 *  mounted screen, because the app chrome's palette changes). The chrome (tab bar, overlays) still follows the route. */
export function TabTheme({ tab, children }: { tab: string; children: React.ReactNode }) {
  const home = useContext(HomeSchemeContext);
  const t = tab === "rank" ? T_CLASSIC : home === "light" ? T_LIGHT : tab === "quiz" ? T_CLASSIC : T_NAVY;
  return <ThemeContext.Provider value={t}>{children}</ThemeContext.Provider>;
}

/** Phase 106 part 3: the same for the root stack's screens - each gets the look its own path gives, so a pre-built
 *  (preloaded) or covered screen doesn't re-render when the route elsewhere switches the chrome's palette. The tabs
 *  navigator itself keeps the route-following theme (its tab bar is chrome). */
export function StackTheme({ name, children }: { name: string; children: React.ReactNode }) {
  const home = useContext(HomeSchemeContext);
  if (name === "(tabs)") return <>{children}</>;
  const t = name.startsWith("rank") ? T_CLASSIC : home === "light" ? T_LIGHT : name.startsWith("rapid") ? T_CLASSIC : T_NAVY;
  return <ThemeContext.Provider value={t}>{children}</ThemeContext.Provider>;
}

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
  // Phase 106 part 2: one fixed object per look, so a route change that lands on the same look is no context change
  const theme = scheme === "light" ? T_LIGHT : classic ? T_CLASSIC : T_NAVY;
  const value = useMemo(() => ({ ready, exam, look, setExam, setLook }), [ready, exam, look, setExam, setLook]);

  return (
    <PrefsContext.Provider value={value}>
      <HomeSchemeContext.Provider value={home}>
        <ThemeContext.Provider value={theme}>{children}</ThemeContext.Provider>
      </HomeSchemeContext.Provider>
    </PrefsContext.Provider>
  );
}
