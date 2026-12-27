// Root (Phase 71): a device signed out by a PIN reset says why on its next open ("Your PIN was changed"), instead of quietly
// becoming a guest. Existing glass primitives only; dismissible; "Sign in" opens the usual sign-in screen.
import { router } from "expo-router";
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { liquidOf, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const RADIUS = 24;

export function PinNotice() {
  const { notice, clearNotice } = useAccount();
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  if (!notice) return null;
  const stillIn = notice.includes("set a new PIN now"); // P118: still signed in - offer the PIN change, not sign-in
  return (
    <View pointerEvents="box-none" style={[styles.wrap, { top: insets.top + 8 }]}>
      {/* the glass's own solid fill underneath, so the screen behind never shows through the notice */}
      <View style={[StyleSheet.absoluteFill, { borderRadius: RADIUS, backgroundColor: liquidOf(colors).solid }]} />
      <GlassCard testID="pin-changed-notice" radius={RADIUS} style={styles.card}>
        <T variant="headline">Your PIN was changed</T>
        <T variant="callout" tone="secondary" testID="pin-changed-notice-text">{notice}</T>
        <View style={styles.row}>
          <PressScale testID={stillIn ? "pin-changed-notice-change" : "pin-changed-notice-signin"} accessibilityRole="button"
            accessibilityLabel={stillIn ? "Set a new PIN" : "Sign in"} style={styles.btn}
            onPress={() => { clearNotice(); router.push(stillIn ? "/change-pin?reset=1" : "/entry"); }}>
            <T variant="callout">{stillIn ? "Set a new PIN" : "Sign in"}</T>
          </PressScale>
          <PressScale testID="pin-changed-notice-dismiss" accessibilityRole="button" accessibilityLabel="Dismiss" style={styles.btn} onPress={clearNotice}>
            <T variant="callout" tone="secondary">OK</T>
          </PressScale>
        </View>
      </GlassCard>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { position: "absolute", left: 16, right: 16 },
  card: { padding: 16, gap: 8 },
  row: { flexDirection: "row", gap: 16, justifyContent: "flex-end" },
  btn: { minHeight: 44, minWidth: 44, justifyContent: "center", paddingHorizontal: 8 },
});
