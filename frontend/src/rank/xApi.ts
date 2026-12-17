// JEE Advanced and WBJEE on the Rank tab: every number comes from our server (/api/rank/x/{adv|wb}/...), nothing is bundled.
// One saved set of details per exam (category, PwD, gender / West Bengal domicile, TFW, score) is shared by all five tools,
// so a student types it once and every tool answers for the same student.
import { useEffect, useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";
import { call, Range, Tag } from "./api";

export type XExam = "adv" | "wb" | "neet";
export const X_ITEMS: { key: XExam; label: string }[] = [{ key: "adv", label: "JEE Adv" }, { key: "wb", label: "WBJEE" }];
export const isX = (e: string): e is XExam => e === "adv" || e === "wb";
/** What one row of a college is: a branch (JEE Advanced, WBJEE) or a course (NEET: MBBS / BDS). */
export const unitOf = (e: XExam) => e === "neet" ? { one: "course", One: "Course", many: "courses" } : { one: "branch", One: "Branch", many: "branches" };
/** "1 course", "3 courses" (NEET) / "1 branch", "12 branches" (JEE). */
export const countOf = (e: XExam, n: number) => `${n} ${n === 1 ? unitOf(e).one : unitOf(e).many}`;
/** A row's group under its name, unless it only repeats it (NEET: MBBS is both). */
export const groupSub = (r: { branch: string; group: string }) => (r.group === r.branch ? "" : r.group);

export type XCollege = { id: number; short: string; name: string; city: string; state: string; kind: string; programs?: number };
/** NEET: a home state, the rank its seats fill on ("AIR" or its own merit list) and how many seats it has here. */
export type XState = { name: string; list: string; ask: string | null; seats: number };
export type XMeta = {
  exam: XExam; name: string; year: number; max_marks: number; rounds: string[]; trend_label: string; groups: string[]; kinds: string[];
  categories: { key: string; label: string }[]; colleges: XCollege[]; notes: string[]; sources: { label: string; url: string }[]; official: string;
  fields: { female: boolean; home: boolean; tfw: boolean; jee_rank: boolean; cat_rank: boolean; pwd_rank: boolean; state?: boolean };
  score: { marks: string; rank: string; marks_min: number }; headline?: string; states?: XState[];
};
export type XLine = { label: string; range: Range };
export type XResult = { summary: string; main: XLine | null; lines: XLine[]; from_marks: boolean; in_reach: number; total: number; spread?: string; check?: string };
export type XItem = {
  id: number; inst: number; college: string; place: string; kind: string; branch: string; degree: string; group: string;
  close: number; round: string; path: string; rank_type: string; y25: number | null; tag?: Tag; gap?: string;
};
export type XCell = { open: number | null; close: number | null; in: boolean; mine: number | null; hi: number | null; need: number | null };
export type XRow = {
  prog: number; branch: string; degree: string; group: string; path: string; rank_type: string; cells: XCell[]; final: { label: string; close: number };
  y25: number | null; need: number | null; tag: Tag | null; first_in: string | null; inst?: number; college?: string; place?: string; kind?: string;
};
export type XPredict = { result: XResult; page: number; pages: number; total: number; items: XItem[]; near: XItem[]; rounds: string[]; trend_label: string; notes: string[] };
export type XList = { rounds: string[]; rows: XRow[]; trend_label: string; you: XResult | null; notes: string[]; official: string; college?: XCollege; group?: string; total?: number };
export type XEstimate = XResult & { exam: XExam; notes: string[]; sources?: { label: string; url: string; rank: number }[]; last_gmr?: number;
  qualify?: { label: string; marks: number; last: number }[] };
export type XSide = { branch: string; close: number; label: string; rank_type: string; need: number | null };
export type XCompareCol = Partial<XCollege> & { id: number; missing?: boolean; branches?: number; path?: string | null; toughest?: XSide | null;
  easiest?: XSide | null; cs?: XSide | null; cs_count?: number; first?: XSide | null; final?: XSide | null; y25?: number | null };
export type XBody = { marks?: number; rank?: number; cat_rank?: number; pwd_rank?: number; jee_rank?: number; category: string; female: boolean; pwd: boolean; home: boolean; tfw: boolean;
  state?: string; state_rank?: number };

const metas: Partial<Record<XExam, Promise<XMeta>>> = {};
export const xMeta = (e: XExam) => (metas[e] ??= call<XMeta>(`/x/${e}/meta`).catch(err => { delete metas[e]; throw err; }));
export const xEstimate = (e: XExam, b: XBody) => call<XEstimate>(`/x/${e}/estimate`, b);
export const xPredict = (e: XExam, b: XBody & { branches: string[]; kind: string; page: number }) => call<XPredict>(`/x/${e}/predict`, b);
export const xCollege = (e: XExam, b: XBody & { id: number }) => call<XList>(`/x/${e}/college`, b);
export const xBranch = (e: XExam, b: XBody & { group: string }) => call<XList>(`/x/${e}/branch`, b);
export const xCompare = (e: XExam, b: XBody & { ids: number[] }) => call<{ items: XCompareCol[]; notes: string[] }>(`/x/${e}/compare`, b);

/** The typed details. `go` changes when the Rank predictor hands its marks to the College predictor. */
export type XProfile = { category: string; female: boolean; pwd: boolean; home: boolean; tfw: boolean; marks: string; rank: string;
  catRank: string; pwdRank: string; jeeRank: string; homeState: string; stateRank: string; go: number };
const BLANK: XProfile = { category: "GEN", female: false, pwd: false, home: true, tfw: false, marks: "", rank: "", catRank: "", pwdRank: "", jeeRank: "",
  homeState: "", stateRank: "", go: 0 };
const KEY = (e: XExam) => `rank.x.${e}.v1`;
const store: Record<XExam, XProfile> = { adv: BLANK, wb: BLANK, neet: BLANK };
const loaded = new Set<XExam>();
const listeners = new Set<() => void>();
const emit = () => listeners.forEach(l => l());

export function setXProfile(e: XExam, p: Partial<XProfile>) {
  store[e] = { ...store[e], ...p };
  const { go: _go, ...kept } = store[e];
  storage.setItem(KEY(e), JSON.stringify(kept));
  emit();
}

export function useXProfile(e: XExam): [XProfile, (p: Partial<XProfile>) => void] {
  useEffect(() => {
    if (loaded.has(e)) return;
    loaded.add(e);
    storage.getItem<string | null>(KEY(e), null).then(raw => {
      if (raw) try { store[e] = { ...BLANK, ...JSON.parse(raw), go: store[e].go }; emit(); } catch { /* keep blank */ }
    });
  }, [e]);
  const p = useSyncExternalStore(l => { listeners.add(l); return () => { listeners.delete(l); }; }, () => store[e]);
  return [p, x => setXProfile(e, x)];
}

const whole = (s: string) => (s.trim() === "" ? undefined : Number(s.trim()));

/** NEET: the chosen home state when its seats fill on its own merit list (Kerala rank ...), else undefined. */
export const ownList = (m: XMeta, p: XProfile) => (m.fields.state ? m.states?.find(s => s.name === p.homeState && s.list !== "AIR") : undefined);

/** Typed details -> request, or the line that says what to fix. A rank from the rank card wins over marks. */
export function toXBody(m: XMeta, p: XProfile, needScore: boolean): XBody | string {
  const f = m.fields;
  const body: XBody = { category: p.category, female: f.female && p.female, pwd: p.pwd, home: !f.home || p.home, tfw: f.tfw && p.home && p.tfw };
  const marks = whole(p.marks), rank = whole(p.rank);
  const cat = f.cat_rank && p.category !== "GEN" ? whole(p.catRank) : undefined;
  const pwd = f.pwd_rank && p.pwd ? whole(p.pwdRank) : undefined;
  const jee = f.jee_rank ? whole(p.jeeRank) : undefined;
  const own = ownList(m, p);
  const state = own ? whole(p.stateRank) : undefined;
  for (const [n, label] of [[rank, m.score.rank], [cat, "Category rank"], [pwd, "PwD rank"], [jee, "JEE Main rank"]] as const)
    if (n !== undefined && !(Number.isInteger(n) && n >= 1 && n <= 2000000)) return `${label}: 1 se upar poora ank daalo.`;
  if (state !== undefined && !(Number.isInteger(state) && state >= 1 && state <= 500000)) return `${own?.ask ?? "State rank"}: 1 se 5,00,000 ke beech poora ank daalo.`;
  if (f.state && p.homeState && m.states?.some(s => s.name === p.homeState)) body.state = p.homeState;
  if (state !== undefined) body.state_rank = state;
  if (rank !== undefined) body.rank = rank;
  else if (marks !== undefined) {
    if (!Number.isInteger(marks) || marks < m.score.marks_min || marks > m.max_marks) return `Marks ${m.score.marks_min} se ${m.max_marks} ke beech poore ank mein daalo.`;
    body.marks = marks;
  }
  if (cat !== undefined) body.cat_rank = cat;
  if (pwd !== undefined) body.pwd_rank = pwd;
  if (jee !== undefined) body.jee_rank = jee;
  if (needScore && body.marks === undefined && body.rank === undefined && body.cat_rank === undefined && body.jee_rank === undefined && body.state_rank === undefined)
    return own ? `Marks, NEET AIR ya ${own.list} mein se koi ek daalo.` : "Marks ya rank mein se koi ek daalo.";
  return body;
}
