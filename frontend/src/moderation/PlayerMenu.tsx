// Phase 144 (REQ-14404..14408): the "…" on another player (leaderboard rows, duel opponent, friends, gang members).
// Opens a bottom sheet: Report (reason + optional note) and Block / Unblock. Guests are asked to sign in.
import { router } from "expo-router";
import { useState } from "react";
import { ActivityIndicator, Modal, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { KeyboardAvoidingView } from "react-native-keyboard-controller";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useWho } from "@/src/duel/api";
import { blockPlayer, REASONS, Reason, reportPlayer, unblockPlayer, useBlocked } from "@/src/moderation/store";
import { useTheme } from "@/src/theme";

type P = { pid: string; name: string; avatar?: string | null; testID?: string; size?: number };

export function PlayerMenu({ pid, name, avatar, testID, size = 44 }: P) {
  const { colors } = useTheme();
  const [open, setOpen] = useState(false);
  return (
    <>
      <Pressable testID={testID ?? `player-menu-${pid}`} accessibilityRole="button" accessibilityLabel={`More for ${name}`} hitSlop={6}
        onPress={() => setOpen(true)} style={({ pressed }) => [styles.dots, { width: size, height: size, opacity: pressed ? 0.6 : 1 }]}>
        <Text style={[styles.dotsText, { color: colors.textSecondary }]}>•••</Text>
      </Pressable>
      {open ? <PlayerSheet pid={pid} name={name} avatar={avatar} onClose={() => setOpen(false)} /> : null}
    </>
  );
}

