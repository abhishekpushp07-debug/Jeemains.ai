import { loadAsync, useFonts } from "expo-font";
import { useEffect } from "react";
import { DarkTheme, Stack, ThemeProvider } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { Platform, StyleSheet, View } from "react-native";
import { GestureHandlerRootView } from "react-native-gesture-handler";
import { KeyboardProvider } from "react-native-keyboard-controller";
import { SafeAreaProvider } from "react-native-safe-area-context";

import { AccountProvider } from "@/src/account/AccountProvider";
import { InviteHost } from "@/src/account/invite/Invite";
import { Backdrop } from "@/src/background/Backdrop";
import { BootSplash } from "@/src/boot/BootSplash";
import { installErrorHandlers, OfflineBanner, RouteError, ScreenTracker } from "@/src/boot/Stability";
import { MarksProvider } from "@/src/witcards/data";
import { MotionProvider } from "@/src/motion/MotionProvider";
import { NoteProvider } from "@/src/note/Note";
import { PrefsProvider } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";

const RF_FONTS = {
  "Figtree-400": require("../assets/fonts/jl/figtree-latin-400-normal.ttf"),
  "Figtree-500": require("../assets/fonts/jl/figtree-latin-500-normal.ttf"),
  "Figtree-600": require("../assets/fonts/jl/figtree-latin-600-normal.ttf"),
  "Figtree-700": require("../assets/fonts/jl/figtree-latin-700-normal.ttf"),
  "Figtree-800": require("../assets/fonts/jl/figtree-latin-800-normal.ttf"),
  "RobotoMono-400": require("../assets/fonts/jl/roboto-mono-latin-400-normal.ttf"),
  "RobotoMono-700": require("../assets/fonts/jl/roboto-mono-latin-700-normal.ttf"),
};
// Phase 102 (web cold start): Home's route chunk is fetched alongside the fonts; with async routes the router would only
// ask for it after them (measured: a 1.8 s serial step at 6× CPU, Fast 4G). Same chunk, so the router's own import is a hit.
if (Platform.OS === "web") void import("./(tabs)/home").catch(() => undefined);
// Phase 105 (pocket 6): the tabs layout chunk too, so the two route chunks arrive together instead of one after the other
if (Platform.OS === "web") void import("./(tabs)/_layout").catch(() => undefined);
installErrorHandlers(); // Phase 102 (REQ-10202): global JS errors and unhandled rejections are reported, capped

// Phase 102 (REQ-10201): a screen that throws shows "Something went wrong · Retry" (expo-router route error boundary)
export function ErrorBoundary(props: { error: Error; retry: () => Promise<void> }) {
  return <RouteError {...props} />;
}

export default function RootLayout() {
  // Prewarm the bundled face before the first paint (all local files, no network font loading).
  // Icons are SVG (src/icons), so there is no icon font to prewarm.
  const [loaded, failed] = useFonts({
    "Geist-400": require("../assets/fonts/Geist-400.ttf"),
    "Geist-500": require("../assets/fonts/Geist-500.ttf"),
    "Geist-600": require("../assets/fonts/Geist-600.ttf"),
    "Geist-700": require("../assets/fonts/Geist-700.ttf"),
  });
  // Rapid Fire arena fonts (Phase 23): the reference Figtree and RobotoMono, used inside Rapid Fire only. Phase 102: they
  // load right after the first render instead of gating it (on the web they were 7 of the 11 font files on the cold path).
  // Phase 102 part 2 (P2): 2.5 s after launch, so their 190 KB do not share the cold start's bandwidth with Home's own code
  useEffect(() => { const t = setTimeout(() => { void loadAsync(RF_FONTS).catch(() => undefined); }, 2500); return () => clearTimeout(t); }, []);
  if (!loaded && !failed) return null;

  return (
    <GestureHandlerRootView style={styles.root}>
      <SafeAreaProvider>
        <KeyboardProvider>
          <PrefsProvider>
            <AccountProvider>
              <MarksProvider>
                <MotionProvider>
                  <ThemedRoot />
                </MotionProvider>
              </MarksProvider>
            </AccountProvider>
          </PrefsProvider>
        </KeyboardProvider>
      </SafeAreaProvider>
    </GestureHandlerRootView>
  );
}

function ThemedRoot() {
  const { scheme, colors } = useTheme();
  return (
    <View style={[styles.root, { backgroundColor: colors.surface }]}>
      <StatusBar style={scheme === "dark" ? "light" : "dark"} />
      <Backdrop live />
      <ThemeProvider value={NAV_THEME}>
      <NoteProvider>
        <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: "transparent" }, animation: "fade" }}>
          <Stack.Screen name="index" options={{ animation: "none" }} />
          <Stack.Screen name="choose" />
          <Stack.Screen name="(tabs)" />
          <Stack.Screen name="me" options={{ animation: "slide_from_right" }} />
          <Stack.Screen name="subject/[subject]" options={{ animation: "slide_from_right" }} />
          <Stack.Screen name="rapid/revision" options={{ animation: "slide_from_right" }} />
          <Stack.Screen name="rapid/session" options={{ animation: "slide_from_bottom", gestureEnabled: false }} />
          <Stack.Screen name="colleges/index" options={{ animation: "slide_from_right" }} />
          <Stack.Screen name="colleges/[id]" options={{ animation: "slide_from_right" }} />
          <Stack.Screen name="colleges/read/[id]" options={{ animation: "fade_from_bottom", presentation: "fullScreenModal" }} />
          <Stack.Screen name="colleges/story/[id]" options={{ presentation: "transparentModal", animation: "fade", gestureEnabled: false, contentStyle: { backgroundColor: "transparent" } }} />
          <Stack.Screen name="stories/[id]" options={{ presentation: "transparentModal", animation: "fade", gestureEnabled: false, contentStyle: { backgroundColor: "transparent" } }} />
          <Stack.Screen name="chapter-stories/[id]" options={{ presentation: "transparentModal", animation: "fade", gestureEnabled: false, contentStyle: { backgroundColor: "transparent" } }} />
          {["chapter/[id]", "cards/[id]", "cards/important", "cards/credits/[id]", "favourites/[subject]", "entry", "recovery-code", "forgot-pin", "change-pin", "new-code", "delete-account", "privacy", "formula"].map((name) => (
            <Stack.Screen key={name} name={name} options={{ animation: "slide_from_right", gestureEnabled: name !== "recovery-code" }} />
          ))}
        </Stack>
        <InviteHost />
        <OfflineBanner />
      </NoteProvider>
      </ThemeProvider>
      {/* Phase 73a: the splash hand-off, on top of everything; it takes no touches */}
      <ScreenTracker />
      <BootSplash />
    </View>
  );
}

// Navigators paint nothing themselves: the luminous backdrop behind them must show through.
const NAV_THEME = { ...DarkTheme, colors: { ...DarkTheme.colors, background: "transparent", card: "transparent" } };

const styles = StyleSheet.create({ root: { flex: 1 } });
