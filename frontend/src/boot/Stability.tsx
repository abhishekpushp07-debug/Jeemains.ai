// Phase 102 (S1, stability): our own crash reporting, the per-route error screen, and the offline banner.
// - report(): POST /api/telemetry/client-error (REQ-10202), at most 10 per session, fire-and-forget, never throws.
// - installErrorHandlers(): global JS errors and unhandled promise rejections (web: window events; native: ErrorUtils,
//   which still hands the error on to React Native's own handler).
// - RouteError: what expo-router shows when a screen throws (REQ-10201): "Something went wrong" with Retry; the error is
//   reported once. The rest of the app (other tabs, back) stays usable.
// - OfflineBanner (REQ-10204): a thin pill above the tab bar while the device is offline; cached screens stay readable; it hides by
//   itself when the connection is back.
import { onUpdateReady } from "@/src/boot/sw";
import { recordCrash } from "@/src/perf/meter";
import NetInfo from "@react-native-community/netinfo";
import Constants from "expo-constants";
import { usePathname, useRouter } from "expo-router";
import { Component, type ReactNode, useEffect, useRef, useState } from "react";
import * as Clipboard from "expo-clipboard";
import { Platform, Pressable, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";

const URL = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api/telemetry/client-error`;
const SESSION = `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
let sent = 0;
let screen = "";
export const setScreen = (s: string) => { screen = s; };
const device = () => `${Platform.OS} ${Platform.OS === "web" ? "browser" : Platform.OS === "ios" && Platform.isPad ? "tablet" : "phone"}`;

// Phase 137: what the error screen's "Details" and the "The app closed last time" card show (and Copy copies). No personal data:
// error name + message, app version + platform, route first (iteration_145: they were cut off behind long web frames), then the stack.
// crashText = the full text (Copy, the saved note); shortCrash = what is shown: each frame cut to file:line, at most 10 frames.
const frame = (l: string) => l.replace(/\(?(?:https?|file):\/\/[^\s)]*?\/([^/\s)?]+)(?:\?[^\s):]*)?((?::\d+){1,2})\)?/g, " $1$2").replace(/\s+/g, " ").trim().slice(0, 120);
export function crashText(e: unknown, route = screen): string {
  const err = e instanceof Error ? e : new Error(String(e));
  const head = `${err.name}: ${err.message}`;
  const stack = String(err.stack ?? "").split("\n").map((l) => l.trim()).filter((l) => l && l !== head);
  return [head, `app ${String(Constants.expoConfig?.version ?? "")} (${Platform.OS} ${String(Platform.Version ?? "")})`, `route ${route || "?"}`, ...stack].join("\n").slice(0, 8000);
}
export function shortCrash(text: string): string {
  const l = text.split("\n");
  return [...l.slice(0, 3), ...l.slice(3).map(frame).filter(Boolean).slice(0, 10)].join("\n");
}
const LAST = "boot.last_crash";
/** Dev only (/crash-lab): what the native fatal handler saves, so the next open shows "The app closed last time". */
export const noteFatalForTest = (e: unknown) => storage.setItem(LAST, crashText(e));

export function report(kind: "error" | "rejection" | "boundary", e: unknown, fatal = false) {
  recordCrash(e);
  if (sent >= 10) return;
  sent += 1;
  const err = e instanceof Error ? e : new Error(String(e));
  try {
    void fetch(URL, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ screen: screen.slice(0, 120), message: String(err.message).slice(0, 500), stack: shortCrash(crashText(err)).split("\n").slice(3).join("\n").slice(0, 2000),
        kind, fatal, route: screen.slice(0, 120), app_version: String(Constants.expoConfig?.version ?? ""), device: device(), session: SESSION }),
    }).catch(() => undefined);
  } catch { /* never */ }
}

