// Quiet note (used for "Stories jald aa rahi hain"): a blurred glass pill above the tab bar, mounted at the root
// so nothing overlaps it. Fades (or simply appears under Reduce Motion) and leaves by itself.
import { usePathname } from "expo-router";
import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { FadeInDown, FadeOut } from "react-native-reanimated";

import { GlassSurface } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const NoteContext = createContext<(text: string) => void>(() => {});
export const useNote = () => useContext(NoteContext);

export function NoteProvider({ children }: { children: React.ReactNode }) {
  const [note, setNote] = useState<{ text: string; n: number; instant?: boolean } | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const show = useCallback((text: string) => {
    if (timer.current) clearTimeout(timer.current);
    setNote((p) => ({ text, n: (p?.n ?? 0) + 1 }));
    timer.current = setTimeout(() => setNote(null), 2600);
  }, []);
  useEffect(() => () => { if (timer.current) clearTimeout(timer.current); }, []);
  const pathname = usePathname();
  // A note belongs to the screen it was shown on: on a screen change it leaves at once (no fade over the next screen).
  useEffect(() => {
    setNote((p) => (p ? { ...p, instant: true } : p));
    const t = setTimeout(() => setNote(null), 0);
    return () => clearTimeout(t);
  }, [pathname]);
  return (
    <NoteContext.Provider value={show}>
      {children}
      {note ? <Note key={note.n} text={note.text} instant={!!note.instant} /> : null}
    </NoteContext.Provider>
  );
}

function Note({ text, instant }: { text: string; instant: boolean }) {
  const { colors } = useTheme();
  const { animate } = useMotion();
  const bottom = useTabContentPad();
  return (
    <View pointerEvents="none" style={[styles.wrap, { bottom }]}>
      <Animated.View entering={animate ? FadeInDown.springify().damping(16).stiffness(220) : undefined} exiting={animate && !instant ? FadeOut.duration(180) : undefined}>
        <GlassSurface testID="note-toast" style={styles.pill}>
          <View accessibilityRole="alert" accessibilityLiveRegion="polite" style={styles.row}>
            <Icon name="info" size={17} color={colors.onSurface} />
            <T testID="note-toast-text" variant="label">{text}</T>
          </View>
        </GlassSurface>
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { position: "absolute", left: 0, right: 0, alignItems: "center", paddingHorizontal: 24 },
  pill: { minHeight: 46 },
  row: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 18, paddingVertical: 13 },
});
