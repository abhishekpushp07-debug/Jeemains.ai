import { useCallback, useEffect, useRef, useState } from "react";
import { AppState } from "react-native";
import { api, ApiError, post, put, uuid } from "@/src/api/client";
import { Draft, DraftMap, loadDrafts, saveDrafts } from "@/src/drafts";
import { loadAttempt, receivedAt, warmResult, prepareImages } from "@/src/api/paperOpening";
import { SHOWN, readyView } from "@/src/components/player/readyClock";
import { createRecorder, Recorder } from "@/src/analysis/timeCapture";
import { originalLook } from "@/src/assets/pieces";
import { newerSolution, SOLUTION_SAVE_REFUSALS } from "@/src/solution/state";

export type Attempt = any;
const mono = () => (globalThis.performance?.now ? globalThis.performance.now() : Date.now());

function postpone(s: { failures: number; after: number }, e?: any, left?: number | null) {
  s.failures = Math.min(6, s.failures + 1);
  // In the last minute a failed save is retried within ~1.5 s: a 30 s pause there would miss the deadline.
  const cap = left != null && left < 60 ? 1500 : 30000;
  s.after = Date.now() + Math.min(Math.max(e?.retryAfterMs || 0, Math.min(cap, 1000 * 2 ** s.failures)), left != null && left < 60 ? 2000 : Infinity) + Math.random() * (cap < 30000 ? 500 : 1500);
}
const transient = (e: any) => !(e instanceof ApiError) || e.status === 0 || e.status === 408 || e.status === 429 || e.status >= 500;
// What a student reads when an answer could not reach the website yet (it is kept on the phone and sent again).
const SAFE_OFFLINE = "No internet right now. Your answer is safe on this phone and is sent as soon as the line is back.";
const SAFE_BUSY = "The website is not answering right now. Your answer is safe on this phone. We are trying again.";
const saveTrouble = (e: any) => (e instanceof ApiError && e.status === 0 ? SAFE_OFFLINE : transient(e) ? SAFE_BUSY : e.message);
// Submit first sends what is still on the phone, trying a few more times (~10 s) before it asks the student to wait.
const SUBMIT_WAITS = [1500, 3000, 5000];
// The paper as the website reads it now: its end time is still ahead on the website's own clock. Anything unclear
// (no end time, no clock) is not "later", so the phone does what it always did.
const endsLater = (d: any) => Number.isFinite(d?.deadline) && Number.isFinite(d?.server_now) && d.deadline > d.server_now;

