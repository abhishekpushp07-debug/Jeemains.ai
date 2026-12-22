// Phase 96b (REQ-9603/9604/9606): the player's own board in a duel: the normal Match board (GameBoard, HudV5, status
// line) on the duel's server RoundConfig through useMatchGame's duel mode. Memoised with stable props, so the opponent's
// live updates (the parent's state) never re-render it. It sends display progress on a 500 ms leading+trailing throttle
// (a merge / score change goes at once if 500 ms have passed, else at the 500 ms mark with the latest state; never over
// the server's 2/s; a 429 is dropped and the next send carries the state), a verified-prefix checkpoint every 5 s (and
// right after a reload's rebuild), keeps the local log for a reload, and posts the full log at the round's end.
import { memo, useCallback, useEffect, useMemo, useRef } from "react";
import { Platform, StyleSheet, View, useWindowDimensions } from "react-native";

import { DEV_ROUTES } from "@/app/design-lab";

import { DUEL_WS } from "@/src/match/api/duels";
import type { Dir, Round, RoundConfig, RoundLog } from "@/src/match/engine";
import { clearDuel, DuelError, duels, saveDuel } from "@/src/match/state/duels";
import type { Who } from "@/src/match/state/api";
import type { GroupKind } from "@/src/match/api/group";
import { group } from "@/src/match/state/group";
import { ColourBook } from "@/src/match/ui/colours";
import { GameBoard } from "@/src/match/ui/game/GameBoard";
import { StatusLine } from "@/src/match/ui/game/Hud5";
import { HudV5 } from "@/src/match/ui/game/HudV5";
import { type DuelMode, useMatchGame } from "@/src/match/ui/game/useMatchGame";
import { useWorld } from "@/src/match/ui/World";
import { TILE } from "@/src/match/tilefit";
import { useMotion } from "@/src/motion/MotionProvider";
import { RUBY } from "@/src/match/ui/palette";

const GAP = 150; // the solo screen's swipe pacing (1 queued ahead)
const snap = (r: Round) => ({ score: r.score, tiles_left: r.session.board.filter((t) => t && t.kind !== "ice").length, lives: r.session.lives, moves: r.session.moves, elapsed_ms: r.elapsedMs });

type Props = { id: string; kind?: "duel" | GroupKind; who: Who; config: RoundConfig; chapters: string[]; endsAt: string | null; restore: RoundLog | null; hold: boolean; setScroll: (b: boolean) => void; onDone: (log: RoundLog) => void };

