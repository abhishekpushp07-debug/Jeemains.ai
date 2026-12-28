// A live match (Phase 15): Quick Match, a friend duel by code, or a room's match. Waiting with the radar sweep, the
// entry show on the server's start_at, the same cards for everyone with server-timed answers, live scores, leave,
// "Waiting for {name} to finish…", then the result paid by the Phase 14 rules.
import { useRoundActive } from "@/src/trial/trial";
import * as Clipboard from "expo-clipboard";
import { StatusBar } from "expo-status-bar";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Linking, ScrollView, StyleSheet, View } from "react-native";
import Animated, { FadeIn, useReducedMotion, ZoomIn } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { inviteMoment, useInviteBusy } from "@/src/account/invite/Invite";
import { Duel, duelShareText, useDuel, useWho } from "@/src/duel/api";
import { useNote } from "@/src/note/Note";
import { decodePicks, Exam, rf, RfCard, RfError, uuid } from "@/src/rapid/api";
import { playSfx } from "@/src/rapid/sfx";
import { Avatar, EntryShow } from "@/src/jl/components/Entry";
import { ArenaWait } from "@/src/jl/rapid/ArenaWait";
import { ArenaBg, CloseButton, GoldTitle, RaisedButton } from "@/src/jl/rapid/arena";
import { CardClock } from "@/src/jl/rapid/CardClock";
import { RapidDiagram } from "@/src/jl/rapid/Diagram";
import { RapidPicture } from "@/src/jl/rapid/Picture";
import { Radar } from "@/src/jl/rapid/juice";
import { Lineup, ScoreStrip } from "@/src/jl/rapid/MatchParts";
import { MatchResult } from "@/src/jl/rapid/MatchResult";
import { RapidText } from "@/src/jl/rapid/RapidText";
import { ErrorBox, Icon, Press, Sheet, T } from "@/src/jl/rapid/ui";
import { ScreenMotion } from "@/src/jl/motion";
import { useAuth } from "@/src/jl/auth";
import { arena, PaletteContext, rapidColors as colors, radius, space, rapidSubjectColor as subjectColor } from "@/src/jl/theme";

type Params = { kind?: "quick" | "code" | "join"; exam?: Exam; picks?: string; n?: string; r?: string; code?: string; id?: string };
type Reply = { index: number; outcome: string; answer: number; explain: string; score: number };

export default function DuelRoute() {
  useRoundActive(true); // 120b (iteration 106): a live round screen holds the trial gate (10 s grace after leaving)
  return <ScreenMotion><PaletteContext.Provider value={colors}><DuelScreen /></PaletteContext.Provider></ScreenMotion>;
}

