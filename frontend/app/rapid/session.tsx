// A Solo Sprint, Weak Topic Sprint, chapter revision, repeat-missed round or Practice rival (Phase 24, pocket B): the
// reference app's own card screen and result (its layout, card, clock, streak gem, gem flare, reward panel, words),
// on Wit Cards' tested rules — the server deals (or, offline or slower than 4000 ms, the phone's own cards), a 20 s
// ring per card, the formula that would give the answer away waits (REQ-280), kept rounds sync later, the celebrations
// come one at a time (result → cheer squad → level-up → then, for a guest, maybe the gentle invitation, Phase 37b).
import { useNote } from "@/src/note/Note";
import { useRoundActive } from "@/src/trial/trial";
import React, { useCallback, useEffect, useRef, useState } from "react";
import { type LayoutChangeEvent, ScrollView, StyleSheet, View, useWindowDimensions } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, { FadeIn, runOnJS, useAnimatedStyle, useReducedMotion, useSharedValue, withSpring, withTiming } from "react-native-reanimated";

import { useAccount } from "@/src/account/AccountProvider";
import { inviteMoment, useInviteBusy } from "@/src/account/invite/Invite";
import { CardClock } from "@/src/jl/rapid/CardClock";
import { RapidDiagram } from "@/src/jl/rapid/Diagram";
import { RapidPicture } from "@/src/jl/rapid/Picture";
import { LevelUpOverlay, RewardPanel } from "@/src/jl/components/game";
import { Button, Card, Empty, ErrorBox, Icon, Press, Sheet, Skeleton, Stat, T, buzz, tap } from "@/src/jl/rapid/ui";
import { RapidText } from "@/src/jl/rapid/RapidText";
import { ArenaBg } from "@/src/jl/rapid/arena";
import { ScoreStrip } from "@/src/jl/rapid/MatchParts";
import { DiamondsWon, GemFlare, StreakGem, gemAt } from "@/src/jl/rapid/StreakGem";
import { GemColor } from "@/src/jl/rapid/Art";
import { ScreenMotion } from "@/src/jl/motion";
import { invalidate } from "@/src/jl/useCached";
import { PaletteContext, rapidColors as colors, radius, space, rapidSubjectColor as subjectColor } from "@/src/jl/theme";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { storage } from "@/src/utils/storage";
import { CheerSquad } from "@/src/rapid/Celebrate";
import { CARD_COUNTS, decodePicks, encodePicks, EMPTY_SCOPE, Exam, KEPT_NOTE, noLine, Res, resultTitle, rf, RfCard, RfError, SLOW_MS, Sprint, summarise, uuid } from "@/src/rapid/api";
import { dealFromPhone } from "@/src/rapid/bank";
import { WEAK_EMPTY_BODY, WEAK_EMPTY_TITLE } from "@/src/rapid/copy";
import { liveBot } from "@/src/rapid/Rival";
import { keepRound, onRoundSent, sendRounds, takeEarly } from "@/src/rapid/rounds";
import { playSfx } from "@/src/rapid/sfx";
import { verdictTitle } from "@/src/rapid/Result";

const LIMIT = 20000;
// The card clock's time base (the ported CardClock counts on the monotonic clock).
const mono = () => (globalThis.performance?.now ? globalThis.performance.now() : Date.now());
type P = { exam?: string; picks?: string; n?: string; ids?: string; review?: string; r?: string; mode?: string; replay?: string }; // 120b: replay = a round id
type PlayCard = RfCard & { diagram?: any };

export default function SessionRoute() {
  const p = useLocalSearchParams<P>();
  return <ScreenMotion><PaletteContext.Provider value={colors}><Round key={JSON.stringify([p.r, p.review, p.ids, p.picks, p.n])} /></PaletteContext.Provider></ScreenMotion>; // PROFILE-TEMP
}

const modeLabel = (mode?: string) => (mode === "weak" ? "Weak Topic Sprint" : mode === "revision" ? "Weak chapter revision" : mode === "rival" ? "Practice rival" : mode === "repeat_missed" ? "Repeat missed" : "Solo Sprint");

