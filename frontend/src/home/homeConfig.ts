// Home config (pockets q + w, r3-j): the built-in Stories row, countdowns and share invite draw at once; the server's row from /api/app/home is
// applied when it arrives and kept on the phone for the next offline start. Server down → built-in, no error.
import { shareLink } from "@/src/share/link";
import { useEffect, useState } from "react";

import { getJson } from "@/src/net/api";
import { storage } from "@/src/utils/storage";
import { bootPart } from "@/src/net/bootstrap";

export type StoryState = "soon" | "live" | "hidden";
export type StorySubject = "Physics" | "Chemistry" | "Maths" | "Botany" | "Zoology";
export type StoryItem = { id: string; subject: StorySubject; cls: "11" | "12"; state: StoryState };
type Exam = "JEE" | "NEET";
export type StoriesByExam = Record<Exam, StoryItem[]>;

// Phase 2 (REQ-136/137/140): one story per subject and class, Class 11 then Class 12. Same as the server's default.
const ROW_SUBJECTS: Record<Exam, StorySubject[]> = { JEE: ["Physics", "Chemistry", "Maths"], NEET: ["Physics", "Chemistry", "Botany", "Zoology"] };
const rowOf = (exam: Exam): StoryItem[] =>
  ROW_SUBJECTS[exam].flatMap((subject) => (["11", "12"] as const).map((cls) => ({ id: `${exam.toLowerCase()}-${subject.toLowerCase()}-${cls}`, subject, cls, state: "soon" as const })));
export const BUILT_IN_STORIES: StoriesByExam = { JEE: rowOf("JEE"), NEET: rowOf("NEET") };

// Revision 3 (r3-j): exam countdowns and the share invite. Same values as the server's defaults, for offline use.
export type Countdown = { exam: "JEE" | "NEET"; name: string; date: string | null; dateLabel: string | null; source: string | null; note: string | null; announcedOn: string | null };
export type ShareConfig = { url: string; message: Record<"JEE" | "NEET", string> };

export const BUILT_IN_COUNTDOWN: Countdown[] = [
  { exam: "JEE", name: "JEE Main 2027 · Session 1", date: "2027-01-20", dateLabel: "20 Jan 2027", source: "Source: NTA notice, 24 Oct 2026", note: null, announcedOn: "2026-10-24" },
  { exam: "NEET", name: "NEET UG 2027", date: null, dateLabel: null, source: null, note: "Date abhi announce nahi hui", announcedOn: null },
];
export const BUILT_IN_SHARE: ShareConfig = {
  url: shareLink(),
  message: {
    JEE: "JEE ki taiyari ke liye Wit Cards try karo: Rank, Rapid Fire aur Stories, ek hi calm app mein. {url}",
    NEET: "NEET ki taiyari ke liye Wit Cards try karo: Rank, Rapid Fire aur Stories, ek hi calm app mein. {url}",
  },
};

const DAY = /^\d{4}-\d{2}-\d{2}$/;
const str = (v: unknown, max = 80) => (typeof v === "string" && v.trim() && v.length <= max ? v : null);

export function parseCountdown(raw: unknown): Countdown[] | null {
  const list = (raw as { countdown?: unknown } | null)?.countdown;
  if (!Array.isArray(list)) return null;
  const out: Countdown[] = [];
  for (const it of list) {
    const r = (it ?? {}) as Record<string, unknown>;
    if (r.exam !== "JEE" && r.exam !== "NEET") return null;
    const name = str(r.name);
    if (!name) return null;
    const date = typeof r.date === "string" && DAY.test(r.date) ? r.date : null;
    const announcedOn = typeof r.announced_on === "string" && DAY.test(r.announced_on) ? r.announced_on : null;
    out.push({ exam: r.exam, name, date, dateLabel: date ? str(r.date_label) : null, source: str(r.source), note: str(r.note), announcedOn });
  }
  return out.some((c) => c.exam === "JEE") && out.some((c) => c.exam === "NEET") ? out : null;
}

export function parseShare(raw: unknown): ShareConfig | null {
  const s = (raw as { share?: { url?: unknown; message?: Record<string, unknown> } } | null)?.share;
  const url = str(s?.url, 200);
  const jee = str(s?.message?.JEE, 300);
  const neet = str(s?.message?.NEET, 300);
  if (!url || !/^https:\/\//.test(url) || !jee || !neet) return null;
  return { url, message: { JEE: jee, NEET: neet } };
}

const CACHE_KEY = "witcards.home.stories";
const STATES: StoryState[] = ["soon", "live", "hidden"];

const SUBJECTS: StorySubject[] = ["Physics", "Chemistry", "Maths", "Botany", "Zoology"];

function parseRow(items: unknown): StoryItem[] | null {
  if (!Array.isArray(items) || items.length === 0 || items.length > 12) return null;
  const out: StoryItem[] = [];
  for (const it of items) {
    const { id, subject, state, cls } = (it ?? {}) as Record<string, unknown>;
    if (typeof id !== "string" || !id || id.length > 40) return null;
    if (!SUBJECTS.includes(subject as StorySubject) || !STATES.includes(state as StoryState)) return null;
    if (cls !== "11" && cls !== "12") return null;
    out.push({ id, subject: subject as StorySubject, cls, state: state as StoryState });
  }
  return out;
}

/** Accepts only a well-formed row for both exams; anything else returns null (the built-in copy stays). */
export function parseStories(raw: unknown): StoriesByExam | null {
  const by = (raw as { stories?: { by_exam?: Record<string, unknown> } } | null)?.stories?.by_exam;
  const jee = parseRow(by?.JEE);
  const neet = parseRow(by?.NEET);
  return jee && neet ? { JEE: jee, NEET: neet } : null;
}

type HomeConfig = { stories: StoriesByExam; countdown: Countdown[]; share: ShareConfig };
const BUILT_IN: HomeConfig = { stories: BUILT_IN_STORIES, countdown: BUILT_IN_COUNTDOWN, share: BUILT_IN_SHARE };

/** Applies each part only when it is well-formed; a bad part keeps its built-in copy. */
function apply(prev: HomeConfig, raw: unknown): HomeConfig {
  return { stories: parseStories(raw) ?? prev.stories, countdown: parseCountdown(raw) ?? prev.countdown, share: parseShare(raw) ?? prev.share };
}

export function useHomeConfig() {
  const [cfg, setCfg] = useState<HomeConfig>(BUILT_IN);
  useEffect(() => {
    let alive = true;
    let fromServer = false;
    storage.getItem(CACHE_KEY, null).then((cached) => {
      if (!alive || fromServer || typeof cached !== "string") return;
      try { const raw = JSON.parse(cached); setCfg((p) => apply(p, raw)); } catch { /* keep built-in */ }
    });
    bootPart("home").then((b) => b ?? getJson("/app/home")).then((data) => { // P133b: from the one bootstrap call
      if (!alive || !parseStories(data)) return;
      fromServer = true;
      setCfg((p) => apply(p, data));
      void storage.setItem(CACHE_KEY, JSON.stringify(data)); // the helper stores primitives only, so the row is kept as one string
    });
    return () => { alive = false; };
  }, []);
  const visible = (exam: Exam) => cfg.stories[exam].filter((s) => s.state !== "hidden");
  return { ...cfg, stories: { JEE: visible("JEE"), NEET: visible("NEET") } };
}
