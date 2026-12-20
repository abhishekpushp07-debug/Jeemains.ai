import { useFonts } from "expo-font";
import { DarkTheme, Stack, ThemeProvider } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { StyleSheet, View } from "react-native";
import { GestureHandlerRootView } from "react-native-gesture-handler";
import { KeyboardProvider } from "react-native-keyboard-controller";
import { SafeAreaProvider } from "react-native-safe-area-context";

import { AccountProvider } from "@/src/account/AccountProvider";
import { InviteHost } from "@/src/account/invite/Invite";
import { Backdrop } from "@/src/background/Backdrop";
import { BootSplash } from "@/src/boot/BootSplash";
import { MarksProvider } from "@/src/witcards/data";
import { MotionProvider } from "@/src/motion/MotionProvider";
import { NoteProvider } from "@/src/note/Note";
import { PrefsProvider } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";

export default function RootLayout() {
  // Prewarm the bundled face before the first paint (all local files, no network font loading).
  // Icons are SVG (src/icons), so there is no icon font to prewarm.
  const [loaded, failed] = useFonts({
    "Geist-400": require("../assets/fonts/Geist-400.ttf"),
    "Geist-500": require("../assets/fonts/Geist-500.ttf"),
    "Geist-600": require("../assets/fonts/Geist-600.ttf"),
    "Geist-700": require("../assets/fonts/Geist-700.ttf"),
    // Rapid Fire arena fonts (Phase 23): the reference Figtree and RobotoMono, used inside Rapid Fire only.
    "Figtree-400": require("../assets/fonts/jl/figtree-latin-400-normal.ttf"),
    "Figtree-500": require("../assets/fonts/jl/figtree-latin-500-normal.ttf"),
    "Figtree-600": require("../assets/fonts/jl/figtree-latin-600-normal.ttf"),
    "Figtree-700": require("../assets/fonts/jl/figtree-latin-700-normal.ttf"),
    "Figtree-800": require("../assets/fonts/jl/figtree-latin-800-normal.ttf"),
    "RobotoMono-400": require("../assets/fonts/jl/roboto-mono-latin-400-normal.ttf"),
    "RobotoMono-700": require("../assets/fonts/jl/roboto-mono-latin-700-normal.ttf"),
  });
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
          {["chapter/[id]", "cards/[id]", "cards/important", "cards/credits/[id]", "favourites/[subject]", "entry", "recovery-code", "forgot-pin", "change-pin", "new-code", "delete-account", "privacy"].map((name) => (
            <Stack.Screen key={name} name={name} options={{ animation: "slide_from_right", gestureEnabled: name !== "recovery-code" }} />
          ))}
        </Stack>
        <InviteHost />
      </NoteProvider>
      </ThemeProvider>
      {/* Phase 73a: the splash hand-off, on top of everything; it takes no touches */}
      <BootSplash />
    </View>
  );
}

// Navigators paint nothing themselves: the luminous backdrop behind them must show through.
const NAV_THEME = { ...DarkTheme, colors: { ...DarkTheme.colors, background: "transparent", card: "transparent" } };

const styles = StyleSheet.create({ root: { flex: 1 } });
