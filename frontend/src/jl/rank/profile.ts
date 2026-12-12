// Meri details -> the Rank tools (the reference profile.ts rule, on Wit Cards' own details store, src/rank/details.ts):
// each time the details are saved, their values become every tool's starting values (CUT OFF, COLLEGE WORLD, TARGET MARKS). After that
// each tool is edited on its own: the edit stays in that tool and never changes the saved details (JRN-331).
import { useEffect, useState } from "react";
import { storage } from "@/src/utils/storage";
import { Details, readScore as readJee, SCORE as JEE_SCORE, useRankDetails } from "@/src/rank/details";
import type { CutoffExam, ScoreKind } from "./api";

/** Where each Rank tool's own form lives on the phone. */
export const SAVED = { cutoff: "witcards.rank.cutoff.v1", college: "witcards.rank.form.v1", target: "witcards.rank.target.v1",
  bitsat: "witcards.rank.bitsat.v1", comedk: "witcards.rank.comedk.v1" } as const; // Phase 30: COLLEGE WORLD's BITSAT and COMEDK forms
const APPLIED = "witcards.rank.applied"; // the details save last written into the tools' forms

type Rule = (typeof JEE_SCORE)["marks"] & { signed?: boolean };
/** Every score a Rank tool accepts, per exam (the reference rules; JEE Main's from Wit Cards' details). Marks may be negative (`signed`). */
export const SCORE: Record<CutoffExam, Partial<Record<ScoreKind, Rule>>> = {
  jee: { ...JEE_SCORE, marks: { ...JEE_SCORE.marks, signed: true } },
  comedk: {
    marks: { min: 0, max: 180, label: "Marks / 180", hint: "e.g. 110", len: 3, bad: "COMEDK marks 0 se 180 ke beech poore ank mein daalo." },
    rank: { min: 1, max: 200000, label: "COMEDK rank", hint: "e.g. 4500", len: 6, bad: "COMEDK rank 1 se 2,00,000 ke beech poore ank mein daalo." },
  },
  bitsat: {
    marks: { min: -130, max: 390, label: "Score / 390", hint: "e.g. 280", len: 4, signed: true, bad: "BITSAT score −130 se 390 ke beech poore ank mein daalo." },
  },
};

export function readScore(exam: CutoffExam, kind: ScoreKind, text: string): number | string | null {
  return exam === "jee" ? readJee(kind, text) : null;
}

async function patch(key: string, f: (old: Record<string, any>) => object) {
  let old: Record<string, any> = {};
  try { const raw = await storage.getItem<string | null>(key, null); if (raw) old = JSON.parse(raw); } catch { /* start fresh */ }
  await storage.setItem(key, JSON.stringify(f(old)));
}

/** The reference's "save profile" step: the details' values into each tool's saved form (JEE Main as before; Phase 30
 *  adds the reference's COMEDK / BITSAT parts: CUT OFF's score, COLLEGE WORLD's COMEDK form and BITSAT score). */
async function fill(d: Details) {
  const j = d.jee, c = d.comedk, b = d.bitsat?.score;
  const comedk = !!(c && (c.marks || c.rank));
  const start = (old: { kind?: string } | undefined, kind: ScoreKind, text: string) => ({ ...old, kind, text, score: null });
  if (j) {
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
  if (comedk || b) await patch(SAVED.cutoff, o => ({ ...o,
    ...(comedk ? { comedk: start(o.comedk, c!.rank ? "rank" : "marks", c!.rank || c!.marks) } : {}),
    ...(b ? { bitsat: start(o.bitsat, "marks", b) } : {}) }));
  if (comedk) await patch(SAVED.comedk, o => ({ ...o, marks: c!.marks, rank: c!.rank }));
  if (b) await storage.setItem(SAVED.bitsat, b);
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
    const at = details.at;
    if (!at || !(details.jee || details.comedk || details.bitsat) || working === at) return;
    working = at;
    void (async () => {
      const done = Number(await storage.getItem<string | number>(APPLIED, 0)) || 0;
      if (at <= done) return;
      await fill(details);
      await storage.setItem(APPLIED, at);
      saves += 1;
      listeners.forEach(f => f(saves));
    })();
  }, [details.at, details.jee, details.comedk, details.bitsat]);
  return n;
}
