import { useMemo } from "react";
import { api } from "@/src/api/client";
import { getPyqCatalogue, paperState, type PyqCatalogue, type PyqPaper } from "@/src/api/pyq";
import { cataloguePath, catalogueKey, chaptersRead } from "@/src/api/examCatalog";
import { useCached } from "@/src/useCached";
import { prettyCode, useFriendCode, useFriends } from "@/src/rapid/social";
import { bestScore, doneCount, nextUp, useTrackMocks } from "@/src/score200/data";
import { MOCKS, TRACKS, type TrackId } from "@/src/score200/tracks";
import { attemptAction } from "@/app/catalogue";
import { HOME_ACTION, MOCK_EXAMS, type Story, type StoryId } from "./config";
import type { PartResult, Slide, SlideAction } from "./slides";

// Each live story's content (Stories 2.0, plan/plan.md §2): its hero, the half-done thing if any, and its spotlight
// pool, from the same reads (and the same keys) as the screens they open, so what Home already warmed shows at once and
// a tap lands on a screen that is already filled. A pool holds only what this student has data for, so a spotlight is
// never empty; with nothing done yet the words are a first step instead.
type Part = (story: Story, uid: string, edition: number) => PartResult;
const failed = (error: string) => (error ? false : null);
const mod = (a: number, n: number) => ((a % n) + n) % n;

const ARENA: SlideAction = { label: "Rapid Fire kholo", to: "/(tabs)/rapid", tab: "arena" };
const GANG: SlideAction = { label: "Gang kholo", to: "/(tabs)/rapid", tab: "gang" };
const useFriendsSlides: Part = (_story, uid) => {
  const friends = useFriends(uid || undefined), mine = useFriendCode(uid || undefined);
  const items = friends.data?.items, code = mine.data?.code;
  return useMemo(() => {
    if (!items) return failed(friends.error);
    const online = items.filter(p => p.online);
    const top = [...items].sort((a, b) => Number(b.online) - Number(a.online) || b.level - a.level).slice(0, 3);
    const pool: Slide[] = [
      { key: "code", kind: "spot", eyebrow: "TUMHARA FRIEND CODE", title: code ? prettyCode(code) : "Friend Code", subtitle: "Dost ko bhejo: Rapid Fire → Gang → code daalo.", action: GANG },
      { key: "gang", kind: "spot", eyebrow: "RAPID FIRE · GANG", title: "Apni Gang banao", subtitle: "Dosto ke saath Gang, Cups aur Match Rooms.", action: GANG },
      items.length
        ? { key: "duel", kind: "spot", eyebrow: "1V1 CHALLENGE", title: "Dost ko 1v1 challenge karo", subtitle: online.length ? `${online[0].name} abhi online hai.` : "Rapid Fire mein kisi bhi dost ko 1v1 bulao.", action: { ...ARENA, label: "Challenge karo" } }
        : { key: "duel", kind: "spot", eyebrow: "1V1 CHALLENGE", title: "Pehle ek dost jodo", subtitle: "Friend Code bhejo, phir 1v1 challenge karo.", action: GANG },
    ];
    if (online.length) pool.push({ key: "online", kind: "spot", eyebrow: "ONLINE DOST", title: `${online.length} dost abhi online`, rows: online.slice(0, 3).map(p => ({ title: p.name, sub: `Level ${p.level}` })), action: ARENA });
    return {
      hero: {
        key: "friends", kind: "hero", eyebrow: "RAPID FIRE · DOST",
        title: items.length ? (online.length ? `${online.length} dost online hain` : `${items.length} dost jude hain`) : "Dost jodo, saath khelo",
        subtitle: items.length ? "Kisi bhi dost ko 1v1 Rapid Fire mein challenge karo." : "Apna Friend Code bhejo. Jo judenge, woh yahan dikhenge.",
        stats: items.length ? [{ label: "Dost", value: String(items.length) }, { label: "Online", value: String(online.length) }] : undefined,
        rows: top.map(p => ({ title: p.name, sub: p.online ? "Online" : `Level ${p.level}` })), action: ARENA,
      },
      pool,
    };
  }, [items, code, friends.error]);
};

