import { useMemo } from "react";
import { api } from "@/src/api/client";
import { getPyqCatalogue, paperState, type PyqCatalogue, type PyqPaper } from "@/src/api/pyq";
import { cataloguePath, catalogueKey, chaptersRead } from "@/src/api/examCatalog";
import { useCached } from "@/src/useCached";
import { prettyCode, useFriendCode, useFriends } from "@/src/rapid/social";
import { bestScore, doneCount, nextUp, useTrackMocks } from "@/src/score200/data";
import { MOCKS, TRACKS, type TrackId } from "@/src/score200/tracks";
import { attemptAction } from "@/app/catalogue";
import type { Story, StoryId } from "./config";
import type { Slide } from "./slides";

// Each live story's slides, one sub-feature each, from the same reads (and the same keys) as the screens they open,
// so what Home already warmed shows at once and a tap lands on a screen that is already filled. null = nothing heard
// yet (the page waits a moment); [] = the read failed (the page falls back to one plain slide).
type Part = (story: Story, uid: string) => Slide[] | null;
const failed = (error: string) => (error ? [] : null);

const useFriendsSlides: Part = (_story, uid) => {
  const friends = useFriends(uid || undefined), mine = useFriendCode(uid || undefined);
  const items = friends.data?.items, code = mine.data?.code;
  return useMemo(() => {
    if (!items) return failed(friends.error);
    const online = items.filter(p => p.online).length;
    const top = [...items].sort((a, b) => Number(b.online) - Number(a.online) || b.level - a.level).slice(0, 3);
    return [
      {
        key: "friends", eyebrow: "RAPID FIRE · DOST",
        title: items.length ? (online ? `${online} dost online hain` : `${items.length} dost jude hain`) : "Dost jodo, saath khelo",
        subtitle: items.length ? "Kisi bhi dost ko 1v1 Rapid Fire mein challenge karo." : "Apna Friend Code bhejo. Jo judenge, woh yahan dikhenge.",
        stats: items.length ? [{ label: "Dost", value: String(items.length) }, { label: "Online", value: String(online) }] : undefined,
        rows: top.map(p => ({ title: p.name, sub: p.online ? "Online" : `Level ${p.level}` })),
        action: { label: "Rapid Fire kholo", to: "/(tabs)/rapid", tab: "arena" },
      },
      {
        key: "code", eyebrow: "TUMHARA FRIEND CODE", title: code ? prettyCode(code) : "Friend Code",
        subtitle: "Dost ko bhejo: Rapid Fire → Gang → code daalo.", action: { label: "Gang kholo", to: "/(tabs)/rapid", tab: "gang" },
      },
    ];
  }, [items, code, friends.error]);
};

const paperName = (p: PyqPaper) => p.title || `${p.exam_date} · Shift ${p.shift}`;
const usePyqSlides: Part = (_story, uid) => {
  const res = useCached<PyqCatalogue>(uid ? `u.${uid}.pyq.jee-main` : null, getPyqCatalogue, false);
  const d = res.data;
  return useMemo(() => {
    if (!d) return failed(res.error);
    const years = [...d.years].sort((a, b) => b - a);
    const done = d.items.filter(p => paperState(p) === "completed").length;
    const open = d.items.find(p => paperState(p) === "active");
    const newest = [...d.items].sort((a, b) => String(b.exam_date).localeCompare(String(a.exam_date))).slice(0, 3);
    const slides: Slide[] = [{
      key: "all", eyebrow: "JEE MAIN · ASLI PAPERS", title: `${d.total} asli papers`,
      subtitle: years.length ? `${years[years.length - 1]} se ${years[0]} tak, har shift ka paper.` : "Har shift ka asli paper.",
      stats: [{ label: "Papers", value: String(d.total) }, { label: "Saal", value: String(years.length) }, { label: "Kiye", value: String(done) }],
      action: { label: "Papers dekho", to: "/pyq" },
    }];
    if (open?.attempt?.id) slides.push({ key: "open", eyebrow: "ADHOORA PAPER", title: paperName(open), subtitle: "Jahan chhoda tha, wahin se shuru.", action: { label: "Wapas shuru karo", to: `/attempt/${encodeURIComponent(open.attempt.id)}` } });
    if (newest.length) slides.push({ key: "new", eyebrow: "SABSE NAYE PAPERS", title: years[0] ? `JEE Main ${years[0]}` : "Naye papers", rows: newest.map(p => ({ title: paperName(p), sub: `${p.count} sawal · ${p.minutes} min` })), action: { label: "Papers dekho", to: "/pyq" } });
    return slides;
  }, [d, res.error]);
};