export function PlayerSheet({ pid, name, avatar, onClose }: P & { onClose: () => void }) {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const who = useWho();
  const { pids } = useBlocked();
  const blocked = pids.has(pid);
  const [step, setStep] = useState<"menu" | "report" | "done">("menu");
  const [reason, setReason] = useState<Reason | null>(null);
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const shown = blocked ? "Blocked player" : name;

  const run = async (f: () => Promise<unknown>, done: string) => {
    setBusy(true); setMsg(null);
    try { await f(); setMsg(done); setStep("done"); setTimeout(onClose, 1100); }
    catch (e) { setMsg(e instanceof Error ? e.message : "Something went wrong."); }
    finally { setBusy(false); }
  };

  const Btn = ({ label, onPress, testID, primary, disabled }: { label: string; onPress: () => void; testID: string; primary?: boolean; disabled?: boolean }) => (
    <Pressable testID={testID} accessibilityRole="button" disabled={disabled || busy} onPress={onPress}
      style={({ pressed }) => [styles.btn, primary ? { backgroundColor: colors.ctaFill } : { backgroundColor: colors.surfaceSecondary, borderColor: colors.border, borderWidth: StyleSheet.hairlineWidth },
        { opacity: disabled ? 0.5 : pressed ? 0.8 : 1 }]}>
      <Text style={[styles.btnText, { color: primary ? colors.ctaLabel : colors.text }]}>{label}</Text>
    </Pressable>
  );

  return (
    <Modal transparent animationType="slide" visible onRequestClose={onClose} statusBarTranslucent>
      <Pressable testID="player-sheet-backdrop" accessibilityLabel="Close" style={styles.backdrop} onPress={onClose} />
      <KeyboardAvoidingView behavior="padding" style={styles.holder} pointerEvents="box-none">
        <View testID="player-sheet" style={[styles.sheet, { backgroundColor: colors.surface, borderColor: colors.borderStrong, paddingBottom: insets.bottom + 16 }]}>
          <View style={[styles.grab, { backgroundColor: colors.borderStrong }]} />
          <Text testID="player-sheet-title" style={[styles.title, { color: colors.text }]} numberOfLines={1}>{step === "report" ? `Report ${shown}` : shown}</Text>
          {!who.token ? (
            <>
              <Text testID="player-sheet-signin-note" style={[styles.body, { color: colors.textSecondary }]}>Sign in to report or block players.</Text>
              <Btn testID="player-sheet-signin" label="Sign in" primary onPress={() => { onClose(); router.push("/entry"); }} />
            </>
          ) : step === "menu" ? (
            <>
              <Btn testID="player-sheet-report" label="Report player" onPress={() => setStep("report")} />
              {blocked
                ? <Btn testID="player-sheet-unblock" label="Unblock" onPress={() => void run(() => unblockPlayer(who, pid), "Unblocked")} />
                : <Btn testID="player-sheet-block" label="Block player" onPress={() => void run(() => blockPlayer(who, { pid, name, avatar }), "Blocked. They can't challenge, add or invite you now.")} />}
              {!blocked ? <Text style={[styles.hint, { color: colors.textSecondary }]}>Blocking stops duels, friend requests and gang invites both ways, and hides their name from you.</Text> : null}
            </>
          ) : step === "report" ? (
            <>
              <Text style={[styles.body, { color: colors.textSecondary }]}>Why are you reporting this player?</Text>
              <View style={styles.reasons}>
                {REASONS.map((r) => (
                  <Pressable key={r} testID={`report-reason-${r.toLowerCase().replace(/\s+/g, "-")}`} accessibilityRole="radio" accessibilityState={{ selected: reason === r }}
                    onPress={() => setReason(r)} style={[styles.reason, { borderColor: reason === r ? colors.brandPrimary : colors.border, backgroundColor: reason === r ? colors.brandTertiary : colors.surfaceSecondary }]}>
                    <View style={[styles.radio, { borderColor: reason === r ? colors.brandPrimary : colors.textTertiary }]}>{reason === r ? <View style={[styles.radioDot, { backgroundColor: colors.brandPrimary }]} /> : null}</View>
                    <Text style={[styles.reasonText, { color: colors.text }]}>{r}</Text>
                  </Pressable>
                ))}
              </View>
              <TextInput testID="report-note-input" value={note} onChangeText={(t) => setNote(t.slice(0, 200))} placeholder="Add a note (optional)"
                placeholderTextColor={colors.textTertiary} multiline maxLength={200}
                style={[styles.note, { color: colors.inputText ?? colors.text, borderColor: colors.border, backgroundColor: colors.surfaceSecondary }]} />
              <Text style={[styles.count, { color: colors.textTertiary }]}>{note.length}/200</Text>
              <Btn testID="report-send-button" label={busy ? "Sending…" : "Send report"} primary disabled={!reason}
                onPress={() => reason && void run(() => reportPlayer(who, pid, reason, note), "Report bhej di. Thanks, we'll take a look.")} />
            </>
          ) : null}
          {busy ? <ActivityIndicator color={colors.brandPrimary} /> : null}
          {msg ? <Text testID="player-sheet-message" style={[styles.msg, { color: colors.text }]}>{msg}</Text> : null}
          {step !== "done" ? <Btn testID="player-sheet-cancel" label="Cancel" onPress={onClose} /> : null}
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}

const styles = StyleSheet.create({
  dots: { alignItems: "center", justifyContent: "center", borderRadius: 22 },
  dotsText: { fontSize: 14, letterSpacing: 1, fontWeight: "700" },
  backdrop: { ...StyleSheet.absoluteFill, backgroundColor: "rgba(0,0,0,0.45)" },
  holder: { flex: 1, justifyContent: "flex-end" },
  sheet: { borderTopLeftRadius: 24, borderTopRightRadius: 24, borderWidth: StyleSheet.hairlineWidth, paddingHorizontal: 20, paddingTop: 8, gap: 12, width: "100%", maxWidth: 560, alignSelf: "center" },
  grab: { width: 40, height: 4, borderRadius: 2, alignSelf: "center", marginBottom: 4 },
  title: { fontSize: 18, fontWeight: "700" },
  body: { fontSize: 15, lineHeight: 21 },
  hint: { fontSize: 13, lineHeight: 18 },
  btn: { minHeight: 48, borderRadius: 14, alignItems: "center", justifyContent: "center", paddingHorizontal: 16 },
  btnText: { fontSize: 16, fontWeight: "600" },
  reasons: { gap: 8 },
  reason: { minHeight: 48, borderRadius: 14, borderWidth: 1, flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 14 },
  radio: { width: 20, height: 20, borderRadius: 10, borderWidth: 2, alignItems: "center", justifyContent: "center" },
  radioDot: { width: 10, height: 10, borderRadius: 5 },
  reasonText: { fontSize: 15, fontWeight: "500" },
  note: { minHeight: 72, borderRadius: 14, borderWidth: 1, padding: 12, fontSize: 15, textAlignVertical: "top" },
  count: { fontSize: 12, alignSelf: "flex-end", marginTop: -8 },
  msg: { fontSize: 14, lineHeight: 20, textAlign: "center" },
});
