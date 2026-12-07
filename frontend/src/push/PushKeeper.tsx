// Mounted once in app/_layout.tsx. While a student is signed in: tells the server this phone's address after a sign-in
// and on every return to the app (only for an account that turned notifications on), and opens the screen of a tapped
// notification. A tap during a test or a live Rapid Fire match only brings the app up: the student is never pulled out.
import { useEffect, useState } from "react";
import { AppState } from "react-native";
import { useRouter, useSegments } from "expo-router";
import { useAuth } from "@/src/auth";
import { studentId } from "@/src/guestMode";
import { PUSH_SUPPORTED, onPushOpen, syncPush, watchAddress } from "./push";

export function PushKeeper() {
  const { user, ready } = useAuth();
  const uid = studentId(user?.id); // a Rapid Fire guest (src/guestMode.ts) gets no notifications
  const router = useRouter();
  const seg = useSegments() as string[];
  const [route, setRoute] = useState<string | null>(null);
  const busy = seg[0] === "attempt" || (seg[0] === "rapid" && ["duel", "session", "daily", "room", "cup", "watch"].includes(seg[1] || ""));

  useEffect(() => {
    if (!PUSH_SUPPORTED || !uid) return;
    void syncPush(uid);
    const app = AppState.addEventListener("change", s => { if (s === "active") void syncPush(uid); });
    const stop = watchAddress(uid);
    return () => { app.remove(); stop(); };
  }, [uid]);

  useEffect(() => PUSH_SUPPORTED ? onPushOpen(setRoute) : undefined, []);

  useEffect(() => {
    if (!route || !ready) return;
    if (uid && !busy) router.push(route as any); // signed out: the sign-in screen comes first, the tap is let go
    setRoute(null);
  }, [route, ready, uid, busy, router]);

  return null;
}