const BITSAT = cataloguePath("bitsat", "mocks", "", "", "", 1);
const useBitsatSlides: Part = (_story, uid) => {
  // The catalogue screen's own key for BITSAT's mocks: a tap on "Mocks kholo" finds the list already read.
  const res = useCached<any>(uid ? catalogueKey(uid, BITSAT, false) : null, signal => api(BITSAT, { signal }));
  const d = res.data;
  return useMemo(() => {
    if (!d || !Array.isArray(d.items)) return failed(res.error || (d ? "bad" : ""));
    const items: any[] = d.items.filter((s: any) => s?.id);
    const total = Number(d.total) || items.length;
    const done = items.filter(s => attemptAction(s).label === "Result").length;
    const open = items.filter(s => s.live_enabled !== false && s.status === "published");
    const next = open.find(s => attemptAction(s).label === "Resume") ?? open.find(s => attemptAction(s).label === "Start");
    const slides: Slide[] = [{
      key: "all", eyebrow: "BITSAT · FULL MOCKS", title: `${total} full mocks`, subtitle: "Asli BITSAT jaisa paper, asli time ke saath.",
      stats: [{ label: "Mocks", value: String(total) }, { label: "Kiye", value: String(done) }, { label: "Baaki", value: String(Math.max(0, total - done)) }],
      action: { label: "Mocks kholo", to: "/catalogue?slug=bitsat&kind=mocks" },
    }];
    if (next) {
      const act = attemptAction(next), resume = act.label === "Resume";
      slides.push({ key: "next", eyebrow: resume ? "ADHOORA MOCK" : "AGLA MOCK", title: String(next.title || "BITSAT Mock"),
        subtitle: next.count ? `${next.count} sawal${resume ? " · jahan chhoda tha wahin se" : ""}` : undefined,
        action: { label: resume ? "Jaari rakho" : "Shuru karo", to: act.to } });
    }
    return slides;
  }, [d, res.error]);
};

const useTrackSlides: Part = (story, uid) => {
  const id = story.id as TrackId, t = TRACKS[id];
  const res = useTrackMocks(id, uid, false);
  const d = res.data;
  return useMemo(() => {
    if (!d) return failed(res.error);
    const to = `/score200/${id}`;
    if (!d.ready) return [{ key: "track", eyebrow: t.caps, title: t.tag, subtitle: `${t.promise}. Mocks jaldi khulenge.`, action: { label: `${story.name} kholo`, to } }];
    const done = doneCount(d.mocks), best = bestScore(d.mocks), next = nextUp(d.mocks);
    const slides: Slide[] = [{
      key: "track", eyebrow: t.caps, title: t.tag, subtitle: t.promise,
      stats: [{ label: "Mocks kiye", value: `${done}/${MOCKS}` }, { label: "Best", value: best ? `${best.score}/${best.max}` : "—" }, { label: "Target", value: String(t.target) }],
      action: { label: `${story.name} kholo`, to },
    }];
    if (next?.state === "resume" && next.attempt) slides.push({ key: "next", eyebrow: "ADHOORA MOCK", title: `Mock ${next.n}`, subtitle: "Jahan chhoda tha, wahin se shuru.", action: { label: "Jaari rakho", to: `/attempt/${encodeURIComponent(next.attempt)}` } });
    else if (next?.state === "start" && next.paper) slides.push({ key: "next", eyebrow: "AGLA MOCK", title: `Mock ${next.n}`, subtitle: `${story.name} ka agla paper tayaar hai.`, action: { label: "Shuru karo", to: `/set/${encodeURIComponent(next.paper)}` } });
    if (d.fresh_open) slides.push({ key: "fresh", eyebrow: "WEIGHTAGE PRECISED MOCK", title: "Apna naya paper", subtitle: "Sabse zyada aane wale chapters par, sirf tumhare liye.", action: { label: "Paper banwao", to } });
    return slides;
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
    const done = d.items.length - left.length;
    const sum = SUBJECTS.reduce((n, [s]) => n + (Number(counts[s]) || 0), 0);
    const slides: Slide[] = [{
      key: "all", eyebrow: "JEE MAIN · CHAPTER-WISE", title: `${sum || d.items.length} chapter tests`, subtitle: "Ek chapter, ek test. Kamzor chapter pakdo.",
      stats: SUBJECTS.filter(([s]) => counts[s]).map(([s, short]) => ({ label: short, value: String(counts[s]) })),
      action: { label: "Chapters kholo", to: "/catalogue?slug=jee-main&kind=chapters" },
    }];
    for (const [s, short] of SUBJECTS) {
      if (!counts[s] && s !== "Physics") continue;
      slides.push({
        key: s, eyebrow: "CHAPTER-WISE", title: s, subtitle: `${counts[s] || d.items.length} chapters, har chapter ka apna test.`,
        ...(s === "Physics" ? { stats: [{ label: "Kiye", value: String(done) }, { label: "Baaki", value: String(left.length) }], rows: left.slice(0, 3).map((x: any) => ({ title: String(x.title) })) } : {}),
        action: { label: `${short} chapters`, to: `/catalogue?slug=jee-main&kind=chapters&subject=${s}` },
      });
    }
    return slides;
  }, [d, res.error]);
};

const none: Part = () => [];
/** Picked by the story's id; a page keeps one story for its whole life (it is keyed by the id), so its hooks never change. */
export const PARTS: Record<StoryId, Part> = {
  friends: useFriendsSlides, pyq: usePyqSlides, bitsat: useBitsatSlides, bloodline: useTrackSlides, wingfire: useTrackSlides,
  chapters: useChaptersSlides, comedk: none, wb: none, advanced: none,
};
