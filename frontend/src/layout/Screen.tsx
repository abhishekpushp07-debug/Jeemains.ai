// Screen root. Tab screens and the chooser are see-through: the one live luminous backdrop sits at the app root.
// Pushed pages (Me, subject, Colleges) are `opaque` and paint a still copy, so the screen below never shows through.
import { useIsFocused } from "expo-router";
import { StyleProp, StyleSheet, View, ViewStyle } from "react-native";

import { Backdrop } from "@/src/background/Backdrop";
import { useTheme } from "@/src/theme";

export function Screen({ children, style, testID, opaque = false, tab = false }: { children?: React.ReactNode; style?: StyleProp<ViewStyle>; testID?: string; opaque?: boolean; tab?: boolean }) {
  const { colors } = useTheme();
  // A see-through screen must vanish when it is not the focused one: on web, inactive tabs stay in the page behind the
  // active tab. Opacity (not unmounting) keeps its scroll position for the way back.
  const focused = useIsFocused();
  const hidden = (!opaque || tab) && !focused; // an opaque *tab* (Rank) must still vanish when another tab is shown
  return (
    <View testID={testID} aria-hidden={hidden} pointerEvents={hidden ? "none" : "auto"} style={[styles.root, opaque && { backgroundColor: colors.surface }, hidden && styles.hidden, style]}>
      {opaque ? <Backdrop /> : null}
      {children}
    </View>
  );
}

const styles = StyleSheet.create({ root: { flex: 1, overflow: "hidden" }, hidden: { opacity: 0 } });
