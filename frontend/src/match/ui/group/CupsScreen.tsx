// Phase 97 (REQ-9715..9719, JRN-9710/9711): Match Cups and Cup Night. /match/cups[?cup=…]
// Hub: the Cup Night card (21:00 IST, doors from 20:30, "Join tonight" for one seat, the T-5 min reminder, tonight's
// subject + chapters when the server sends them; hidden when the exam's night is unavailable), open a 4/8/16 cup or a
// private one, or join a cup with its invite. Cup: polls GET /cups/{id} every 2 s and shows the lobby, then the bracket
// (QF -> SF -> Final) with live status, the 10 s breaks and practice-rival fill. Your match is played on the duel screen
// (/match/duel?id=…&cup=…) and comes back here. "Leave cup" sits behind a confirm. Finished: champion / runner-up + prize.
import * as Clipboard from "expo-clipboard";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useMemo, useRef, useState } from "react";
import { ActivityIndicator, Modal, Pressable, ScrollView, Share, StyleSheet, TextInput, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard, RoundButton } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { CupView, OpenCup } from "@/src/match/api/group";
import type { Who } from "@/src/match/state/api";
import { DuelError, duelMessage } from "@/src/match/state/duels";
import { cups, groupMessage, skewOf } from "@/src/match/state/group";
import { WorldScreen, useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { Bracket, CupEnd } from "./CupBracket";
import { NightCard } from "./CupNight";

const msg = (e: unknown) => groupMessage(e, duelMessage);
export const cupInvite = (c: CupView) => (c.code ? `Join my private Match cup on Wit Cards: Match → Cups → Join private cup, code ${c.code}` : `Join my Match cup on Wit Cards: Match → Cups → Open cups (cup of ${c.size}).`);

export function CupsScreen() {
  const p = useLocalSearchParams<{ cup?: string; chapter_ids?: string; level?: string; title?: string }>();
  const router = useRouter(), insets = useSafeAreaInsets();
  const { token, guestId } = useAccount(), who = useMemo(() => ({ token, guestId }), [token, guestId]);
  const back = () => (router.canGoBack() ? router.back() : router.replace("/match"));
  return (
    <WorldScreen testID="match-cups-screen">
      <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={[styles.body, { paddingTop: insets.top + 8, paddingBottom: insets.bottom + 24 }]}>
        <View style={styles.head}>
          <RoundButton testID="match-cups-back" accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={back} />
          <T variant="headline" style={{ flex: 1, fontFamily: fonts.bold }}>Match Cups</T>
        </View>
        {p.cup ? <Cup id={p.cup} who={who} title={p.title} /> : <Hub who={who} chosen={(p.chapter_ids ?? "").split(",").filter(Boolean)} level={Number(p.level) || 1} title={p.title} />}
      </ScrollView>
    </WorldScreen>
  );
}

function Hub({ who, chosen, level, title }: { who: Who; chosen: string[]; level: number; title?: string }) {
  const router = useRouter(), w = useWorld(), { colors } = useTheme();
  const [busy, setBusy] = useState(""), [note, setNote] = useState(""), [inv, setInv] = useState(""), [off, setOff] = useState(false);
  const open = (id: string) => router.setParams({ cup: id, ...(title ? { title } : {}) } as never);
  const run = async (k: string, f: () => Promise<CupView>) => { setBusy(k); setNote(""); try { open((await f()).cup_id); } catch (e) { if (e instanceof DuelError && e.code === "not_available") setOff(true); else setNote(msg(e)); } finally { setBusy(""); } };
  const [size, setSize] = useState<4 | 8 | 16>(4), [list, setList] = useState<OpenCup[] | null>(null), [skew, setSkew] = useState(0), [now, setNow] = useState(Date.now()), [period, setPeriod] = useState("");
  useEffect(() => { // 97u: public lobbies with a free seat, every 3 s; server_now corrects the phone's clock
    let on = true; setList(null);
    const load = () => void cups.open(who, size).then((r) => { if (on) { setList(r.cups); setSkew(skewOf(r.server_now)); if (r.period) setPeriod(r.period.start_label); } }).catch((e) => { if (on) { setList([]); if (e instanceof DuelError && e.code === "not_available") setOff(true); } });
    load(); const t = setInterval(load, 3000), k = setInterval(() => setNow(Date.now()), 1000);
    return () => { on = false; clearInterval(t); clearInterval(k); };
  }, [who, size]);
  if (off) return <GlassCard testID="match-cups-off" radius={22} style={styles.card}><T variant="callout" tone="secondary">{"Match Cups aren't open yet."}</T></GlassCard>;
  return (
    <>
      <NightCard who={who} onCup={open} />
      <GlassCard testID="match-cups-open" radius={22} style={styles.card}>
        <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>OPEN A CUP</T>
        <T variant="caption" tone="secondary">{chosen.length ? "A knockout of Match duels on your chapters. The lobby waits 40 s, then practice rivals fill the empty seats." : "Pick chapters in Match first: the cup plays them."}</T>
        {period ? <T testID="match-cups-period" variant="caption" tone="secondary">{`Cups season from ${period}`}</T> : null}
        <View style={styles.btns}>{([4, 8, 16] as const).map((n) => (
          <GlossyCTA key={n} testID={`match-cup-open-${n}`} label={`Cup of ${n}`} busy={busy === `o${n}`} disabled={!chosen.length || !!busy} onPress={() => void run(`o${n}`, () => cups.create(who, chosen, level, "open", n))} style={{ flex: 1 }} />))}</View>
        <GlossyCTA testID="match-cup-private" label="Private cup of 4 (with a code)" busy={busy === "p"} disabled={!chosen.length || !!busy} onPress={() => void run("p", () => cups.create(who, chosen, level, "private", 4))} />
      </GlassCard>
      <GlassCard testID="match-cups-list" radius={22} style={styles.card}>
        <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>OPEN CUPS</T>
        <View style={styles.btns}>{([4, 8, 16] as const).map((n) => (
          <Pressable key={n} testID={`match-cups-size-${n}`} hitSlop={{ top: 2, bottom: 2 }} accessibilityRole="tab" accessibilityState={{ selected: size === n }} onPress={() => setSize(n)} style={[styles.chip, { borderColor: size === n ? w.deep : colors.hairline, backgroundColor: size === n ? w.deep : "transparent" }]}>
            <T variant="label" style={{ color: size === n ? "#FFFFFF" : colors.text, fontFamily: fonts.bold }}>{`Cup of ${n}`}</T>
          </Pressable>))}</View>
        {list === null ? <ActivityIndicator testID="match-cups-list-loading" /> : !list.length ? <T testID="match-cups-list-empty" variant="caption" tone="secondary">{`No open cups of ${size} right now. Open one above.`}</T>
          : list.map((x) => (
            <View key={x.cup_id} testID={`match-cups-open-${x.cup_id}`} style={[styles.item, { borderColor: colors.hairline }]}>
              <View style={{ flex: 1, minWidth: 0 }}>
                <T variant="label" numberOfLines={1} style={{ fontFamily: fonts.bold }}>{`${x.host}'s cup · L${x.level}`}</T>
                <T variant="caption" tone="secondary">{`${x.players} of ${x.size} · starts in ${Math.max(0, Math.ceil(x.lobby_ends_ts - (now + skew) / 1000))} s`}</T>
              </View>
              {x.you_in ? <GlossyCTA testID={`match-cups-open-${x.cup_id}-in`} label="You're in" onPress={() => open(x.cup_id)} />
                : <GlossyCTA testID={`match-cups-open-${x.cup_id}-join`} label="Join" busy={busy === x.cup_id} disabled={!!busy} onPress={() => void run(x.cup_id, () => cups.join(who, x.cup_id))} />}
            </View>))}
      </GlassCard>
      <GlassCard testID="match-cups-join-card" radius={22} style={styles.card}>
        <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>JOIN PRIVATE CUP</T>
        <TextInput allowFontScaling={false} testID="match-cup-code-input" value={inv} onChangeText={(t) => setInv(t.replace(/[^A-Za-z0-9]/g, "").toUpperCase().slice(0, 6))} placeholder="6-character code" placeholderTextColor={colors.textTertiary} autoCapitalize="characters" autoCorrect={false}
          style={[styles.input, styles.code, { borderColor: colors.hairline, color: colors.text }]} />
        <GlossyCTA testID="match-cup-join-code" label="Join private cup" busy={busy === "j"} disabled={inv.length !== 6 || !!busy} onPress={() => void run("j", () => cups.joinCode(who, inv))} />
      </GlassCard>
      {note ? <T testID="match-cups-note" variant="caption" tone="secondary">{note}</T> : null}
    </>
  );
}

function Cup({ id, who, title }: { id: string; who: Who; title?: string }) {
  const router = useRouter(), w = useWorld();
  const [c, setC] = useState<CupView | null>(null), [err, setErr] = useState<unknown>(null), [confirm, setConfirm] = useState(false), [note, setNote] = useState(""), [now, setNow] = useState(Date.now()), [copied, setCopied] = useState(false);
  const sent = useRef<string | null>(null), skew = useRef(0); // 97u: server_now (epoch s) - the phone's clock
  useEffect(() => {
    let on = true;
    const load = () => void cups.get(who, id).then((x) => { if (on) { setC(x); setErr(null); skew.current = skewOf(x.server_now); } }).catch((e) => { if (on) setErr(e); });
    load(); const t = setInterval(load, 2000), k = setInterval(() => setNow(Date.now()), 500);
    return () => { on = false; clearInterval(t); clearInterval(k); };
  }, [id, who]);
  const me = c?.players.find((x) => x.you)?.seat ?? null;
  const live = c?.status === "live" && c.my_duel && c.rounds.at(-1)?.matches.some((m) => m.duel_id === c.my_duel && m.winner == null);
  const lastRow = c?.rounds.at(-1)?.matches.find((m) => me != null && (m.a === me || m.b === me));
  const out = !!c && c.status === "live" && me != null && (!lastRow || (lastRow.winner != null && lastRow.winner !== me)); // knocked out: watch the rest
  const play = () => { if (c?.my_duel) router.push({ pathname: "/match/duel", params: { id: c.my_duel, cup: id, title: `${title ?? "Match cup"} · ${c.rounds.at(-1)?.name ?? ""}` } } as never); };
  useEffect(() => { if (live && c?.my_duel && sent.current !== c.my_duel) { sent.current = c.my_duel; play(); } }, [live, c?.my_duel]); // eslint-disable-line react-hooks/exhaustive-deps -- straight to your match, once each
  const leave = async () => { setConfirm(false); try { const r = await cups.leave(who, id); if ("cup_id" in r) setC(r); else router.setParams({ cup: undefined } as never); } catch (e) { setNote(msg(e)); } };
  if (!c) return err ? <GlassCard testID="match-cup-error" radius={22} style={styles.card}><T variant="callout">{msg(err)}</T></GlassCard> : <ActivityIndicator testID="match-cup-loading" style={{ marginTop: 40 }} />;
  const secsTo = (ts: number | null) => (ts ? Math.max(0, Math.ceil(ts - (now + skew.current) / 1000)) : 0); // on the server's clock
  return (
    <View style={{ gap: 12 }}>
      <GlassCard testID="match-cup" radius={22} style={styles.card}>
        <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>{`${c.kind === "night" ? "CUP NIGHT" : c.kind === "private" ? "PRIVATE CUP" : "OPEN CUP"} · ${c.size} PLAYERS · L${c.level}`}</T>
        <T testID="match-cup-status" variant="headline" style={{ fontFamily: fonts.bold, color: w.deep }}>
          {c.status === "lobby" ? `Lobby · ${c.players.length} of ${c.size} · starts in ${secsTo(c.lobby_ends_ts)} s` : c.status === "finished" ? "Cup finished" : c.next_round_ts ? `Break · next round in ${secsTo(c.next_round_ts)} s` : `${c.rounds.at(-1)?.name ?? "Live"} · live`}
        </T>
        {c.status === "lobby" ? <>
          <T variant="caption" tone="secondary">{`${c.players.map((x) => (x.you ? "You" : x.name)).join(", ")}. Practice rivals fill the empty seats when the lobby closes.`}</T>
          <View style={styles.btns}>
            <GlossyCTA testID="match-cup-share" label="Share invite" onPress={() => void Share.share({ message: cupInvite(c) }).catch(() => {})} style={{ flex: 1 }} />
            <GlossyCTA testID="match-cup-copy" label="Copy" done={copied} doneLabel="Copied" onPress={() => void Clipboard.setStringAsync(cupInvite(c)).then(() => setCopied(true))} style={{ flex: 1 }} />
          </View>
          {c.code ? <T testID="match-cup-code" variant="label" selectable style={{ color: w.deep, letterSpacing: 4, fontFamily: fonts.bold }}>{`Code ${c.code}`}</T> : null}
        </> : null}
        {live ? <GlossyCTA testID="match-cup-play" label="Play your match" icon="bolt" onPress={play} /> : null}
        {out ? <T testID="match-cup-out" variant="caption" tone="secondary">{"You're out of this cup. The bracket plays on to the champion."}</T> : null}
        {c.status !== "finished" && me != null && !c.players[me]?.forfeit && !out ? <GlossyCTA testID="match-cup-leave" label="Leave cup" onPress={() => setConfirm(true)} /> : null}
        {note ? <T testID="match-cup-note" variant="caption" tone="secondary">{note}</T> : null}
      </GlassCard>
      {c.status === "finished" ? <CupEnd c={c} me={me} /> : null}
      {c.rounds.length ? <Bracket c={c} me={me} /> : null}
      <GlossyCTA testID="match-cup-back-hub" label="All cups" onPress={() => router.setParams({ cup: undefined } as never)} />
      {confirm ? <Modal transparent animationType="fade" visible onRequestClose={() => setConfirm(false)}>
        <View style={styles.scrim}><GlassCard testID="match-cup-leave-confirm" radius={24} style={styles.card}>
          <T variant="headline">Leave this cup?</T>
          <T variant="caption" tone="secondary">{c.status === "lobby" ? "Your seat frees up." : "You forfeit your live match and your opponent goes through."}</T>
          <View style={styles.btns}>
            <GlossyCTA testID="match-cup-leave-no" label="Stay" onPress={() => setConfirm(false)} style={{ flex: 1 }} />
            <GlossyCTA testID="match-cup-leave-yes" label="Leave cup" onPress={() => void leave()} style={{ flex: 1 }} />
          </View>
        </GlassCard></View>
      </Modal> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  body: { gap: 12, paddingHorizontal: 14, width: "100%", maxWidth: 640, alignSelf: "center" },
  head: { flexDirection: "row", alignItems: "center", gap: 10 },
  card: { padding: 16, gap: 8 },
  btns: { flexDirection: "row", gap: 8 },
  input: { borderWidth: 1, borderRadius: 14, minHeight: 46, paddingHorizontal: 12, paddingVertical: 10, fontSize: 15 },
  code: { fontSize: 22, letterSpacing: 6, fontFamily: fonts.bold },
  chip: { flex: 1, minHeight: 40, borderWidth: 1.5, borderRadius: 999, alignItems: "center", justifyContent: "center" },
  item: { flexDirection: "row", alignItems: "center", gap: 10, borderWidth: 1, borderRadius: 14, paddingHorizontal: 12, paddingVertical: 6, minHeight: 52 },
  scrim: { flex: 1, backgroundColor: "rgba(10,20,30,0.45)", alignItems: "center", justifyContent: "center", padding: 24 },
});
