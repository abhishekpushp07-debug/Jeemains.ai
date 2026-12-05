import { useEffect, useMemo, useRef, useState } from "react";
import { AppState } from "react-native";
import { api, ApiError, post, uuid } from "@/src/api/client";
import { buttonLook, readSolution } from "./state";

// The player's side of a Solution during a paper (pack v7 §2): the button's press, the sheet's content, its close and
// its 10-minute end. Every rule and every number is the website's; this only follows them.

type Player = {
  attempt: any; online: boolean; load: () => Promise<void> | void; takeClock: (from: any) => void;
  takeSolution: (reply: any) => void; serverNow: () => number; prepareOpen: () => Promise<boolean>;
};
export type SheetContent = {
  question_id: string; type?: string; answer?: string | number; source_option_labels?: Record<string, string>; solution?: string;
  solution_kind?: string; solution_asset_count?: number; pictures?: string[]; ai_solution?: unknown;
};

export const SAVE_FIRST = "Pehle aapke jawab save ho rahe hain. Thodi der mein dobara dabaiye.";
const CONTENT_DOWN = "Solution abhi nahi khul paaya. Dobara koshish kijiye.";
const lineTrouble = (e: any) => !(e instanceof ApiError) || e.status === 0 || e.status === 408 || e.status === 429 || e.status >= 500;
export const pictureCount = (c?: SheetContent) => (Array.isArray(c?.pictures) ? c!.pictures!.length : Math.max(0, Number(c?.solution_asset_count) || 0));

