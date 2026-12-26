// Wit Cards data (pockets d–g, k, l): syllabus + counts + chapter cards with a device cache (offline), and the
// student's marks (favourite cards / chapters, seen cards) kept on the phone and synced to the account.
import { createContext, startTransition, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";

import { call } from "@/src/account/api";
import { useAccount } from "@/src/account/AccountProvider";
import { GOAL, istDay, MILESTONES, readDays, summarize, writeDays, type Days, type Streak } from "@/src/witcards/streak";
import { storage } from "@/src/utils/storage";
import { inviteMoment } from "@/src/account/invite/Invite";

export type Subtopic = { id: string; name: string; section: string | null };
export type Chapter = { id: string; name: string; subject: string; group?: string; class: string; order: number; subtopics: Subtopic[] };
export type DiagramItem = Record<string, unknown> & { t: string; tone?: "ink" | "accent" | "muted" };
export type WitCard = {
  id: string; title: string; core: string; shortcut: string; insight: string; trap?: string; ncert: string; chapter_id: string;
  beyond_ncert?: boolean; source_line?: string; not_in_neet?: boolean; // not_in_neet: topic the NMC NEET 2026 syllabus excludes // NEET-plus: beyond NCERT, inside the NMC NEET syllabus
  subtopic_id: string; subtopic_key: string; formula_svg?: string | null; diagram?: { w: number; h: number; items: DiagramItem[] } | null;
  // Phase 59 (REQ-1249): witcard.v2, optional and backward compatible (a v1 card simply has neither)
  figure?: CardFigure | null; example?: string | null; asked_in?: { qid: string; label: string }[];
  // Phase 61 (witcard.v3): a <= 160-character summary for the Important face; retired ids whose star this card carries
  gist?: string | null; aliases?: string[];
};
export type CardFigure = { key: string; kind: "free" | "ai" | "diagram" | "kit" | "owned"; w?: number; h?: number; credit?: string; licence?: string; source_url?: string; url?: string; source?: string; labels?: string[];
  /** Phase 76: a key-fact card face ("cardface") carries its text, drawn live in the app (`spec`: term, chip, gist, subject) */
  family?: string; spec?: unknown };
/** Phase 59: one subject's saved (Important) cards, for the same viewer. */
export async function loadImportant(exam: Exam, chapters: Chapter[], counts: Record<string, number> | null) {
  const withCards = chapters.filter((c) => (counts ?? {})[c.id]);
  const loaded = await Promise.all(withCards.map((c) => loadChapterCards(c.id)));
  return { cards: loaded.flatMap((r) => r?.cards ?? []), glyphs: Object.assign({}, ...loaded.map((r) => r?.glyphs ?? {})) as Record<string, string> };
}
type Exam = "JEE" | "NEET";
type Syllabus = { subjects: { name: string; classes?: { name: string; chapters: Chapter[] }[]; groups?: { name: string; classes: { name: string; chapters: Chapter[] }[] }[] }[] };

// The storage util keeps primitives, so cached payloads are kept as their JSON text.
// Phase 102 (JRN-10211): stale-while-revalidate. A copy on the phone answers at once while the network refreshes it in
// the background, for the next open; with no copy yet, the network answers (8 s timeout, then the screen's retry card).
const fresh = new Set<string>(); // refreshed in this session already
// Phase 106 (S4): once refreshed in this session, a second open answered from the network again, and waited for it
// (a whole round trip plus the 115 KB syllabus on every subject open, 0.5-1 s on 4G). Now the session's copy answers at
// once, and a background refresh runs at most every 5 minutes, so new content still shows on a later open.
const mem = new Map<string, { at: number; data: unknown }>();
const REFRESH_MS = 5 * 60_000;
async function cached<T>(key: string, path: string): Promise<T | null> {
  const m = mem.get(key);
  if (m) {
    if (Date.now() - m.at > REFRESH_MS) { m.at = Date.now(); void call<T>("GET", path).then((r) => { if (r.ok) { mem.set(key, { at: Date.now(), data: r.data }); void storage.setItem(key, JSON.stringify(r.data)); } }); }
    return m.data as T;
  }
  const raw = await storage.getItem(key, "");
  let saved: T | null = null;
  try { saved = typeof raw === "string" && raw ? (JSON.parse(raw) as T) : null; } catch { saved = null; }
  const net = call<T>("GET", path).then((r) => {
    if (r.ok) { fresh.add(key); mem.set(key, { at: Date.now(), data: r.data }); void storage.setItem(key, JSON.stringify(r.data)); return r.data; }
    return saved;
  });
  if (saved !== null && !fresh.has(key)) { void net; return saved; }
  return net;
}

export const loadSyllabus = (exam: Exam) => cached<Syllabus>(`witcards.syllabus.${exam}`, `/content/syllabus?exam=${exam}`);
export const loadCounts = (exam: Exam) => cached<Record<string, number>>(`witcards.counts.${exam}`, `/witcards/counts?exam=${exam}`);
/** Phase 106 part 2: this session's copy, if it already has one (a screen opened again renders it in its first frame) */
export const peekSyllabus = (exam: Exam) => mem.get(`witcards.syllabus.${exam}`)?.data as Syllabus | undefined;
export const peekCounts = (exam: Exam) => mem.get(`witcards.counts.${exam}`)?.data as Record<string, number> | undefined;
export type ChapterCards = { chapter_id: string; cards: WitCard[]; glyphs?: Record<string, string> };
const BACKEND = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";
/** Phase 60: the payload's figure URL is the app's own /api path; images need it absolute. */
const withFigureUrls = (r: ChapterCards | null) => {
  r?.cards.forEach((c) => { if (c.figure?.url && c.figure.url.startsWith("/")) c.figure.url = BACKEND + c.figure.url; });
  return r;
};
// Phase 61 (REQ-1281): a regenerated chapter's card lists the retired ids it replaces; a star on a retired id shows on its card.
const ALIAS: Record<string, string> = {};
const aliasListeners = new Set<() => void>();
const learnAliases = (r: ChapterCards | null) => {
  let grew = false;
  r?.cards.forEach((c) => c.aliases?.forEach((a) => { if (ALIAS[a] !== c.id) { ALIAS[a] = c.id; grew = true; } }));
  if (grew) aliasListeners.forEach((f) => f());
  return r;
};
// 18 Dec: stars on ids the app has not loaded yet (renamed / retired) are resolved by the server once and the map is kept for offline use.
const ALIAS_KEY = "witcards.aliases";
const asked = new Set<string>();
void storage.getItem(ALIAS_KEY, "").then((raw) => {
  try {
    const m = typeof raw === "string" && raw ? (JSON.parse(raw) as Record<string, string>) : {};
    if (Object.keys(m).some((a) => ALIAS[a] !== m[a])) { Object.assign(ALIAS, m); aliasListeners.forEach((f) => f()); }
  } catch { /* a bad cache is ignored */ }
});
export async function resolveRemote(ids: string[]) {
  const todo = ids.filter((x) => !ALIAS[x] && !asked.has(x));
  if (!todo.length) return;
  todo.forEach((x) => asked.add(x));
  const r = await call<{ map: Record<string, string> }>("POST", "/witcards/resolve", { ids: todo });
  if (!r.ok) { todo.forEach((x) => asked.delete(x)); return; } // offline: tried again next time
  if (!Object.keys(r.data.map).length) return;
  Object.assign(ALIAS, r.data.map);
  void storage.setItem(ALIAS_KEY, JSON.stringify(ALIAS));
  aliasListeners.forEach((f) => f());
}
/** The marked ids with every retired id replaced by the card that carries it (deduped). */
export const resolveIds = (ids: string[]) => [...new Set(ids.map((x) => ALIAS[x] ?? x))];
export const loadChapterCards = (id: string) => cached<ChapterCards>(`witcards.chapter.${id}`, `/witcards/chapter/${id}`).then(withFigureUrls).then(learnAliases);

/** Chapters of one subject in backbone order, grouped (Biology: Botany / Zoology) per class. */
export function subjectChapters(s: Syllabus | null, subject: string, cls: "Class 11" | "Class 12") {
  const subj = s?.subjects.find((x) => x.name === subject);
  if (!subj) return [];
  if (subj.groups) return subj.groups.map((g) => ({ group: g.name, chapters: g.classes.find((c) => c.name === cls)?.chapters ?? [] }));
  return [{ group: null as string | null, chapters: subj.classes?.find((c) => c.name === cls)?.chapters ?? [] }];
}

// ---------- marks ----------
export const MARKS_KEY = "witcards.marks";
type Marks = { fav_cards: string[]; fav_chapters: string[]; seen: string[] };
const EMPTY: Marks = { fav_cards: [], fav_chapters: [], seen: [] };
/** `markSeen(id, true)`: seen inside Chapter Stories (Phase 34h: feeds the Story streak). */
type MarksCtx = Marks & { toggleCard: (id: string) => void; toggleChapter: (id: string) => void; markSeen: (id: string, story?: boolean) => void; streak: Streak };
const Ctx = createContext<MarksCtx | null>(null);
export const useMarks = () => {
  const c = useContext(Ctx);
  if (!c) throw new Error("useMarks outside MarksProvider");
  return c;
};

export async function readGuestMarks(): Promise<Marks> {
  const raw = await storage.getItem(MARKS_KEY, "");
  try { return typeof raw === "string" && raw ? { ...EMPTY, ...JSON.parse(raw) } : EMPTY; } catch { return EMPTY; }
}

export function MarksProvider({ children }: { children: React.ReactNode }) {
  const { account, token } = useAccount();
  const [marks, setMarks] = useState<Marks>(EMPTY);
  // The phone's saved marks join whatever was marked before they finished loading.
  useEffect(() => {
    void readGuestMarks().then((saved) => startTransition(() => setMarks((m) => ({
      fav_cards: [...new Set([...saved.fav_cards, ...m.fav_cards])], fav_chapters: [...new Set([...saved.fav_chapters, ...m.fav_chapters])], seen: [...new Set([...saved.seen, ...m.seen])],
    }))));
  }, []);
  // Signed in: the phone's marks and the account's are joined (nothing starred on either side is lost, even when
  // this phone's guest id was already merged once); anything only on the phone is sent up.
  // Signing out leaves this phone a clean guest, so one account's stars never pass to the next account here.
  // Story streak (Phase 34h): a guest's day counts live on the phone; an account's numbers come from the server.
  const [days, setDays] = useState<Days>({});
  const [server, setServer] = useState<Streak | null>(null);
  const daysRef = useRef(days);
  useEffect(() => { void readDays().then((d) => { daysRef.current = { ...d, ...daysRef.current }; setDays(daysRef.current); }); }, []);
  useEffect(() => {
    if (!account || !token) { setServer(null); return; }
    void call<Streak>("GET", "/witcards/streak/me", undefined, token).then((r) => { if (r.ok) setServer(r.data); });
  }, [account, token]);
  const wasIn = useRef(false);
  useEffect(() => {
    if (account) wasIn.current = true;
    else if (wasIn.current) {
      wasIn.current = false; setMarks(EMPTY); void storage.setItem(MARKS_KEY, JSON.stringify(EMPTY));
      daysRef.current = {}; setDays({}); void writeDays({});
    }
  }, [account]);
  useEffect(() => {
    if (!account || !token) return;
    void (async () => {
      const [r, local] = await Promise.all([call<Marks>("GET", "/me/witcards", undefined, token), readGuestMarks()]);
      if (!r.ok) return;
      const join = (a: string[], b: string[]) => [...new Set([...a, ...b])];
      const next = { fav_cards: join(r.data.fav_cards, local.fav_cards), fav_chapters: join(r.data.fav_chapters, local.fav_chapters), seen: join(r.data.seen, local.seen) };
      setMarks(next);
      void storage.setItem(MARKS_KEY, JSON.stringify(next));
      if (next.fav_cards.length > r.data.fav_cards.length || next.fav_chapters.length > r.data.fav_chapters.length)
        void call("PUT", "/me/favourites", { cards: next.fav_cards, chapters: next.fav_chapters }, token);
      const newSeen = local.seen.filter((x) => !r.data.seen.includes(x));
      if (newSeen.length) void call("POST", "/me/seen", { ids: newSeen.slice(0, 500) }, token);
    })();
  }, [account, token]);

  // Every change starts from the latest marks (a ref), so quick taps and timers never undo each other.
  const latest = useRef(marks);
  latest.current = marks;
  const save = useCallback((change: (m: Marks) => Marks, favChanged: boolean) => {
    const next = change(latest.current);
    latest.current = next;
    setMarks(next);
    void storage.setItem(MARKS_KEY, JSON.stringify(next));
    if (token && favChanged) void call("PUT", "/me/favourites", { cards: next.fav_cards, chapters: next.fav_chapters }, token);
  }, [token]);

  const flip = (list: string[], id: string) => (list.includes(id) ? list.filter((x) => x !== id) : [...list, id]);
  const toggleCard = useCallback((id: string) => {
    const first = !latest.current.fav_cards.length && !latest.current.fav_chapters.length;
    save((m) => ({ ...m, fav_cards: flip(resolveIds(m.fav_cards), id) }), true); // a toggle also moves retired ids onto their cards
    if (first && !token) inviteMoment("favourite"); // Phase 37b: the first favourite is a value moment
  }, [save, token]);
  const toggleChapter = useCallback((id: string) => {
    const first = !latest.current.fav_cards.length && !latest.current.fav_chapters.length;
    save((m) => ({ ...m, fav_chapters: flip(m.fav_chapters, id) }), true);
    if (first && !token) inviteMoment("favourite"); // Phase 37c (REQ-899): a first starred chapter is the same moment
  }, [save, token]);
  const markSeen = useCallback((id: string, story?: boolean) => {
    if (latest.current.seen.includes(id)) return;
    save((m) => ({ ...m, seen: [...m.seen, id] }), false);
    if (token) {
      void call<{ ok: boolean; streak?: Streak }>("POST", "/me/seen", story ? { ids: [id], story: true } : { ids: [id] }, token).then((r) => { if (r.ok && r.data.streak) setServer(r.data.streak); });
    } else if (story) {
      const today = istDay();
      daysRef.current = { ...daysRef.current, [today]: (daysRef.current[today] ?? 0) + 1 };
      setDays(daysRef.current); void writeDays(daysRef.current);
      const run = summarize(daysRef.current);
      if (daysRef.current[today] === GOAL && MILESTONES.includes(run.current)) inviteMoment("streak"); // Phase 37b: waits for the story to close
    }
  }, [save, token]);
  const streak = useMemo(() => (account ? server ?? summarize({}) : summarize(days)), [account, server, days]);

  const [aliasV, setAliasV] = useState(0);
  useEffect(() => { const f = () => setAliasV((v) => v + 1); aliasListeners.add(f); return () => { aliasListeners.delete(f); }; }, []);
  useEffect(() => { void resolveRemote(marks.fav_cards); }, [marks.fav_cards]); // counts by subject need the current ids before any chapter loads
  const value = useMemo(() => ({ ...marks, fav_cards: resolveIds(marks.fav_cards), toggleCard, toggleChapter, markSeen, streak }),
    [marks, toggleCard, toggleChapter, markSeen, streak, aliasV]); // eslint-disable-line react-hooks/exhaustive-deps
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
