// Phase 97 (REQ-9717..9719, JRN-9711): tonight's Match Cup Night card: 9:00 pm IST, doors from 8:30 pm, "Join tonight"
// (one seat a night), the T-5 min reminder (GET /cups/night/reminder), tonight's subject and chapters only when the server
// sends them. A server content.label ("Tonight: Chemistry · …") is the main line, exactly as sent. The exam's night is hidden while the server says it's unavailable (NEET while its portal is off).
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";

import { GlassCard } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { NightNotice, NightView } from "@/src/match/api/group";
import type { Who } from "@/src/match/state/api";
import { duelMessage } from "@/src/match/state/duels";
import { cups, groupMessage, skewOf } from "@/src/match/state/group";
import { useWorld } from "@/src/match/ui/World";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { fonts } from "@/src/theme";
import { T } from "@/src/type/Text";

export function NightCard({ who, onCup }: { who: Who; onCup: (id: string) => void }) {
  const w = useWorld(), exam = usePrefs().exam === "NEET" ? "NEET" : "JEE";
  const [skew, setSkew] = useState(0), [now, setNow] = useState(Date.now());
  useEffect(() => { const k = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(k); }, []);
  const [n, setN] = useState<NightView | null | "off">(null), [rem, setRem] = useState<NightNotice | null>(null), [busy, setBusy] = useState(false), [note, setNote] = useState("");
  useEffect(() => {
    if (!who.token && !who.guestId) return;
    let on = true;
    const load = () => { void cups.night(who, exam).then((v) => { if (on) { setN(v); setSkew(skewOf(v.server_now)); } }).catch(() => { if (on) setN("off"); }); void cups.reminder(who).then((r) => { if (on) setRem(r.notice); }).catch(() => {}); };
    load(); const t = setInterval(load, 20000);
    return () => { on = false; clearInterval(t); };
  }, [who, exam]);
  if (n === "off" || n === null) return null; // not_available (NEET while its portal is off) or not loaded: nothing to show
  const t = (now + skew) / 1000, until = (ts: number) => { const s = Math.max(0, Math.round(ts - t)); return s >= 3600 ? `${Math.floor(s / 3600)} h ${Math.floor((s % 3600) / 60)} min` : s >= 60 ? `${Math.floor(s / 60)} min ${s % 60} s` : `${s} s`; }; // 97u: on the server's clock
  const count = t < n.doors_ts ? `Doors open in ${until(n.doors_ts)}` : t < n.start_ts ? `Starts in ${until(n.start_ts)}` : null;
  const join = async () => { setBusy(true); setNote(""); try { await cups.nightJoin(who, exam); setN({ ...n, seated: true, seats: n.seats + 1 }); } catch (e) { setNote(groupMessage(e, duelMessage)); } finally { setBusy(false); } };
  return (
    <GlassCard testID="match-night" radius={24} style={styles.card}>
      <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>{`MATCH CUP NIGHT · ${n.exam}`}</T>
      {n.content?.label ? <>{/* the server's ready-made label, exactly as sent, as the main line; time + level as secondary lines */}
        <T testID="match-night-label" variant="headline" style={{ color: w.deep, fontFamily: fonts.bold, flexShrink: 1 }}>{n.content.label}</T>
        <T testID="match-night-time" variant="label" style={{ fontFamily: fonts.bold }}>{`${n.time_label} IST · doors from ${n.doors_label}`}</T>
        <View style={styles.meta}>
          <View testID="match-night-level" style={[styles.chip, { borderColor: w.deep }]}><T variant="caption" style={{ color: w.deep, fontFamily: fonts.bold }}>{`L${n.content.level}`}</T></View>
          <T testID="match-night-doors" variant="caption" tone="secondary" style={{ flexShrink: 1 }}>{`groups of up to 16 · ${n.seats} seated`}</T>
        </View>
        {count ? <T testID="match-night-countdown" variant="label" style={{ color: w.deep, fontFamily: fonts.bold }}>{count}</T> : null}
      </> : <>
        <T testID="match-night-time" variant="title" style={{ color: w.deep, fontFamily: fonts.bold }}>{`Tonight ${n.time_label} IST`}</T>
        <T testID="match-night-doors" variant="caption" tone="secondary">{`Doors open from ${n.doors_label} · groups of up to 16 · ${n.seats} seated`}</T>
        {count ? <T testID="match-night-countdown" variant="label" style={{ color: w.deep, fontFamily: fonts.bold }}>{count}</T> : null}
        {n.content ? <View testID="match-night-content" style={{ gap: 2 }}>
          <T variant="label" style={{ fontFamily: fonts.bold }}>{`${n.content.subject} · L${n.content.level}`}</T>
          <T variant="caption" tone="secondary">{n.content.chapters.join(" · ")}</T>
        </View> : null}
      </>}
      {rem ? <T testID="match-night-reminder" variant="label" style={{ color: w.accentText, fontFamily: fonts.bold }}>{`Cup Night starts at ${rem.time_label}: 5 minutes to go`}</T> : null}
      {n.phase === "live" && n.cup_id ? <GlossyCTA testID="match-night-open-cup" label="Open your cup" icon="bolt" onPress={() => onCup(n.cup_id!)} />
        : n.seated ? <T testID="match-night-seated" variant="callout" style={{ color: w.deep, fontFamily: fonts.bold }}>{n.phase === "live" ? "You have a seat: the draw is on…" : "You have a seat tonight"}</T>
        : n.phase === "doors" ? <GlossyCTA testID="match-night-join" label="Join tonight" icon="users" busy={busy} disabled={busy} onPress={() => void join()} />
        : n.phase === "before" ? null : <T testID="match-night-closed" variant="caption" tone="secondary">{"Tonight's Cup Night has started."}</T>}
      {note ? <T testID="match-night-note" variant="caption" tone="secondary">{note}</T> : null}
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { padding: 16, gap: 8 },
  meta: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 8 },
  chip: { borderWidth: 1.5, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 1 },
});
