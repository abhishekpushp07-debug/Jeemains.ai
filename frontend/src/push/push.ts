// Notifications through the owner's own Firebase (Android) and Apple (iPhone) accounts (Phase 2, 30 Nov 2026).
// The phone asks only after the student taps "On karo" (the Home card or Account), never by itself. It then gives its
// own address (getDevicePushTokenAsync: Firebase's on Android, Apple's on iPhone; never Expo's push service) to the
// app's server behind the Rapid Fire grant: POST /api/rf/push/device (backend/push_devices.py). Each account chooses for
// itself: another student signing in on this phone gets nothing until they turn it on too. Turning off and signing out
// tell the server (/device/off). A tap opens the screen the owner picked (screens.json; anything else opens Home).
// The web has its own copy of this file (push.web.ts) that does nothing: browsers get no notifications.
import { useSyncExternalStore } from "react";
import { Platform } from "react-native";
import Constants from "expo-constants";
import * as Notifications from "expo-notifications";
import { ApiError, rf } from "@/src/api/client";
import { storage } from "@/src/utils/storage";
import SCREENS from "./screens.json";

/** on · off (may be turned on) · denied (asked once and refused: one more ask) · blocked (only the phone's Settings) ·
 *  unavailable (this phone could not get its address, e.g. a build without Firebase) · unknown (not read yet). */
export type PushState = "unknown" | "on" | "off" | "denied" | "blocked" | "unavailable";
export const PUSH_SUPPORTED = true;
const want = (uid: string) => "jl_push_want_" + uid;
const cardKey = (uid: string) => "jl_push_card_" + uid;
const LINK = "jl_push_link", ASKS = "jl_push_asks", MOST_ASKS = 2, RESYNC_MS = 3 * 86400_000;
type Link = { uid: string; token: string; at: number };

// A notification that comes while the app is open shows as a banner too.
Notifications.setNotificationHandler({ handleNotification: async () => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: true, shouldSetBadge: false }) });

let state: PushState = "unknown";
const subs = new Set<() => void>();
const put = (next: PushState) => { if (next !== state) { state = next; subs.forEach(f => f()); } };
const subscribe = (f: () => void) => { subs.add(f); return () => { subs.delete(f); }; };
const read = () => state;
export const usePushState = () => useSyncExternalStore(subscribe, read, read);

const pause = (ms: number) => new Promise<void>(done => setTimeout(done, ms));
async function readLink(): Promise<Link | null> {
  try { return JSON.parse((await storage.getItem<string | null>(LINK, null)) || "null"); } catch { return null; }
}
async function address(): Promise<string> {
  const t = await Promise.race([Notifications.getDevicePushTokenAsync(), pause(15000).then(() => { throw new Error("no address"); })]);
  return String(t.data);
}
async function tell(uid: string, token: string) {
  await rf("/push/device", uid, { method: "POST", body: { platform: Platform.OS, token, app: Constants.expoConfig?.version ?? "" } });
  await storage.setItem(LINK, JSON.stringify({ uid, token, at: Date.now() }));
}
async function untell(uid: string, token: string, why: "student" | "signed_out") {
  await rf("/push/device/off", uid, { method: "POST", body: { token, why } });
  await storage.removeItem(LINK);
}
// Android 13+: the channel exists before the ask (and every notification uses it).
const channel = () => Platform.OS === "android"
  // eslint-disable-next-line import/namespace -- exported through expo-notifications' `export *` (the rule cannot follow it)
  ? Notifications.setNotificationChannelAsync("default", { name: "JEELIVE updates", importance: Notifications.AndroidImportance.HIGH, sound: "default" }).then(() => {}, () => {})
  : Promise.resolve();

/** Reads the state for the Account row and the Home card; asks nothing. */
export async function refreshPushState(uid: string) {
  const [perm, wanted, asks] = await Promise.all([Notifications.getPermissionsAsync().catch(() => null), storage.getItem<boolean>(want(uid), false), storage.getItem<number>(ASKS, 0).then(n => n ?? 0)]);
  if (!perm) return put("unavailable");
  if (perm.granted) return put(wanted ? "on" : "off");
  if (perm.status === "denied") return put(!perm.canAskAgain || asks >= MOST_ASKS ? "blocked" : "denied");
  put("off");
}