function Summary({ s, cards, historical, onRepeat, onAgain, onExit }: { s: Sprint; cards: PlayCard[]; historical: boolean; onRepeat: (ids: string[]) => void; onAgain: () => void; onExit: () => void }) {
  const [review, setReview] = useState(false);
  const sum = s.summary!;
  const byId = Object.fromEntries(cards.map((c) => [c.id, c]));
  const missed = (s.results || []).filter((r) => r.outcome !== "correct");
  const title = s.rival ? verdictTitle(s.rival.verdict) : resultTitle(sum);
  return (
    <ScrollView contentContainerStyle={{ padding: space.lg, gap: space.md }} testID="rf-summary">
      <RewardPanel reward={s.reward as any} historical={historical} ownLevelUp={false} title={title} />
      {s.rival ? <ScoreStrip total={sum.total} players={[
        { you: true, name: "You", score: sum.correct, answered: sum.answered, rank: s.rival.verdict === "loss" ? 2 : 1 },
        { you: false, bot: true, name: "Rival", score: s.rival.score, answered: sum.total, rank: s.rival.verdict === "loss" ? 1 : 2, forfeit: s.rival.forfeit }]} /> : null}
      {s.kept ? <T testID="rf-kept-note" w="bold" size={13} color={colors.custom_neonCyan}>{KEPT_NOTE} Coins aur XP tab judenge.</T> : null}
      {s.mode === "fresh" || !s.mode ? <DiamondsWon reward={s.reward as any} /> : null}
      <T testID="rf-summary-exam" w="bold" size={12} color={colors.custom_neonCyan}>{s.exam} · {modeLabel(s.mode)}</T>
      <Card style={{ alignItems: "center", gap: 4, backgroundColor: colors.surfaceInverse, borderColor: colors.surfaceInverse }}>
        <T w="bold" size={11} color={colors.custom_whiteA70} style={{ letterSpacing: 1 }}>SESSION SCORE</T>
        <T w="heavy" size={44} color={colors.onSurfaceInverse} testID="rf-summary-score">{sum.score}<T w="semibold" size={22} color={colors.custom_whiteA70}> / {sum.total}</T></T>
        <T testID="rf-summary-accuracy" size={13} color={colors.custom_whiteA70} style={styles.center}>Answered accuracy {sum.accuracy != null ? sum.accuracy + "%" : "—"} ({sum.correct}/{sum.answered} answered)</T>
      </Card>
      <View style={styles.row}>
        <Stat testID="rf-sum-correct" label="Correct" value={sum.correct} color={colors.success} />
        <Stat testID="rf-sum-incorrect" label="Incorrect" value={sum.incorrect} color={colors.error} />
      </View>
      <View style={styles.row}>
        <Stat testID="rf-sum-skipped" label="Skipped" value={sum.skipped} />
        <Stat testID="rf-sum-timeout" label="Timed out" value={sum.timed_out} color={colors.warning} />
      </View>
      {sum.revise_topics?.length ? (
        <Card style={{ gap: 4 }} testID="rf-revise-topics">
          <T w="heavy" size={15}>Worth revising (from this session)</T>
          {sum.revise_topics.map((t) => <T key={t} size={13}>• {t}</T>)}
          <T size={10} color={colors.muted}>Based on just these cards — not a diagnosis of your ability.</T>
        </Card>
      ) : null}
      {missed.length ? <Button testID="rf-review-missed" kind="secondary" icon="eye-outline" label={review ? "Hide review" : `Review ${missed.length} missed card${missed.length > 1 ? "s" : ""}`} onPress={() => setReview(!review)} /> : null}
      {review ? missed.map((m) => {
        const c = byId[m.card_id];
        if (!c) return null;
        return (
          <Card key={m.card_id} testID={"rf-review-" + m.card_id} style={{ gap: 6 }}>
            <T w="bold" size={11} color={colors.muted}>{c.chapter}</T>
            <RapidText testID={`rf-review-prompt-${c.id}`} text={c.prompt} size={16} />
            <RapidDiagram diagram={c.diagram} testID={`rf-review-diagram-${c.id}`} />
            <RapidPicture picture={c.picture} sourceLabel={c.source_label} testID={`rf-review-picture-${c.id}`} />
            {c.formula ? <RapidText testID={`rf-review-formula-${c.id}`} text={c.formula} size={18} /> : null}
            <RapidText testID={`rf-review-chosen-${c.id}`} size={13} w="regular" color={colors.error} text={m.outcome === "timed_out" ? "⏱ Timed out" : m.outcome === "skipped" ? "↷ Skipped" : `✗ You chose: ${c.options[m.choice ?? 0]}`} />
            <RapidText testID={`rf-review-correct-${c.id}`} size={13} w="bold" color={colors.success} text={`✓ Correct: ${c.options[c.answer]}`} />
            {c.explain ? <RapidText testID={`rf-review-explain-${c.id}`} size={12} w="regular" color={colors.muted} text={c.explain} /> : null}
          </Card>
        );
      }) : null}
      {missed.length && !s.rival ? <Button testID="rf-repeat-missed" icon="repeat" label="Galat wale dobara" onPress={() => onRepeat(missed.map((m) => m.card_id))} /> : null}
      <Button testID="rf-start-another" kind="secondary" icon="lightning-bolt" label="Start another session" onPress={onAgain} />
      <Button testID="rf-done" kind="ghost" label="Done" onPress={onExit} />
    </ScrollView>
  );
}

