import { loadAsync, useFonts } from "expo-font";
import { useEffect, useRef, useState } from "react";
import { DarkTheme, Stack, ThemeProvider, usePathname } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { Platform, StyleSheet, View } from "react-native";
import { GestureHandlerRootView } from "react-native-gesture-handler";
import { KeyboardProvider } from "react-native-keyboard-controller";
import { SafeAreaProvider } from "react-native-safe-area-context";

import { AccountProvider } from "@/src/account/AccountProvider";
import { InviteHost } from "@/src/account/invite/Invite";
import { Backdrop } from "@/src/background/Backdrop";
import { BootSplash } from "@/src/boot/BootSplash";
import { loadMdi } from "@/src/jl/components/mdi";
import { installBusy, whenCalm } from "@/src/motion/busy";
import { premountSawPath } from "@/src/nav/premount";
import { registerStaticCache } from "@/src/boot/sw";
import { markScreenOpen, markTouch, startPerfMeter } from "@/src/perf/meter";
import { installErrorHandlers, OfflineBanner, RouteError, ScreenTracker } from "@/src/boot/Stability";
import { MarksProvider } from "@/src/witcards/data";
import { MotionProvider } from "@/src/motion/MotionProvider";
import { NoteProvider } from "@/src/note/Note";
import { PrefsProvider, StackTheme } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";

const WEB = Platform.OS === "web";
const GEIST = {
  "Geist-400": require("../assets/fonts/Geist-400.ttf"),
  "Geist-500": require("../assets/fonts/Geist-500.ttf"),
  "Geist-600": require("../assets/fonts/Geist-600.ttf"),
  "Geist-700": require("../assets/fonts/Geist-700.ttf"),
};
// Phase 106 part 2 (web): the four Geist weights are the files index.html preloads alongside the JS (public/fonts/v1; not under /assets, which the dev server keeps for its own assets).
// They are registered straight through the browser's font API as soon as this module runs, so they are usually ready
// before the first render.
let webFontsReady = !WEB;
const webFonts: Promise<void> | null = WEB && typeof FontFace !== "undefined"
  ? Promise.all(["400", "500", "600", "700"].map((w) => new FontFace(`Geist-${w}`, `url(/fonts/v1/Geist-${w}.ttf)`).load().then((f) => { document.fonts.add(f); })))
      .then(() => { webFontsReady = true; performance.mark?.("wc:fonts"); }, () => { console.warn("Geist web fonts did not load from /fonts/v1; using expo-font"); return loadAsync(GEIST).catch(() => undefined).then(() => { webFontsReady = true; }); }) // fallback: expo-font's own copies
  : null;
if (WEB && !webFonts) webFontsReady = true;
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
registerStaticCache(); // Phase 106 part 2: exported web builds cache their hashed bundles (warm starts)
installBusy(); // Phase 106 part 2 (REQ-10608): web loops pause while scrolling / navigating
installErrorHandlers(); // Phase 102 (REQ-10202): global JS errors and unhandled rejections are reported, capped

// Phase 102 (REQ-10201): a screen that throws shows "Something went wrong · Retry" (expo-router route error boundary)
export function ErrorBoundary(props: { error: Error; retry: () => Promise<void> }) {
  return <RouteError {...props} />;
}

// Phase 106 (REQ-10601): the speed meter starts with the app; every route change is one screen-open sample
function PerfRoutes() {
  const path = usePathname();
  const first = useRef(true);
  useEffect(() => { const t = setTimeout(startPerfMeter, 3000); return () => clearTimeout(t); }, []); // part 2: off the start path
  useEffect(() => { premountSawPath(path); if (first.current) { first.current = false; return; } markScreenOpen(); }, [path]);
  return null;
}

export default function RootLayout() {
  // Prewarm the bundled face before the first paint (all local files, no network font loading).
  // Icons are SVG (src/icons), so there is no icon font to prewarm.
  if (WEB) performance.mark?.("wc:root"); // Phase 106 part 2: start-path marks for the waterfall (p106_wf.mjs)
  const [nativeLoaded, failed] = useFonts(WEB ? {} : GEIST);
  // Phase 106 part 2: fonts never hold the first paint for more than ~100 ms (on the web they are preloaded by
  // index.html alongside the JS; phones read local files)
  const [webReady, setWebReady] = useState(webFontsReady);
  const [late, setLate] = useState(false);
  const loaded = WEB ? webReady : nativeLoaded;
  const readyRef = useRef(false);
  readyRef.current = loaded || !!failed;
  useEffect(() => {
    if (!webReady) void webFonts?.then(() => setWebReady(true));
    // only when the fonts are still missing: a state change here re-renders the whole app
    const t = setTimeout(() => { if (!readyRef.current) setLate(true); }, 100);
    return () => clearTimeout(t);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps -- once
  // Rapid Fire arena fonts (Phase 23): the reference Figtree and RobotoMono, used inside Rapid Fire only. Phase 102: they
  // load right after the first render instead of gating it (on the web they were 7 of the 11 font files on the cold path).
  // Phase 102 part 2 (P2): 2.5 s after launch, so their 190 KB do not share the cold start's bandwidth with Home's own code
  useEffect(() => whenCalm(() => { void loadAsync(RF_FONTS).catch(() => undefined); void loadMdi(); }, 2500), []); // part 3: never mid-scroll
  if (!loaded && !failed && !late) return null;

  return (
    <GestureHandlerRootView style={styles.root} onTouchStart={markTouch}>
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
        <Stack screenLayout={({ route, children }) => <StackTheme name={route.name}>{children}</StackTheme>} screenOptions={{ headerShown: false, contentStyle: { backgroundColor: "transparent" }, animation: "fade", animationDuration: 220 /* Phase 106 (REQ-10611): native transitions ≤ 220 ms (iOS honours it; Android uses its own short system animation) */ }}>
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
      <PerfRoutes />
    </View>
  );
}

// Navigators paint nothing themselves: the luminous backdrop behind them must show through.
const NAV_THEME = { ...DarkTheme, colors: { ...DarkTheme.colors, background: "transparent", card: "transparent" } };

const styles = StyleSheet.create({ root: { flex: 1 } });
