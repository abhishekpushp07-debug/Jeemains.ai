// Phase 96b (REQ-9601..9610): one Match duel, from waiting to result. /match/duel?id=…[&watch=1][&title=…]
// waiting ("Finding a rival…" with the 20 s ring, or the invite code to share) -> the countdown to the server's start_at
// (join + 3 s), on the server's clock (server_now corrects the phone's skew); no input and no round clock before it ->
// the board (DuelBoard) under the rival's live strip, Forfeit behind a confirm ->
// "Waiting for rival to finish…" until the server settles -> the verified result. A reload before ends_at rebuilds the
// board from the local log; after ends_at it goes straight to the result. watch=1: read-only strips of both seats.
import * as Clipboard from "expo-clipboard";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ActivityIndicator, Modal, ScrollView, Share, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import Svg, { Circle } from "react-native-svg";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard, RoundButton } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { DuelView } from "@/src/match/api/duels";
import type { RoundConfig, RoundLog } from "@/src/match/engine";
import { clearDuel, DuelError, duelMessage, duels, loadDuel, useDuelView } from "@/src/match/state/duels";
import { WorldScreen, useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { DuelBoard } from "./DuelBoard";
import { DuelResult } from "./DuelResult";
import { OpponentStrip } from "./OpponentStrip";

const BOT_WAIT_S = 20;

export function DuelScreen() {
  const p = useLocalSearchParams<{ id: string; watch?: string; title?: string; cup?: string }>();
  const router = useRouter(), insets = useSafeAreaInsets();
  const { token, guestId } = useAccount();
  const who = useMemo(() => ({ token, guestId }), [token, guestId]);
  const whoRef = useRef(who); whoRef.current = who;
  const watch = p.watch === "1", id = p.id;
  const { d, err, apply, serverNow } = useDuelView(id, who, watch);
  const [restore, setRestore] = useState<RoundLog | null | undefined>(undefined); // undefined: the local log is loading
  useEffect(() => { void loadDuel(id).then((s) => setRestore(s?.log ?? null)); }, [id]);
  const [done, setDone] = useState(false), [finErr, setFinErr] = useState(""), [scroll, setScroll] = useState(true), [confirm, setConfirm] = useState(false);
  const cfg = useRef<RoundConfig | null>(null);
  if (!cfg.current && d?.config) cfg.current = d.config as unknown as RoundConfig;
  const chKey = d?.chapter_ids.join(",") ?? "";
  const chapters = useMemo(() => chKey.split(",").filter(Boolean), [chKey]);
  const back = useCallback(() => (router.canGoBack() ? router.back() : router.replace("/match")), [router]);
  const onDone = useCallback((log: RoundLog) => { // REQ-9605: the full log; the server replays it (retries if offline, until ends_at)
    setDone(true);
    const go = async (n: number) => {
      try { apply(await duels.finish(whoRef.current, id, log)); } catch (e) {
        if (!(e instanceof DuelError) && n < 6) setTimeout(() => void go(n + 1), 2000);
        else if (!(e instanceof DuelError && e.code === "too_late")) setFinErr(duelMessage(e));
      }
    };
    void go(0);
  }, [apply, id]);
  const forfeit = async () => { setConfirm(false); try { apply(await duels.forfeit(whoRef.current, id)); void clearDuel(); } catch (e) { setFinErr(duelMessage(e)); } };
  const cancel = async () => { try { await duels.forfeit(whoRef.current, id); } catch { /* gone already */ } void clearDuel(); back(); };
  const rematch = (nid: string) => router.replace({ pathname: "/match/duel", params: { id: nid, ...(p.title ? { title: p.title } : {}) } } as never);
  // the countdown: hold the board until start_at + 3 s on the server's clock (none after a reload: the board is mid-round)
  const goAt = d?.start_at ? Date.parse(d.start_at) : null; // the server already leads by COUNTDOWN_LEAD_S
  const [left, setLeft] = useState<number | null>(null);
  useEffect(() => {
    if (!goAt || restore === undefined) return;
    if (restore) { setLeft(0); return; }
    let t: ReturnType<typeof setTimeout> | undefined;
    const beat = () => { const ms = goAt - serverNow(); setLeft(Math.max(0, ms)); if (ms > 0) t = setTimeout(beat, Math.min(100, ms)); }; // lands on start_at, never before it
    beat();
    return () => clearTimeout(t);
  }, [goAt, restore, serverNow]);
  const title = p.title || "Match duel";
  const toCup = p.cup ? () => (router.canGoBack() ? router.back() : router.replace({ pathname: "/match/cups", params: { cup: p.cup } } as never)) : undefined; // phase 97: a cup match returns to its bracket
  const me = d?.you_seat ?? null, mine = me != null ? d?.seats[me] : null, rival = d && me != null ? d.seats.find((s) => s.seat !== me) ?? null : null;
  const over = !!(d?.ends_at && serverNow() > Date.parse(d.ends_at));
  const lives0 = (cfg.current?.lives as number | undefined) ?? 5;

  let body: React.ReactNode;
  if (!d) body = err ? <Note testID="match-duel-error" text={duelMessage(err)} onBack={back} /> : <ActivityIndicator testID="match-duel-loading" style={{ marginTop: 60 }} />;
  else if (watch) body = <Watch d={d} lives0={lives0} />;
  else if (d.status === "settled" && d.result) body = <DuelResult d={d} who={who} title={title} onRematch={rematch} onBack={() => router.replace("/match")} onCup={toCup} />;
  else if (d.status === "expired" || d.status === "cancelled") body = <Note testID="match-duel-gone" text={d.status === "expired" ? "This duel expired before anyone joined." : "This duel was cancelled."} onBack={back} />;
  else if (d.status === "waiting") body = <Waiting d={d} onCancel={() => void cancel()} />;
  else if (done || mine?.finished || mine?.forfeit || over) body = (
    <View style={styles.col}>
      {rival ? <OpponentStrip seat={rival} testID="match-duel-rival-strip" lives0={lives0} /> : null}
      <GlassCard testID="match-duel-waiting-result" radius={22} style={styles.card}><ActivityIndicator /><T variant="callout" style={{ textAlign: "center" }}>{over && !done ? "Time's up. Waiting for the result…" : "Waiting for rival to finish…"}</T>
        {finErr ? <T testID="match-duel-finish-error" variant="caption" tone="secondary">{finErr}</T> : null}</GlassCard>
    </View>);
  else body = (
    <View style={styles.col}>
      {rival ? <OpponentStrip seat={rival} testID="match-duel-rival-strip" lives0={lives0} /> : null}
      {cfg.current && restore !== undefined && left !== null ? <DuelBoard id={id} who={who} config={cfg.current} chapters={chapters} endsAt={d.ends_at} restore={restore} hold={left > 0} setScroll={setScroll} onDone={onDone} /> : <ActivityIndicator testID="match-duel-loading" style={{ marginTop: 40 }} />}
      {left !== null && left > 0 ? <View testID="match-duel-countdown" pointerEvents="none" style={styles.count}><T variant="title" style={styles.countT}>{Math.ceil(left / 1000)}</T></View> : null}
    </View>);
  const playing = d?.status === "live" && !watch && !done && !over && !mine?.finished;
  return (
    <WorldScreen testID="match-duel-screen">
      <ScrollView scrollEnabled={scroll} contentContainerStyle={[styles.body, { paddingTop: insets.top + 8, paddingBottom: insets.bottom + 24 }]}>
        <View style={styles.head}>
          <RoundButton testID="match-duel-close" accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={playing ? () => setConfirm(true) : back} />
          <T variant="headline" numberOfLines={1} style={{ flex: 1, fontFamily: fonts.bold }}>{watch ? `Watching · ${title}` : title}</T>
          {playing ? <GlossyCTA testID="match-duel-forfeit" label="Forfeit" onPress={() => setConfirm(true)} /> : null}
        </View>
        {body}
      </ScrollView>
      {confirm ? <Confirm onYes={() => void forfeit()} onNo={() => setConfirm(false)} /> : null}
    </WorldScreen>
  );
}

function Waiting({ d, onCancel }: { d: DuelView; onCancel: () => void }) {
  const w = useWorld(), { colors } = useTheme();
  const [t0] = useState(Date.now()), [s, setS] = useState(0), [copied, setCopied] = useState(false);
  useEffect(() => { const i = setInterval(() => setS(Math.floor((Date.now() - t0) / 1000)), 250); return () => clearInterval(i); }, [t0]);
  if (d.code) { // an invite: the code to share (30 min)
    const mins = d.code_expires_at ? Math.max(0, Math.round((Date.parse(d.code_expires_at) - Date.parse(d.server_now)) / 60000)) : 30;
    const msg = `Duel me in Wit Cards Match! Open Wit Cards → Match → Join with code and enter ${d.code}.`;
    return (
      <GlassCard testID="match-duel-invite" radius={24} style={styles.card}>
        <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>CHALLENGE A FRIEND</T>
        <T testID="match-duel-code" variant="title" selectable style={[styles.code, { color: w.deep }]}>{d.code}</T>
        <T testID="match-duel-code-expiry" variant="caption" tone="secondary">{`Expires in ${mins} min. The duel starts when your friend joins.`}</T>
        <View style={styles.btns}>
          <GlossyCTA testID="match-duel-share-code" label="Share code" onPress={() => void Share.share({ message: msg }).catch(() => {})} style={{ flex: 1 }} />
          <GlossyCTA testID="match-duel-copy-code" label="Copy" done={copied} doneLabel="Copied" onPress={() => void Clipboard.setStringAsync(d.code ?? "").then(() => setCopied(true))} style={{ flex: 1 }} />
        </View>
        <GlossyCTA testID="match-duel-cancel" label="Cancel" onPress={onCancel} />
      </GlassCard>
    );
  }
  const r = 34, c = 2 * Math.PI * r, f = Math.min(1, s / BOT_WAIT_S);
  return (
    <GlassCard testID="match-duel-waiting" radius={24} style={[styles.card, { alignItems: "center" }]}>
      <Svg width={84} height={84} testID="match-duel-wait-ring">
        <Circle cx={42} cy={42} r={r} stroke={colors.hairline} strokeWidth={6} fill="none" />
        <Circle cx={42} cy={42} r={r} stroke={w.deep} strokeWidth={6} fill="none" strokeDasharray={`${c} ${c}`} strokeDashoffset={c * (1 - f)} strokeLinecap="round" transform="rotate(-90 42 42)" />
      </Svg>
      <T testID="match-duel-wait-text" variant="callout" style={{ textAlign: "center" }}>Finding a rival…</T>
      <T testID="match-duel-wait-note" variant="caption" tone="secondary" style={{ textAlign: "center" }}>{s < BOT_WAIT_S ? `If nobody joins in ${BOT_WAIT_S - s} s, a practice rival (a bot) plays you.` : "Bringing in your practice rival (a bot)…"}</T>
      <GlossyCTA testID="match-duel-cancel" label="Cancel" onPress={onCancel} />
    </GlassCard>
  );
}

function Watch({ d, lives0 }: { d: DuelView; lives0: number }) {
  const res = d.result;
  return (
    <View testID="match-duel-watch" style={styles.col}>
      <T variant="caption" tone="secondary">{d.status === "live" ? "Live · read-only" : d.status === "settled" ? "Finished" : "Waiting to start"}</T>
      {d.seats.map((s) => <OpponentStrip key={s.seat} seat={s} testID={`match-duel-watch-seat-${s.seat}`} lives0={lives0} />)}
      {res ? <GlassCard testID="match-duel-watch-result" radius={22} style={styles.card}>
        <T variant="headline">{res.winner_seat == null ? "It's a tie" : `${d.seats[res.winner_seat]?.bot ? "Practice rival" : d.seats[res.winner_seat]?.name} wins`}</T>
        {res.seats.map((x, i) => <T key={i} variant="caption" tone="secondary">{`${d.seats[i]?.bot ? "Practice rival" : d.seats[i]?.name}: ${x.score} · ${x.stars}★`}</T>)}
      </GlassCard> : null}
    </View>
  );
}

function Note({ testID, text, onBack }: { testID: string; text: string; onBack: () => void }) {
  return <GlassCard testID={testID} radius={22} style={styles.card}><T variant="callout">{text}</T><GlossyCTA testID={`${testID}-back`} label="Back to Match" onPress={onBack} /></GlassCard>;
}

function Confirm({ onYes, onNo }: { onYes: () => void; onNo: () => void }) {
  return (
    <Modal transparent animationType="fade" visible onRequestClose={onNo}>
      <View style={styles.scrim}>
        <GlassCard testID="match-duel-forfeit-confirm" radius={24} style={styles.card}>
          <T variant="headline">Forfeit this duel?</T>
          <T variant="caption" tone="secondary">Your rival wins straight away. The clock keeps running if you stay.</T>
          <View style={styles.btns}>
            <GlossyCTA testID="match-duel-forfeit-no" label="Keep playing" onPress={onNo} style={{ flex: 1 }} />
            <GlossyCTA testID="match-duel-forfeit-yes" label="Forfeit" onPress={onYes} style={{ flex: 1 }} />
          </View>
        </GlassCard>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  body: { gap: 10, paddingHorizontal: 12, width: "100%", maxWidth: 640, alignSelf: "center", flexGrow: 1 },
  head: { flexDirection: "row", alignItems: "center", gap: 10 },
  col: { gap: 10 },
  card: { padding: 18, gap: 10 },
  code: { fontFamily: fonts.bold, letterSpacing: 6, fontSize: 34, lineHeight: 42 },
  btns: { flexDirection: "row", gap: 10 },
  count: { position: "absolute", top: 120, left: 0, right: 0, alignItems: "center" },
  countT: { fontSize: 72, lineHeight: 80, fontFamily: fonts.bold, color: "#FFFFFF", textShadowColor: "rgba(0,0,0,0.35)", textShadowRadius: 8 },
  scrim: { flex: 1, backgroundColor: "rgba(10,20,30,0.45)", alignItems: "center", justifyContent: "center", padding: 24 },
});