function DuelScreen() {
  const p = useLocalSearchParams<Params>();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const reduced = useReducedMotion();
  const uid = useAuth().user?.id || "";
  const note = useNote();
  const who = useWho();
  const { account, ready } = useAccount();
  const [id, setId] = useState<string | null>(p.id || null);
  const [error, setError] = useState("");
  const [packed, setPacked] = useState(0);
  const [noLine, setNoLine] = useState(false);
  const { d, apply, serverNow } = useDuel(id, who);
  const [now, setNow] = useState(() => Date.now() / 1000);
  const [idx, setIdx] = useState(0);
  const [choice, setChoice] = useState<number | null>(null);
  const [shown, setShown] = useState<Reply | null>(null);
  const [leave, setLeave] = useState(false);
  const [badla] = useState<{ busy: boolean; note: string }>({ busy: false, note: "" }); // Badla now lives in the result itself
  const busy = useRef(false);
  const reveal = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const advance = useRef<(() => void) | undefined>(undefined);
  useEffect(() => () => clearTimeout(reveal.current), []);
  const asked = useRef(false);

  // start: create (Quick Match or a code duel) or join by code; "The arena is packed!" retries by itself
  const began = useRef(false);
  useEffect(() => {
    if (id || !p.kind || began.current || !ready || (!who.token && !who.guestId)) return;
    began.current = true;
    let stop = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const go = async () => {
      try {
        const v = p.kind === "join" ? await rf<Duel>("/duels/join", who, { method: "POST", body: { code: String(p.code || "").toUpperCase(), exam: p.exam } })
          : await rf<Duel>("/duels", who, { method: "POST", body: { exam: p.exam, picks: decodePicks(p.picks) || [], mode: p.kind === "quick" ? "random" : "invite", count: Number(p.n) || 30, request_id: p.r || uuid() } });
        if (!stop) { apply(v); setId(v.id); setPacked(0); }
      } catch (e) {
        if (stop) return;
        if (e instanceof RfError && (e.status === 503 || e.status === 0)) {
          let n = 3 + Math.floor(Math.random() * 3);
          setNoLine(e.status === 0);
          setPacked(n);
          const tick = () => { n -= 1; setPacked(Math.max(1, n)); timer = setTimeout(n > 0 ? tick : go, 1000); };
          timer = setTimeout(tick, 1000);
        } else setError(e instanceof Error ? e.message : "Something went wrong.");
      }
    };
    void go();
    return () => { stop = true; clearTimeout(timer); };
  }, [ready, who.token, who.guestId]); // eslint-disable-line react-hooks/exhaustive-deps

  // a clock for the entry show and the wait
  useEffect(() => { const t = setInterval(() => setNow(serverNow()), 250); return () => clearInterval(t); }, [serverNow]);

  // Quick Match: nobody in 5–7 s → a practice rival takes the seat (REQ-292)
  useEffect(() => {
    if (!d || d.status !== "waiting" || d.mode !== "random") return;
    const t = setTimeout(() => { void rf<Duel>(`/duels/${d.id}/bot`, who, { method: "POST", body: {} }).then(apply).catch(() => {}); }, 5000 + Math.random() * 2000);
    return () => clearTimeout(t);
  }, [d?.id, d?.status]); // eslint-disable-line react-hooks/exhaustive-deps

  const me = d?.players.find((x) => x.you);
  useEffect(() => { if (me && me.answered > idx && !shown && !busy.current) setIdx(me.answered); /* never while an answer is out: the reveal belongs to that card */ }, [me?.answered]); // eslint-disable-line react-hooks/exhaustive-deps
  const finished = d?.status === "finished";
  useInviteBusy(!!d && !finished); // never mid-match (Phase 37b)
  useEffect(() => {
    if (!finished || asked.current) return;
    asked.current = true;
    playSfx(d?.you_won ? "win" : "wrong");
    if (!account && !d?.cup_id) setTimeout(() => inviteMoment("rapid"), 1200); // Phase 37b: on the result; a cup match goes straight back to the cup
  }, [finished]); // eslint-disable-line react-hooks/exhaustive-deps

  const playing = d?.status === "ready" && d.start_at != null && now >= d.start_at && !!me && (!me.done || !!shown) && !me.forfeit; // the last reveal stays up
  const raw: RfCard | undefined = playing ? d?.cards?.[idx] : undefined;
  const card = useMemo(() => (raw ? { ...raw, answer: shown && shown.index === idx ? shown.answer : -1, explain: shown?.explain || "" } : undefined), [raw, shown, idx]);

  const send = useCallback(async (body: { choice?: number; outcome: "answer" | "skipped" | "timed_out" }) => {
    if (!d || busy.current) return;
    busy.current = true;
    const i = idx;
    try {
      const r = await rf<Reply>(`/duels/${d.id}/answer`, who, { method: "POST", body: { index: i, choice: body.choice ?? null, outcome: body.outcome } });
      setShown(r);
      playSfx(r.outcome === "correct" ? "correct" : r.outcome === "timed_out" ? "timeout" : "wrong");
      const last = i + 1 >= d.total;
      const next = () => {
        clearTimeout(reveal.current); reveal.current = undefined; setShown(null); setChoice(null); setIdx((k) => Math.max(k, i + 1)); busy.current = false;
        if (last) void rf<Duel>(`/duels/${d.id}`, who).then(apply).catch(() => {}); // after the last reveal: the wait / result at once, not after the next push
      };
      advance.current = next;
      reveal.current = setTimeout(next, r.outcome === "correct" ? 1000 : body.outcome === "skipped" ? 600 : 2400);
    } catch (e) {
      busy.current = false;
      if (e instanceof RfError && e.status === 409) { void rf<Duel>(`/duels/${d.id}`, who).then(apply).catch(() => {}); note(e.message); }
      else note("No line right now. Trying again…");
      setChoice(null);
    }
  }, [d, idx, who, apply, note]);

  const skip = () => { if (shown) advance.current?.(); else void send({ outcome: "skipped" }); }; // during a reveal, Skip just moves on
  const pick = (k: number) => { if (shown || busy.current) return; setChoice(k); void send({ choice: k, outcome: "answer" }); };
  const back = () => (d?.cup_id ? router.replace({ pathname: "/rapid/cup/[cid]", params: { cid: d.cup_id } }) : router.canGoBack() ? router.back() : router.replace("/quiz"));
  const again = () => router.replace({ pathname: "/rapid/duel", params: { kind: "quick", exam: d?.exam || p.exam, picks: JSON.stringify(d?.picks || decodePicks(p.picks) || []), n: String(d?.total || p.n || 30), r: uuid() } });
  const leaveNow = async () => {
    setLeave(false);
    if (d && d.status === "waiting") { await rf(`/duels/${d.id}/cancel`, who, { method: "POST", body: {} }).catch(() => {}); back(); return; }
    if (d) await rf(`/duels/${d.id}/forfeit`, who, { method: "POST", body: {} }).then(() => rf<Duel>(`/duels/${d.id}`, who).then(apply)).catch(() => {});
  };

  const others = d?.players.filter((x) => !x.you) || [];
  const goneNow = others.find((x) => x.forfeit);
  const slow = others.find((x) => !x.done);
  const human = others.some((x) => !x.bot);
  const leftEntry = d?.start_at ? d.start_at - now : 0;

  const startedAt = useRef(0);
  useEffect(() => { startedAt.current = globalThis.performance?.now ? globalThis.performance.now() : Date.now(); }, [card?.id]); // the ported clock's time base
  const entrants = me && d ? [me, ...d.players.filter((x) => !x.you)] : d?.players || [];
  const mine = (d?.players.find((x) => x.you) as any)?.streak ?? null;
  const edge = shown ? (shown.outcome === "correct" ? colors.success : shown.outcome === "timed_out" ? colors.warning : colors.error) : subjectColor(card?.subject) + "66";
  const inMatch = !!d && !finished && d.status !== "expired" && d.status !== "cancelled" && !me?.forfeit && !me?.done && !error;
  const close = () => (inMatch ? setLeave(true) : back());
  const showing = !!d && !finished && !!d.start_at && now < d.start_at && d.status === "ready";

  let body: React.ReactNode;
  if (error) body = <View style={styles.middle}><ErrorBox testID="duel-error" error={error} /><RaisedButton testID="duel-error-back" tone="wine" label="Back to the Arena" onPress={back} style={styles.stretch} /></View>;
  else if (packed && !noLine) body = <ArenaWait testID="duel-packed" left={packed} onCancel={back} />;
  else if (packed) body = (
    <View testID="duel-packed" style={styles.middle}>
      <Radar size={200}><Avatar icon={(me as any)?.avatar} size={84} /></Radar>
      <GoldTitle size={24} center testID="duel-packed-title">{noLine ? "No internet right now" : "The arena is packed!"}</GoldTitle>
      <T testID="duel-packed-retry" w="bold" size={13} color={arena.aqua} style={styles.center}>{noLine ? `Trying again in ${packed} s…` : `Getting you a seat in ${packed} s…`}</T>
    </View>);
  else if (!d) body = <View style={styles.middle} testID="duel-loading"><Radar size={200}><Icon name="sword-cross" size={56} color={arena.gold} /></Radar><T w="bold" color={arena.muted}>Setting up your match…</T></View>;
  else if (d.status === "waiting" && d.mode === "random") body = (
    <View style={styles.middle} testID="duel-waiting">
      <Radar size={250}><Avatar icon={(me as any)?.avatar} frame={(me as any)?.frame} size={104} /></Radar>
      <GoldTitle size={26} center testID="duel-finding">Finding a rival…</GoldTitle>
      <T w="bold" size={13} color={arena.aqua} style={styles.center} numberOfLines={2}>{d.label} · {d.total} cards</T>
      <T testID="duel-finding-sub" size={12} color={arena.muted} style={styles.center}>A practice rival steps in if nobody is free.</T>
      <RaisedButton testID="duel-cancel-search" tone="wine" label="Cancel" onPress={() => setLeave(true)} style={styles.stretch} />
    </View>);
  else if (d.status === "waiting") body = (
    <View testID="duel-code-wait" style={styles.middle}>
      <Radar size={200}><Avatar icon={(me as any)?.avatar} frame={(me as any)?.frame} size={84} /></Radar>
      <T w="bold" size={13} color={arena.muted}>Your duel code</T>
      <GoldTitle size={34} center testID="duel-code">{d.code || ""}</GoldTitle>
      <T size={12} color={arena.muted} style={styles.center}>Valid for 30 minutes · friends only · {d.total} cards</T>
      <View style={styles.row2}>
        <RaisedButton testID="duel-code-copy" tone="wine" glyph="content-copy" label="Copy" onPress={() => { void Clipboard.setStringAsync(d.code || ""); note("Code copied"); }} style={styles.flex} />
        <RaisedButton testID="duel-code-share" glyph="whatsapp" label="WhatsApp" onPress={() => void Linking.openURL(`https://api.whatsapp.com/send?text=${encodeURIComponent(duelShareText(d.code || ""))}`)} style={styles.flex} />
      </View>
      <RaisedButton testID="duel-start-now" icon="rival" height={58} streak label="Start now" sub="Calls a practice rival" onPress={() => void rf<Duel>(`/duels/${d.id}/bot`, who, { method: "POST", body: {} }).then(apply).catch((e) => note(e.message))} style={styles.stretch} />
    </View>);
  else if (d.status === "expired" || d.status === "cancelled") body = (
    <View style={styles.middle} testID="duel-expired">
      <GoldTitle size={24} center>Nobody joined this time</GoldTitle>
      <RaisedButton testID="duel-expired-again" icon="swords" height={60} label="Quick Match" onPress={again} style={styles.stretch} />
      <RaisedButton testID="duel-back" tone="wine" label="Back to the Arena" onPress={back} style={styles.stretch} />
    </View>);
  else if (finished) body = (
    <View>
      <MatchResult d={d} uid={uid} onDone={back} />
      {human && account ? null : null /* Badla, rematch and play again live in the result itself (the reference's own buttons) */}
      {badla.note ? <T testID="duel-badla-note" size={12} color={arena.danger}>{badla.note}</T> : null}
    </View>);
  else if (d.start_at && now < d.start_at) body = (
    <View style={styles.middle} testID="duel-countdown">
      <Lineup players={entrants as any} />
      <T testID="duel-countdown-left" w="heavy" size={48} color={arena.gold}>{Math.max(1, Math.ceil(leftEntry))}</T>
      <T testID="duel-countdown-rules" size={13} color={arena.muted} style={styles.center}>Same {d.total} cards for everyone · 20 s each · +1 per correct</T>
    </View>);
  else if (me?.forfeit) body = (
    <View style={styles.middle} testID="duel-you-left">
      <GoldTitle size={24} center>You left the match</GoldTitle>
      <T size={13} color={arena.muted} style={styles.center}>It counts as a loss, with no diamonds. Your result comes to Battles when the match ends.</T>
      <RaisedButton testID="duel-you-left-back" tone="wine" label="Back to the Arena" onPress={back} style={styles.stretch} />
    </View>);
  else if (me && (me.done || idx >= d.total) && !shown) body = (
    <View style={styles.middle} testID="duel-wait-finish">
      <ScoreStrip players={d.players as any} total={d.total} />
      <Radar size={200}><Avatar icon={(slow as any)?.avatar} frame={(slow as any)?.frame} size={84} /></Radar>
      <GoldTitle size={22} center testID="duel-wait-text">Waiting for {slow?.name || "your rival"} to finish…</GoldTitle>
    </View>);
  else if (card) body = (
    <View style={styles.flex} testID="duel-play">
      <ScoreStrip players={d.players as any} total={d.total} streak={mine} />
      {goneNow ? <View testID="duel-opponent-left" style={styles.leftNote}><T w="heavy" size={12} color={arena.badgeInk} style={styles.center}>{goneNow.name} left. Finish your cards to take the win!</T></View> : null}
      <Animated.View key={card.id} entering={reduced ? undefined : FadeIn.duration(160)} testID="duel-card" style={[styles.questionCard, { borderColor: edge }]}>
        <View style={styles.cardTop}>
          <View style={[styles.tick, { backgroundColor: subjectColor(card.subject) }]} />
          {shown ? <Animated.View entering={reduced ? undefined : ZoomIn.duration(200)} testID="duel-verdict" style={[styles.verdict, { backgroundColor: edge }]}>
            <T w="heavy" size={12} color={colors.custom_gameBg}>{shown.outcome === "correct" ? "✓ CORRECT" : shown.outcome === "timed_out" ? "⏱ TIME UP" : shown.outcome === "skipped" ? "↷ SKIPPED" : "✗ WRONG"}</T>
          </Animated.View> : null}
        </View>
        <RapidText text={card.prompt} size={20} testID="duel-card-prompt" />
        <RapidDiagram diagram={(card as any).diagram} testID="duel-card-diagram" />
        <RapidPicture picture={(card as any).picture} sourceLabel={(card as any).source_label} testID="duel-card-picture" />
        {card.formula && (!card.formula_after || shown) ? <View style={styles.formula}><RapidText text={card.formula} size={20} testID="duel-card-formula" /></View> : null}
        <View style={{ gap: space.sm }}>
          {card.options.map((o, k) => {
            const isAns = !!shown && k === card.answer, picked = k === choice;
            const bg = isAns ? colors.custom_successSoft : shown && picked ? colors.custom_errorSoft : picked ? colors.surface : colors.surfaceSecondary;
            const bd = isAns ? colors.success : shown && picked ? colors.error : picked ? arena.gold : colors.border;
            return <Press key={k} testID={"duel-option-" + k} disabled={!!shown || choice !== null} onPress={() => pick(k)} haptic={false} style={[styles.option, { borderColor: bd, backgroundColor: bg }]}>
              <T w="heavy" size={13} color={colors.muted}>{"ABCD"[k]}</T>
              <View style={styles.optionText}><RapidText text={o} size={16} testID={`duel-option-text-${k}`} /></View>
              {isAns ? <Icon name="check-circle" size={20} color={colors.success} /> : shown && picked ? <Icon name="close-circle" size={20} color={colors.error} /> : null}
            </Press>;
          })}
        </View>
        {shown?.explain ? <RapidText testID="duel-explain" text={shown.explain} size={14} /> : null}
      </Animated.View>
      <RaisedButton testID="duel-skip" tone="wine" glyph="skip-next-outline" label={shown ? "Next card" : "Skip this card"} onPress={skip} style={styles.skipBtn} />
    </View>);
  else body = <View style={styles.middle} testID="duel-loading"><Radar size={200}><Icon name="sword-cross" size={56} color={arena.gold} /></Radar></View>;

  return (
    <ArenaBg dim={!!card} testID="duel-screen" style={{ paddingTop: insets.top + space.sm, paddingBottom: insets.bottom }}>
      <StatusBar style="light" />
      <View style={styles.top}>
        <CloseButton testID="duel-exit" label={inMatch ? "Leave match" : "Close"} onPress={close} />
        <View style={styles.flex}>
          <T testID="duel-head" w="heavy" size={12} color={arena.aqua} numberOfLines={2}>{d ? `${d.team_mode ? "GANG WAR · " : d.cup_id ? "KNOCKOUT CUP · " : ""}${d.team_mode || d.cup_id ? "" : d.mode === "random" ? "Quick Match" : d.players.length > 2 ? "Match room" : "Friend duel"}${d.team_mode || d.cup_id ? "" : " · "}${d.label}` : "Live match"}</T>
          <T testID="duel-count" w="heavy" size={17} color={arena.text} numberOfLines={1}>{card ? `Card ${idx + 1} / ${d?.total}` : finished ? "Match over" : "Rapid Fire"}</T>
        </View>
        {card ? <CardClock key={card.id} startedAt={startedAt} limit={20000} running={!shown && !leave} expired={false} color={subjectColor(card.subject)} onExpire={() => void send({ outcome: "timed_out" })} /> : null}
      </View>
      <ScrollView contentContainerStyle={styles.body} showsVerticalScrollIndicator={false}>{body}</ScrollView>
      {showing && d ? <EntryShow key={d.id} testID="duel-entry-show" players={entrants as any} elapsed={Math.max(0, now - (d.start_at! - ((d as any).entry_seconds ?? 3)))} /> : null}
      <Sheet visible={leave} onClose={() => setLeave(false)} testID="duel-leave-sheet">
        <T w="heavy" size={19}>{d?.status === "waiting" ? "Stop looking for a rival?" : "Leave the match?"}</T>
        {d?.status !== "waiting" ? <T size={13} color={arena.muted}>Leaving counts as a loss, with no diamonds.</T> : null}
        <RaisedButton testID="duel-leave-stay" label="Keep playing" height={56} onPress={() => setLeave(false)} />
        <RaisedButton testID="duel-leave-confirm" tone="danger" label={d?.status === "waiting" ? "Stop" : "Leave match"} onPress={() => void leaveNow()} />
      </Sheet>
    </ArenaBg>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1, minWidth: 0 },
  top: { flexDirection: "row", alignItems: "center", gap: space.md, paddingHorizontal: space.lg, minHeight: 56 },
  body: { flexGrow: 1, paddingHorizontal: space.lg, paddingTop: space.sm, paddingBottom: space.xl, maxWidth: 600, width: "100%", alignSelf: "center", gap: space.md },
  middle: { flexGrow: 1, alignItems: "center", justifyContent: "center", gap: space.md, paddingVertical: space.lg },
  center: { textAlign: "center" },
  stretch: { alignSelf: "stretch" },
  row2: { flexDirection: "row", gap: space.sm, alignSelf: "stretch" },
  leftNote: { backgroundColor: arena.gold, borderRadius: radius.md, padding: space.sm, marginTop: space.sm },
  questionCard: { backgroundColor: colors.custom_reading, borderRadius: 26, padding: 20, gap: 16, borderWidth: 2, marginTop: space.md },
  cardTop: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", minHeight: 24 },
  tick: { height: 4, width: 48, borderRadius: 2 },
  verdict: { paddingHorizontal: 10, paddingVertical: 4, borderRadius: radius.pill },
  formula: { padding: 14, backgroundColor: colors.surface, borderRadius: 14 },
  option: { minHeight: 52, borderRadius: radius.md, borderWidth: 2, flexDirection: "row", alignItems: "center", paddingHorizontal: space.md, gap: space.sm },
  optionText: { flex: 1, paddingVertical: 12 },
  skipBtn: { marginTop: space.md },
});
