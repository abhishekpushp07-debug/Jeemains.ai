// Device choices (pockets l, m, n): the exam (JEE / NEET) and the Look (System / Dark / Light).
// Saved on the device. An unreadable saved exam counts as "not chosen" (the chooser shows again).
// A failed save keeps the choice for this session, silently (REQ-13).
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { usePathname } from "expo-router";
import { useColorScheme } from "react-native";

import { palettes, Scheme, ThemeContext } from "@/src/theme";
import { storage } from "@/src/utils/storage";

export type Exam = "JEE" | "NEET";
export type Look = "system" | "dark" | "light";

const EXAM_KEY = "witcards.exam";
const LOOK_KEY = "witcards.look";

const isExam = (v: unknown): v is Exam => v === "JEE" || v === "NEET";
const isLook = (v: unknown): v is Look => v === "system" || v === "dark" || v === "light";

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
  const [look, setLookState] = useState<Look>("system");

  useEffect(() => {
    let alive = true;
    Promise.all([storage.getItem(EXAM_KEY, null), storage.getItem(LOOK_KEY, null)]).then(([e, l]) => {
      if (!alive) return;
      setExamState(isExam(e) ? e : null);
      setLookState(isLook(l) ? l : "system");
      setReady(true);
    });
    return () => { alive = false; };
  }, []);

  const setExam = useCallback((e: Exam) => { setExamState(e); void storage.setItem(EXAM_KEY, e); }, []);
  const setLook = useCallback((l: Look) => { setLookState(l); void storage.setItem(LOOK_KEY, l); }, []);

  const phone = useColorScheme();
  const home: Scheme = look === "system" ? (phone === "light" ? "light" : "dark") : look;
  // Rank is inverted against Home (Home light -> Rank dark and back), switched in the same render as the tab: no flash.
  const path = usePathname();
  const onRank = path === "/rank" || path.startsWith("/rank/");
  const scheme: Scheme = onRank ? (home === "dark" ? "light" : "dark") : home;
  const theme = useMemo(() => ({ scheme, colors: palettes[scheme] }), [scheme]);
  const value = useMemo(() => ({ ready, exam, look, setExam, setLook }), [ready, exam, look, setExam, setLook]);

  return (
    <PrefsContext.Provider value={value}>
      <ThemeContext.Provider value={theme}>{children}</ThemeContext.Provider>
    </PrefsContext.Provider>
  );
}