/** The student tapped "On karo": asks the phone (at most twice in all), then gives the address to the server.
 *  Throws an ApiError only when the server could not be reached (the choice is kept: the next app open tries again). */
export async function turnOnPush(uid: string): Promise<PushState> {
  await channel();
  let perm = await Notifications.getPermissionsAsync();
  if (!perm.granted) {
    const asks = (await storage.getItem<number>(ASKS, 0)) ?? 0;
    if (perm.status === "denied" && (!perm.canAskAgain || asks >= MOST_ASKS)) { put("blocked"); return "blocked"; }
    await storage.setItem(ASKS, asks + 1);
    perm = await Notifications.requestPermissionsAsync();
    if (!perm.granted) { const s = perm.canAskAgain && asks + 1 < MOST_ASKS ? "denied" : "blocked"; put(s); return s; }
  }
  await storage.setItem(want(uid), true);
  let token: string;
  try { token = await address(); } catch { put("unavailable"); return "unavailable"; }
  await tell(uid, token);
  put("on");
  return "on";
}

export async function turnOffPush(uid: string) {
  await storage.setItem(want(uid), false);
  put("off");
  const link = await readLink();
  if (link?.uid === uid) await untell(uid, link.token, "student").catch(() => {}); // offline: the next app open tells it
}

/** After a sign-in and on every return to the app: says the address again when it changed (or every few days), and
 *  tells the server when notifications were switched off in the phone's Settings. Never asks anything. */
export async function syncPush(uid: string) {
  try {
    const [perm, wanted, link] = await Promise.all([Notifications.getPermissionsAsync(), storage.getItem<boolean>(want(uid), false), readLink()]);
    if (wanted && perm.granted) {
      const token = await address().catch(() => null);
      if (!token) return put("unavailable");
      put("on");
      if (link?.uid !== uid || link.token !== token || Date.now() - link.at > RESYNC_MS) await tell(uid, token);
      return;
    }
    if (link?.uid === uid) await untell(uid, link.token, "student");
  } catch { /* no line, or the server is busy: the next return to the app tries again */ }
  await refreshPushState(uid).catch(() => {});
}

/** Signing out: this phone stops getting that account's notifications (at most 3 seconds; offline it is skipped). */
export async function unlinkPush(uid: string) {
  const link = await readLink();
  if (link?.uid !== uid) return;
  await Promise.race([untell(uid, link.token, "signed_out"), pause(3000)]).catch(() => {});
  put("unknown");
}

/** A new address from Firebase / Apple (they change it now and then) goes to the server at once. */
export function watchAddress(uid: string) {
  const sub = Notifications.addPushTokenListener(async t => {
    if (await storage.getItem<boolean>(want(uid), false)) await tell(uid, String(t.data)).catch(() => {});
  });
  return () => sub.remove();
}

const ROUTES: Record<string, string> = Object.fromEntries(SCREENS.map(s => [s.id, s.route]));
/** The screen a notification opens: its `screen` (Apple and the Expo shape give it as data, Firebase as JSON text). */
export function routeOf(data: any): string {
  let d = data;
  if (d && typeof d.body === "string") { try { d = JSON.parse(d.body); } catch { /* not ours */ } }
  return (typeof d?.screen === "string" && ROUTES[d.screen]) || ROUTES.home;
}

/** Calls `open` with the screen of a tapped notification: the one that opened the app, and every later tap. */
export function onPushOpen(open: (route: string) => void) {
  const handle = (r: Notifications.NotificationResponse | null) => {
    if (!r?.notification) return;
    open(routeOf(r.notification.request.content.data));
    try { Notifications.clearLastNotificationResponse(); } catch { /* older native part: the same tap is not seen twice anyway */ }
  };
  try { handle(Notifications.getLastNotificationResponse()); } catch { /* nothing opened the app */ }
  const sub = Notifications.addNotificationResponseReceivedListener(handle);
  return () => sub.remove();
}

export const cardDismissed = (uid: string) => storage.getItem<boolean>(cardKey(uid), false);
export const dismissCard = (uid: string) => storage.setItem(cardKey(uid), true);
export { ApiError };
