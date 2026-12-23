// Home header (pocket o, Revision 2; Phase 75): the owner's ruby wordmark on the left, the round profile button on
// the right. The exam is chosen at first open and changed in Me (no switch on Home).
import { useRouter } from "expo-router";
import { useRef } from "react";
import { StyleSheet, View } from "react-native";

import { setHeaderTarget, useHeaderWordmarkHidden } from "@/src/boot/handoff";
import { RubyWordmark, WORDMARK_ASPECT } from "@/src/brand/RubyWordmark";
import { RoundButton } from "@/src/glass/Glass";
import { afterPaint } from "@/src/kit/afterPaint";

export function HomeHeader({ compact }: { compact: boolean }) {
  const router = useRouter();
  const hidden = useHeaderWordmarkHidden(); // while the launch splash's word flies in
  const ref = useRef<React.ComponentRef<typeof View>>(null);
  const h = compact ? 32 : 36;
  // Tell the splash hand-off exactly where the word sits on screen (phones; the web reads the page directly).
  const report = () => ref.current?.measureInWindow((x: number, y: number, w: number, hh: number) => { if (w > 0) setHeaderTarget({ x, y, w, h: hh }); });
  return (
    <View testID="home-header" style={styles.row}>
      <View ref={ref} testID="home-logo" accessible accessibilityRole="header" accessibilityLabel="Wit Cards" onLayout={report}
        style={{ width: h * WORDMARK_ASPECT, height: h, opacity: hidden ? 0 : 1 }}>
        <RubyWordmark height={h} />
      </View>
      <RoundButton testID="home-profile-button" accessibilityLabel="Open Me" icon="me" size={compact ? 40 : 42} onPress={() => afterPaint(() => router.push("/me"))} />
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", height: 52 },
});
