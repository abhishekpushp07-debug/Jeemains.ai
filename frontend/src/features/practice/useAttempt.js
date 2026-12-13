import { useCallback, useEffect, useRef, useState } from "react";
import { useLiveStatus, LIVE_DAY } from '../../lib/liveStatus';
import { useNavigate, useLocation } from "react-router-dom";
import { api, post, put } from "../../lib/api";
import {takeStartedAttempt} from '../../lib/privateResources';
import { PACK_HEADERS, withPack } from '../../lib/pack';
import { createRecorder } from '../../lib/timeCapture';
import { markMissionDue } from '../../components/mission/gate';
import SITE from '../../exam-site.json';
import { queueGet, queuePutSoon, queueDel } from '../../lib/answerQueue';
// Phase 94 (NeetLive only): changed answers go as one batch (≤ 1.5 s window, or at once on question change / page hide / submit / last seconds).
const BATCH = SITE.batch_save === true;
const BATCH_HEADERS = { 'X-NL-Batch': '1' };
const WINDOW_MS = 1500;
const postpone = (state, error) => {
  state.current.failures = Math.min(6, state.current.failures + 1);
  state.current.after = Date.now() + Math.max(error?.retryAfterMs || 0, Math.min(30000, 1000 * 2 ** state.current.failures) + Math.random() * 1500);
};
export function useAttempt(id, user) {
  const navigate = useNavigate();
  const location = useLocation();
  const navigationState = useRef(location.state);
  const [attempt, setAttempt] = useState(null);
  const [pending, setPending] = useState({});
  const [error, setError] = useState("");
  const [deadlineError, setDeadlineError] = useState("");
  const [saving, setSaving] = useState(false);
  const [online, setOnline] = useState(navigator.onLine);
  const [seconds, setSeconds] = useState(null);
  const [, setReadyTick] = useState(0);
  const [conflict, setConflict] = useState(false);
  const data = useRef(null),
    drafts = useRef({}),
    running = useRef(false),
    loading = useRef(false),
    loadController = useRef(null),
    retryState = useRef({ failures: 0, after: 0 }),
    deadlineRetry = useRef({ failures: 0, after: 0 }),
    anchor = useRef({ server: 0, mono: 0 }),
    timer = useRef(null),
    conflictRef = useRef(false),
    batchOff = useRef(!BATCH),   // the one-answer save, as before: sites without batch_save, or after the server asked for it
    sentRev = useRef({});        // the highest revision sent per question (an unacknowledged batch may already be saved)
  const recorder = useRef(null), shown = useRef(null);
  const storage = `tejas-draft-${user.id}-${id}`;
  const confidenceStorage = `tejas-confidence-${user.id}-${id}`;
  const [confidencePreferences,setConfidencePreferences]=useState({});
  useEffect(()=>{
    try { const value=JSON.parse(localStorage.getItem(confidenceStorage)||'{}');setConfidencePreferences(value&&typeof value==='object'&&!Array.isArray(value)?value:{}); }
    catch { setConfidencePreferences({}); }
  },[confidenceStorage]);
  const chooseConfidence=(qid,value)=>{
    if(data.current?.confidence_observations?.[qid] || String(drafts.current[qid]?.value||data.current?.answers?.[qid]?.value||'').trim())return;
    const next={...confidencePreferences,[qid]:value};setConfidencePreferences(next);
    try{localStorage.setItem(confidenceStorage,JSON.stringify(next));}catch{setError('Optional confidence could not be stored on this device. Answer saving is unchanged.');}
  };
  const syncClock = (server) => {
    anchor.current = { server: server * 1000, mono: performance.now() };
  };
  const persist = useCallback(() => {
    setPending({ ...drafts.current });
    try {
      const encoded = JSON.stringify(drafts.current);
      if (localStorage.getItem(storage) !== encoded) {
        localStorage.setItem(storage, encoded);
        localStorage.setItem(storage.replace('tejas-draft-', 'tejas-draft-meta-'), JSON.stringify({title:data.current?.title,updated_at:Date.now(),attempt_id:id}));
      }
      if (BATCH) queuePutSoon(storage, encoded);
    } catch {
      if (BATCH) queuePutSoon(storage, JSON.stringify(drafts.current));
      setError(
        "Browser storage is unavailable. Pending drafts cannot survive a refresh; stay connected.",
      );
    }
  }, [storage, id]);
  const openResult = useCallback(
    () => {
      recorder.current?.show(null);
      navigate(
        "/results/" +
          id +
          (Object.keys(drafts.current).length ? "?late=true" : ""),
        { replace: true, state: navigationState.current },
      );
    },
    [id, navigate],
  );
  const load = useCallback(async () => {
    if (loading.current || Date.now() < retryState.current.after) return;
    loading.current = true;
    const controller = new AbortController();
    loadController.current = controller;
    try {
      const d = await withPack(takeStartedAttempt(user.id,id) || await api('/attempts/' + id, {signal:controller.signal, headers: PACK_HEADERS}));
      if (controller.signal.aborted) return;
      syncClock(d.server_now);
      data.current = d;
      setAttempt(d);
      if (!d.solution && d.status === "active")   // a start reply without the Solution block: read it now, not only after a reload
        api("/attempts/" + id + "/solution").then((s) => {
          if (!s?.solution) return;
          data.current = { ...data.current, solution: s.solution, ...(typeof s.deadline === "number" ? { deadline: s.deadline } : {}) };
          setAttempt(data.current);
        }).catch(() => {});
      if (d.status === "active" && !recorder.current)
        recorder.current = createRecorder(user.id, id, () => (anchor.current.server + performance.now() - anchor.current.mono) / 1000);
      let stored = {};
      try {
        let raw = localStorage.getItem(storage);
        if (raw == null && BATCH) raw = await queueGet(storage);   // the IndexedDB copy, when localStorage lost it
        stored = JSON.parse(raw || "{}");
        if (!stored || typeof stored !== 'object' || Array.isArray(stored) || Object.values(stored).some(v=>!v || typeof v.value !== 'string' || typeof v.request_id !== 'string' || !Number.isInteger(v.revision))) throw new Error('Invalid draft');
      } catch {
        conflictRef.current = true; setConflict(true);
        setError('The local draft could not be read safely and has been preserved. Open Saved drafts from your account menu to inspect or explicitly discard it; it has not been scored.');
        return;
      }
      for (const [qid, v] of Object.entries(stored)) {
        if (d.answers[qid]?.request_id === v.request_id) delete stored[qid];
      }
      drafts.current = stored;
      persist();
      setError("");
      retryState.current = { failures: 0, after: 0 };
      if (d.status === "completed") openResult();
    } catch (e) {
      if (controller.signal.aborted) return;
      postpone(retryState, e);
      setError(e.message);
    } finally {
      if (loadController.current === controller) loading.current = false;
    }
  }, [id, user.id, storage, persist, openResult]);
  useEffect(() => {
    if(data.current?.id!==id)load();
    return () => { loadController.current?.abort(); loading.current = false; };
  }, [load, id]);
  const flushBatch = useCallback(async (opts = {}) => {
    const sent = [];
    for (const [qid, draft] of Object.entries(drafts.current)) {
      if (!draft) continue;
      const q = data.current.questions.find((q) => q.id === qid);
      if (q?.type === "integer" && draft.value.trim() && !/^[+−-]?[0-9]{1,20}$/.test(draft.value.trim())) {
        setError("Enter an exact integer. Decimal values such as 3.0 and pasted letters are not accepted. Your draft has not been scored.");
        continue;
      }
      sent.push({ question_id: qid, ...draft });
      sentRev.current[qid] = Math.max(sentRev.current[qid] || 0, draft.revision);
    }
    if (!sent.length) return true;
    try {
      const batch = recorder.current?.take();
      const res = await post(`/attempts/${id}/answers/batch`, { batch_id: crypto.randomUUID(), answers: sent, ...(batch ? { timeline: batch } : {}) },
        { headers: BATCH_HEADERS, ...(opts.keepalive ? { keepalive: true } : {}) });
      recorder.current?.ack(res.timeline_cursor);
      retryState.current = { failures: 0, after: 0 };
      let newer = false;
      for (const x of sent) {
        const qid = x.question_id, got = res.answers[qid];
        if (!got) continue;
        if (got.request_id !== x.request_id) {   // the server holds another device's newer answer: the existing conflict view
          if (drafts.current[qid]?.request_id === x.request_id) newer = true;
          continue;
        }
        data.current.answers[qid] = got;
        const normalized = got.normalized_value;
        const observation = data.current.confidence_observations?.[qid];
        if (!observation && normalized) {
          data.current.confidence_observations = {...data.current.confidence_observations, [qid]: {probability: got.confidence ?? null, response: normalized}};
        } else if (observation?.probability != null && observation.response !== normalized) {
          data.current.confidence_changed_questions = [...new Set([...(data.current.confidence_changed_questions || []), qid])];
        }
        data.current.visited = [...new Set([...(data.current.visited || []), qid])];
        if (drafts.current[qid]?.request_id === x.request_id) delete drafts.current[qid];
        else if (drafts.current[qid]) drafts.current[qid].revision = Math.max(drafts.current[qid].revision, got.revision + 1);
      }
      setAttempt({ ...data.current, answers: { ...data.current.answers } });
      syncClock(res.server_now);
      persist();
      if (newer) {
        conflictRef.current = true;
        setConflict(true);
        setError('Another tab or device changed this answer. Reload the saved response before editing.');
      } else setError("");
      return true;
    } catch (e) {
      if (!e.status || e.status === 429 || e.status === 503 || e.retryAfterMs) {   // busy or offline: later, after Retry-After with jitter; nothing is dropped
        postpone(retryState, e);
        setError(e.message);
        return true;
      }
      // anything else: the one-answer save decides, with its own rules and words (revisions back on the server's count)
      batchOff.current = true;
      for (const [qid, d] of Object.entries(drafts.current)) if (d) d.revision = (data.current.answers[qid]?.revision || 0) + 1;
      persist();
      return false;
    }
  }, [id, persist]);
  const flush = useCallback(async (opts = {}) => {
    if (!batchOff.current) {
      if (running.current || (!opts.force && Date.now() < retryState.current.after) || !navigator.onLine || !data.current || conflictRef.current) return;
      running.current = true;
      setSaving(true);
      let done;
      try { done = await flushBatch(opts); } finally { running.current = false; setSaving(false); }
      if (done) return;
    }
    if (
      running.current ||
      Date.now() < retryState.current.after ||
      !navigator.onLine ||
      !data.current ||
      conflictRef.current
    )
      return;
    running.current = true;
    setSaving(true);
    try {
      for (const qid of Object.keys(drafts.current)) {
        const draft = drafts.current[qid];
        if (!draft) continue;
        const q = data.current.questions.find((q) => q.id === qid);
        if (
          q?.type === "integer" &&
          draft.value.trim() &&
          !/^[+−-]?[0-9]{1,20}$/.test(draft.value.trim())
        ) {
          setError(
            "Enter an exact integer. Decimal values such as 3.0 and pasted letters are not accepted. Your draft has not been scored.",
          );
          continue;
        }
        try {
          const batch = recorder.current?.take();
          const res = await put(`/attempts/${id}/answers/${qid}`, batch ? { ...draft, timeline: batch } : draft);
          recorder.current?.ack(res.timeline_cursor);
          retryState.current = { failures: 0, after: 0 };
          if (res.current_revision > res.accepted.revision) {
            conflictRef.current = true;
            setConflict(true);
            setError('This retry was already saved, but another device has a newer answer. Review the server version before continuing.');
            break;
          }
          data.current.answers[qid] = res.accepted;
          const normalized = res.accepted.normalized_value;
          const observation = data.current.confidence_observations?.[qid];
          if (!observation && normalized) {
            data.current.confidence_observations = {...data.current.confidence_observations, [qid]: {probability: res.accepted.confidence ?? null, response: normalized}};
          } else if (observation?.probability != null && observation.response !== normalized) {
            data.current.confidence_changed_questions = [...new Set([...(data.current.confidence_changed_questions || []), qid])];
          }
          data.current.visited = [
            ...new Set([...(data.current.visited || []), qid]),
          ];
          setAttempt({ ...data.current, answers: { ...data.current.answers } });
          syncClock(res.server_now);
          if (drafts.current[qid]?.request_id === draft.request_id)
            delete drafts.current[qid];
          else if (drafts.current[qid])
            drafts.current[qid].revision = res.accepted.revision + 1;
          persist();
          setError("");
        } catch (e) {
          postpone(retryState, e);
          setError(e.message);
          if (e.status === 409) {
            const latest = await api("/attempts/" + id).catch(() => null);
            if (!latest) break;
            if (latest.status === "completed") {
              openResult();
              return;
            }
            if (latest.answers[qid]?.request_id === draft.request_id) {
              data.current = latest;
              setAttempt(latest);
              if (drafts.current[qid]?.request_id === draft.request_id)
                delete drafts.current[qid];
              else if (drafts.current[qid])
                drafts.current[qid].revision = latest.answers[qid].revision + 1;
              persist();
            } else {
              conflictRef.current = true;
              setConflict(true);
            }
          }
          break;
        }
      }
    } finally {
      running.current = false;
      setSaving(false);
    }
  }, [id, persist, openResult, flushBatch]);
  const flushRef = useRef(null);
  flushRef.current = flush;
  useEffect(() => {
    const recover = async () => {
      if (!navigator.onLine) return;
      if (!data.current) await load();
      await flush();
      if (recorder.current?.pending() >= 100) recorder.current.flush().catch(() => {});
    };
    const on = () => {
      setOnline(true);
      recover();
    };
    const off = () => setOnline(false);
    window.addEventListener("online", on);
    window.addEventListener("offline", off);
    let stopped = false;
    let retry;
    const schedule = () => {
      retry = setTimeout(async () => {
        await recover();
        if (!stopped) schedule();
      }, 5000 + Math.random() * 2000);
    };
    schedule();
    return () => {
      stopped = true;
      window.removeEventListener("online", on);
      window.removeEventListener("offline", off);
      clearTimeout(retry);
      clearTimeout(timer.current);
    };
  }, [flush, load]);
  // Phase 98 (NeetLive live_day): the owner extended the day → take the server's later deadline in place (never an earlier one).
  const later = useCallback(latest => {
    if (!LIVE_DAY || latest?.status !== "active" || !data.current || !(latest.deadline > (data.current.deadline || 0) + 0.5)) return;
    data.current = { ...data.current, deadline: latest.deadline };
    setAttempt(data.current);
  }, []);
  const deadlineV = useLiveStatus().deadline_v;
  const seenV = useRef(0);
  useEffect(() => {
    if (!LIVE_DAY || !deadlineV || deadlineV === seenV.current || !data.current?.deadline || data.current.status !== "active") return;
    seenV.current = deadlineV;
    api("/attempts/" + id + "/status").then(latest => { syncClock(latest.server_now); later(latest); }).catch(() => {});
  }, [deadlineV, id, later]);
  useEffect(() => {
    if (!attempt?.deadline) return;
    let checking = false;
    const confirmDeadline = async () => {
      if (checking || !navigator.onLine || Date.now() < deadlineRetry.current.after) return;
      checking = true;
      deadlineRetry.current.after = Date.now() + 5000 + Math.random() * 1500;
      try {
        const latest = await api("/attempts/" + id + "/status");
        deadlineRetry.current.failures = 0;
        setDeadlineError("");
        syncClock(latest.server_now);
        if (latest.status === "completed") openResult();
        else later(latest);   // Phase 98: an extended day → the timer moves on in place, nothing is submitted
      } catch (e) {
        postpone(deadlineRetry, e);
        setDeadlineError(e.message);
      } finally {
        checking = false;
      }
    };
    const tick = () => {
      const serverNow =
        anchor.current.server + performance.now() - anchor.current.mono;
      const left = Math.max(
        0,
        Math.ceil((attempt.deadline * 1000 - serverNow) / 1000),
      );
      setSeconds(left);
      if (!batchOff.current && left > 0 && left <= 5 && Object.keys(drafts.current).length) flush({ force: true });   // O: the queue goes before time ends
      if (left === 0) confirmDeadline();
    };
    tick();
    const interval = setInterval(tick, 1000);
    const visible = () => {
      if (document.visibilityState === "visible") confirmDeadline();
    };
    document.addEventListener("visibilitychange", visible);
    return () => {
      clearInterval(interval);
      document.removeEventListener("visibilitychange", visible);
    };
  }, [attempt?.deadline, id, openResult, flush, later]);
  const readyLeft = () => attempt?.ready_until && attempt.status === "active"
    ? Math.max(0, Math.ceil((attempt.ready_until * 1000 - (anchor.current.server + performance.now() - anchor.current.mono)) / 1000))
    : 0;
  const ready = readyLeft();
  useEffect(() => {
    if (!attempt?.ready_until || attempt.status !== "active") return;
    const interval = setInterval(() => {
      setReadyTick(v => v + 1);
      if (Math.ceil((attempt.ready_until * 1000 - (anchor.current.server + performance.now() - anchor.current.mono)) / 1000) <= 0) clearInterval(interval);
    }, 250);
    return () => clearInterval(interval);
  }, [attempt?.ready_until, attempt?.status]);
  const begin = async () => {
    const r = await post("/attempts/" + id + "/begin", {});
    syncClock(r.server_now);
    data.current = { ...data.current, ready_until: r.ready_until, deadline: r.deadline };
    setAttempt(data.current);
  };
  useEffect(() => {
    const warn = (e) => {
      if (Object.keys(drafts.current).length) {
        e.preventDefault();
        e.returnValue = "";
      }
    };
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, []);
  useEffect(() => {
    const seen = () => recorder.current?.show(document.visibilityState === "visible" ? shown.current : null);
    const away = () => {
      recorder.current?.show(null);
      if (!batchOff.current && Object.keys(drafts.current).length) flushRef.current?.({ keepalive: true, force: true });
    };
    const beat = setInterval(() => recorder.current?.beat(), 5000);
    const hidden = () => { if (document.visibilityState === "hidden" && !batchOff.current && Object.keys(drafts.current).length) flushRef.current?.({ keepalive: true, force: true }); };
    document.addEventListener("visibilitychange", seen);
    if (BATCH) document.addEventListener("visibilitychange", hidden);
    window.addEventListener("pagehide", away);
    return () => {
      clearInterval(beat);
      document.removeEventListener("visibilitychange", seen);
      document.removeEventListener("visibilitychange", hidden);
      window.removeEventListener("pagehide", away);
      away();
    };
  }, []);
  const watch = useCallback((qid) => {
    if (!batchOff.current && shown.current && shown.current !== qid && Object.keys(drafts.current).length) flushRef.current?.();   // C: question change
    shown.current = qid;
    if (document.visibilityState === "visible") recorder.current?.show(qid);
  }, []);
  const edit = (qid, change) => {
    if (seconds === 0 || conflictRef.current) return;
    const sol = data.current?.solution;
    const frozen = !!(sol?.open || sol?.questions?.[qid]?.locked);   // a seen answer stays; nothing changes while a solution is open
    if (frozen && "value" in change) return;
    const old = drafts.current[qid] ||
      data.current.answers[qid] || { value: "", marked: false };
    const probability=!frozen&&Object.prototype.hasOwnProperty.call(confidencePreferences,qid)?confidencePreferences[qid]:old.confidence;
    drafts.current[qid] = {
      ...(typeof probability==='number' && Number.isFinite(probability) && probability>=0 && probability<=1 ? {confidence:probability}:{}),
      value: old.value,
      marked: old.marked,
      ...change,
      revision: batchOff.current ? (data.current.answers[qid]?.revision || 0) + 1 : Math.max(data.current.answers[qid]?.revision || 0, sentRev.current[qid] || 0) + 1,
      request_id: crypto.randomUUID(),
    };
    if ("value" in change) recorder.current?.answer(qid, change.value);
    if ("marked" in change) recorder.current?.mark(qid, change.marked);
    persist();
    if (!batchOff.current) {   // one window from the first change; later changes ride along
      if (!timer.current) timer.current = setTimeout(() => { timer.current = null; flush(); }, WINDOW_MS);
      return;
    }
    clearTimeout(timer.current);
    timer.current = setTimeout(flush, 350);
  };
  const visit = useCallback(
    async (qid) => {
      if (
        !data.current ||
        data.current.status !== "active" ||
        data.current.visited?.includes(qid)
      )
        return;
      try {
        const r = await post(`/attempts/${id}/visit`, { question_id: qid });
        data.current.visited = r.visited;
        setAttempt({ ...data.current });
      } catch (e) {
        if (e.status === 409) load();
      }
    },
    [id, load],
  );
  const discard = () => {
    drafts.current = {};
    persist();
    conflictRef.current = false;
    setConflict(false);
    setError("");
    load();
  };
  const submit = async () => {
    setError("");
    if (!batchOff.current) { clearTimeout(timer.current); timer.current = null; }
    await flush(batchOff.current ? undefined : { force: true });
    for (let i = 0; !batchOff.current && i < 30 && (running.current || Object.keys(drafts.current).length) && navigator.onLine; i++) {   // N: the last answers go first
      if (running.current) await new Promise(r => setTimeout(r, 100));
      else await flush({ force: true });
    }
    if (running.current || Object.keys(drafts.current).length)
      throw new Error(
        "Wait for pending responses to be acknowledged before submitting.",
      );
    const rec = recorder.current;
    rec?.show(null);
    if (rec?.pending() > 200) await rec.flush().catch(() => {});
    const batch = rec?.take();
    let receipt;
    try {
      receipt = await post("/attempts/" + id + "/submit", { ...(batch ? { timeline: batch } : {}), manual: true });
    } catch (e) {
      rec?.show(shown.current);
      throw e;
    }
    rec?.ack(receipt.timeline_cursor);
    if (rec && !rec.pending()) rec.clear();
    localStorage.removeItem(storage);
    localStorage.removeItem(storage.replace('tejas-draft-', 'tejas-draft-meta-'));
    localStorage.removeItem(confidenceStorage);
    if (BATCH) queueDel(storage);
    markMissionDue(receipt.id);
    navigate("/results/" + receipt.id, {state:navigationState.current});
  };
  const enterBonus = async () => {
    setError("");
    await flush();
    if (running.current || Object.keys(drafts.current).length)
      throw new Error("Wait for pending responses to be acknowledged before entering the bonus section.");
    const r = await post("/attempts/" + id + "/bonus");
    data.current = { ...data.current, bonus_unlocked_at: r.bonus_unlocked_at };
    setAttempt(data.current);
  };
  const serverNow = () => anchor.current.server + performance.now() - anchor.current.mono;
  const applySolution = (r, block) => {
    if (r?.server_now) syncClock(r.server_now);
    data.current = { ...data.current, ...(typeof r?.deadline === "number" ? { deadline: r.deadline } : {}), ...(block ? { solution: block } : {}) };
    setAttempt(data.current);
  };
  // Solution during a paper: every reply carries the new end time and server time; the paper clock follows it.
  const solution = async (action, qid) => {
    if (action === "open" && Object.keys(drafts.current).length) await flush();
    if (action === "open" && Object.keys(drafts.current).length) throw new Error("Pehle jawab save hone dijiye, phir Solution kholiye.");
    try {
      const r = action === "open" ? await post("/attempts/" + id + "/solution/open", { question_id: qid, request_key: crypto.randomUUID() })
        : action === "close" ? await post("/attempts/" + id + "/solution/close", { question_id: qid })
          : await api("/attempts/" + id + "/solution");
      applySolution(r, action === "state" ? r.solution : r.state);
      if (r.status === "completed") openResult();
      return r;
    } catch (e) {
      if (e.info?.deadline) applySolution(e.info, null);
      if (e.code === "submitted") openResult();
      else if (e.code && e.code !== "not_ready") api("/attempts/" + id + "/solution").then((s) => applySolution(s, s.solution)).catch(() => {});
      throw e;
    }
  };
  return {
    attempt,
    pending,
    error: error || deadlineError,
    setError,
    saving,
    online,
    seconds,
    ready,
    begin,
    conflict,
    load,
    edit,
    confidencePreferences,
    chooseConfidence,
    visit,
    watch,
    discard,
    submit,
    enterBonus,
    solution,
    serverNow,
  };
}
