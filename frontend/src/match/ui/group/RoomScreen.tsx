// Phase 97 (JRN-9708/9709): one Match room or gang war, lobby -> countdown -> play -> result. /match/room?id=…&kind=room|gangwar
// The countdown runs to the server's start_at on the server's clock (server_now); no input and no round clock before it.
// The board is the duel board (memoised: the strips' pushes never re-render it), posting progress at the duel pacing to
// the room's own routes; a reload before ends_at rebuilds it from the local log.
import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ActivityIndicator, Modal, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard, RoundButton } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { GroupKind } from "@/src/match/api/group";
import type { RoundConfig, RoundLog } from "@/src/match/engine";
import { clearDuel, DuelError, duelMessage, loadDuel } from "@/src/match/state/duels";
import { group, groupMessage, useRoomView } from "@/src/match/state/group";
import { DuelBoard } from "@/src/match/ui/duel/DuelBoard";
import { WorldScreen } from "@/src/match/ui/World";
import { fonts } from "@/src/theme";
import { T } from "@/src/type/Text";
import { Lobby } from "./RoomLobby";
import { RoomResult } from "./RoomResult";
import { StripRow } from "./StripRow";

const msg = (e: unknown) => groupMessage(e, duelMessage);

export function RoomScreen() {
  const p = useLocalSearchParams<{ id: string; kind?: string; title?: string }>();
  const kind: GroupKind = p.kind === "gangwar" ? "gangwar" : "room", id = p.id;
  const router = useRouter(), insets = useSafeAreaInsets();
  const { token, guestId } = useAccount();
  const who = useMemo(() => ({ token, guestId }), [token, guestId]);
  const whoRef = useRef(who); whoRef.current = who;
  const { v, err, apply, serverNow } = useRoomView(kind, id, who);
  const api = useMemo(() => group(kind), [kind]);
  const [restore, setRestore] = useState<RoundLog | null | undefined>(undefined);
  useEffect(() => { void loadDuel(id).then((s) => setRestore(s?.log ?? null)); }, [id]);
  const [done, setDone] = useState(false), [note, setNote] = useState(""), [scroll, setScroll] = useState(true), [confirm, setConfirm] = useState(false);
  const cfg = useRef<RoundConfig | null>(null);
  if (!cfg.current && v?.config) cfg.current = v.config as unknown as RoundConfig;
  const chKey = v?.chapter_ids.join(",") ?? "";
  const chapters = useMemo(() => chKey.split(",").filter(Boolean), [chKey]);
  const home = useCallback(() => router.replace("/match"), [router]);
  const onDone = useCallback((log: RoundLog) => {
    setDone(true);
    const go = async (n: number) => {
      try { apply(await api.finish(whoRef.current, id, log)); } catch (e) {
        if (!(e instanceof DuelError) && n < 6) setTimeout(() => void go(n + 1), 2000);
        else if (!(e instanceof DuelError && e.code === "too_late")) setNote(msg(e));
      }
    };
    void go(0);
  }, [apply, api, id]);
  const leave = async () => { setConfirm(false); try { apply(await api.forfeit(whoRef.current, id)); } catch (e) { setNote(msg(e)); } void clearDuel(); };
  const leaveLobby = async () => { try { await api.forfeit(whoRef.current, id); } catch { /* gone */ } home(); };
  const goAt = v?.start_at ? Date.parse(v.start_at) : null;
  const [left, setLeft] = useState<number | null>(null);
  useEffect(() => {
    if (!goAt || restore === undefined) return;
    if (restore) { setLeft(0); return; }
    let t: ReturnType<typeof setTimeout> | undefined;
    const beat = () => { const ms = goAt - serverNow(); setLeft(Math.max(0, ms)); if (ms > 0) t = setTimeout(beat, Math.min(100, ms)); };
    beat();
    return () => clearTimeout(t);
  }, [goAt, restore, serverNow]);
  const me = v?.you_seat ?? null, mine = v && me != null ? v.seats[me] : null;
  const over = !!(v?.ends_at && serverNow() > Date.parse(v.ends_at));
  const lives0 = (cfg.current?.lives as number | undefined) ?? 5;
  const title = p.title || (kind === "gangwar" ? "Gang War" : "Match room");

  let body: React.ReactNode;
  if (!v) body = err ? <Note testID="match-room-error" text={msg(err)} onBack={home} /> : <ActivityIndicator testID="match-room-loading" style={{ marginTop: 60 }} />;
  else if (v.status === "settled" && v.result) body = <RoomResult v={v} who={who} onBack={home} />;
  else if (v.status === "cancelled") body = <Note testID="match-room-gone" text="This room was cancelled." onBack={home} />;
  else if (v.status === "lobby") body = <Lobby v={v} who={who} apply={apply} onLeave={() => void leaveLobby()} />;
  else if (done || mine?.finished || mine?.forfeit || over || me == null) body = (
    <View style={styles.col}>
      <StripRow v={v} lives0={lives0} />
      <GlassCard testID="match-room-waiting-result" radius={22} style={styles.card}><ActivityIndicator />
        <T variant="callout" style={{ textAlign: "center" }}>{over && !done ? "Time's up. Waiting for the result…" : "Waiting for everyone to finish…"}</T>
        {note ? <T testID="match-room-finish-error" variant="caption" tone="secondary">{note}</T> : null}</GlassCard>
    </View>);
  else body = (
    <View style={styles.col}>
      <StripRow v={v} lives0={lives0} />
      {cfg.current && restore !== undefined && left !== null ? <DuelBoard id={id} kind={kind} who={who} config={cfg.current} chapters={chapters} endsAt={v.ends_at} restore={restore} hold={left > 0} setScroll={setScroll} onDone={onDone} /> : <ActivityIndicator testID="match-room-loading" style={{ marginTop: 40 }} />}
      {left !== null && left > 0 ? <View testID="match-room-countdown" pointerEvents="none" style={styles.count}><T variant="title" style={styles.countT}>{Math.ceil(left / 1000)}</T></View> : null}
    </View>);
  const playing = v?.status === "live" && !done && !over && !mine?.finished && me != null;
  return (
    <WorldScreen testID="match-room-screen">
      <ScrollView scrollEnabled={scroll} contentContainerStyle={[styles.body, { paddingTop: insets.top + 8, paddingBottom: insets.bottom + 24 }]}>
        <View style={styles.head}>
          <RoundButton testID="match-room-close" accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={playing ? () => setConfirm(true) : home} />
          <T variant="headline" numberOfLines={1} style={{ flex: 1, fontFamily: fonts.bold }}>{title}</T>
          {playing ? <GlossyCTA testID="match-room-forfeit" label="Leave" onPress={() => setConfirm(true)} /> : null}
        </View>
        {body}
      </ScrollView>
      {confirm ? (
        <Modal transparent animationType="fade" visible onRequestClose={() => setConfirm(false)}>
          <View style={styles.scrim}>
            <GlassCard testID="match-room-forfeit-confirm" radius={24} style={styles.card}>
              <T variant="headline">Leave this game?</T>
              <T variant="caption" tone="secondary">{"You'll rank last. The others keep playing."}</T>
              <View style={styles.btns}>
                <GlossyCTA testID="match-room-forfeit-no" label="Keep playing" onPress={() => setConfirm(false)} style={{ flex: 1 }} />
                <GlossyCTA testID="match-room-forfeit-yes" label="Leave" onPress={() => void leave()} style={{ flex: 1 }} />
              </View>
            </GlassCard>
          </View>
        </Modal>) : null}
    </WorldScreen>
  );
}

function Note({ testID, text, onBack }: { testID: string; text: string; onBack: () => void }) {
  return <GlassCard testID={testID} radius={22} style={styles.card}><T variant="callout">{text}</T><GlossyCTA testID={`${testID}-back`} label="Back to Match" onPress={onBack} /></GlassCard>;
}

const styles = StyleSheet.create({
  body: { gap: 10, paddingHorizontal: 12, width: "100%", maxWidth: 640, alignSelf: "center", flexGrow: 1 },
  head: { flexDirection: "row", alignItems: "center", gap: 10 },
  col: { gap: 8 },
  card: { padding: 18, gap: 10 },
  btns: { flexDirection: "row", gap: 10 },
  count: { position: "absolute", top: 120, left: 0, right: 0, alignItems: "center" },
  countT: { fontSize: 72, lineHeight: 80, fontFamily: fonts.bold, color: "#FFFFFF", textShadowColor: "rgba(0,0,0,0.35)", textShadowRadius: 8 },
  scrim: { flex: 1, backgroundColor: "rgba(10,20,30,0.45)", alignItems: "center", justifyContent: "center", padding: 24 },
});
