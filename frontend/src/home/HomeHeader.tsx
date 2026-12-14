// Home header (pocket o, Revision 2): the logo with "Wit Cards" on the left, the round profile button on the right.
// The exam is chosen at first open and changed in Me (no switch on Home).
import { useRouter } from "expo-router";
import { StyleSheet, View } from "react-native";

import { Logo } from "@/src/brand/Logo";
import { RoundButton } from "@/src/glass/Glass";

export function HomeHeader({ compact }: { compact: boolean }) {
  const router = useRouter();
  return (
    <View testID="home-header" style={styles.row}>
      <Logo testID="home-logo" mark={compact ? 30 : 32} word={compact ? 14 : 15} gap={compact ? 8 : 10} />
      <RoundButton testID="home-profile-button" accessibilityLabel="Open Me" icon="me" size={compact ? 40 : 42} onPress={() => router.push("/me")} />
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", height: 52 },
});