const paperName = (p: PyqPaper) => p.title || `${p.exam_date} · Shift ${p.shift}`;
const PAPERS = HOME_ACTION.pyq!;
const usePyqSlides: Part = (_story, uid, edition) => {
  const res = useCached<PyqCatalogue>(uid ? `u.${uid}.pyq.jee-main` : null, getPyqCatalogue, false);
  const d = res.data;
  return useMemo(() => {
    if (!d) return failed(res.error);
    const years = [...d.years].sort((a, b) => b - a);
    const done = d.items.filter(p => paperState(p) === "completed").length;
    const open = d.items.find(p => paperState(p) === "active");
    const fresh = d.items.filter(p => paperState(p) === "new");
    const newest = [...d.items].sort((a, b) => String(b.exam_date).localeCompare(String(a.exam_date))).slice(0, 3);
    const perYear = years.map(y => ({ label: String(y), value: String(d.items.filter(p => p.year === y).length) })).filter(s => s.value !== "0");
    const pool: Slide[] = [];
    if (newest.length) pool.push({ key: "new", kind: "spot", eyebrow: "SABSE NAYE PAPERS", title: years[0] ? `JEE Main ${years[0]}` : "Naye papers", rows: newest.map(p => ({ title: paperName(p), sub: `${p.count} sawal · ${p.minutes} min` })), action: PAPERS });
    if (perYear.length) pool.push({ key: "years", kind: "spot", eyebrow: "SAAL-WISE", title: `${years.length} saal ke papers`, subtitle: "Har saal ki har shift, asli paper.", stats: perYear.slice(0, 3), action: PAPERS });
    if (fresh.length) {
      const p = fresh[mod(edition, fresh.length)];
      pool.push({ key: "today", kind: "spot", eyebrow: "AAJ KA PAPER", title: paperName(p), subtitle: `${p.count} sawal · ${p.minutes} min · ${p.maximum} marks`, action: PAPERS });
    }
    pool.push({ key: "done", kind: "spot", eyebrow: "KITNE KIYE", title: done ? `${done} papers kiye` : "Abhi 0 papers kiye", subtitle: done ? "Baaki papers bhi pakdo." : "Pehla paper aaj shuru karo.",
      stats: [{ label: "Kiye", value: String(done) }, { label: "Baaki", value: String(Math.max(0, d.total - done)) }, { label: "Papers", value: String(d.total) }], action: PAPERS });
    return {
      hero: {
        key: "all", kind: "hero", eyebrow: "JEE MAIN · ASLI PAPERS", title: `${d.total} asli papers`,
        subtitle: !done ? "Pehla paper shuru karo. Har shift ka asli paper." : years.length ? `${years[years.length - 1]} se ${years[0]} tak, har shift ka paper.` : "Har shift ka asli paper.",
        stats: [{ label: "Papers", value: String(d.total) }, { label: "Saal", value: String(years.length) }, { label: "Kiye", value: String(done) }], action: PAPERS,
      },
      next: open?.attempt?.id ? { key: "open", kind: "next", eyebrow: "ADHOORA PAPER", title: paperName(open), subtitle: "Jahan chhoda tha, wahin se shuru.", action: { label: "Wapas shuru karo", to: `/attempt/${encodeURIComponent(open.attempt.id)}` } } : null,
      pool,
    };
  }, [d, res.error, edition]);
};