// Native port of the web useAttempt contract: acknowledged autosave, immutable request IDs,
// revision conflicts surfaced (never auto-bumped), monotonic server-anchored timer.
export function useAttempt(id: string, uid: string, onCompleted: () => void) {
  const [attempt, setAttempt] = useState<Attempt | null>(null);
  const [pending, setPending] = useState<DraftMap>({});
  const [inflight, setInflight] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [online, setOnline] = useState(true);
  const [seconds, setSeconds] = useState<number | null>(null);
  const [conflict, setConflict] = useState(false);
  const [, setBeat] = useState(0); // re-renders the get-ready countdown
  const data = useRef<Attempt | null>(null);
  const drafts = useRef<DraftMap>({});
  const running = useRef(false);
  const flight = useRef<Promise<void> | null>(null); // the save run on its way, if any
  const saveOffline = useRef(false); // the last save failed for network/busy reasons (not refused by the server)
  const loading = useRef(false);
  const retryState = useRef({ failures: 0, after: 0 });
  const anchor = useRef({ server: 0, mono: 0 });
  const debounce = useRef<any>(null);
  const conflictRef = useRef(false);
  const done = useRef(onCompleted);
  useEffect(() => { done.current = onCompleted; }, [onCompleted]);
  // Time capture (Analysis 2.0): how long each question stays on screen, answer changes and mark toggles, on the server's clock.
  const recorder = useRef<Recorder | null>(null);
  const shown = useRef<string | null>(null); // the question the student is looking at
  const making = useRef(false), alive = useRef(true);
  const visible = () => alive.current && AppState.currentState === "active";

  const syncClock = (server: number, at = mono()) => (anchor.current = { server: server * 1000, mono: at });
  const secondsLeft = () => data.current?.deadline ? (data.current.deadline * 1000 - (anchor.current.server + mono() - anchor.current.mono)) / 1000 : null;
  const relearn = useRef<() => void>(() => {});
  // The website's clock and end time from any of its answers (a save receipt, a visit, the light status, a refusal:
  // pack v7 §1). The website clock is the only clock; a value that is not a number is not used. An end time that moved
  // on a paper with Solution means a sheet opened or closed somewhere: the paper is read once more for its state.
  const takeClock = (from: any, learn = true) => {
    if (!from || !data.current) return;
    if (Number.isFinite(from.server_now)) anchor.current = { server: from.server_now * 1000, mono: mono() }; // = syncClock
    if (Number.isFinite(from.deadline) && from.deadline !== data.current.deadline) {
      data.current = { ...data.current, deadline: from.deadline };
      setAttempt(data.current);
      if (learn && data.current.solution?.offered === true) setTimeout(() => relearn.current(), 0);
    }
  };
  // A Solution reply (open, close: pack v7 §2.3, §2.4): its state block and its clock.
  const takeSolution = useCallback((reply: any) => {
    if (reply?.state && data.current) {
      data.current = { ...data.current, solution: newerSolution(data.current.solution, reply.state) };
      setAttempt(data.current);
    }
    takeClock(reply, false);
  }, []);
  const serverNow = useCallback(() => (anchor.current.server + mono() - anchor.current.mono) / 1000, []);
  const persist = useCallback(() => {
    setPending({ ...drafts.current });
    saveDrafts(uid, id, data.current?.title || "Attempt", drafts.current);
  }, [uid, id]);
  const net = (e: any) => setOnline(!(e instanceof ApiError && e.status === 0));

  const load = useCallback(async () => {
    if (loading.current || Date.now() < retryState.current.after) return;
    loading.current = true;
    try {
      const d = await loadAttempt(id);
      if (!d) throw new Error("Sign in to open this attempt.");
      if (data.current?.id === d.id) d.solution = newerSolution(data.current.solution, d.solution);
      syncClock(d.server_now, receivedAt(d));
      data.current = d;
      setAttempt(d);
      setOnline(true);
      // A reply without the Solution block (pack v7 §2.2, 5 Dec): its state is read once before the first question.
      if (d.status === "active" && !("solution" in d)) setTimeout(() => relearn.current(), 0);
      if (d.status === "active" && uid !== "anon" && !recorder.current && !making.current) {
        making.current = true;
        void createRecorder(uid, id, () => (anchor.current.server + mono() - anchor.current.mono) / 1000)
          .then(rec => { recorder.current = rec; if (visible()) rec.show(shown.current); })
          .finally(() => { making.current = false; });
      }
      const stored = await loadDrafts(uid, id);
      if (stored === "corrupt") {
        conflictRef.current = true;
        setConflict(true);
        setError("The local draft could not be read safely and was preserved. It has not been scored.");
        return;
      }
      for (const [qid, v] of Object.entries(stored)) if (d.answers?.[qid]?.request_id === v.request_id) delete stored[qid];
      drafts.current = stored;
      persist();
      setError("");
      retryState.current = { failures: 0, after: 0 };
      if (d.status === "completed") done.current();
    } catch (e: any) {
      net(e);
      postpone(retryState.current, e, secondsLeft());
      setError(e.message);
    } finally {
      loading.current = false;
    }
  }, [id, uid, persist]);

  const flush = useCallback(async () => {
    if (running.current || Date.now() < retryState.current.after || !data.current || conflictRef.current) return;
    running.current = true;
    let finished = () => {};
    flight.current = new Promise<void>(resolve => { finished = resolve; });
    try {
      for (const qid of Object.keys(drafts.current)) {
        const draft = drafts.current[qid];
        if (!draft) continue;
        const q = data.current.questions.find((x: any) => x.id === qid);
        if (q?.type === "integer" && draft.value.trim() && !/^[+−-]?[0-9]{1,20}$/.test(draft.value.trim())) {
          setError("Enter an exact integer. Decimals and letters are not accepted. Your draft has not been scored.");
          continue;
        }
        setInflight(qid);
        try {
          // Time events ride on the answer save: no extra request during the rush.
          const batch = recorder.current?.take();
          const res = await put(`/attempts/${id}/answers/${qid}`, batch ? { ...draft, timeline: batch } : draft);
          recorder.current?.ack(res.timeline_cursor);
          setOnline(true);
          saveOffline.current = false;
          retryState.current = { failures: 0, after: 0 };
          if (res.current_revision > res.accepted.revision) {
            conflictRef.current = true;
            setConflict(true);
            setError("Another device saved a newer answer. Review the server version before continuing.");
            break;
          }
          data.current.answers = { ...data.current.answers, [qid]: res.accepted };
          data.current.visited = [...new Set([...(data.current.visited || []), qid])];
          setAttempt({ ...data.current });
          takeClock(res); // the receipt carries the website's end time too (a Solution opened elsewhere moves it)
          // Only clear the draft if this ACK matches the exact pending command.
          if (drafts.current[qid]?.request_id === draft.request_id) delete drafts.current[qid];
          else if (drafts.current[qid]) drafts.current[qid].revision = res.accepted.revision + 1;
          persist();
          setError("");
        } catch (e: any) {
          net(e);
          takeClock(e?.info);
          // A Solution refusal (pack v7 §2.6) is not "another device changed this paper": the website's own sentence,
          // the screen stays, no conflict box, no reload.
          if (e instanceof ApiError && e.code && SOLUTION_SAVE_REFUSALS.has(e.code)) {
            saveOffline.current = false;
            if (e.code === "answer_locked") {
              // The solution was seen, so the website keeps the answer it had: the phone's change goes and the
              // website's answer shows (read once, quietly). A review mark changed with it is sent on its own.
              if (drafts.current[qid]?.request_id === draft.request_id) delete drafts.current[qid];
              const latest = originalLook(await api("/attempts/" + id).catch(() => null));
              if (latest?.status === "completed") { persist(); done.current(); return; }
              if (latest?.answers && data.current) {
                data.current = { ...data.current, answers: latest.answers, ...(latest.solution !== undefined ? { solution: newerSolution(data.current.solution, latest.solution) } : {}) };
                setAttempt(data.current);
                takeClock(latest, false);
                const kept = latest.answers[qid] || { value: "", marked: false, revision: 0 };
                if (!drafts.current[qid] && !!kept.marked !== !!draft.marked)
                  drafts.current[qid] = { value: kept.value ?? "", marked: !!draft.marked, revision: (kept.revision || 0) + 1, request_id: uuid() };
              }
              persist();
            } else postpone(retryState.current, e, secondsLeft()); // solution_open: the answer waits on the phone
            setError(e.message);
            break;
          }
          saveOffline.current = transient(e);
          postpone(retryState.current, e, secondsLeft());
          setError(saveTrouble(e));
          if (e.status === 409) {
            const left = secondsLeft();
            if (left != null && left <= 0) break; // time is up: the paper is sealed, the submit step takes over (no full re-download)
            const latest = originalLook(await api("/attempts/" + id).catch(() => null));
            if (!latest) break;
            if (latest.status === "completed") {
              done.current();
              return;
            }
            // The paper read again also brings the website's end time, which may have moved (owner, 2 Dec 2026): the
            // clock takes it, on the website's clock.
            if (Number.isFinite(latest.server_now)) syncClock(latest.server_now);
            if (latest.answers?.[qid]?.request_id === draft.request_id) {
              data.current = latest;
              setAttempt(latest);
              if (drafts.current[qid]?.request_id === draft.request_id) delete drafts.current[qid];
              else if (drafts.current[qid]) drafts.current[qid].revision = latest.answers[qid].revision + 1;
              persist();
            } else {
              if (Number.isFinite(latest.deadline) && latest.deadline !== data.current?.deadline) {
                data.current = { ...data.current, deadline: latest.deadline };
                setAttempt(data.current);
              }
              // Already over on the website's clock: no "another device" box; the submit step takes over, as at 00:00.
              if (endsLater(latest) || !Number.isFinite(latest.deadline)) {
                conflictRef.current = true;
                setConflict(true);
              }
            }
          }
          break;
        }
      }
    } finally {
      running.current = false;
      flight.current = null;
      finished();
      setInflight(null);
    }
  }, [id, persist]);

  // Before a submit: waits for a save run already on its way (it may have started before the last answers), then
  // sends whatever is still pending, ignoring the retry pause.
  const drain = useCallback(async () => {
    clearTimeout(debounce.current);
    if (flight.current) await flight.current;
    retryState.current.after = 0;
    await flush();
  }, [flush]);
  // Before a Solution opens (pack v7 §2.3: the answer saved before the press is the one that counts): every answer
  // still on the phone goes first, and only when the website has taken them all may it open.
  const prepareOpen = useCallback(async () => {
    await drain();
    return !conflictRef.current && !running.current && !Object.keys(drafts.current).length;
  }, [drain]);
  useEffect(() => {
    // Only the Solution state and the clock are read again (light), never the whole paper: answers on the phone stay as they are.
    relearn.current = () => {
      void api(`/attempts/${id}/solution`).then(r => {
        if (r?.status === "completed") { done.current(); return; }
        takeSolution({ state: r?.solution, deadline: r?.deadline, server_now: r?.server_now });
      }).catch(() => {});
    };
  }, [id, takeSolution]);

  useEffect(() => {
    let alive = true;
    Promise.resolve().then(() => { if (alive) void load(); });
    return () => { alive = false; };
  }, [load]);

  useEffect(() => {
    let stopped = false;
    let t: any;
    const recover = async () => {
      if (!data.current) await load();
      await flush();
      // A student who reads for long without answering: the time record goes up on its own before it grows too big.
      if ((recorder.current?.pending() || 0) >= 100) await recorder.current!.flush().catch(() => {});
    };
    const loop = () => {
      t = setTimeout(async () => {
        await recover();
        if (!stopped) loop();
      }, 5000 + Math.random() * 2000);
    };
    loop();
    const sub = AppState.addEventListener("change", (s) => {
      // App in the background, phone locked, another app on top: the question is not on screen, its clock stops.
      recorder.current?.show(s === "active" ? shown.current : null);
      if (s === "active") {
        retryState.current.after = 0;
        load().then(flush);
      }
    });
    return () => {
      stopped = true;
      clearTimeout(t);
      clearTimeout(debounce.current);
      sub.remove();
    };
  }, [flush, load]);

  // Every 5 s the open stretch notes it is still alive, so a killed app loses at most 5 s of it.
  useEffect(() => {
    alive.current = true;
    const beat = setInterval(() => recorder.current?.beat(), 5000);
    return () => { alive.current = false; clearInterval(beat); recorder.current?.show(null); };
  }, []);
  // null = no question is being read (a Solution sheet covers it): its clock stops.
  const watch = useCallback((qid: string | null) => {
    shown.current = qid;
    if (visible()) recorder.current?.show(qid);
  }, []);
  // The submit carries the last time events; a failed submit puts the question back on the clock. `auto` = the phone's
  // own 00:00 submit (the website refuses it while time remains), `manual` = the student's Submit (pack v7 §2.8).
  const sendSubmit = useCallback(async (how: "auto" | "manual") => {
    const rec = recorder.current;
    rec?.show(null);
    if ((rec?.pending() || 0) > 200) await rec!.flush().catch(() => {});
    const batch = rec?.take();
    let receipt: any;
    try { receipt = await post(`/attempts/${id}/submit`, { [how]: true, ...(batch ? { timeline: batch } : {}) }); }
    catch (e) { if (visible()) rec?.show(shown.current); throw e; }
    rec?.ack(receipt?.timeline_cursor);
    if (rec && !rec.pending()) rec.clear();
    return receipt;
  }, [id]);

  // Timer: deadline − anchored server time (monotonic), never the device wall clock.
  // At 00:00 the paper is sealed. Each phone waits a random 0-10 s (a crowd must not reach the server in the same
  // second), then reads the paper once more, and the website's clock decides (owner, 2 Dec 2026: the website may move
  // the end time). Still time there: no submit, the clock runs to the website's end time and the paper opens again.
  // Not read (offline, busy): no submit, tried again later, the answers stay on the phone. Over there: it sends its
  // pending answers (also again before each retry: answers that failed offline get another go), then submits. Answers
  // still unsent because of the network hold the submit back for up to 3 retries (~40 s), then it goes anyway. Busy or
  // offline: retried with growing, spread pauses that honour Retry-After. One read per try, never a full paper
  // re-download every 5 s. A new end time reaching the phone by any road ends a try on its way at once.
  useEffect(() => {
    if (!attempt?.deadline) return;
    const mine = attempt.deadline;
    let sealing = false, stopped = false, timer: any;
    const over = () => stopped || data.current?.deadline !== mine;
    const seal = async (round: number) => {
      if (over()) return;
      try {
        // The light clock read first (pack v7 §2.8: status, end time, website clock). A website that refuses it outright
        // is read the old way (the whole paper); refused outright again (not offline, not busy): nothing clear to go
        // by, so the phone does what it always did.
        const latest = await api(`/attempts/${id}/status`).catch(e => {
          if (transient(e)) throw e;
          return api("/attempts/" + id).catch(e2 => { if (transient(e2)) throw e2; return null; });
        });
        if (over()) return;
        if (latest?.status === "completed") { await saveDrafts(uid, id, "", {}); if (!stopped) done.current(); return; }
        if (endsLater(latest)) {
          syncClock(latest.server_now);
          if (latest.deadline !== mine) { data.current = { ...data.current, deadline: latest.deadline }; setAttempt(data.current); }
          else sealing = false;
          return;
        }
        await drain();
        if (over()) return;
        if (round < 3 && saveOffline.current && Object.keys(drafts.current).length)
          throw new ApiError("Kuch answers abhi save nahi hue. Internet check karo, hum dobara bhej rahe hain.", 0);
        await sendSubmit("auto");
        void warmResult(id).catch(() => {});
        await saveDrafts(uid, id, "", {});
        if (!stopped) done.current();
      } catch (e: any) {
        net(e);
        if (stopped) return;
        if (e instanceof ApiError && e.code === "not_yet_ended") {
          // Still time on the website (a Solution opened elsewhere moved the end): no submit, the clock goes to the
          // website's end time and the paper continues. Without its numbers it is simply tried again later.
          if (Number.isFinite(e.info?.server_now)) {
            takeClock(e.info);
            if (!over()) sealing = false;
            return;
          }
        } else if (!transient(e)) {
          // Refused (for example already sealed by the server): one look tells whether the paper is completed.
          const latest = await api("/attempts/" + id).catch(() => null);
          if (latest?.status === "completed") { await saveDrafts(uid, id, "", {}); if (!stopped) done.current(); }
          else setError(e.message);
          return;
        }
        const wait = Math.max(e?.retryAfterMs || 0, Math.min(30000, 5000 * 2 ** round)) + Math.random() * 5000;
        timer = setTimeout(() => seal(round + 1), wait);
      }
    };
    const tick = () => {
      const serverNow = anchor.current.server + mono() - anchor.current.mono;
      const left = Math.max(0, Math.ceil((attempt.deadline * 1000 - serverNow) / 1000));
      setSeconds(left);
      if (left === 0 && !sealing) { sealing = true; timer = setTimeout(() => seal(0), Math.random() * 10000); }
    };
    tick();
    const iv = setInterval(tick, 1000);
    return () => { stopped = true; clearInterval(iv); clearTimeout(timer); };
  }, [attempt?.deadline, id, uid, drain, sendSubmit]);

  const edit = (qid: string, change: Partial<Draft>) => {
    if (seconds === 0 || conflictRef.current || !data.current) return;
    const old: any = drafts.current[qid] || data.current.answers?.[qid] || { value: "", marked: false };
    const next: Draft = {
      value: old.value ?? "",
      marked: !!old.marked,
      ...(typeof old.confidence === "number" ? { confidence: old.confidence } : {}),
      ...change,
      revision: (data.current.answers?.[qid]?.revision || 0) + 1,
      request_id: uuid(),
    };
    drafts.current[qid] = next;
    // Only real changes are recorded (saving confidence with the same answer is not an answer change).
    if ("value" in change && (change.value ?? "") !== (old.value ?? "")) recorder.current?.answer(qid, change.value ?? "");
    if ("marked" in change && !!change.marked !== !!old.marked) recorder.current?.mark(qid, !!change.marked);
    persist();
    clearTimeout(debounce.current);
    debounce.current = setTimeout(flush, 350);
  };

  const visit = useCallback(async (qid: string) => {
    const d = data.current;
    if (!d || d.status !== "active" || d.visited?.includes(qid)) return;
    try {
      const r = await post(`/attempts/${id}/visit`, { question_id: qid });
      takeClock(r);
      if (Array.isArray(r?.visited) && data.current) {
        data.current.visited = r.visited;
        setAttempt({ ...data.current });
      }
    } catch (e: any) {
      takeClock(e?.info);
      if (e.status === 409) load();
    }
  }, [id, load]);

  const discard = () => {
    drafts.current = {};
    persist();
    conflictRef.current = false;
    setConflict(false);
    setError("");
    retryState.current.after = 0;
    load();
  };

  const settle = async () => {
    for (let round = 0; ; round++) {
      await drain();
      if (!running.current && !Object.keys(drafts.current).length) return;
      if (conflictRef.current || round >= SUBMIT_WAITS.length) break;
      await new Promise(resolve => setTimeout(resolve, SUBMIT_WAITS[round]));
    }
    throw new Error("Some answers are still on this phone and not on the website yet. They are safe. Submit again in a moment — it goes through as soon as they are sent.");
  };

  const submit = async () => {
    setError("");
    await settle();
    const receipt = await sendSubmit("manual");
    // Grading/embargo rules stay authoritative. Warm only a released result.
    void warmResult(id).catch(() => {});
    await saveDrafts(uid, id, "", {});
    return receipt;
  };

  const enterBonus = async () => {
    setError("");
    await settle();
    const r = await post(`/attempts/${id}/bonus`, {});
    data.current = { ...data.current, bonus_unlocked_at: r.bonus_unlocked_at };
    prepareImages(data.current);
    setAttempt(data.current);
  };

  // Get-ready minute (website contract): the paper was started with get_ready, the clock begins at ready_until or
  // when the student presses Begin now. Read on the server's clock, like the deadline.
  const ready = attempt?.status === "active" && Number(attempt?.ready_until) > 0
    ? Math.max(0, Math.ceil((attempt.ready_until * 1000 - (anchor.current.server + mono() - anchor.current.mono)) / 1000)) : 0;
  const gettingReady = ready > 0;
  // On the screen (owner, 5 Dec 2026): 30 seconds that last 45, then the paper begins by itself (readyClock.ts).
  const view = gettingReady ? readyView(Number(attempt.ready_until), Number(attempt.started_at) || 0, serverNow()) : null;
  useEffect(() => {
    if (!gettingReady) return;
    const timer = setInterval(() => setBeat(b => b + 1), 250);
    return () => clearInterval(timer);
  }, [gettingReady, attempt?.ready_until]);
  const begin = useCallback(async () => {
    const r = await post(`/attempts/${id}/begin`, {});
    if (!data.current) return;
    if (r?.server_now) syncClock(r.server_now);
    data.current = { ...data.current, ready_until: r?.ready_until ?? null, deadline: r?.deadline ?? data.current.deadline };
    setAttempt(data.current);
  }, [id]);
  // The wait has run out on the screen: the app begins the paper. No line: tried again every 3 s; the website's own
  // window opens it anyway (the same Begin as the button, so a press at the same moment does no harm).
  const due = !!view?.due;
  const [beginTry, setBeginTry] = useState(0);
  useEffect(() => {
    if (!due) return;
    let alive = true, again: ReturnType<typeof setTimeout> | undefined;
    begin().catch(() => { if (alive) again = setTimeout(() => setBeginTry(n => n + 1), 3000); });
    return () => { alive = false; if (again) clearTimeout(again); };
  }, [due, beginTry, begin]);

  return { attempt, pending, inflight, error, setError, online, seconds, ready, readyShown: view?.shown ?? 0, readyTotal: view?.total ?? SHOWN, begin, conflict, load, edit, visit, watch, discard, submit, enterBonus,
    takeClock, takeSolution, serverNow, prepareOpen };
}
