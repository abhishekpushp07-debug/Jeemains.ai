// Phase 37b: the gentle sign-in invitation. One shared glass sheet, "Apni progress safe karo", offered only at value
// moments (a Rapid Fire game done, the first Wit Card favourite, a Dream college, a Story-streak milestone, a Rank result
// in Meri details, a Colleges Compare). It never blocks anything and signed-in players never see it. The caps live in
// ./rule.ts (pure); the counters are kept on the device (offline-safe) and mirrored to the guest's server record.
// While a game, match or story is running the moment waits for its close / result screen (useInviteBusy).
import { useRouter } from "expo-router";
import { useCallback, useEffect, useRef, useState } from "react";
import { StyleSheet, View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { PressScale } from "@/src/glass/Glass";
import { GlassSheet, useGlassInk } from "@/src/kit/WaterKit";
import { rk } from "@/src/rank/api";
import { useTheme } from "@/src/theme";
import { useWaterHue } from "@/src/tint/water";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";

import { blocked, closed, newer, opened, shown, START, type Close, type InviteState } from "./rule";

export type Moment = "rapid" | "favourite" | "dream" | "streak" | "rank" | "compare";
const KEY = "witcards.invite";

// ---- module bus: data modules raise moments without React plumbing; screens mark themselves busy ----
const moments = new Set<(m: Moment) => void>();
export const inviteMoment = (m: Moment) => moments.forEach((f) => f(m));
let busy = 0;
const busyWatch = new Set<() => void>();
/** A running game / match / story: an invitation raised now waits for its close or result screen. */
export function useInviteBusy(active: boolean) {
  useEffect(() => {
    if (!active) return;
    busy += 1;
    busyWatch.forEach((f) => f());
    return () => { busy -= 1; busyWatch.forEach((f) => f()); };
  }, [active]);
}

/** Raises a moment when a result / close screen appears (e.g. the All India result). */
export function InviteAt({ moment }: { moment: Moment }) {
  useEffect(() => { inviteMoment(moment); }, [moment]);
  return null;
}

// ---- test-only controls (preview / dev builds; production builds have no __DEV__) ----
let offset = 0;
const now = () => Date.now() + offset;

export function InviteHost() {
  const { account, guestId } = useAccount();
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const st = useRef<InviteState | null>(null);
  const pending = useRef(false);
  const signedIn = !!account;

  const save = useCallback((next: InviteState) => {
    st.current = next;
    void storage.setItem(KEY, JSON.stringify(next));
    if (guestId) rk<{ state: InviteState }>("/rf/invite", { token: null, guestId }, { method: "PUT", body: next }).catch(() => { /* offline: sent next time */ });
  }, [guestId]);

  // Load the device copy (and the server mirror when online); record the very first session.
  useEffect(() => {
    let live = true;
    (async () => {
      const raw = await storage.getItem(KEY, "");
      let s: InviteState = typeof raw === "string" && raw ? { ...START, ...JSON.parse(raw) } : START;
      if (guestId) {
        const srv = await rk<{ state: InviteState | null }>("/rf/invite", { token: null, guestId }).catch(() => null);
        if (srv?.state) s = newer(s, { ...START, ...srv.state });
      }
      if (live) save(opened(s, now()));
    })();
    return () => { live = false; };
  }, [guestId, save]);

  const tryShow = useCallback(() => {
    const s = st.current;
    if (!s || open) return;
    const why = blocked(s, now(), { signedIn, busy: busy > 0 });
    if (why === "busy") { pending.current = true; return; }
    if (why) return;
    pending.current = false;
    save(shown(s, now()));
    setOpen(true);
  }, [open, signedIn, save]);

  useEffect(() => {
    const onMoment = () => tryShow();
    const onBusy = () => { if (busy === 0 && pending.current) setTimeout(tryShow, 600); }; // on the close / result screen
    moments.add(onMoment);
    busyWatch.add(onBusy);
    return () => { moments.delete(onMoment); busyWatch.delete(onBusy); };
  }, [tryShow]);

  const close = useCallback((how: Close) => {
    if (st.current) save(closed(st.current, how, now()));
    setOpen(false);
  }, [save]);

  // test-only hooks for the preview tester (see /app/memory/test_credentials.md)
  useEffect(() => {
    if (!__DEV__) return;
    (globalThis as Record<string, unknown>).__witInvite = {
      setNow: (t: number) => { offset = t - Date.now(); },
      advance: (ms: number) => { offset += ms; },
      reset: () => { offset = 0; save({ ...START, first: Date.now() - 3 * 60_000 }); },
      state: () => ({ ...st.current, now: now(), busy, open }),
      moment: (m: Moment) => inviteMoment(m),
    };
  }, [save, open]);

  if (signedIn) return null;
  return (
    <GlassSheet open={open} onClose={() => close("soft")} testID="invite-sheet" scrimTestID="invite-sheet-scrim">
      <InviteBody
        onSignIn={() => { close("soft"); router.push("/entry"); }} // back here after (merged) or on cancel, nothing lost
        onLater={() => close("abhi")} />
    </GlassSheet>
  );
}

function InviteBody({ onSignIn, onLater }: { onSignIn: () => void; onLater: () => void }) {
  const { colors } = useTheme();
  const hue = useWaterHue();
  const ink = useGlassInk();
  const deep = hue.ink === "#FFFFFF" ? colors.surface : "#FFFFFF";
  return (
    <View style={styles.body}>
      <T testID="invite-title" variant="title" style={{ color: ink.on }}>Apni progress safe karo</T>
      <T testID="invite-text" variant="callout" style={{ color: ink.soft }}>Sign in karo to tumhare cards, streak, Dream aur Rapid Fire sab safe rahenge, naye phone pe bhi.</T>
      <PressScale testID="invite-sign-in" accessibilityRole="button" accessibilityLabel="Sign in / Sign up" onPress={onSignIn}
        style={[styles.primary, { backgroundColor: hue.ink === "#FFFFFF" ? hue.stroke : hue.ink }]}>
        <T variant="label" style={{ color: deep }}>Sign in / Sign up</T>
      </PressScale>
      <PressScale testID="invite-later" accessibilityRole="button" accessibilityLabel="Abhi nahi" onPress={onLater} style={[styles.later, { borderColor: ink.faint }]}>
        <T variant="label" style={{ color: ink.on }}>Abhi nahi</T>
      </PressScale>
    </View>
  );
}

const styles = StyleSheet.create({
  body: { gap: 12, paddingTop: 4 },
  primary: { minHeight: 48, borderRadius: 24, alignItems: "center", justifyContent: "center", marginTop: 4 },
  later: { minHeight: 48, borderRadius: 24, alignItems: "center", justifyContent: "center", borderWidth: 1 },
});