const BITSAT = cataloguePath("bitsat", "mocks", "", "", "", 1);
const MOCKS_LIST = HOME_ACTION.bitsat!;
const signed = (n: unknown) => { const v = Number(n); return !Number.isFinite(v) ? "" : v > 0 ? `+${v}` : v < 0 ? `−${-v}` : "0"; };
const useBitsatSlides: Part = (_story, uid) => {
  // The catalogue screen's own key for BITSAT's mocks: a tap on "Mocks kholo" finds the list already read.
  const res = useCached<any>(uid ? catalogueKey(uid, BITSAT, false) : null, signal => api(BITSAT, { signal }));
  const d = res.data;
  return useMemo(() => {
    if (!d || !Array.isArray(d.items)) return failed(res.error || (d ? "bad" : ""));
    const items: any[] = d.items.filter((s: any) => s?.id);
    const total = Number(d.total) || items.length;
    const done = items.filter(s => attemptAction(s).label === "Result").length, left = Math.max(0, total - done);
    const open = items.filter(s => s.live_enabled !== false && s.status === "published");
    const resume = open.find(s => attemptAction(s).label === "Resume"), start = open.find(s => attemptAction(s).label === "Start");
    const shape = items.find(s => Number(s.count) > 0);
    const pool: Slide[] = [];
    if (start) pool.push({ key: "start", kind: "spot", eyebrow: "AGLA MOCK", title: String(start.title || "BITSAT Mock"), subtitle: start.count ? `${start.count} sawal, asli BITSAT jaisa.` : undefined, action: { label: "Shuru karo", to: attemptAction(start).to } });
    pool.push({ key: "count", kind: "spot", eyebrow: "KITNE KIYE", title: done ? `${done} mocks kiye` : "Abhi 0 mocks kiye", subtitle: done ? `${left} baaki. Agla aaj hi do.` : "Pehla full mock aaj do.",
      stats: [{ label: "Kiye", value: String(done) }, { label: "Baaki", value: String(left) }, { label: "Mocks", value: String(total) }], action: MOCKS_LIST });
    if (shape) {
      const r = shape.rules || {}, mins = Number(r.minutes) || 0;
      pool.push({ key: "pattern", kind: "spot", eyebrow: "FULL MOCK KA PATTERN", title: mins ? `${shape.count} sawal · ${mins} min` : `${shape.count} sawal`,
        subtitle: r.correct !== undefined ? `Har sahi par ${signed(r.correct)}, har galat par ${signed(r.wrong)}.` : undefined,
        stats: [{ label: "Sawal", value: String(shape.count) }, ...(mins ? [{ label: "Minute", value: String(mins) }] : []), ...(shape.maximum ? [{ label: "Marks", value: String(shape.maximum) }] : [])], action: MOCKS_LIST });
    }
    return {
      hero: {
        key: "all", kind: "hero", eyebrow: "BITSAT · FULL MOCKS", title: `${total} full mocks`, subtitle: done ? "Asli BITSAT jaisa paper, asli time ke saath." : "Pehla mock shuru karo. Asli BITSAT jaisa paper.",
        stats: [{ label: "Mocks", value: String(total) }, { label: "Kiye", value: String(done) }, { label: "Baaki", value: String(left) }], action: MOCKS_LIST,
      },
      next: resume ? { key: "next", kind: "next", eyebrow: "ADHOORA MOCK", title: String(resume.title || "BITSAT Mock"), subtitle: `${resume.count ? `${resume.count} sawal · ` : ""}jahan chhoda tha wahin se`, action: { label: "Jaari rakho", to: attemptAction(resume).to } } : null,
      pool,
    };
  }, [d, res.error]);
};

