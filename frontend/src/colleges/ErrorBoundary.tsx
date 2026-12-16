// Phase 49 (REQ-1160): one error boundary per Colleges screen and per section. A render error shows a calm card with
// Retry (and Back on a screen) instead of taking the app down; the rest of the app keeps working.
import React from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";
import { fonts, radius, space, useTheme } from "@/src/theme";

type Props = { children: React.ReactNode; where: string; screen?: boolean };
type State = { error: Error | null; key: number };

export class CollegesBoundary extends React.Component<Props, State> {
  state: State = { error: null, key: 0 };

  static getDerivedStateFromError(error: Error) {
    return { error };
  }

  componentDidCatch(error: Error) {
    console.warn(`[colleges] ${this.props.where} failed:`, error?.message);
  }

  retry = () => this.setState((s) => ({ error: null, key: s.key + 1 }));

  render() {
    if (this.state.error) return <Fallback where={this.props.where} screen={!!this.props.screen} onRetry={this.retry} />;
    return <React.Fragment key={this.state.key}>{this.props.children}</React.Fragment>;
  }
}

function Fallback({ where, screen, onRetry }: { where: string; screen: boolean; onRetry: () => void }) {
  const { colors } = useTheme();
  const router = useRouter();
  return (
    <View testID={`colleges-error-${where}`} style={[s.box, screen && s.screen]}>
      <Text style={[s.title, { color: colors.text }]}>Ye hissa abhi khul nahi paaya.</Text>
      <View style={s.row}>
        <Pressable testID={`colleges-error-retry-${where}`} onPress={onRetry} style={[s.btn, { backgroundColor: colors.brandPrimary }]}>
          <Text style={[s.btnText, { color: colors.ctaLabel }]}>Retry</Text>
        </Pressable>
        {screen ? (
          <Pressable testID={`colleges-error-back-${where}`} onPress={() => (router.canGoBack() ? router.back() : router.replace("/home"))} style={[s.btn, { borderColor: colors.border, borderWidth: 1 }]}>
            <Text style={[s.btnText, { color: colors.text }]}>Back</Text>
          </Pressable>
        ) : null}
      </View>
    </View>
  );
}

const s = StyleSheet.create({
  box: { padding: space.lg, borderRadius: radius.md, gap: space.md, alignItems: "flex-start" },
  screen: { flex: 1, justifyContent: "center" },
  title: { fontFamily: fonts.medium, fontSize: 16 },
  row: { flexDirection: "row", gap: space.sm },
  btn: { minHeight: 44, paddingHorizontal: space.lg, borderRadius: radius.pill, alignItems: "center", justifyContent: "center" },
  btnText: { fontFamily: fonts.medium, fontSize: 15 },
});
