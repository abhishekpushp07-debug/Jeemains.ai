// Meri details (REQ-525–530; the reference profile.ts / profileSync.ts): one saved copy on the phone and on the Wit Cards
// account, newest save wins. Saving prefills every Rank tool; a tool's own edits never change the saved details.
import { useEffect, useState } from "react";

import { useWho } from "@/src/duel/api";
import { Category, CATEGORY_LABEL, fmt, Level, rk } from "@/src/rank/api";
import { storage } from "@/src/utils/storage";

export type JeeDetails = { marks: string; pct: string; rank: string; level: Level; category: Category; female: boolean; pwd: boolean; state: string | null };
export type Details = { jee: JeeDetails | null; at: number };
export const EMPTY_JEE: JeeDetails = { marks: "", pct: "", rank: "", level: "normal", category: "GEN", female: false, pwd: false, state: null };

type Rule = { min: number; max: number; label: string; hint: string; bad: string; len: number; decimal?: boolean };
export const SCORE: Record<"marks" | "percentile" | "rank", Rule> = {
  marks: { min: -75, max: 300, label: "Marks / 300", hint: "e.g. 180", len: 4, bad: "JEE Main marks −75 se 300 ke beech poore ank mein daalo." },
  percentile: { min: 0, max: 100, label: "Percentile", hint: "e.g. 97.4", len: 10, decimal: true, bad: "Percentile 0 se 100 ke beech daalo." },
  rank: { min: 1, max: 2000000, label: "Rank (CRL)", hint: "e.g. 12000", len: 7, bad: "JEE Main rank 1 se 20,00,000 ke beech poore ank mein daalo." },
};

/** Typed text -> the number, null when the box is empty, or the line saying what to fix. */
export function readScore(kind: keyof typeof SCORE, text: string): number | string | null {
  const rule = SCORE[kind], v = text.trim();
  if (!v) return null;
  const n = Number(v);
  return (rule.decimal ? Number.isFinite(n) : Number.isInteger(n)) && n >= rule.min && n <= rule.max ? n : rule.bad;
}

export function detailsLine(j: JeeDetails): string {
  const scores = [j.marks && `${j.marks} marks`, j.pct && `${j.pct} percentile`, j.rank && `rank ${fmt(Number(j.rank))}`].filter(Boolean).join(", ") || null;
  return `JEE Main: ${[scores, CATEGORY_LABEL[j.category], j.female ? "Female" : null, j.pwd ? "PwD" : null, j.state].filter(Boolean).join(" · ")}`;
}

const KEY = "witcards.rank.details";
let shared: Details = { jee: null, at: 0 };
let bucket = ""; // "account" or "guest": each identity keeps its own copy on the phone
const listeners = new Set<(d: Details) => void>();
const publish = (d: Details) => { shared = d; listeners.forEach((f) => f(d)); if (bucket) void storage.setItem(`${KEY}.${bucket}`, JSON.stringify(d)); };
const newer = (a: Details, b: Details) => (a.at >= b.at ? a : b);

export function useRankDetails() {
  const who = useWho();
  const [d, setD] = useState<Details>(shared);
  useEffect(() => { listeners.add(setD); return () => { listeners.delete(setD); }; }, []);
  useEffect(() => {
    if (!who.token && !who.guestId) return;
    void (async () => {
      const b = who.token ? "account" : "guest";
      if (bucket !== b) {
        bucket = b;
        shared = { jee: null, at: 0 };
        try { const raw = await storage.getItem(`${KEY}.${b}`, ""); if (raw) shared = newer(JSON.parse(String(raw)) as Details, shared); } catch { /* start fresh */ }
        listeners.forEach((f) => f(shared));
      }
      try {
        const server = await rk<Details>("/profile/rank-details", who);
        if (server.at > shared.at) publish(server); // another phone saved later
        else if (shared.at > server.at) void rk("/profile/rank-details", who, { method: "PUT", body: shared }).catch(() => {}); // this phone's save goes up
        else setD(shared);
      } catch { setD(shared); }
    })();
  }, [who.token, who.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  const save = async (jee: JeeDetails | null) => {
    const next: Details = { jee, at: Date.now() };
    const got = await rk<Details>("/profile/rank-details", who, { method: "PUT", body: next });
    publish(got.at >= next.at ? got : next);
  };
  return { details: d, save };
}