const useTrackSlides: Part = (story, uid) => {
  const id = story.id as TrackId, t = TRACKS[id];
  const res = useTrackMocks(id, uid, false);
  const d = res.data;
  return useMemo(() => {
    if (!d) return failed(res.error);
    const home = HOME_ACTION[id]!, to = home.to;
    if (!d.ready) return { hero: { key: "track", kind: "hero", eyebrow: t.caps, title: t.tag, subtitle: `${t.promise}. Mocks jaldi khulenge.`, action: home }, pool: [] };
    const done = doneCount(d.mocks), best = bestScore(d.mocks), next = nextUp(d.mocks);
    const bestN = best ? Number(best.score) || 0 : 0;
    const pool: Slide[] = [];
    if (next?.state === "start" && next.paper) pool.push({ key: "start", kind: "spot", eyebrow: "AGLA MOCK", title: `Mock ${next.n}`, subtitle: `${story.name} ka agla paper tayaar hai.`, action: { label: "Shuru karo", to: `/set/${encodeURIComponent(next.paper)}` } });
    pool.push({ key: "best", kind: "spot", eyebrow: "BEST VS TARGET", title: best ? `${bestN} / ${best.max}` : `Target ${t.target}`,
      subtitle: !best ? "Pehla mock do, phir yahan best score dikhega." : bestN >= t.target ? `Target ${t.target} paar. Ab aur upar.` : `Target ${t.target} se ${t.target - bestN} marks door.`,
      stats: best ? [{ label: "Best", value: String(bestN) }, { label: "Target", value: String(t.target) }] : undefined, action: home });
    if (d.fresh_open) pool.push({ key: "fresh", kind: "spot", eyebrow: "WEIGHTAGE PRECISED MOCK", title: "Apna naya paper", subtitle: "Sabse zyada aane wale chapters par, sirf tumhare liye.", action: { label: "Paper banwao", to } });
    return {
      hero: {
        key: "track", kind: "hero", eyebrow: t.caps, title: t.tag, subtitle: done ? t.promise : `${t.promise}. Pehla mock aaj do.`,
        stats: [{ label: "Mocks kiye", value: `${done}/${MOCKS}` }, { label: "Best", value: best ? `${best.score}/${best.max}` : "—" }, { label: "Target", value: String(t.target) }], action: home,
      },
      next: next?.state === "resume" && next.attempt ? { key: "next", kind: "next", eyebrow: "ADHOORA MOCK", title: `Mock ${next.n}`, subtitle: "Jahan chhoda tha, wahin se shuru.", action: { label: "Jaari rakho", to: `/attempt/${encodeURIComponent(next.attempt)}` } } : null,
      pool,
    };
  }, [d, res.error, id, t, story.name]);
};

const SUBJECTS = [["Physics", "Physics"], ["Chemistry", "Chemistry"], ["Mathematics", "Maths"]] as const;
const useChaptersSlides: Part = (_story, uid) => {
  // Home's warm read (Physics, the list the catalogue opens on): its counts cover all three subjects.
  const read = chaptersRead(uid, "jee-main");
  const res = useCached<any>(uid ? read.key : null, read.load);
  const d = res.data;
  return useMemo(() => {
    if (!d || !Array.isArray(d.items)) return failed(res.error || (d ? "bad" : ""));
    const counts: Record<string, number> = d.subject_counts || {};
    const left = d.items.filter((s: any) => s?.id && attemptAction(s).label !== "Result");
    const resume = d.items.find((s: any) => s?.id && attemptAction(s).label === "Resume");
    const done = d.items.length - left.length;
    const sum = SUBJECTS.reduce((n, [s]) => n + (Number(counts[s]) || 0), 0);
    const physics = { label: "Physics chapters", to: "/catalogue?slug=jee-main&kind=chapters&subject=Physics" };
    const pool: Slide[] = SUBJECTS.filter(([s]) => counts[s] || s === "Physics").map(([s, short]) => ({
      key: s, kind: "spot" as const, eyebrow: "CHAPTER-WISE", title: s, subtitle: `${counts[s] || d.items.length} chapters, har chapter ka apna test.`,
      action: { label: `${short} chapters`, to: `/catalogue?slug=jee-main&kind=chapters&subject=${s}` },
    }));
    pool.push({ key: "left", kind: "spot", eyebrow: "PHYSICS · KITNE BAAKI", title: `${left.length} chapters baaki`, subtitle: done ? "Ek-ek karke sab pakdo." : "Pehla chapter test aaj do.",
      stats: [{ label: "Kiye", value: String(done) }, { label: "Baaki", value: String(left.length) }], rows: left.slice(0, 3).map((x: any) => ({ title: String(x.title) })), action: physics });
    return {
      hero: {
        key: "all", kind: "hero", eyebrow: "JEE MAIN · CHAPTER-WISE", title: `${sum || d.items.length} chapter tests`, subtitle: "Ek chapter, ek test. Kamzor chapter pakdo.",
        stats: SUBJECTS.filter(([s]) => counts[s]).map(([s, short]) => ({ label: short, value: String(counts[s]) })), action: HOME_ACTION.chapters!,
      },
      next: resume ? { key: "next", kind: "next", eyebrow: "ADHOORA CHAPTER TEST", title: String(resume.title || "Chapter test"), subtitle: "Jahan chhoda tha, wahin se shuru.", action: { label: "Jaari rakho", to: attemptAction(resume).to } } : null,
      pool,
    };
  }, [d, res.error]);
};

