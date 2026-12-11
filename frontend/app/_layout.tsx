import { ARENA, HOME_ROUTE, arenaAllows } from "@/src/arenaMode"; // first: the browser arena sets up its column before any screen measures the window
import { Stack, useGlobalSearchParams, usePathname, useRouter, useSegments } from "expo-router";
import { useEffect, useState } from "react";
import { useFonts } from "expo-font";
import { ActivityIndicator, LogBox, StyleSheet, View } from "react-native";
import { GestureHandlerRootView } from "react-native-gesture-handler";
import { KeyboardProvider } from "react-native-keyboard-controller";
import { StatusBar } from "expo-status-bar";

import { ErrorBoundary } from "@/src/components/error-boundary";
import { AuthProvider, useAuth } from "@/src/auth";
import { InboxPoller, isRoomPath } from "@/src/rapid/social";
import { SmoothMode } from "@/src/analysis/smooth";
import { MatchedGate } from "@/src/matched/gate";
import { OfflineDoor, OfflineKeeper } from "@/src/offline/door";
import { init, ScreenTracker } from "@/src/jlTracker";
import { FeatureTracker } from "@/src/featureTrack";
import { PushKeeper } from "@/src/push/PushKeeper";
import { WitcircleKeeper } from "@/src/witcircle/Keeper";
import { Painter } from "@/src/witcircle/Painter";
import { useWcSwitches } from "@/src/witcircle/exam";
import { loadType, useStudentType } from "@/src/witcircle/type";
import { arenaScreenLayout } from "@/src/arenaGate";
import { GUEST_HOME, guestAllows, useGuestMode } from "@/src/guestMode";
import { colors, space, wc } from "@/src/theme";

// "matched" (JEE Main questions that matched ours) is open to people who have not signed in.
// "offline" (what this phone keeps, used without a line) has its own rule of who may enter: src/offline/door.tsx.
// expo-router's own not-found and route-list pages stay open to everyone in the app, as before; the arena sends them on.
// "choose" (Witcircle: the exam and class) is asked before sign-in.
const PUBLIC_ROUTES = ["entry", "forgot-pin", "privacy", "delete-account", "matched", "offline", "choose", ...(ARENA ? [] : ["+not-found", "_sitemap"])];

LogBox.ignoreAllLogs(true);
// JLive Command analytics (first-party; src/jlTracker.ts): app_open, sessions, heartbeats and screens. Never awaited.
// An automated browser (this project's own checks) is never counted; every real browser and phone is.
if (!(globalThis as any).navigator?.webdriver) void init();

export default function RootLayout() {
  // Prewarm brand + icon fonts so icons render on first paint (Expo Go Android).
  const [loaded, failed] = useFonts({
    "Figtree-400": require("../assets/website-2026-10-26/figtree-latin-400-normal.ttf"),
    "Figtree-500": require("../assets/website-2026-10-26/figtree-latin-500-normal.ttf"),
    "Figtree-600": require("../assets/website-2026-10-26/figtree-latin-600-normal.ttf"),
    "Figtree-700": require("../assets/website-2026-10-26/figtree-latin-700-normal.ttf"),
    "Figtree-800": require("../assets/website-2026-10-26/figtree-latin-800-normal.ttf"),
    // The website's number face (scores, ranks, times in the analysis).
    "RobotoMono-400": require("../assets/website-2026-10-26/roboto-mono-latin-400-normal.ttf"),
    "RobotoMono-700": require("../assets/website-2026-10-26/roboto-mono-latin-700-normal.ttf"),
    MaterialDesignIcons: require("@react-native-vector-icons/material-design-icons/fonts/MaterialDesignIcons.ttf"),
  });
  if (!loaded && !failed) return null;

  return (
    <GestureHandlerRootView style={styles.root}>
      <ErrorBoundary>
        <AuthProvider>
          <KeyboardProvider>
            <StatusBar style="dark" />
            <AuthGate />
            <InboxPoller />
            <SmoothMode />
            <MatchedGate />
            <OfflineKeeper />
            <ScreenTracker />
            <FeatureTracker />
            <PushKeeper />
            <WitcircleKeeper />
            <SessionBoundary><Stack screenLayout={arenaScreenLayout} screenOptions={{ headerShown: false, contentStyle: { backgroundColor: colors.surface }, animation: "slide_from_right" }}>
              <Stack.Screen name="offline/index" options={{ animation: "none" }} />
              <Stack.Screen name="choose" options={{ animation: "fade", contentStyle: { backgroundColor: wc.night } }} />
              <Stack.Screen name="offline/rapid" options={{ gestureEnabled: false, animation: "none" }} />
              <Stack.Screen name="attempt/[id]" options={{ gestureEnabled: false }} />
              <Stack.Screen name="rapid/session" options={{ gestureEnabled: false, animation: "fade_from_bottom" }} />
              <Stack.Screen name="rapid/daily" options={{ gestureEnabled: false, animation: "fade_from_bottom" }} />
              <Stack.Screen name="rapid/duel" options={{ gestureEnabled: false, animation: "fade" }} />
              <Stack.Screen name="rapid/room/[cid]" options={{ gestureEnabled: false, animation: "fade_from_bottom" }} />
              <Stack.Screen name="stories/[id]" options={{ presentation: "transparentModal", animation: "fade", gestureEnabled: false, contentStyle: { backgroundColor: "transparent" } }} />
            </Stack></SessionBoundary>
            {/* Witcircle: the exam's colour washes over everything before the app restarts in it. */}
            <Painter />
          </KeyboardProvider>
        </AuthProvider>
      </ErrorBoundary>
    </GestureHandlerRootView>
  );
}

