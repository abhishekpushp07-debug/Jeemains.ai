// Phase 95 (REQ-9508): "Resume round" / "Abandon" for a round the app was killed in. Shown on the next open of Match
// setup, or of Home while the portal switch is on. Resume opens play with resume=1 (the play hook replays the saved log
// and continues; finishing is verified by the server as usual). A round older than the session expiry (24 h) can only
// be abandoned, and so can a saved log that no longer replays. The line shows the round rebuilt by replayRound (its
// moves, lives and time left), never a separate counter. Light on purpose: the engine loads only with a saved round.
import { router, useIsFocused } from "expo-router";
import { useEffect, useState } from "react";
import { Modal, Pressable, StyleSheet, Text, View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { clearResume, loadResume, type Resumable, sendEnded } from "@/src/match/state/resume";
import { fonts } from "@/src/theme";

export function ResumePrompt({ where }: { where: "home" | "setup" }) {
  const focused = useIsFocused();
  const [sv, setSv] = useState<Resumable | null>(null);
  const [sent, setSent] = useState<string | null>(null), [busy, setBusy] = useState(false);
  const { token, guestId } = useAccount();
  useEffect(() => { if (!focused) return; let live = true; void loadResume().then((v) => { if (live) setSv(v); }); return () => { live = false; }; }, [focused]);
  if ((!sv && !sent) || !focused) return null;
  if (!sv) return <Done text={sent ?? ""} onClose={() => setSent(null)} />;
  const names = (() => { try { return Object.values(JSON.parse(sv.names) as Record<string, string>); } catch { return []; } })();
  const title = names.length ? names.slice(0, 2).join(" + ") + (names.length > 2 ? ` +${names.length - 2}` : "") : "Your round";
  const rb = sv.round, stuck = !sv.expired && !rb, ended = !sv.expired && !!rb && !!sv.ended; // stuck: the saved log doesn't replay
  const left = rb ? Math.max(0, Math.ceil((rb.limitMs - rb.elapsedMs) / 1000)) : 0;
  const abandon = () => { void clearResume(); setSv(null); };
  const send = async () => { // a round that ended while its finish was unanswered (killed, reloaded, offline)
    setBusy(true);
    const r = await sendEnded({ token, guestId }, sv);
    setBusy(false);
    if (!r.ok && r.offline) { setSent("Still offline. It stays saved; try again when you're online."); return; }
    setSv(null);
    setSent(r.ok ? `${r.verified ? "Verified by the server" : "Checked"}: ${r.score} points · ${r.stars} of 3 stars` : r.code === "already_finished" ? "That round was already checked." : `Not verified (${r.code})`);
  };
  const resume = () => {
    setSv(null);
    router.push({ pathname: "/match/play", params: { chapter_ids: sv.played.join(","), level: String(sv.config.level), resume: "1", names: sv.names } });
  };
  return (
    <Modal transparent animationType="fade" visible onRequestClose={abandon}>
      <View testID="match-resume-prompt" style={styles.back}>
        <View style={styles.card} accessibilityViewIsModal>
          <Text style={styles.eyebrow}>{where === "home" ? "MATCH · UNFINISHED" : "UNFINISHED ROUND"}</Text>
          <Text testID="match-resume-title" style={styles.title}>{sv.expired ? "This round has expired" : stuck ? "This round can't be resumed" : ended ? "Your last round wasn't checked yet" : "Resume your round?"}</Text>
          <Text testID="match-resume-line" style={styles.line}>{`${title} · L ${sv.config.level}${rb ? ` · ${rb.session.moves} moves · ${ended ? `${rb.score} points` : `${rb.session.lives} lives${sv.expired ? "" : ` · ${left}s left`}`}` : ""}`}</Text>
          {sv.expired ? <Text testID="match-resume-expired" style={styles.note}>Rounds can be resumed for 24 hours. This one can only be abandoned.</Text> : null}
          {ended ? <Text testID="match-resume-ended" style={styles.note}>{"It ended while the server was checking it (or you were offline). Send it now to keep your score and level."}</Text> : null}
          {sv && sent ? <Text testID="match-resume-note" style={styles.note}>{sent}</Text> : null}
          {stuck ? <Text testID="match-resume-stuck" style={styles.note}>{"Its saved moves couldn't be rebuilt on this phone, so it can only be abandoned."}</Text> : null}
          <View style={styles.row}>
            <Pressable testID="match-resume-abandon" accessibilityRole="button" onPress={abandon} style={({ pressed }) => [styles.btn, styles.ghost, pressed && styles.pressed]}>
              <Text style={styles.ghostT}>Abandon</Text>
            </Pressable>
            {ended ? <Pressable testID="match-resume-send" accessibilityRole="button" disabled={busy} onPress={() => void send()} style={({ pressed }) => [styles.btn, styles.primary, (pressed || busy) && styles.pressed]}>
              <Text style={styles.primaryT}>{busy ? "Sending…" : "Send result"}</Text>
            </Pressable> : null}
            {sv.expired || stuck || ended ? null : <Pressable testID="match-resume-yes" accessibilityRole="button" onPress={resume} style={({ pressed }) => [styles.btn, styles.primary, pressed && styles.pressed]}>
              <Text style={styles.primaryT}>Resume round</Text>
            </Pressable>}
          </View>
        </View>
      </View>
    </Modal>
  );
}

function Done({ text, onClose }: { text: string; onClose: () => void }) {
  return (
    <Modal transparent animationType="fade" visible onRequestClose={onClose}>
      <View testID="match-resume-sent" style={styles.back}>
        <View style={styles.card} accessibilityViewIsModal>
          <Text style={styles.eyebrow}>LAST ROUND</Text>
          <Text testID="match-resume-sent-line" style={styles.line}>{text}</Text>
          <View style={styles.row}>
            <Pressable testID="match-resume-sent-ok" accessibilityRole="button" onPress={onClose} style={({ pressed }) => [styles.btn, styles.primary, pressed && styles.pressed]}>
              <Text style={styles.primaryT}>OK</Text>
            </Pressable>
          </View>
        </View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  back: { flex: 1, backgroundColor: "rgba(6,40,44,0.35)", alignItems: "center", justifyContent: "center", padding: 24 },
  card: { width: "100%", maxWidth: 380, borderRadius: 26, padding: 22, gap: 8, backgroundColor: "rgba(244,255,253,0.98)", borderWidth: 2, borderColor: "#FFFFFF", shadowColor: "#0A8F95", shadowOpacity: 0.35, shadowRadius: 22, shadowOffset: { width: 0, height: 8 } },
  eyebrow: { fontFamily: fonts.bold, fontSize: 11.5, letterSpacing: 1.4, color: "#056A70" },
  title: { fontFamily: fonts.bold, fontSize: 21, color: "#0C3B40" },
  line: { fontFamily: fonts.medium, fontSize: 14.5, lineHeight: 20, color: "#22555A" },
  note: { fontFamily: fonts.regular, fontSize: 13.5, lineHeight: 19, color: "#22555A" },
  row: { flexDirection: "row", gap: 10, marginTop: 10 },
  btn: { flex: 1, minHeight: 48, borderRadius: 999, alignItems: "center", justifyContent: "center", paddingHorizontal: 12 },
  primary: { backgroundColor: "#07767C", borderWidth: 2, borderColor: "#FFFFFF", shadowColor: "#0A8F95", shadowOpacity: 0.45, shadowRadius: 10, shadowOffset: { width: 0, height: 4 } },
  ghost: { backgroundColor: "rgba(255,255,255,0.95)", borderWidth: 1.5, borderColor: "rgba(5,106,112,0.25)" },
  primaryT: { fontFamily: fonts.bold, fontSize: 15.5, color: "#FFFFFF" },
  ghostT: { fontFamily: fonts.bold, fontSize: 15.5, color: "#056A70" },
  pressed: { opacity: 0.85, transform: [{ scale: 0.98 }] },
});
