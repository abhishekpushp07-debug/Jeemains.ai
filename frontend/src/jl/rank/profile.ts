// Meri details -> the Rank tools (the reference profile.ts rule, on Wit Cards' own details store, src/rank/details.ts):
// each time the details are saved, their values become every tool's starting values (CUT OFF, COLLEGE WORLD, TARGET MARKS). After that
// each tool is edited on its own: the edit stays in that tool and never changes the saved details (JRN-331).
import { useEffect, useState } from "react";
import { storage } from "@/src/utils/storage";
import { JeeDetails, readScore as readJee, SCORE as JEE_SCORE, useRankDetails } from "@/src/rank/details";
import type { CutoffExam, ScoreKind } from "./api";

/** Where each Rank tool's own form lives on the phone. */
export const SAVED = { cutoff: "witcards.rank.cutoff.v1", college: "witcards.rank.form.v1", target: "witcards.rank.target.v1" } as const;
const APPLIED = "witcards.rank.applied"; // the details save last written into the tools' forms

type Rule = (typeof JEE_SCORE)["marks"] & { signed?: boolean };
/** Every score a Rank tool accepts: JEE Main only for now (REQ-726). Marks may be negative (the reference `signed`). */
export const SCORE: Record<CutoffExam, Partial<Record<ScoreKind, Rule>>> = { jee: { ...JEE_SCORE, marks: { ...JEE_SCORE.marks, signed: true } }, comedk: {}, bitsat: {} };

export function readScore(exam: CutoffExam, kind: ScoreKind, text: string): number | string | null {
  return exam === "jee" ? readJee(kind, text) : null;
}

async function patch(key: string, f: (old: Record<string, any>) => object) {
  let old: Record<string, any> = {};
  try { const raw = await storage.getItem<string | null>(key, null); if (raw) old = JSON.parse(raw); } catch { /* start fresh */ }
  await storage.setItem(key, JSON.stringify(f(old)));
}

/** The reference's "save profile" step: the details' values into each tool's saved form. */
async function fill(j: JeeDetails) {
  const who = { category: j.category, female: j.female, pwd: j.pwd, state: j.state };
  const jee = !!(j.marks || j.pct || j.rank);
  await Promise.all([
    patch(SAVED.cutoff, o => ({
      ...o, ...who, level: j.level,
      ...(jee ? { jee: { ...o.jee, kind: j.rank ? "rank" : j.pct ? "percentile" : "marks", text: j.rank || j.pct || j.marks, score: null } } : {}),
    })),
    patch(SAVED.target, o => ({ ...o, ...who })),
    patch(SAVED.college, o => ({ ...o, ...who, level: j.level, ...(jee ? { marks: j.marks, pct: j.pct, rank: j.rank } : {}) })),
  ]);
}

let saves = 0;
let working: number | null = null;
const listeners = new Set<(n: number) => void>();

/** Counts details saves written into the tools since the app opened: a tool re-reads its saved form each time it goes up. */
export function useProfileSaves() {
  const { details } = useRankDetails();
  const [n, setN] = useState(saves);
  useEffect(() => { listeners.add(setN); return () => { listeners.delete(setN); }; }, []);
  useEffect(() => {
    const at = details.at, j = details.jee;
    if (!at || !j || working === at) return;
    working = at;
    void (async () => {
      const done = Number(await storage.getItem<string | number>(APPLIED, 0)) || 0;
      if (at <= done) return;
      await fill(j);
      await storage.setItem(APPLIED, at);
      saves += 1;
      listeners.forEach(f => f(saves));
    })();
  }, [details.at, details.jee]);
  return n;
}