// Signed-out users opening any inner route are sent to entry (no endless placeholders). A match link comes back to its room after sign-in.
// The browser arena is Rapid Fire only: tests stay on the website, so their routes lead back to the lobby.
function AuthGate() {
  const { user, ready } = useAuth();
  const guest = useGuestMode();
  const segments = useSegments();
  const pathname = usePathname();
  const { next } = useGlobalSearchParams<{ next?: string }>();
  const router = useRouter();
  // Witcircle part 2: the first open asks the exam and class once, before sign-in (app/choose.tsx), while the owner has
  // "choose" on. A match link plays first (entry with ?next): the question waits for the next open.
  const wcChoose = useWcSwitches().choose;
  const type = useStudentType();
  const [typeRead, setTypeRead] = useState(false);
  useEffect(() => { void loadType().finally(() => setTypeRead(true)); }, []);
  useEffect(() => {
    const first = segments[0] as string | undefined;
    if (ready && !user && first && !PUBLIC_ROUTES.includes(first)) router.replace(isRoomPath(pathname) ? { pathname: "/entry", params: { next: pathname } } : "/entry");
    else if (!ARENA && ready && !user && first === "entry" && !next && wcChoose && typeRead && !type) router.replace({ pathname: "/choose", params: { next: "/entry" } });
    // A Rapid Fire guest plays Rapid Fire only (src/guestMode.ts): a match link asks for a sign-in first, as for anyone
    // signed out; any other screen leads to the lobby.
    else if (ready && user && guest && !guestAllows(segments as string[])) router.replace(isRoomPath(pathname) ? { pathname: "/entry", params: { next: pathname } } : GUEST_HOME);
    else if (ARENA && ready && user && !arenaAllows(segments as string[])) router.replace(HOME_ROUTE);
  }, [ready, user, guest, segments, pathname, router, next, wcChoose, typeRead, type]);
  return null;
}

function SessionBoundary({ children }: { children: React.ReactNode }) {
  const { ready, user } = useAuth();
  const guest = useGuestMode();
  const segments = useSegments();
  const first = segments[0] as string;
  const publicScreen = PUBLIC_ROUTES.includes(first);
  // Public help/entry/policy must stay usable while the account server connects.
  // Private routes remain covered until a verified session has settled.
  // In the browser arena a test route is never shown, not even for the moment before it leads back to the lobby; nor,
  // anywhere, a screen outside Rapid Fire to a guest.
  const blocked = (!publicScreen && (!ready || !user)) || (ARENA && !arenaAllows(segments as string[])) || (guest && !guestAllows(segments as string[]));
  // Keep the root navigator mounted (required for Expo deep links), but never
  // expose a private route while validating or redirecting an expired session.
  return <View style={styles.root}>
    <View style={[styles.root, blocked && styles.hidden]} pointerEvents={blocked ? "none" : "auto"} accessibilityElementsHidden={blocked} importantForAccessibility={blocked ? "no-hide-descendants" : "auto"}>{children}</View>
    {blocked ? <View testID="session-verifying" style={styles.verifying}>
      <ActivityIndicator testID="session-verifying-spinner" color={colors.brandPrimary} accessibilityLabel="Checking your session" />
      {/* The session check is still unanswered after 5 seconds (no line, or a very slow one): the phone's own cards can be played meanwhile. */}
      {!ready ? <OfflineDoor after={5000} /> : null}
    </View> : null}
  </View>;
}

const styles = StyleSheet.create({ root: { flex: 1 }, hidden: { opacity: 0 }, verifying: { position: "absolute", top: 0, left: 0, bottom: 0, right: 0, alignItems: "center", justifyContent: "center", gap: space.lg, backgroundColor: colors.surface } });