let installed = false;
export function installErrorHandlers() {
  if (installed) return;
  installed = true;
  if (Platform.OS === "web" && typeof window !== "undefined") {
    window.addEventListener("error", (ev) => report("error", ev.error ?? ev.message));
    window.addEventListener("unhandledrejection", (ev) => report("rejection", ev.reason));
    return;
  }
  const EU = (globalThis as { ErrorUtils?: { getGlobalHandler: () => (e: unknown, fatal?: boolean) => void; setGlobalHandler: (h: (e: unknown, fatal?: boolean) => void) => void } }).ErrorUtils;
  if (EU) {
    const prev = EU.getGlobalHandler();
    EU.setGlobalHandler((e, fatal) => {
      report("error", e, !!fatal);
      if (!fatal) return prev(e, fatal);
      // a fatal error closes the app: keep a note for the next open ("The app closed last time"), then let React Native go on
      void storage.setItem(LAST, crashText(e)).catch(() => undefined);
      setTimeout(() => prev(e, fatal), 150);
    });
  }
}

/** Keeps the current route in the reports (mounted once in the root layout). */
export function ScreenTracker() {
  const path = usePathname();
  useEffect(() => { setScreen(path); }, [path]);
  return null;
}

export function RouteError({ error, retry }: { error: Error; retry: () => Promise<void> }) {
  const { colors } = useTheme();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const once = useRef(false);
  const [open, setOpen] = useState(false);
  const path = usePathname(); // the screen that threw on its first render never reached ScreenTracker's effect
  const text = crashText(error, path || screen);
  useEffect(() => { if (!once.current) { once.current = true; if (path) setScreen(path); report("boundary", error); } }, [error, path]);
  return (
    <View testID="route-error" style={[styles.wrap, { backgroundColor: colors.surface, paddingTop: insets.top + 24, paddingBottom: insets.bottom + 24 }]}>
      <T variant="title" style={styles.center}>Something went wrong</T>
      <T variant="body" tone="secondary" style={styles.center}>This screen hit a problem. Your progress is safe.</T>
      <Pressable testID="route-error-retry" accessibilityRole="button" onPress={() => void retry()} style={[styles.btn, { backgroundColor: colors.brandPrimary }]}>
        <T variant="body" style={{ color: colors.onBrandPrimary }}>Retry</T>
      </Pressable>
      <Pressable testID="route-error-home" accessibilityRole="button" onPress={() => router.replace("/home")} style={styles.link}>
        <T variant="body" tone="secondary">Go to Home</T>
      </Pressable>
      <Pressable testID="route-error-details-toggle" accessibilityRole="button" onPress={() => setOpen((v) => !v)} style={styles.link}>
        <T variant="label" tone="secondary">{open ? "Hide details" : "Details"}</T>
      </Pressable>
      {open ? <CrashDetails text={text} id="route-error" /> : null}
    </View>
  );
}

function CrashDetails({ text, id }: { text: string; id: string }) {
  const { colors } = useTheme();
  const [copied, setCopied] = useState(false);
  return (
    <View testID={`${id}-details`} style={[styles.details, { borderColor: colors.border, backgroundColor: colors.surfaceSecondary }]}>
      <ScrollView style={styles.detailsScroll} nestedScrollEnabled showsVerticalScrollIndicator>
        <T testID={`${id}-details-text`} variant="caption" tone="secondary" selectable>{shortCrash(text)}</T>
      </ScrollView>
      <Pressable testID={`${id}-copy`} accessibilityRole="button" onPress={() => { void Clipboard.setStringAsync(text).then(() => setCopied(true)).catch(() => undefined); }} style={styles.copy}>
        <T variant="label" style={{ color: colors.brandPrimary }}>{copied ? "Copied" : "Copy"}</T>
      </Pressable>
    </View>
  );
}

/** Phase 137: once after a fatal native crash, on the next open: "The app closed last time" with the details and Copy. */
export function LastCrashCard() {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const [last, setLast] = useState<{ text: string } | null>(null);
  useEffect(() => {
    void storage.getItem(LAST, "").then((v) => { if (typeof v === "string" && v) { setLast({ text: v }); void storage.removeItem(LAST); } }).catch(() => undefined);
  }, []);
  if (!last) return null;
  return (
    <View pointerEvents="box-none" style={[styles.lastWrap, { top: insets.top + 12 }]}>
      <View testID="last-crash-card" style={[styles.lastCard, { backgroundColor: colors.surface, borderColor: colors.border }]}>
        <T variant="body">The app closed last time</T>
        <T variant="caption" tone="secondary">Sorry about that. These details help us fix it.</T>
        <CrashDetails text={last.text} id="last-crash" />
        <Pressable testID="last-crash-dismiss" accessibilityRole="button" onPress={() => setLast(null)} style={styles.copy}>
          <T variant="label" tone="secondary">Dismiss</T>
        </Pressable>
      </View>
    </View>
  );
}

