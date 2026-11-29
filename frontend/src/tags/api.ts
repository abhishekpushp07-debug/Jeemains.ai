// Question tags: what the website's super admin says about each question of a paper (topic, type, a note, the JEE Main
// question it matched, ...). Read from our own server (backend/question_tags.py), which decides WHICH tags exist, their
// words, colours and order: the phone only knows five shapes (./shapes.tsx) and draws what it is told, so a tag the
// website starts sending later shows by itself, with no app update.
// Off until our server's switch `tags` says so (GET /api/app/switches); a paper without tags, a server that does not
// answer, or anything that cannot be drawn rightly gives nothing, and every screen looks as it always has.
import { createContext, useContext, useEffect, useSyncExternalStore } from "react";
import { BACKEND, appSwitches, askSwitches, onAppSwitches } from "@/src/api/client";
import { useCached } from "@/src/useCached";
import { TONE, Tone } from "@/src/analysis/format";
import type { Picture, Side } from "@/src/matched/api";

export type Chip = { key: string; name: string; text: string; tone: Tone };
export type Note = { title: string; text: string };
/** A JEE Main question one of ours matched: the words over it, how close it is, and the question itself. */
export type Jee = { head: string; where: string; tag: string; jee: Side };
export type QuestionTags = { chips: Chip[]; notes: Note[]; jee: Jee[] };
/** A table of one tag: each row is a value and the questions that carry it. The numbers are counted on the phone. */
export type Table = { key: string; title: string; kicker: string; note: string; rows: { name: string; ids: string[] }[] };
export type Card = { title: string; text: string; tone: Tone; ids: string[] };
/** `levels`: levels our own server lends for a paper on which the website's analysis carries none (src/analysis/levels.ts
 *  reads them); `levelsLook`: they are a made-up sample for the owner's preview, and the screen says so. */
export type PaperTags = { questions: Record<string, QuestionTags>; tables: Table[]; cards: Card[]; levels: Record<string, string>; levelsLook: boolean };

const ID = /^[A-Za-z0-9_-]{6,80}$/;
const str = (v: unknown, max: number) => (typeof v === "string" ? v.trim().slice(0, max) : "");
// A piece that cannot be drawn is dropped before the limit is counted, so it never takes a good one's place.
const list = (v: unknown, max = 60): any[] => (Array.isArray(v) ? v.slice(0, max) : []);
const tone = (v: unknown): Tone => (typeof v === "string" && Object.prototype.hasOwnProperty.call(TONE, v) ? (v as Tone) : "mute");
const ids = (v: unknown) => list(v, 300).filter((x): x is string => typeof x === "string" && ID.test(x));
const size = (v: unknown) => (typeof v === "number" && Number.isFinite(v) && v > 0 ? v : null);
const pictures = (v: unknown): Picture[] => list(v).map(p => ({ url: str(p?.url, 600), w: size(p?.w), h: size(p?.h) })).filter(p => p.url.startsWith("https://")).slice(0, 6);

function side(v: any): Side | null {
  if (!v || typeof v !== "object") return null;
  const text = str(v.text, 6000), images = pictures(v.images), given = list(v.options, 6).map(o => str(o, 1500));
  if (!text && !images.length) return null;
  const options = given.length && given.every(Boolean) ? given : [];
  return { text, options, images, correct: Number.isInteger(v.correct) && v.correct >= 0 && v.correct < options.length ? v.correct : null,
    answer: str(v.answer, 300), solution: str(v.solution, 6000), solution_images: pictures(v.solution_images) };
}

/** Whatever cannot be drawn rightly is left out; nothing here can throw on an answer of the wrong kind. */
function clean(d: any): PaperTags {
  const questions: Record<string, QuestionTags> = {};
  const given = d?.on === true && d.questions && typeof d.questions === "object" && !Array.isArray(d.questions) ? Object.entries<any>(d.questions).slice(0, 300) : [];
  for (const [qid, q] of given) {
    const chips = list(q?.chips).map(c => ({ key: str(c?.key, 30), name: str(c?.name, 40), text: str(c?.text, 40), tone: tone(c?.tone) })).filter(c => c.text).slice(0, 6);
    const notes = list(q?.notes).map(n => ({ title: str(n?.title, 40), text: str(n?.text, 600) })).filter(n => n.text).slice(0, 3);
    const jee = list(q?.jee).map(j => ({ head: str(j?.head, 40), where: str(j?.where, 40), tag: str(j?.tag, 40), jee: side(j?.jee) })).filter((j): j is Jee => !!j.jee && !!j.head).slice(0, 2);
    if (chips.length || notes.length || jee.length) questions[qid] = { chips, notes, jee };
  }
  if (d?.on !== true) return { questions, tables: [], cards: [], levels: {}, levelsLook: false };
  const tables = list(d.tables).map(t => ({ key: str(t?.key, 30), title: str(t?.title, 40), kicker: str(t?.kicker, 30), note: str(t?.note, 120),
    rows: list(t?.rows).map(r => ({ name: str(r?.name, 40), ids: ids(r?.ids) })).filter(r => r.name && r.ids.length).slice(0, 40) })).filter(t => t.key && t.title && t.rows.length).slice(0, 6);
  const cards = list(d.cards).map(c => ({ title: str(c?.title, 40), text: str(c?.text, 120), tone: tone(c?.tone), ids: ids(c?.ids) })).filter(c => c.title).slice(0, 2);
  const levels: Record<string, string> = {};
  for (const [qid, v] of d.levels && typeof d.levels === "object" && !Array.isArray(d.levels) ? Object.entries<unknown>(d.levels).slice(0, 300) : []) {
    if (ID.test(qid) && str(v, 20)) levels[qid] = str(v, 20);
  }
  return { questions, tables, cards, levels, levelsLook: d.levels_look === true };
}

const getTags = (paper: string) => async (signal: AbortSignal) => {
  const res = await fetch(`${BACKEND}/api/tags/paper/${paper}`, { signal, headers: { Accept: "application/json" } });
  if (!res.ok) throw new Error("Tags not loaded.");
  return clean(await res.json());
};

const subscribe = (fn: () => void) => onAppSwitches(fn);
const switched = () => appSwitches()?.tags === true;

/** The tags of a paper (its id on the website), or null: switched off, none sent, or not answered. Kept in memory while
 *  the app is open; never on the phone's disk, so a result read without a line shows none. */
export function usePaperTags(paper?: string | null): PaperTags | null {
  useEffect(() => { void askSwitches(); }, []);
  const on = useSyncExternalStore(subscribe, switched, switched);
  const known = on && typeof paper === "string" && ID.test(paper);
  const d = useCached<PaperTags>(known ? `tags.paper.${paper}` : null, getTags(paper || ""), false).data;
  return d && (d.tables.length || d.cards.length || Object.keys(d.questions).length || Object.keys(d.levels).length) ? d : null;
}

/** The open result's tags, for the parts of its Analysis and Solutions that draw them. */
export const TagsContext = createContext<PaperTags | null>(null);
export const useTags = () => useContext(TagsContext);