export function useSolution(id: string, A: Player, onTimeOver: (qid: string) => void, onOpened: (qid: string) => void) {
  const sol = useMemo(() => readSolution(A.attempt?.status === "active" ? A.attempt?.solution : null), [A.attempt?.solution, A.attempt?.status]);
  const open = sol?.open || null;
  const [content, setContent] = useState<Record<string, SheetContent>>({});
  const [contentError, setContentError] = useState("");
  const [contentTry, setContentTry] = useState(0);
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState<{ qid: string; text: string } | null>(null);
  const [closed, setClosed] = useState<string | null>(null); // closed on this phone; hidden while the website hears of it
  const [lost, setLost] = useState(false); // that close could not reach the website (no line)
  const keys = useRef<Record<string, string>>({});
  const flying = useRef(false);
  const byStudent = useRef<string | null>(null); // the sheet the student closed (its 10-minute end then moves nothing)
  const player = useRef(A);
  const timeOver = useRef(onTimeOver);
  const opened = useRef(onOpened);
  useEffect(() => { player.current = A; timeOver.current = onTimeOver; opened.current = onOpened; });
  const shown = open && closed !== open.question_id ? open : null;
  const openId = open?.question_id;
  useEffect(() => { if (!openId) { setClosed(null); setLost(false); } }, [openId]);

  // The website's state again (light): the button and the sheet follow it. A finished paper goes to its result.
  const refresh = async () => {
    try {
      const r = await api(`/attempts/${id}/solution`);
      if (r?.status && r.status !== "active") { void player.current.load(); return; }
      player.current.takeSolution({ state: r?.solution, deadline: r?.deadline, server_now: r?.server_now });
    } catch { /* the next read of the paper brings it */ }
  };

  const press = async (qid: string) => {
    if (flying.current) return;
    flying.current = true; setBusy(true); setNote(null);
    try {
      if (!(await player.current.prepareOpen())) { setNote({ qid, text: SAVE_FIRST }); return; }
      for (let again = 0; again < 2; again++) {
        // A new key for each press; a press whose answer was lost on the way keeps its key, so trying again brings the same sheet.
        const request_key = keys.current[qid] || (keys.current[qid] = uuid());
        try {
          const r = await post(`/attempts/${id}/solution/open`, { question_id: qid, request_key });
          delete keys.current[qid];
          if (r?.solution?.question_id === qid) setContent(c => ({ ...c, [qid]: r.solution }));
          byStudent.current = null; setClosed(null); setLost(false);
          player.current.takeSolution(r);
          opened.current(qid); // moved on while it was on its way: back to the question whose solution opened
          return;
        } catch (e: any) {
          player.current.takeClock(e?.info);
          if (e instanceof ApiError && e.code === "request_key_reused" && !again) { delete keys.current[qid]; continue; }
          setNote({ qid, text: e.message });
          if (lineTrouble(e)) return;
          delete keys.current[qid];
          await refresh(); // locked, time over, switch off, another sheet open, submitted: the website's state shows it
          return;
        }
      }
    } finally { flying.current = false; setBusy(false); }
  };

  const close = async (qid: string) => {
    setClosed(qid);
    try {
      const r = await post(`/attempts/${id}/solution/close`, { question_id: qid });
      setLost(false);
      player.current.takeSolution(r);
      if (r?.status && r.status !== "active") void player.current.load();
    } catch (e: any) {
      player.current.takeClock(e?.info);
      if (lineTrouble(e)) setLost(true); // the website closes it itself at `until`; tried again below
      else await refresh();
    }
  };
  // A close that did not reach the website is sent again every few seconds until it does (or the website says no sheet).
  useEffect(() => {
    if (!lost || !openId) return;
    const t = setInterval(() => { void close(openId); }, 5000);
    return () => clearInterval(t);
  }, [lost, openId]); // eslint-disable-line react-hooks/exhaustive-deps

  // The sheet's own end (`until`, 10 minutes): it closes, and the next question opens (the last one: the palette). On a
  // phone that comes back after the end (it was in the background), the student stays on that question.
  const until = open?.until, timed = sol?.per_question_seconds != null, endsPaper = !!open?.ends_paper;
  useEffect(() => {
    if (!openId || until == null || !timed) return;
    const t = setTimeout(async () => {
      if (byStudent.current === openId) return;
      const late = player.current.serverNow() - until > 3 || AppState.currentState !== "active";
      await close(openId);
      if (!late && !endsPaper) timeOver.current(openId);
    }, Math.max(0, (until - player.current.serverNow()) * 1000));
    return () => clearTimeout(t);
  }, [openId, until, timed, endsPaper]); // eslint-disable-line react-hooks/exhaustive-deps

  // A sheet open without its content (the app opened again, or the sheet was opened on another device): read it.
  const need = shown && !content[shown.question_id] ? shown.question_id : null;
  useEffect(() => {
    if (!need) return;
    let alive = true;
    setContentError("");
    api(`/attempts/${id}/solution/${encodeURIComponent(need)}`).then(r => {
      if (!alive) return;
      player.current.takeClock(r);
      if (r?.solution?.question_id === need) setContent(c => ({ ...c, [need]: r.solution }));
      else setContentError(CONTENT_DOWN);
    }).catch((e: any) => {
      if (!alive) return;
      player.current.takeClock(e?.info);
      if (e instanceof ApiError && e.code === "closed") { void refresh(); return; }
      setContentError(e?.message || CONTENT_DOWN);
    });
    return () => { alive = false; };
  }, [need, contentTry, id]); // eslint-disable-line react-hooks/exhaustive-deps

  const sheetContent = shown ? content[shown.question_id] : undefined;
  return {
    sol, shown, timed, lost, refresh,
    content: sheetContent,
    contentError: shown && !sheetContent ? contentError : "",
    retryContent: () => setContentTry(n => n + 1),
    busy,
    noteFor: (qid: string) => (note?.qid === qid ? note.text : ""),
    press,
    close: (qid: string) => { byStudent.current = qid; return close(qid); },
    // While a sheet is open the paper's clock stands still at `paper_left` (its end time moved on by the sheet's time).
    frozen: open && A.attempt?.deadline ? Math.max(0, Math.ceil(open.paper_left)) : null,
    pictures: shown && sheetContent ? { qid: shown.question_id, count: pictureCount(sheetContent) } : null,
    look: (qid: string, blocked: boolean, chosenOff: boolean) => (sol ? buttonLook(sol, qid, A.online, blocked || busy, chosenOff) : null),
    locked: (qid: string) => !!sol?.questions[qid]?.locked,
  };
}