export function OfflineBanner() {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const [offline, setOffline] = useState(false);
  useEffect(() => {
    const off = NetInfo.addEventListener((s) => setOffline(s.isConnected === false));
    if (Platform.OS !== "web" || typeof window === "undefined") return off;
    // web: NetInfo listens to navigator.connection "change", which going offline does not fire in Chromium
    const on = () => setOffline(false), down = () => setOffline(true);
    window.addEventListener("online", on);
    window.addEventListener("offline", down);
    if (typeof navigator !== "undefined" && navigator.onLine === false) setOffline(true);
    return () => { off(); window.removeEventListener("online", on); window.removeEventListener("offline", down); };
  }, []);
  if (!offline) return null;
  return (
    <View testID="offline-banner" pointerEvents="none" style={[styles.banner, { bottom: insets.bottom + 104, backgroundColor: colors.surfaceInverse, borderColor: colors.hairline }]}>
      <T variant="caption" style={{ color: colors.onSurfaceInverse }}>You&apos;re offline · saved screens still work</T>
    </View>
  );
}

/** Phase 133b (REQ-13330): a new version is on the server (the web worker said so): one line, Refresh on tap. Never automatic. */
export function UpdateBanner() {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const [show, setShow] = useState(false);
  useEffect(() => onUpdateReady(() => setShow(true)), []);
  if (!show) return null;
  return (
    <Pressable testID="update-banner" accessibilityRole="button" accessibilityLabel="Naya version aa gaya, refresh" onPress={() => { if (typeof location !== "undefined") location.reload(); }}
      style={[styles.banner, styles.update, { top: insets.top + 12, backgroundColor: colors.surfaceInverse, borderColor: colors.hairline }]}>
      <T variant="caption" style={{ color: colors.onSurfaceInverse }}>Naya version aa gaya · Refresh</T>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  details: { alignSelf: "stretch", marginTop: 8, padding: 12, borderRadius: 12, borderWidth: StyleSheet.hairlineWidth, gap: 8 },
  detailsScroll: { maxHeight: 260 },
  copy: { alignSelf: "flex-end", minHeight: 44, minWidth: 64, alignItems: "center", justifyContent: "center" },
  lastWrap: { position: "absolute", left: 16, right: 16, alignItems: "center" },
  lastCard: { width: "100%", maxWidth: 520, padding: 16, borderRadius: 16, borderWidth: StyleSheet.hairlineWidth, gap: 6 },
  update: { minHeight: 44, justifyContent: "center", paddingHorizontal: 18 },
  wrap: { flex: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: 24, gap: 12 },
  center: { textAlign: "center" },
  btn: { marginTop: 12, minHeight: 48, minWidth: 160, borderRadius: 24, alignItems: "center", justifyContent: "center", paddingHorizontal: 24 },
  link: { minHeight: 44, justifyContent: "center", paddingHorizontal: 16 },
  banner: { position: "absolute", alignSelf: "center", paddingHorizontal: 14, paddingVertical: 6, borderRadius: 16, borderWidth: StyleSheet.hairlineWidth },
});

/** Phase 102 part 2: around a lazily loaded piece that is not the screen itself (an overlay, the arena bar). If its code
 *  fails to arrive (offline at launch on web) or it throws, that piece is simply absent (and `onError` may offer the
 *  usual fallback) instead of the error taking over every tab. */
export class SilentBoundary extends Component<{ children: ReactNode; onError?: () => void }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch() { this.props.onError?.(); }
  render() { return this.state.failed ? null : this.props.children; }
}