export const DuelBoard = memo(function DuelBoard({ id, kind = "duel", who, config, chapters, endsAt, restore, hold, setScroll, onDone }: Props) {
  const { width } = useWindowDimensions();
  const { reduceMotion } = useMotion();
  const w = useWorld();
  const whoRef = useRef(who); whoRef.current = who;
  const api = useMemo(() => (kind === "duel" ? duels : group(kind)), [kind]); // phase 97: a room / gang war seat posts to its own routes
  const sent = useRef({ progress: 0, checkpoint: 0, dirty: false, retried: false, shown: "", moves: -1, timer: null as ReturnType<typeof setTimeout> | null, last: null as null | { log: RoundLog; r: Round } });
  const post = useCallback(() => { // display progress: never decides anything
    const x = sent.current, l = x.last; if (!l) return;
    x.progress = Date.now(); x.dirty = false;
    const body = snap(l.r); x.moves = body.moves;
    void api.progress(whoRef.current, id, body)
      .then(() => { sent.current.retried = false; })
      .catch((e) => { const x = sent.current; if (e instanceof DuelError && e.status === 429 && !x.retried) { x.retried = true; again.current(); } }); // one re-arm per 429 run, so a second writer on this seat can never start a 429 loop // display only: a 429 (too_fast) drops this one and the next send (at the 500 ms mark) carries the latest state; a blip just drops it
  }, [id, api]);
  const again = useRef(() => {});
  const throttle = useCallback(() => { // 500 ms leading + trailing (+30 ms so network jitter never lands two inside the server's 0.5 s): under 2 per second
    const x = sent.current; x.dirty = true;
    if (x.timer) return; // the trailing send at the 500 ms mark takes the latest state
    const wait = x.progress + DUEL_WS.progressMinMs - Date.now();
    if (wait <= 0) post();
    else x.timer = setTimeout(() => { x.timer = null; if (x.dirty) post(); }, wait);
  }, [post]);
  again.current = throttle;
  const mode: DuelMode = useMemo(() => ({
    config, chapters, restore,
    onEntry: (log, r, merged) => {
      const x = sent.current; x.last = { log, r };
      void saveDuel({ duel_id: id, ends_at: endsAt, log });
      const now = Date.now(), p = snap(r), shown = `${p.score}|${p.tiles_left}|${p.lives}`, moved = shown !== x.shown; x.shown = shown;
      if (merged || moved || x.progress === 0) throttle(); // a merge / score change (anything the rival's strip shows): now, or at the 500 ms mark
      else if (p.moves !== x.moves && now - x.progress >= DUEL_WS.progressSlowMs) throttle(); // only the move count changed: about 1/s (an idle beat, time only, sends nothing)
      if (now - x.checkpoint >= DUEL_WS.checkpointEveryMs || (x.checkpoint === 0 && log.moves.length > 0)) { x.checkpoint = now; void api.checkpoint(whoRef.current, id, log).catch(() => {}); }
    },
    onEnd: (log, r) => {
      sent.current.last = { log, r };
      throttle(); // the final state, still within 2/s (the result itself goes with /finish)
      onDone(log);
      void clearDuel();
    },
  }), [config, chapters, restore, id, endsAt, throttle, onDone, api]);
  const m = useMatchGame(chapters, config.level, hold, false, mode);
  const book = useRef(new ColourBook()).current;
  const col = useMemo(() => (m.s ? book.update(m.s) : null), [m.s, book]);
  const boardW = Math.min(width - 2 * TILE.margin, 520);
  const byId = useMemo(() => m.game.current?.byId ?? new Map(), [m.s]); // eslint-disable-line react-hooks/exhaustive-deps
  const swipeRef = useRef(m.swipe); swipeRef.current = m.swipe;
  const lastAt = useRef(0), pend = useRef<Dir | null>(null), timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const onSwipe = useCallback((d: Dir) => {
    if (hold) return;
    const now = performance.now(), wait = lastAt.current + GAP - now;
    if (wait <= 0 && !timer.current) { lastAt.current = now; swipeRef.current(d); return; }
    pend.current = d;
    if (!timer.current) timer.current = setTimeout(() => { timer.current = null; const x = pend.current; pend.current = null; if (x) { lastAt.current = performance.now(); swipeRef.current(x); } }, Math.max(0, wait));
  }, [hold]);
  const holdRef = useRef(hold); holdRef.current = hold;
  useEffect(() => { if (!__DEV__) return; if (DEV_ROUTES && Platform.OS === "web") (globalThis as { __matchAuto?: (n: number) => void }).__matchAuto = (n: number) => { if (!holdRef.current) m.auto(n); }; }, [m.auto]); // eslint-disable-line react-hooks/exhaustive-deps -- dev tests only (stripped from production)
  const skin = useMemo(() => ({ rim: w.boardRim, glow: w.boardGlow, shade: w.cellShade, light: w.cellLight }), [w]);
  const anchors = useMemo(() => (m.s?.board ?? []).filter((t) => t?.kind === "anchor").map((t) => `${byId.get(t!.set)?.anchor.text ?? ""}: ${t!.absorbed?.length ?? 0} of ${m.s?.facts[t!.set]?.length ?? 0}`).join(", "), [m.s, byId]);
  if (!m.s || !col) return null;
  return (
    <View testID="match-duel-board" style={styles.play}>
      <HudV5 s={m.s} r={m.round} width={width} reduce={reduceMotion} anchors={anchors} onHint={() => void m.hint()} onUndo={() => void m.undo()} onHelp={() => {}} />
      <View style={[styles.boardCard, { width: boardW }]}>
        <GameBoard s={m.s} fx={m.fx} col={col} byId={byId} w={boardW} reduce={reduceMotion} dark={false} tint={RUBY} deep="#7A0A20" onSwipe={onSwipe} setScroll={setScroll} onHold={() => {}}
          surface={w.board} cell={w.cell} hint={m.round.hint} skin={skin} />
      </View>
      <StatusLine st={m.round.status} level={m.s.level} reduce={reduceMotion} />
    </View>
  );
});

const styles = StyleSheet.create({
  play: { gap: 10 },
  boardCard: { alignSelf: "center" },
});
