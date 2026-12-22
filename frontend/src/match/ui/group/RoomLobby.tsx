// Phase 97 (REQ-9710/9711/9713): the lobby of a room / gang war. Room: 5 seats, the share code, Invite friends (the
// shared friends list; a blocked / non-friend invite answers "Can't invite this player"), Add a practice rival (host),
// Start when 3-5 seats are filled (host). Gang war: sides A and B (up to 5 a side), the war ID for your gang-mates to
// join with, Start once both sides have a member (challenger). Everyone else waits for the host.
import * as Clipboard from "expo-clipboard";
import { useEffect, useState } from "react";
import { Modal, Pressable, ScrollView, Share, StyleSheet, View } from "react-native";

import { GlassCard } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { RoomSeat, RoomView, Side } from "@/src/match/api/group";
import type { Who } from "@/src/match/state/api";
import { duelMessage, duels, type Friend } from "@/src/match/state/duels";
import { group, groupMessage, rooms } from "@/src/match/state/group";
import { useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { seatName } from "./StripRow";

const msg = (e: unknown) => groupMessage(e, duelMessage);

export function Lobby({ v, who, apply, onLeave }: { v: RoomView; who: Who; apply: (x: RoomView) => void; onLeave: () => void }) {
  const w = useWorld();
  const host = v.you_seat === v.host_seat, war = v.kind === "gangwar";
  const [busy, setBusy] = useState(""), [note, setNote] = useState(""), [sheet, setSheet] = useState(false), [copied, setCopied] = useState(false);
  const run = async (k: string, f: () => Promise<RoomView>) => { setBusy(k); setNote(""); try { apply(await f()); } catch (e) { setNote(msg(e)); } finally { setBusy(""); } };
  const n = v.seats.length, ready = war ? (["A", "B"] as Side[]).every((sd) => v.seats.some((s) => s.side === sd)) : n >= 3 && n <= 5;
  const token = war ? "" : v.code ?? ""; // 97u: gang-mates find a war in their inbox and under Open wars (no ID to pass on)
  const share = () => void Share.share({ message: `Join my Match room on Wit Cards: Match → Play with friends → Join with code ${v.code}` }).catch(() => {});
  return (
    <GlassCard testID="match-room-lobby" radius={24} style={styles.card}>
      <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>{war ? `GANG WAR · ${v.gangs?.A.name ?? "A"} vs ${v.gangs?.B.name ?? "B"}` : `ROOM · ${n} of 5 seats`}</T>
      {war ? <View style={styles.sides}>{(["A", "B"] as Side[]).map((sd) => (
        <View key={sd} testID={`match-war-lobby-side-${sd}`} style={{ flex: 1, gap: 6 }}>
          <T variant="label" numberOfLines={1} style={{ fontFamily: fonts.bold }}>{`${v.gangs?.[sd]?.name ?? sd} · ${v.seats.filter((s) => s.side === sd).length}/5`}</T>
          {v.seats.filter((s) => s.side === sd).map((s) => <SeatRow key={s.seat} s={s} />)}
        </View>))}</View>
        : <View style={{ gap: 6 }}>{Array.from({ length: 5 }, (_, i) => v.seats[i] ? <SeatRow key={i} s={v.seats[i]} host={i === v.host_seat} /> : <Empty key={i} i={i} />)}</View>}
      {token ? <View style={styles.codeRow}>
        <View style={{ flex: 1 }}>
          <T variant="caption" tone="tertiary">Room code: anyone with it can join</T>
          <T testID="match-room-code" selectable variant="headline" numberOfLines={1} style={{ color: w.deep, fontFamily: fonts.bold, letterSpacing: 4 }}>{token}</T>
        </View>
        <GlossyCTA testID="match-room-share" label="Share" onPress={share} />
        <GlossyCTA testID="match-room-copy" label="Copy" done={copied} doneLabel="Copied" onPress={() => void Clipboard.setStringAsync(token).then(() => setCopied(true))} />
      </View> : null}
      {war ? <T testID="match-war-lobby-note" variant="caption" tone="secondary">Both gangs got this war in their Match inbox and under Gang War → Open wars.</T> : null}
      {!war && v.invites?.length ? <View testID="match-room-invites" style={{ gap: 4 }}>
        <T variant="caption" tone="tertiary">INVITED</T>
        {v.invites.map((x, i) => <View key={i} testID={`match-room-invite-${i}`} style={styles.inv}>
          <T variant="label" numberOfLines={1} style={{ flex: 1 }}>{x.name}</T>
          <T testID={`match-room-invite-${i}-status`} variant="caption" style={{ color: x.status === "joined" ? w.accentText : undefined, fontFamily: fonts.bold }} tone={x.status === "joined" ? undefined : "secondary"}>{x.status === "pending" ? "Pending" : x.status === "joined" ? "Joined" : "Declined"}</T>
        </View>)}
      </View> : null}
      {host && !war ? <View style={styles.btns}>
        <GlossyCTA testID="match-room-invite-open" label="Invite friends" icon="users" disabled={n >= 5 || !!busy} onPress={() => setSheet(true)} style={{ flex: 1 }} />
        <GlossyCTA testID="match-room-add-rival" label="Add practice rival" busy={busy === "rival"} disabled={n >= 5 || !!busy} onPress={() => void run("rival", () => rooms.rivals(who, v.room_id, 1))} style={{ flex: 1 }} />
      </View> : null}
      {note ? <T testID="match-room-note" variant="caption" tone="secondary">{note}</T> : null}
      {host ? <GlossyCTA testID="match-room-start" label={ready ? "Start" : war ? "Start (both sides need a member)" : "Start (needs 3 to 5 seats)"} icon="bolt" busy={busy === "start"} disabled={!ready || !!busy} onPress={() => void run("start", () => group(v.kind).start(who, v.room_id))} />
        : <T testID="match-room-wait-host" variant="callout" tone="secondary">{war ? "Waiting for the challenger to start…" : "Waiting for the host to start…"}</T>}
      <GlossyCTA testID="match-room-leave" label={host ? "Cancel" : "Leave"} onPress={onLeave} />
      {sheet ? <InviteSheet v={v} who={who} onClose={() => setSheet(false)} /> : null}
    </GlassCard>
  );
}

function SeatRow({ s, host }: { s: RoomSeat; host?: boolean }) {
  const { colors } = useTheme(), w = useWorld();
  return (
    <View testID={`match-room-seat-${s.seat}`} style={[styles.seat, { borderColor: colors.hairline }]}>
      <View style={[styles.av, { backgroundColor: w.deep }]}><T variant="caption" style={styles.avT}>{(s.bot ? "R" : s.name.trim()[0] ?? "?").toUpperCase()}</T></View>
      <T variant="label" numberOfLines={1} style={{ flex: 1, color: colors.text }}>{`${s.you ? "You" : seatName(s)}${host ? " · host" : ""}`}</T>
      {s.bot ? <T variant="caption" style={{ color: w.accentText }}>practice rival · bot</T> : null}
    </View>
  );
}
function Empty({ i }: { i: number }) {
  const { colors } = useTheme();
  return <View testID={`match-room-seat-empty-${i}`} style={[styles.seat, styles.empty, { borderColor: colors.hairline }]}><T variant="caption" tone="tertiary">Empty seat</T></View>;
}

function InviteSheet({ v, who, onClose }: { v: RoomView; who: Who; onClose: () => void }) {
  const { colors } = useTheme(), w = useWorld();
  const [list, setList] = useState<Friend[] | null>(null), [state, setState] = useState<Record<string, string>>({});
  useEffect(() => { void duels.friends(who).then((r) => setList(r.items)).catch(() => setList([])); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const sent = Object.values(state).filter((x) => x === "Invited").length;
  const invite = async (f: Friend) => {
    setState((s) => ({ ...s, [f.pid]: "Sending…" }));
    try { await rooms.invite(who, v.room_id, f.pid); setState((s) => ({ ...s, [f.pid]: "Invited" })); } catch (e) { setState((s) => ({ ...s, [f.pid]: msg(e) })); }
  };
  return (
    <Modal transparent animationType="fade" visible onRequestClose={onClose}>
      <Pressable testID="match-room-invite-backdrop" style={styles.scrim} onPress={onClose}>
        <Pressable onPress={() => {}} style={styles.wrap}>
          <GlassCard testID="match-room-invite-sheet" radius={24} style={styles.card}>
            <T variant="headline" style={{ fontFamily: fonts.bold }}>Invite up to 4 friends</T>
            <T variant="caption" tone="secondary">Your friends from Rapid Fire, one list. They get the invite in Match.</T>
            <ScrollView style={{ maxHeight: 280 }} contentContainerStyle={{ gap: 6 }}>
              {list === null ? <T testID="match-room-friends-loading" variant="caption" tone="tertiary">Loading friends…</T>
                : !list.length ? <T testID="match-room-friends-empty" variant="caption" tone="secondary">No friends yet. Add friends in Rapid Fire → Friends.</T>
                : list.map((f) => { const st = state[f.pid]; const off = st === "Sending…" || st === "Invited" || (sent >= 4 && !st); return (
                  <Pressable key={f.pid} testID={`match-room-friend-${f.pid}`} accessibilityRole="button" accessibilityLabel={`Invite ${f.name}`} disabled={off} onPress={() => void invite(f)}
                    style={({ pressed }) => [styles.seat, { borderColor: colors.hairline, opacity: pressed ? 0.6 : 1 }]}>
                    <View style={[styles.dot, { backgroundColor: f.online ? "#22B573" : colors.hairline }]} />
                    <T variant="label" numberOfLines={1} style={{ flex: 1, color: colors.text }}>{f.name}</T>
                    <T testID={`match-room-friend-${f.pid}-state`} variant="caption" numberOfLines={2} style={{ maxWidth: 150, textAlign: "right", color: st && st !== "Invited" && st !== "Sending…" ? colors.textSecondary : w.accentText, fontFamily: fonts.bold }}>{st ?? "Invite"}</T>
                  </Pressable>); })}
            </ScrollView>
            <GlossyCTA testID="match-room-invite-close" label="Done" onPress={onClose} />
          </GlassCard>
        </Pressable>
      </Pressable>
    </Modal>
  );
}

const styles = StyleSheet.create({
  card: { padding: 18, gap: 10 },
  sides: { flexDirection: "row", gap: 10 },
  seat: { flexDirection: "row", alignItems: "center", gap: 10, borderWidth: 1, borderRadius: 14, paddingHorizontal: 10, minHeight: 44 },
  empty: { borderStyle: "dashed", justifyContent: "center" },
  av: { width: 26, height: 26, borderRadius: 13, alignItems: "center", justifyContent: "center" },
  avT: { color: "#FFFFFF", fontFamily: fonts.bold },
  codeRow: { flexDirection: "row", alignItems: "center", gap: 8 },
  btns: { flexDirection: "row", gap: 10 },
  dot: { width: 8, height: 8, borderRadius: 4 },
  inv: { flexDirection: "row", alignItems: "center", gap: 8, minHeight: 28 },
  scrim: { flex: 1, backgroundColor: "rgba(10,20,30,0.45)", justifyContent: "center", padding: 20 },
  wrap: { width: "100%", maxWidth: 460, alignSelf: "center" },
});
