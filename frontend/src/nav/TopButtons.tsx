// Phase 120b (REQ-12011, REQ-12016): Profile (-> /me) and Settings (-> /settings) at the top-right of Mission, Rank, Quiz
// and Battles, in Home's round profile-button style (RoundButton, 42 pt).
import { useRouter } from "expo-router";
import { StyleSheet, View } from "react-native";

import { RoundButton } from "@/src/glass/Glass";
import { afterPaint } from "@/src/kit/afterPaint";

export function TopButtons({ id, size = 42 }: { id: string; size?: number }) {
  const router = useRouter();
  return (
    <View testID={`${id}-top-buttons`} style={styles.row}>
      <RoundButton testID={`${id}-settings-button`} accessibilityLabel="Open Settings" icon="settings" size={size} onPress={() => afterPaint(() => router.push("/settings"))} />
      <RoundButton testID={`${id}-profile-button`} accessibilityLabel="Open Me" icon="me" size={size} onPress={() => afterPaint(() => router.push("/me"))} />
    </View>
  );
}

const styles = StyleSheet.create({ row: { flexDirection: "row", alignItems: "center", gap: 10 } });