// Stories 2.0 Phase 2 (mocks on): COMEDK, WB and JEE Advanced once the owner puts the story live. Their full mocks
// from the website's own catalogue (the catalogue screen's own key, so "Mocks kholo" finds the list already read). No
// catalogue for the exam yet, or no mock in it: false, and the phone keeps the coming-soon story.
const useExamMockSlides: Part = (story, uid) => {
  const exam = MOCK_EXAMS[story.id]!, path = cataloguePath(exam.slug, "mocks", "", "", "", 1);
  const res = useCached<any>(uid ? catalogueKey(uid, path, false) : null, signal => api(path, { signal }));
  const d = res.data;
  return useMemo(() => {
    if (!d || !Array.isArray(d.items)) return failed(res.error || (d ? "bad" : ""));
    const items: any[] = d.items.filter((s: any) => s?.id);
    if (!items.length) return false;
    const list = exam.action, name = exam.name;
    const total = Number(d.total) || items.length;
    const done = items.filter(s => attemptAction(s).label === "Result").length, left = Math.max(0, total - done);
    const open = items.filter(s => s.live_enabled !== false && s.status === "published");
    const resume = open.find(s => attemptAction(s).label === "Resume"), start = open.find(s => attemptAction(s).label === "Start");
    const shape = items.find(s => Number(s.count) > 0);
    const pool: Slide[] = [];
    if (start) pool.push({ key: "start", kind: "spot", eyebrow: "AGLA MOCK", title: String(start.title || `${name} Mock`), subtitle: start.count ? `${start.count} sawal, asli ${name} jaisa.` : undefined, action: { label: "Shuru karo", to: attemptAction(start).to } });
    pool.push({ key: "count", kind: "spot", eyebrow: "KITNE KIYE", title: done ? `${done} mocks kiye` : "Abhi 0 mocks kiye", subtitle: done ? `${left} baaki. Agla aaj hi do.` : "Pehla full mock aaj do.",
      stats: [{ label: "Kiye", value: String(done) }, { label: "Baaki", value: String(left) }, { label: "Mocks", value: String(total) }], action: list });
    if (shape) {
      const r = shape.rules || {}, mins = Number(r.minutes) || 0;
      pool.push({ key: "pattern", kind: "spot", eyebrow: "FULL MOCK KA PATTERN", title: mins ? `${shape.count} sawal · ${mins} min` : `${shape.count} sawal`,
        subtitle: r.correct !== undefined ? `Har sahi par ${signed(r.correct)}, har galat par ${signed(r.wrong)}.` : undefined,
        stats: [{ label: "Sawal", value: String(shape.count) }, ...(mins ? [{ label: "Minute", value: String(mins) }] : []), ...(shape.maximum ? [{ label: "Marks", value: String(shape.maximum) }] : [])], action: list });
    }
    return {
      hero: {
        key: "all", kind: "hero", eyebrow: `${name.toUpperCase()} · FULL MOCKS`, title: `${total} full mocks`, subtitle: done ? `Asli ${name} jaisa paper, asli time ke saath.` : `Pehla mock shuru karo. Asli ${name} jaisa paper.`,
        stats: [{ label: "Mocks", value: String(total) }, { label: "Kiye", value: String(done) }, { label: "Baaki", value: String(left) }], action: list,
      },
      next: resume ? { key: "next", kind: "next", eyebrow: "ADHOORA MOCK", title: String(resume.title || `${name} Mock`), subtitle: `${resume.count ? `${resume.count} sawal · ` : ""}jahan chhoda tha wahin se`, action: { label: "Jaari rakho", to: attemptAction(resume).to } } : null,
      pool,
    };
  }, [d, res.error, exam]);
};
/** Picked by the story's id; a page keeps one story for its whole life (it is keyed by the id), so its hooks never change. */
export const PARTS: Record<StoryId, Part> = {
  friends: useFriendsSlides, pyq: usePyqSlides, bitsat: useBitsatSlides, bloodline: useTrackSlides, wingfire: useTrackSlides,
  chapters: useChaptersSlides, comedk: useExamMockSlides, wb: useExamMockSlides, advanced: useExamMockSlides,
};