function Round() {
  const p = useLocalSearchParams<P>();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const narrow = useWindowDimensions().width < 360;
  const reduced = useReducedMotion();
  const prefs = usePrefs();
  const { ready, token, guestId, account } = useAccount();
  const who = { token, guestId };
  const exam: Exam = p.exam === "NEET" || p.exam === "JEE" ? p.exam : prefs.exam ?? "JEE";
  const picks = decodePicks(p.picks);
  const size = (CARD_COUNTS as readonly number[]).includes(Number(p.n)) ? Number(p.n) : 30;
  const reqId = useRef(p.r || uuid()).current;

  const [cards, setCards] = useState<PlayCard[]>([]);
  const [session, setSession] = useState<Sprint | null>(null);
  const [offline, setOffline] = useState(false);
  const [done, setDone] = useState<Sprint | null>(null);
  const note = useNote();
  useRoundActive(!p.review && !done && cards.length > 0); // 120b (REQ-12023): the trial gate waits for the results
  const [empty, setEmpty] = useState("");
  const [error, setError] = useState("");
  const [i, setI] = useState(0);
  // The answer and the time-out belong to one card, so a new card never shows the last card's lock.
  const [picked, setPicked] = useState<{ id: string; k: number } | null>(null);
  const [expired, setExpired] = useState("");
  const [exit, setExit] = useState(false);
  const [combo, setCombo] = useState(0);
  const [flare, setFlare] = useState<GemColor | null>(null);
  const results = useRef<Res[]>([]);
  const startedAt = useRef(0);
  const scrollRef = useRef<React.ComponentRef<typeof ScrollView>>(null);
  const x = useSharedValue(0);
  const card = done ? undefined : cards[i];
  const choice = picked && picked.id === card?.id ? picked.k : null;
  const timedOut = !!card && expired === card.id;
  const locked = choice !== null || timedOut;
  const fresh = !p.mode || p.mode === "fresh";
  const back = () => (router.canGoBack() ? router.back() : router.replace("/quiz"));

  // After the result: the cheer squad (REQ-274), then the level-up (REQ-253), then — for a guest — "Save your progress".
  const [stage, setStage] = useState<"none" | "wait" | "cheer" | "level" | "free">("none");
  const celebrated = useRef(false);
  const levelUp = useRef(false);
  const askSave = useRef(false);
  useInviteBusy(stage !== "free"); // never mid-game: only once the result and its celebrations are on screen
  levelUp.current = !!done?.reward?.level_up;
  useEffect(() => {
    if (!done || !done.summary) return;
    if (p.review) { setStage("free"); return; }
    if (celebrated.current) { if (done.reward?.level_up) setStage((st) => (st === "free" ? "level" : st)); return; } // confirmed after sync
    celebrated.current = true;
    const s = done.summary;
    if (resultTitle(s) === "What a run!" || done.rival?.verdict === "win" || done.reward?.level_up || (s.total >= 10 && s.correct === s.total)) {
      setStage("wait");
      setTimeout(() => setStage("cheer"), 600); // after the result has drawn
    } else setStage(done.reward?.level_up ? "level" : "free");
  }, [done]); // eslint-disable-line react-hooks/exhaustive-deps
  const closeCheer = useCallback(() => setStage((st) => (st === "cheer" ? (levelUp.current ? "level" : "free") : st)), []);
  const closeLevel = useCallback(() => setStage((st) => (st === "level" ? "free" : st)), []);
  useEffect(() => {
    if (stage === "free" && askSave.current) { askSave.current = false; inviteMoment("rapid"); } // Phase 37b: a value moment, on the result screen
  }, [stage]);
  // A kept round (REQ-256): once the line is back and it is accepted, the confirmed reward replaces the note.
  const unconfirmed = !!done?.kept && !done.reward;
  useEffect(() => {
    if (!unconfirmed) return;
    const off = onRoundSent((id, s) => { if (id === reqId && s.summary) setDone({ ...s, kept: false }); });
    const t = setInterval(() => { void sendRounds(who); }, 8000);
    return () => { off(); clearInterval(t); };
  }, [unconfirmed]); // eslint-disable-line react-hooks/exhaustive-deps

  // Deal (REQ-215, REQ-225), once the guest identity or the session is known.
  useEffect(() => {
    if (!ready) return;
    let alive = true;
    const toPhone = async () => {
      if (!alive || !picks || p.ids || p.replay || (p.mode && p.mode !== "fresh")) return false; // weak, rival, revision need the server
      const own = await dealFromPhone(exam, picks, size);
      if (!own || !alive) return false;
      alive = false;
      setOffline(true);
      setCards(own);
      return true;
    };
    if (p.review) {
      rf<Sprint>(`/sessions/${p.review}`, who).then((s) => { if (alive) { setCards(s.cards ?? []); setDone(s); } }).catch((e) => alive && setError(e.message));
      return () => { alive = false; };
    }
    const slow = setTimeout(() => { void toPhone(); }, SLOW_MS);
    (takeEarly<Sprint>(reqId) ?? rf<Sprint>("/sessions", who, { method: "POST", body: p.replay ? { exam, request_id: reqId, replay_of: p.replay } : { exam, request_id: reqId, mode: p.mode || "fresh", ...(p.ids ? { card_ids: p.ids.split(",") } : { picks: picks ?? [], count: size }) } }))
      .then((s) => { clearTimeout(slow); if (!alive) return; alive = false; setSession(s); setCards(s.cards ?? []); if ((s as Sprint & { replay_note?: string }).replay_note) note((s as Sprint & { replay_note?: string }).replay_note!); })
      .catch(async (e: RfError) => {
        clearTimeout(slow);
        if (!alive) return;
        if (e.status === 404) setEmpty(e.message || EMPTY_SCOPE);
        else if (noLine(e) && (await toPhone())) return;
        else if (alive) setError(noLine(e) ? "Internet nahi mil raha. Net check karke dobara try karo." : e.message);
      });
    return () => { alive = false; clearTimeout(slow); };
  }, [ready]); // eslint-disable-line react-hooks/exhaustive-deps

  // The clock starts only when the card is visible.
  useEffect(() => {
    if (!card) return;
    startedAt.current = mono();
    scrollRef.current?.scrollTo({ y: 0, animated: false });
    x.set(0);
  }, [card?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  // The Practice rival plays on its own clock from the first card (the old app's simulate_bot).
  const bot = session?.bot;
  const meNow = results.current.filter((r) => r.outcome === "correct").length;
  const [botNow, setBotNow] = useState(0);
  const botStartRef = useRef(0);
  const botSeenRef = useRef(0);
  botSeenRef.current = botNow;
  const [tick, setTick] = useState(0);
  useEffect(() => {
    if (!bot || !cards.length || done) return;
    if (!botStartRef.current) botStartRef.current = Date.now();
    const t = setInterval(() => setTick((k) => k + 1), 500);
    return () => clearInterval(t);
  }, [bot, cards.length, done]);
  useEffect(() => {
    if (bot && botStartRef.current && !done) setBotNow((prev) => liveBot(bot, cards.length, (Date.now() - botStartRef.current) / 1000, meNow, prev));
  }, [tick, meNow]); // eslint-disable-line react-hooks/exhaustive-deps
  const rivalSeen = () => (session?.bot && botStartRef.current ? { rival_seen: botSeenRef.current, elapsed_ms: Date.now() - botStartRef.current } : {});

  const finishing = useRef(false);
  const finish = useCallback(async () => {
    if (finishing.current) return; // once: the exit sheet and the last auto-advance may both ask
    finishing.current = true;
    const played = { card_ids: cards.map((c) => c.id), results: results.current, played_at: new Date().toISOString() };
    const local = (): Sprint => ({ id: "", exam, mode: p.ids ? "repeat_missed" : p.mode || "fresh", label: "", status: "completed", picks: picks ?? null, completed_at: played.played_at, card_ids: played.card_ids, ...summarise(cards, results.current), kept: true });
    const keep = async () => { await keepRound({ request_id: reqId, exam, ...(session && !offline ? { session: session.id } : { picks: picks ?? null, repeat: !!p.ids }), ...played }); setDone(local()); void sendRounds(who); };
    if (session && !offline) {
      try {
        setDone(await rf<Sprint>(`/sessions/${session.id}/complete`, who, { method: "POST", body: { results: results.current, ...rivalSeen() } }));
      } catch (e) {
        if (noLine(e)) await keep();
        else {
          // REQ-610: never a bare "Session not found". The server may hold the result already (a repeated finish); else
          // the answers stay on this phone, shown as a kept round, and go up by themselves.
          const saved = await rf<Sprint>(`/sessions/${session.id}`, who).catch(() => null);
          if (saved?.status === "completed" && saved.summary) setDone(saved);
          else await keep();
        }
      }
    } else await keep();
    const uid = token ? `acct-${account?.phone_masked}` : `guest-${guestId}`; // the arena's cache keys (src/jl/auth.tsx)
    for (const k of ["rfprofile.wc", `revision.${exam}`, `rfweaktopics.${exam}`]) invalidate(`u.${uid}.${k}`);
    playSfx("win");
    askSave.current = true; // REQ-233: once the celebrations have closed
  }, [cards, session, offline, exam]); // eslint-disable-line react-hooks/exhaustive-deps

  const advance = useCallback(() => {
    if (i + 1 >= cards.length) void finish();
    else setI(i + 1);
  }, [i, cards.length, finish]);
  const fly = (dir: number) => {
    if (reduced) { advance(); return; }
    x.set(withTiming(dir * 500, { duration: 180 }, (f) => { if (f) runOnJS(advance)(); }));
  };
  const record = (r: Res) => { results.current = [...results.current.filter((y) => y.card_id !== r.card_id), r]; };

  const expire = () => {
    if (!card || locked) return;
    record({ card_id: card.id, outcome: "timed_out", choice: null, ms: LIMIT });
    setCombo(0);
    setExpired(card.id);
  };
  // Auto-advance (REQ-217, REQ-218): 1000 ms after a right answer, 2400 ms after a wrong one or a timeout.
  useEffect(() => {
    if (!card || !locked || exit) return;
    if (timedOut) { playSfx("timeout"); buzz("warning"); }
    const t = setTimeout(() => (timedOut ? advance() : fly(1)), timedOut || choice !== card.answer ? 2400 : 1000);
    return () => clearTimeout(t);
  }, [locked, card?.id, exit]); // eslint-disable-line react-hooks/exhaustive-deps
  const fit = useRef({ view: 0, content: 0 });
  const onFitLayout = useCallback((e: LayoutChangeEvent) => { fit.current.view = e.nativeEvent.layout.height; }, []);
  const onFitContent = useCallback((_w: number, h: number) => { fit.current.content = h; }, []);
  // Once a card locks, bring the explanation into view on short screens.
  useEffect(() => {
    if (!locked) return;
    // Only when the explanation actually falls below the fold — a needless animated scroll repaints the whole card (Q-163).
    const t = setTimeout(() => { if (fit.current.content > fit.current.view + 1) scrollRef.current?.scrollToEnd({ animated: !reduced }); }, 60);
    return () => clearTimeout(t);
  }, [locked, reduced]);

  const answer = (k: number) => {
    if (locked || !card) return;
    setPicked({ id: card.id, k });
    const ok = k === card.answer;
    const streak = ok ? combo + 1 : 0;
    setCombo(streak);
    // Diamonds come from fresh sprints only; the flare plays in the gap before the next card.
    const gem = fresh ? gemAt(streak) : null;
    if (gem) { setFlare(gem); playSfx("combo"); } else playSfx(ok ? "correct" : "wrong");
    buzz(ok ? "success" : "error");
    record({ card_id: card.id, outcome: ok ? "correct" : "incorrect", choice: k, ms: Math.min(LIMIT, Math.round(mono() - startedAt.current)) });
  };
  const skip = () => {
    if (locked || !card) return;
    tap();
    setCombo(0);
    record({ card_id: card.id, outcome: "skipped", choice: null, ms: Math.min(LIMIT, Math.round(mono() - startedAt.current)) });
    fly(-1);
  };
  const next = () => { if (choice === null) return; tap(); fly(1); };
  // Stable handlers for the memoised card face and buttons (Q-163): a card change redraws only what changed.
  const act = useRef({ answer, skip, next, expire });
  act.current = { answer, skip, next, expire };
  const onAnswer = useCallback((k: number) => act.current.answer(k), []);
  const onSkip = useCallback(() => act.current.skip(), []);
  const onNext = useCallback(() => act.current.next(), []);
  const onExpire = useCallback(() => act.current.expire(), []);
  // One swipe gesture for the whole round (rebuilding it on every tap costs frames, Q-163): it reads the card's state from refs.
  const swipe = useRef({ next, skip, canNext: false, canSkip: false });
  swipe.current = { next, skip, canNext: choice !== null, canSkip: choice === null && !timedOut };
  const onSwipe = useCallback((dx: number) => {
    const sw = swipe.current;
    if (dx > 110 && sw.canNext) sw.next();
    else if (dx < -110 && sw.canSkip) sw.skip();
    else x.set(withSpring(0));
  }, [x]);
  const pan = React.useMemo(() => Gesture.Pan().activeOffsetX([-15, 15]).onUpdate((e) => { x.set(e.translationX); }).onEnd((e) => { runOnJS(onSwipe)(e.translationX); }), [x, onSwipe]);
  const cardStyle = useAnimatedStyle(() => ({ transform: [{ translateX: x.value }, { rotate: `${x.value / 25}deg` }] }));

  const again = async () => {
    const ex = done?.exam ?? exam;
    if (p.mode === "weak") { router.replace({ pathname: "/rapid/session", params: { exam: ex, mode: "weak", n: String(size), r: uuid() } }); return; }
    const own = p.picks || (done?.picks?.length ? encodePicks(done.picks) : session?.picks?.length ? encodePicks(session.picks) : "");
    const saved = own || (await storage.getItem<string>(`witcards.rf.picks.${ex}`, "")) || "";
    if (!decodePicks(saved)?.length) { router.replace("/quiz"); return; } // nothing to play yet: the arena's picker
    router.replace({ pathname: "/rapid/session", params: { exam: ex, picks: saved, n: String(size), r: uuid(), ...(p.mode === "rival" ? { mode: "rival" } : {}) } });
  };
  const repeat = (ids: string[]) => router.replace({ pathname: "/rapid/session", params: { exam: done?.exam ?? exam, ids: ids.join(","), r: uuid() } });
  const tint = subjectColor(card?.subject);
  const head = done ? `${done.exam} · ${done.label || modeLabel(done.mode)}` : card ? p.mode === "weak" ? `Weak Topic · ${card.topic || card.chapter}` : `${exam} · ${p.mode && p.mode !== "fresh" ? modeLabel(p.mode) : card.subject} · ${card.chapter}` : "Rapid Fire";
  const formulaShown = !!card?.formula && (!card.formula_after || locked); // REQ-280: a formula that gives the answer away waits

  return (
    <ArenaBg dim testID="rf-session" style={{ paddingTop: insets.top + space.sm, paddingBottom: insets.bottom }}>
      <StatusBar style="light" />
      <View style={styles.top}>
        <Press testID="rf-exit-button" onPress={() => (done || empty || (error && !cards.length) ? back() : setExit(true))} accessibilityLabel="Exit session" style={styles.exit}>
          <Icon name={empty || error ? "chevron-left" : "close"} size={22} color={colors.onSurface} />
        </Press>
        <View style={styles.flex}>
          <T testID="rf-session-exam" w="heavy" size={12} color={colors.onSurfaceSecondary} numberOfLines={2}>{head}</T>
          {card ? (
            <View style={styles.counter}>
              <T w="heavy" size={16} color={colors.onSurfaceInverse} testID="rf-session-count" numberOfLines={1}>{narrow ? `${i + 1} / ${cards.length}` : `Card ${i + 1} of ${cards.length}`}</T>
              {fresh ? <StreakGem streak={combo} /> : null}
            </View>
          ) : <T w="heavy" size={16} color={colors.onSurfaceInverse}>{done ? "Session complete" : "Loading cards…"}</T>}
        </View>
        {card ? <CardClock key={card.id} startedAt={startedAt} limit={LIMIT} running={!locked && !exit} expired={timedOut} color={tint} onExpire={onExpire} /> : null}
      </View>
      {card ? (cards.length > 30
        ? <View testID="rf-progress" style={styles.track}><View style={[styles.fill, { width: `${(100 * i) / cards.length}%`, backgroundColor: tint }]} /></View>
        : <Segments ids={cards.map((c) => c.id).join(",")} i={i} tint={tint} />
      ) : null}

      {error ? <View style={styles.pad}><ErrorBox error={error} retry={back} testID="rf-error" /></View> : null}
      {empty ? <View style={styles.pad}><Card testID="rf-empty"><Empty icon="cards-outline" title={empty} body={empty === WEAK_EMPTY_TITLE ? WEAK_EMPTY_BODY : undefined} action={<Button testID="rf-empty-back" kind="secondary" label="Back to arena" onPress={back} />} /></Card></View> : null}
      {!card && !error && !empty && !done ? <View style={styles.pad} testID="rf-loading"><Skeleton h={380} /></View> : null}

      {done && done.summary ? <Summary s={done} cards={cards} historical={!!p.review} onExit={back} onAgain={again} onRepeat={repeat} /> : card ? (
        <View style={styles.play}>
          {offline ? <T testID="rf-offline-note" w="bold" size={12} color={colors.custom_neonCyan} style={styles.note}>Offline · cards from your phone</T> : null}
          {bot ? <View testID="rf-rival-bar" style={styles.note}><ScoreStrip total={cards.length} players={[
            { you: true, name: "You", score: meNow, answered: results.current.length, rank: meNow >= botNow ? 1 : 2 },
            { you: false, bot: true, name: "Rival", score: botNow, answered: Math.min(cards.length, Math.max(botNow, i)), rank: meNow >= botNow ? 2 : 1 }]} /></View> : null}
          <ScrollView ref={scrollRef} testID="rf-card-scroll" onLayout={onFitLayout} onContentSizeChange={onFitContent} style={styles.flex} contentContainerStyle={styles.cardArea} showsVerticalScrollIndicator={false}>
            {cards[i + 1] ? <View pointerEvents="none" style={[styles.under, { backgroundColor: tint + "33", borderColor: tint + "88" }]} /> : null}
            <GestureDetector gesture={pan}>
              <Animated.View entering={reduced ? undefined : FadeIn.duration(180)} testID="rf-card" style={[styles.questionCard, { borderColor: locked ? timedOut ? colors.warning : choice === card.answer ? colors.success : colors.error : tint + "66" }, cardStyle]}>
                <CardFace card={card} choice={choice} locked={locked} timedOut={timedOut} formulaShown={formulaShown} tint={tint} onAnswer={onAnswer} />
              </Animated.View>
            </GestureDetector>
          </ScrollView>
          <RoundButtons locked={locked} canNext={choice !== null} last={i + 1 >= cards.length} onSkip={onSkip} onNext={onNext} />
          <T size={11} color={colors.muted} style={styles.hint}>Tap an option to lock it · swipe right for next · swipe left to skip</T>
        </View>
      ) : null}

      <Sheet visible={exit} onClose={() => setExit(false)} testID="rf-exit-sheet">
        <T w="heavy" size={19}>Leave this session?</T>
        <T testID="rf-exit-explanation" size={13} color={colors.muted}>{bot ? "Leaving now counts as a loss against your practice rival." : "Finish now to save your answers. Unanswered cards are recorded as skipped, not incorrect."}</T>
        <Button testID="rf-exit-finish" label="Finish & see summary" onPress={() => { setExit(false); void finish(); }} />
        <Button testID="rf-exit-discard" kind="secondary" label={bot ? "Leave (counts as a loss)" : "Leave without saving"}
          onPress={() => { if (bot && session) void rf(`/sessions/${session.id}/complete`, who, { method: "POST", body: { results: results.current, forfeit: true, ...rivalSeen() } }).catch(() => {}); back(); }} />
        <Button testID="rf-exit-stay" kind="ghost" label="Keep going" onPress={() => setExit(false)} />
      </Sheet>
      {flare ? <GemFlare key={`${i}-${flare}`} color={flare} onDone={() => setFlare(null)} /> : null}
      <CheerSquad open={stage === "cheer" && !exit} title={done?.rival?.verdict === "win" ? "VICTORY" : "What a run!"} onClose={closeCheer} />
      {stage === "level" && !exit && done?.reward ? <LevelUpOverlay level={done.reward.level_after ?? 1} onClose={closeLevel} /> : null}
    </ArenaBg>
  );
}

/** The card's face: prompt, diagram, formula, options and the verdict. Memoised, so a tick or a parent update that does
 *  not change the card leaves it alone (Q-163). */
const CardFace = React.memo(function CardFace({ card, choice, locked, timedOut, formulaShown, tint, onAnswer }: { card: PlayCard; choice: number | null; locked: boolean; timedOut: boolean; formulaShown: boolean; tint: string; onAnswer: (k: number) => void }) {
  const answer = onAnswer;
  return <>
    <View style={[styles.tick, { backgroundColor: tint }]} />
    <RapidText text={card.prompt} size={20} testID="rf-card-prompt" />
    <RapidDiagram diagram={card.diagram} testID="rf-card-diagram" />
    <RapidPicture picture={card.picture} sourceLabel={card.source_label} testID="rf-card-picture" />
    {formulaShown ? <View style={styles.formula}><RapidText text={card.formula} size={21} testID="rf-card-formula" /></View> : null}
    <View style={{ gap: space.sm }}>
      {card.options.map((o, k) => {
        const isAns = k === card.answer, mine = k === choice;
        const bg = locked && isAns ? colors.custom_successSoft : locked && mine ? colors.custom_errorSoft : colors.surfaceSecondary;
        const bd = locked && isAns ? colors.success : locked && mine ? colors.error : colors.border;
        return (
          <Press key={k} testID={"rf-option-" + k} disabled={locked} onPress={() => answer(k)} haptic={false} accessibilityLabel={`${o}${locked && isAns ? ", correct answer" : locked && mine ? ", your choice, incorrect" : ""}`}
            style={[styles.option, { borderColor: bd, backgroundColor: bg }]}>
            <T w="heavy" size={13} color={colors.muted}>{"ABCD"[k]}</T>
            <View style={styles.optionText}><RapidText text={o} size={16} testID={`rf-option-text-${k}`} /></View>
            {locked && isAns ? <Icon name="check-circle" size={20} color={colors.success} /> : locked && mine ? <Icon name="close-circle" size={20} color={colors.error} /> : null}
          </Press>
        );
      })}
    </View>
    {locked ? (
      <View testID="rf-feedback" accessibilityLiveRegion="polite" style={{ gap: 2 }}>
        <T testID={timedOut ? "rf-timed-out" : "rf-feedback-verdict"} w="heavy" size={15} color={timedOut ? colors.warning : choice === card.answer ? colors.success : colors.error}>{timedOut ? "⏱ Timed out" : choice === card.answer ? "✓ Correct" : "✗ Incorrect"}</T>
        {card.explain ? <RapidText text={card.explain} size={14} testID="rf-explain" /> : null}
      </View>
    ) : null}
  </>;
});

const RoundButtons = React.memo(function RoundButtons({ locked, canNext, last, onSkip, onNext }: { locked: boolean; canNext: boolean; last: boolean; onSkip: () => void; onNext: () => void }) {
  return <View style={styles.buttons}>
    <Button testID="rf-skip" kind="secondary" icon="skip-next-outline" label="Skip" disabled={locked} onPress={onSkip} style={styles.flex} />
    <Button testID="rf-next-button" icon="arrow-right" label={last ? "Finish" : "Next"} disabled={!canNext} onPress={onNext} style={styles.next} />
  </View>;
});

/** The progress segments, redrawn only when the card changes. */
const Segments = React.memo(function Segments({ ids, i, tint }: { ids: string; i: number; tint: string }) {
  return <View testID="rf-progress" style={styles.segs}>
    {ids.split(",").map((id, k) => <View key={id} style={[styles.seg, { backgroundColor: k < i ? tint : k === i ? colors.onSurfaceInverse : colors.custom_gameLine }]} />)}
  </View>;
});

const styles = StyleSheet.create({
  flex: { flex: 1 },
  center: { textAlign: "center" },
  row: { flexDirection: "row", gap: space.sm },
  top: { flexDirection: "row", alignItems: "center", paddingHorizontal: space.lg, gap: space.md, minHeight: 56 },
  exit: { width: 44, height: 44, borderRadius: 22, alignItems: "center", justifyContent: "center", backgroundColor: colors.surfaceSecondary, borderWidth: 1, borderColor: colors.border },
  counter: { flexDirection: "row", alignItems: "center", gap: space.sm },
  track: { height: 6, borderRadius: 3, marginHorizontal: space.lg, marginBottom: space.md, backgroundColor: colors.custom_gameLine, overflow: "hidden" },
  fill: { height: 6, borderRadius: 3 },
  segs: { flexDirection: "row", gap: 2, paddingHorizontal: space.lg, marginBottom: space.md },
  seg: { flex: 1, height: 4, borderRadius: 1 },
  pad: { padding: space.lg },
  play: { flex: 1, paddingHorizontal: space.lg },
  note: { marginBottom: space.sm },
  cardArea: { flexGrow: 1, justifyContent: "center", paddingVertical: space.sm },
  under: { position: "absolute", left: 14, right: 14, top: 30, bottom: 6, borderRadius: radius.lg, borderWidth: 1, transform: [{ scale: 0.95 }] },
  questionCard: { backgroundColor: colors.custom_reading, borderRadius: 26, padding: 20, gap: 18, borderWidth: 1, shadowColor: colors.custom_gameBg, shadowOpacity: 0.3, shadowRadius: 16, elevation: 4 },
  tick: { height: 4, width: 48, borderRadius: 2 },
  formula: { padding: 14, backgroundColor: colors.surface, borderRadius: 14 },
  option: { minHeight: 52, borderRadius: radius.md, borderWidth: 2, flexDirection: "row", alignItems: "center", paddingHorizontal: space.md, gap: space.sm },
  optionText: { flex: 1, paddingVertical: 12 },
  buttons: { flexDirection: "row", gap: space.sm, paddingVertical: space.md },
  next: { flex: 1.4 },
  hint: { textAlign: "center", paddingBottom: space.sm },
});
