// Phase 96b (REQ-9601/9602/9609): the duel entries in Match setup. Below Play: Quick Match and Challenge a friend, then
// Join with code and Play a practice rival. Above the chapters: the duel-invite inbox banner (Accept / Not now) and
// "Friends playing now" (tap to watch). Friends are the one shared list (Rapid Fire's). If the server says duels are
// closed (not_available, flag off) every entry hides. Errors are the server's codes in plain words.
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { Modal, Pressable, ScrollView, StyleSheet, TextInput, View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { DuelInvite } from "@/src/match/api/duels";
import { duelMessage, duels, duelsUnavailable, type Friend, type LiveDuel, noteUnavailable } from "@/src/match/state/duels";
import { rooms, wars } from "@/src/match/state/group";
import { useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Go = (id: string, extra?: Record<string, string>) => void;
function useGo(title: string): Go {
  const router = useRouter();
  return (id, extra) => router.push({ pathname: "/match/duel", params: { id, title, ...extra } } as never);
}
const useWho = () => { const { token, guestId } = useAccount(); return { token, guestId }; };

/** Below Play (in the level dock). */
export function DuelDock({ chosen, level, title }: { chosen: string[]; level: number; title: string }) {
  const who = useWho(), go = useGo(title), w = useWorld(), { colors } = useTheme();
  const [busy, setBusy] = useState(""), [note, setNote] = useState(""), [sheet, setSheet] = useState<"friend" | "code" | null>(null), [off, setOff] = useState(duelsUnavailable());
  if (off) return null;
  const run = async (k: string, f: () => Promise<void>) => {
    setBusy(k); setNote("");
    try { await f(); } catch (e) { if (noteUnavailable(e)) setOff(true); else setNote(duelMessage(e)); } finally { setBusy(""); }
  };
  const none = !chosen.length;
  const quick = (rival: boolean) => run(rival ? "rival" : "quick", async () => { const v = await duels.quick(who, chosen, level, rival); go(v.duel_id); }); // rival: already live, straight to the countdown
  return (
    <View testID="match-duel-entries" style={styles.dock}>
      <View style={styles.row}>
        <GlossyCTA testID="match-duel-quick" label="Quick Match" icon="users" busy={busy === "quick"} disabled={none || !!busy} onPress={() => void quick(false)} style={{ flex: 1 }} />
        <GlossyCTA testID="match-duel-challenge" label="Challenge a friend" disabled={none || !!busy} onPress={() => setSheet("friend")} style={{ flex: 1 }} />
      </View>
      <View style={styles.row}>
        <Link testID="match-duel-join-open" label="Join with code" onPress={() => setSheet("code")} color={w.accentText} />
        <Link testID="match-duel-practice-rival" label={busy === "rival" ? "Starting…" : "Play a practice rival"} onPress={() => { if (!none && !busy) void quick(true); }} color={none ? colors.textTertiary : w.accentText} />
      </View>
      {note ? <T testID="match-duel-entry-note" variant="caption" tone="secondary" numberOfLines={2}>{note}</T> : null}
      {sheet === "friend" ? <FriendSheet chosen={chosen} level={level} go={go} onOff={() => setOff(true)} onClose={() => setSheet(null)} /> : null}
      {sheet === "code" ? <CodeSheet go={go} onClose={() => setSheet(null)} /> : null}
    </View>
  );
}

function Link({ testID, label, onPress, color }: { testID: string; label: string; onPress: () => void; color: string }) {
  return <Pressable testID={testID} accessibilityRole="button" hitSlop={8} onPress={onPress} style={({ pressed }) => [styles.link, { opacity: pressed ? 0.6 : 1 }]}><T variant="label" style={{ color, fontFamily: fonts.bold }}>{label}</T></Pressable>;
}

function Sheet({ testID, title, onClose, children }: { testID: string; title: string; onClose: () => void; children: React.ReactNode }) {
  return (
    <Modal transparent animationType="fade" visible onRequestClose={onClose}>
      <Pressable style={styles.scrim} onPress={onClose} testID={`${testID}-backdrop`}>
        <Pressable onPress={() => {}} style={styles.sheetWrap}>
          <GlassCard testID={testID} radius={24} style={styles.sheet}>
            <T variant="headline" style={{ fontFamily: fonts.bold }}>{title}</T>
            {children}
            <GlossyCTA testID={`${testID}-close`} label="Close" onPress={onClose} />
          </GlassCard>
        </Pressable>
      </Pressable>
    </Modal>
  );
}

function FriendSheet({ chosen, level, go, onOff, onClose }: { chosen: string[]; level: number; go: Go; onOff: () => void; onClose: () => void }) {
  const who = useWho(), { colors } = useTheme(), w = useWorld();
  const [list, setList] = useState<Friend[] | null>(null), [busy, setBusy] = useState(""), [note, setNote] = useState("");
  useEffect(() => { void duels.friends(who).then((r) => setList(r.items)).catch(() => setList([])); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const invite = async (f: Friend | null) => {
    setBusy(f?.pid ?? "code"); setNote("");
    try { const v = await duels.invite(who, chosen, level, f?.pid); onClose(); go(v.duel_id); }
    catch (e) { if (noteUnavailable(e)) { onClose(); onOff(); } else setNote(duelMessage(e)); } finally { setBusy(""); }
  };
  return (
    <Sheet testID="match-duel-friend-sheet" title="Challenge a friend" onClose={onClose}>
      <T variant="caption" tone="secondary">Your friends from Rapid Fire are here too: one list.</T>
      <ScrollView style={{ maxHeight: 260 }} contentContainerStyle={{ gap: 6 }}>
        {list === null ? <T testID="match-duel-friends-loading" variant="caption" tone="tertiary">Loading friends…</T>
          : !list.length ? <T testID="match-duel-friends-empty" variant="caption" tone="secondary">No friends yet. Add friends in Rapid Fire → Friends, or share a code below.</T>
          : list.map((f) => (
            <Pressable key={f.pid} testID={`match-duel-friend-${f.pid}`} accessibilityRole="button" accessibilityLabel={`Challenge ${f.name}`} disabled={!!busy} onPress={() => void invite(f)}
              style={({ pressed }) => [styles.friend, { borderColor: colors.hairline, opacity: pressed || busy === f.pid ? 0.6 : 1 }]}>
              <View style={[styles.dot, { backgroundColor: f.online ? "#22B573" : colors.hairline }]} />
              <T variant="label" numberOfLines={1} style={{ flex: 1, color: colors.text }}>{f.name}</T>
              <T variant="caption" style={{ color: w.accentText, fontFamily: fonts.bold }}>{busy === f.pid ? "Sending…" : "Invite"}</T>
            </Pressable>))}
      </ScrollView>
      {note ? <T testID="match-duel-friend-note" variant="caption" tone="secondary">{note}</T> : null}
      <GlossyCTA testID="match-duel-share-code-open" label="Share code" busy={busy === "code"} disabled={!!busy} onPress={() => void invite(null)} />
    </Sheet>
  );
}

function CodeSheet({ go, onClose }: { go: Go; onClose: () => void }) {
  const who = useWho(), { colors } = useTheme();
  const [code, setCode] = useState(""), [busy, setBusy] = useState(false), [note, setNote] = useState("");
  const join = async () => {
    setBusy(true); setNote("");
    try { const v = await duels.join(who, code); onClose(); go(v.duel_id); } catch (e) { setNote(duelMessage(e)); } finally { setBusy(false); }
  };
  return (
    <Sheet testID="match-duel-code-sheet" title="Join with code" onClose={onClose}>
      <TextInput allowFontScaling={false} testID="match-duel-code-input" value={code} onChangeText={(t) => setCode(t.replace(/[^A-Za-z0-9]/g, "").toUpperCase().slice(0, 6))} autoCapitalize="characters" autoCorrect={false}
        placeholder="6-character code" placeholderTextColor={colors.textTertiary} style={[styles.input, { borderColor: colors.hairline, color: colors.text }]} onSubmitEditing={() => { if (code.length === 6) void join(); }} />
      {note ? <T testID="match-duel-code-note" variant="caption" tone="secondary">{note}</T> : null}
      <GlossyCTA testID="match-duel-join" label="Join duel" busy={busy} disabled={code.length !== 6 || busy} onPress={() => void join()} />
    </Sheet>
  );
}

/** Above the chapters: incoming invites + friends' live duels. */
export function DuelInbox({ title }: { title: string }) {
  const who = useWho(), go = useGo(title), w = useWorld(), { colors } = useTheme(), router = useRouter();
  const [inv, setInv] = useState<DuelInvite[]>([]), [live, setLive] = useState<LiveDuel[]>([]), [hide, setHide] = useState<Set<string>>(new Set()), [note, setNote] = useState("");
  const ready = !!(who.token || who.guestId);
  useEffect(() => {
    if (!ready) return;
    let on = true;
    const load = () => {
      void duels.inbox(who).then((r) => { if (on) setInv(r.invites); }).catch(() => {});
      void duels.live(who).then((r) => { if (on) setLive(r.duels); }).catch(() => {});
    };
    load(); const t = setInterval(load, 15000);
    return () => { on = false; clearInterval(t); };
  }, [ready]); // eslint-disable-line react-hooks/exhaustive-deps
  if (duelsUnavailable()) return null;
  const top = inv.find((i) => !hide.has(i.inbox_id));
  const accept = async (i: DuelInvite) => { setNote(""); try {
    if (i.kind === "room") { const r = await rooms.join(who, i.code ?? ""); router.push({ pathname: "/match/room", params: { id: r.room_id, kind: "room", title } } as never); return; } // phase 97: a room invite
    if (i.kind === "gangwar") { const r = await wars.join(who, i.room_id ?? ""); router.push({ pathname: "/match/room", params: { id: r.room_id, kind: "gangwar", title: "Gang War" } } as never); return; } // 97u: a gang war for your gang
    const v = await duels.join(who, i.code ?? ""); go(v.duel_id); } catch (e) { setNote(duelMessage(e)); setHide((h) => new Set([...h, i.inbox_id])); } };
  if (!top && !live.length && !note) return null;
  return (
    <View style={{ gap: 8 }}>
      {top ? <GlassCard testID="match-duel-inbox" radius={20} style={styles.banner}>
        <T variant="label" style={{ color: colors.text, fontFamily: fonts.bold }}>{top.kind === "room" ? `${top.from_name} invited you to a Match room` : top.kind === "gangwar" ? `Gang War: ${top.gangs?.A.name ?? top.from_name} vs ${top.gangs?.B.name ?? "your gang"}` : `${top.from_name} challenged you to a Match duel`}</T>
        <View style={styles.row}>
          <GlossyCTA testID="match-duel-inbox-accept" label="Accept" onPress={() => void accept(top)} style={{ flex: 1 }} />
          <GlossyCTA testID="match-duel-inbox-later" label="Not now" onPress={() => { if (top.kind === "room" && top.room_id) void rooms.decline(who, top.room_id).catch(() => {}); setHide((h) => new Set([...h, top.inbox_id])); }} style={{ flex: 1 }} />
        </View>
      </GlassCard> : null}
      {note ? <T testID="match-duel-inbox-note" variant="caption" tone="secondary">{note}</T> : null}
      {live.length ? <GlassCard testID="match-duel-live" radius={20} style={styles.banner}>
        <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>FRIENDS PLAYING NOW</T>
        {live.slice(0, 5).map((x) => (
          <Pressable key={x.duel_id} testID={`match-duel-live-${x.duel_id}`} accessibilityRole="button" accessibilityLabel={`Watch ${x.players.join(" vs ")}`} onPress={() => go(x.duel_id, { watch: "1" })}
            style={({ pressed }) => [styles.friend, { borderColor: colors.hairline, opacity: pressed ? 0.6 : 1 }]}>
            <T variant="label" numberOfLines={1} style={{ flex: 1, color: colors.text }}>{x.players.join(" vs ")}</T>
            <T variant="caption" style={{ color: w.accentText, fontFamily: fonts.bold }}>{`Watch · L${x.level}`}</T>
          </Pressable>))}
      </GlassCard> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  dock: { gap: 8 },
  row: { flexDirection: "row", gap: 10, alignItems: "center", justifyContent: "space-between" },
  link: { minHeight: 32, justifyContent: "center", paddingHorizontal: 4 },
  scrim: { flex: 1, backgroundColor: "rgba(10,20,30,0.45)", justifyContent: "center", padding: 20 },
  sheetWrap: { width: "100%", maxWidth: 460, alignSelf: "center" },
  sheet: { padding: 18, gap: 10 },
  friend: { flexDirection: "row", alignItems: "center", gap: 10, borderWidth: 1, borderRadius: 14, paddingHorizontal: 12, minHeight: 44 },
  dot: { width: 8, height: 8, borderRadius: 4 },
  input: { borderWidth: 1, borderRadius: 14, minHeight: 48, paddingHorizontal: 14, fontSize: 22, letterSpacing: 6, fontFamily: fonts.bold },
  banner: { padding: 14, gap: 8 },
});
