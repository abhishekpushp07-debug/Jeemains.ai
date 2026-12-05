// High chance chapter-wise, step 2: how the mock is made from the ticked chapters.
//   Weightage: one count for the whole mock (shared by the chapters' sizes) or a count for each subject; "Zyada ×2"
//              gives a chapter twice its share.
//   Sawaal khud chuno: the ticked chapters' questions (never their options); tap 1 to 75.
// Then the website's review (it makes no paper): each chapter's share, new and again, time and marks. "Haan, mock
// banao" makes it with the rows he saw; counts that changed meanwhile bring a fresh review (409).
import React, { useRef, useState } from "react";
import { FlatList, StyleSheet, View, useWindowDimensions } from "react-native";
import { useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useAuth } from "@/src/auth";
import { uuid } from "@/src/api/client";
import { useCached } from "@/src/useCached";
import { Empty, ErrorBox, Notice, Skeleton, T } from "@/src/components/ui";
import { DCard, DSheet, Pill, ScreenHeader } from "@/src/components/design";
import { RedTabs } from "@/src/components/RedTabs";
import { ScreenMotion } from "@/src/motion";
import { colors, space, subjectColor } from "@/src/theme";
import { NONE, Question, SHORT, SUBJECTS, Subject } from "@/src/choice/api";
import { QuestionCard, StepBar, stemWidth } from "@/src/choice/parts";
import { MoreChip } from "@/src/choice/ShuffleChapters";
import { HcQuestions, getHcQuestions } from "@/src/highchance/api";
import { CountPicker, useNote } from "@/src/highchance/parts";
import { CwAsk, CwChapter, Review, TOP, changed, makeCw, pickId, reviewCw, useCwList, useCwOpen } from "@/src/highchance/cw/api";
import { ReviewBox } from "@/src/highchance/cw/parts";
import { clearPicks, picksOf, toggleMore, togglePick, useCwTicks } from "@/src/highchance/cw/ticks";

const QUICK = [10, 15, 25, 30, 50, 75];
const MARK = 4; // the website's review: maximum = count × 4
type Way = "weightage" | "pick";
type Split = "total" | "subjects";
type Row = { head: CwChapter; n: number } | { q: Question; k: number };
const slug = (c: CwChapter) => `${c.subject.toLowerCase()}-${c.key.replace(/[^a-z0-9]+/gi, "-")}`;

export default function HcChapterwiseMake() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { user } = useAuth();
  const uid = user?.id || "";
  const gate = useCwOpen(uid);
  const list = useCwList(uid, gate.open);
  const ticks = useCwTicks(uid, list.data);
  const ticked = (list.data?.subjects || []).flatMap(x => x.chapters).filter(c => ticks.on.has(pickId(c)));
  const room = (s: Subject) => ticked.filter(c => c.subject === s).reduce((n, c) => n + c.total, 0);
  const subs = SUBJECTS.filter(s => room(s) > 0);
  const all = Math.min(TOP, list.data?.max ?? TOP, subs.reduce((n, s) => n + room(s), 0));
  const [way, setWay] = useState<Way>("weightage");
  const [split, setSplit] = useState<Split>("total");
  const [total, setTotal] = useState(30);
  const [per, setPer] = useState<Partial<Record<Subject, number>>>({});
  const totalN = Math.max(1, Math.min(total, all));
  // Each subject's count: what was set (10 at first), within its ticked chapters and the 75 of the whole mock.
  const counts = { ...NONE };
  let left = all;
  for (const s of subs) { counts[s] = Math.max(0, Math.min(per[s] ?? 10, room(s), left)); left -= counts[s]; }
  const perMost = (s: Subject) => Math.min(room(s), all - subs.reduce((n, x) => n + (x === s ? 0 : counts[x]), 0));
  const bySubject = split === "subjects" && subs.length > 1;
  const weightN = bySubject ? subs.reduce((n, s) => n + counts[s], 0) : totalN;
  const more = ticked.filter(c => ticks.more.has(pickId(c)));

  // "Sawaal khud chuno": the subjects' own lists (words or pictures, never options), only the ticked chapters' questions.
  const need = (s: Subject) => (way === "pick" && subs.includes(s) && uid ? `hc.questions.${s}` : null);
  const lists: Record<Subject, ReturnType<typeof useCached<HcQuestions>>> = {
    Physics: useCached<HcQuestions>(need("Physics"), getHcQuestions(uid, "Physics"), false),
    Chemistry: useCached<HcQuestions>(need("Chemistry"), getHcQuestions(uid, "Chemistry"), false),
    Mathematics: useCached<HcQuestions>(need("Mathematics"), getHcQuestions(uid, "Mathematics"), false),
  };
  const byId = new Map<string, Question>();
  for (const s of subs) for (const q of lists[s].data?.items || []) byId.set(q.id, q);
  const rows: Row[] = [];
  let k = 0;
  if (way === "pick") for (const c of ticked) {
    const qs = c.ids.map(id => byId.get(id)).filter((q): q is Question => !!q);
    if (!qs.length) continue;
    rows.push({ head: c, n: qs.length });
    for (const q of qs) rows.push({ q, k: k++ });
  }
  const mine = new Set(picksOf(uid));
  const picked = rows.flatMap(r => ("q" in r && mine.has(r.q.id) ? [r.q.id] : [])); // in the list's order
  const pickMost = Math.min(TOP, k);
  const qLoading = way === "pick" && subs.some(s => !lists[s].data && !lists[s].error);
  const qError = way === "pick" ? subs.map(s => lists[s].error).find(Boolean) || "" : "";
  const [full, say] = useNote();
  const width = stemWidth(useWindowDimensions().width);

  const chapters = ticked.map(c => ({ subject: c.subject, key: c.key }));
  const ask: CwAsk = way === "pick" ? { mode: "chapter_pick", chapters, question_ids: picked }
    : { mode: "weightage", chapters, more: more.map(c => ({ subject: c.subject, key: c.key })), ...(bySubject ? { counts } : { total: totalN }) };
  const asked = way === "pick" ? picked.length : weightN;

  // The review sheet: the website's own numbers before anything is made.
  const [sheet, setSheet] = useState(false);
  const [review, setReview] = useState<Review | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [stale, setStale] = useState(false); // the website said the picked questions changed: this review cannot be made
  const [fresh, setFresh] = useState("");
  const asking = useRef<CwAsk | null>(null);
  const key = useRef({ sig: "", key: "" });
  const look = async (a: CwAsk, note = "") => {
    asking.current = a;
    setReview(null); setError(""); setStale(false); setFresh(note); setBusy(true);
    try { const r = await reviewCw(a); if (asking.current === a) setReview(r); } catch (e: any) { if (asking.current === a) setError(e?.message || "Ginti abhi nahi aa paayi. Dobara try karo."); }
    if (asking.current === a) setBusy(false);
  };
  const make = async () => {
    const a = asking.current;
    if (!a || !review || busy) return;
    const sig = JSON.stringify([a, review.rows.map(r => [r.subject, r.key, r.n])]);
    if (key.current.sig !== sig) key.current = { sig, key: uuid() }; // the same key for every retry of this review
    setBusy(true); setError("");
    try {
      const id = await makeCw(a, key.current.key, review);
      setBusy(false); setSheet(false);
      if (a.mode === "chapter_pick") clearPicks(uid);
      router.push(`/set/${id}`);
    } catch (e: any) {
      setBusy(false);
      if (changed(e) && a.mode === "weightage") void look(a, e?.message || "Chune hue chapters ki ginti abhi badli hai. Nayi ginti dekh kar dobara banao.");
      else { setError(e?.message || "Mock ban nahi paaya. Dobara try karo."); if (changed(e)) setStale(true); }
    }
  };
  const back = () => (router.canGoBack() ? router.back() : router.replace("/high-chance/chapterwise"));
  const ready = gate.open && !!list.data && ticks.ready;
  const pick = (q: Question) => { if (!togglePick(uid, q.id)) say(`${TOP} sawaal ho gaye: ek mock mein isse zyada nahi. Koi hatao, tab naya chuno.`); };

  const chosen = <DCard testID="hc-cwm-chosen" style={styles.gap}>
    <View style={styles.head}>
      <T w="heavy" size={10.5} color={colors.brandText} style={styles.caps}>CHUNE HUE CHAPTERS</T>
      <Pill testID="hc-cwm-change" size="sm" kind="outline" label="Badlo" onPress={back} />
    </View>
    <T testID="hc-cwm-chosen-line" w="bold" size={14}>{subs.map(s => `${SHORT[s]} ${ticked.filter(c => c.subject === s).length}`).join(" · ")} · {subs.reduce((n, s) => n + room(s), 0)} sawaal</T>
  </DCard>;

  const weightage = <>
    <DCard testID="hc-cwm-count" style={styles.gap}>
      <View style={styles.head}>
        <T w="heavy" size={10.5} color={colors.brandText} style={styles.caps}>KITNE SAWAAL</T>
        <T testID="hc-cwm-most" size={12} color={colors.muted}>Max {all}</T>
      </View>
      {subs.length > 1 ? <RedTabs prefix="hc-cwm-split" value={split} onChange={setSplit} items={[{ key: "total", label: "Poore mock ki ginti" }, { key: "subjects", label: "Har subject alag" }]} /> : null}
      {bySubject ? subs.map(s => <View key={s} testID={`hc-cwm-subject-${s.toLowerCase()}`} style={styles.gapSm}>
        <View style={styles.head}>
          <View style={styles.row}><View style={[styles.dot, { backgroundColor: subjectColor(s) }]} /><T w="bold" size={14}>{SHORT[s]}</T></View>
          <T size={12} color={colors.muted}>{room(s)} mein se</T>
        </View>
        <CountPicker id={`hc-cwm-count-${s.toLowerCase()}`} value={counts[s]} least={0} most={perMost(s)} quick={[]} note="sawaal" onChange={n => setPer(p => ({ ...p, [s]: n }))} />
      </View>) : <CountPicker id="hc-cwm-total" value={totalN} least={1} most={all} quick={QUICK} note="sawaal" onChange={setTotal} />}
      <T size={12.5} color={colors.muted} style={styles.lh}>Har chapter ko uske sawaalon ke hisaab se hissa milta hai. Pehle woh sawaal aate hain jo aapne kisi High chance mock mein nahi kiye.</T>
    </DCard>
    <DCard testID="hc-cwm-more" style={styles.gap}>
      <T w="heavy" size={10.5} color={colors.brandText} style={styles.caps}>ZYADA ×2</T>
      <T size={12.5} color={colors.muted} style={styles.lh}>Kisi chapter ko dugna hissa dena ho to us par “Zyada ×2” lagao.</T>
      {ticked.map(c => <View key={pickId(c)} testID={`hc-cwm-more-${slug(c)}`} style={styles.moreRow}>
        <View style={[styles.dot, { backgroundColor: subjectColor(c.subject) }]} />
        <View style={styles.grow}>
          <T w="bold" size={13.5} numberOfLines={2}>{c.name}</T>
          <T size={11.5} color={colors.muted}>{c.total} sawaal</T>
        </View>
        <MoreChip testID={`hc-cwm-more-${slug(c)}-chip`} on={ticks.more.has(pickId(c))} onPress={() => toggleMore(uid, pickId(c))} />
      </View>)}
    </DCard>
  </>;

  return <ScreenMotion>
    <View testID="hc-cwm-screen" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
      <ScreenHeader testID="hc-cwm-header" title="Apna mock" eyebrow="High chance · Chapter-wise" backTestID="hc-cwm-back" onBack={back} />
      <FlatList testID="hc-cwm-list" data={ready && ticked.length && way === "pick" ? rows : []} keyExtractor={r => ("q" in r ? r.q.id : "head-" + pickId(r.head))} extraData={picked.length}
        renderItem={({ item }) => ("q" in item ? <QuestionCard q={item.q} k={item.k} on={mine.has(item.q.id)} width={width} onToggle={pick} />
          : <View testID={`hc-cwm-head-${slug(item.head)}`} style={styles.chapterHead}>
            <View style={[styles.dot, { backgroundColor: subjectColor(item.head.subject) }]} />
            <T w="bold" size={11.5} color={colors.custom_eyebrow} style={[styles.caps, styles.grow]} numberOfLines={1}>{item.head.name.toUpperCase()}</T>
            <T size={11.5} color={colors.muted}>{item.n}</T>
          </View>)}
        initialNumToRender={6} maxToRenderPerBatch={6} windowSize={7} showsVerticalScrollIndicator={false}
        contentContainerStyle={{ paddingHorizontal: space.lg, paddingBottom: space.xl, gap: space.md }}
        ListHeaderComponent={<View style={styles.top}>
          {gate.known && !gate.open ? <Empty testID="hc-cwm-closed" icon="clock-outline" title="Chapter-wise abhi shuru nahi hua." action={<Pill testID="hc-cwm-closed-back" kind="outline" label="Wapas" onPress={() => router.replace("/exam/jee-main")} />} /> : null}
          <ErrorBox testID="hc-cwm-error" error={list.error} retry={list.reload} />
          {!ready && !(gate.known && !gate.open) && !list.error ? <View style={styles.gap}><Skeleton h={90} /><Skeleton h={200} /></View> : null}
          {ready && !ticked.length ? <Empty testID="hc-cwm-none" icon="book-check-outline" title="Pehle chapters chuno"
            action={<Pill testID="hc-cwm-none-go" kind="brand" label="Chapters chuno" onPress={() => router.replace("/high-chance/chapterwise")} />} /> : null}
          {ready && ticked.length ? <>
            {chosen}
            <RedTabs prefix="hc-cwm-way" value={way} onChange={setWay} items={[{ key: "weightage", label: "Weightage" }, { key: "pick", label: "Sawaal khud chuno" }]} />
            {way === "weightage" ? weightage : <>
              <T testID="hc-cwm-pick-hint" size={12.5} color={colors.muted} style={styles.lh}>Yahan sirf sawaal hain, options mock mein milenge. Tap karke 1 se {pickMost || TOP} sawaal chuno.</T>
              <ErrorBox testID="hc-cwm-questions-error" error={qError} retry={() => subs.forEach(s => lists[s].reload())} />
              {qLoading ? <View style={styles.gap}><Skeleton h={96} /><Skeleton h={96} /></View> : null}
              {!qLoading && !qError && !rows.length ? <Empty testID="hc-cwm-questions-empty" title="In chapters ke sawaal abhi yahan nahi mile" body="Thodi der mein dobara dekho." /> : null}
            </>}
          </> : null}
        </View>} />
      {full ? <View style={styles.full}><Notice testID="hc-cwm-full" tone="warning">{full}</Notice></View> : null}
      {ready && ticked.length ? <StepBar testID="hc-cwm-bar" big={way === "pick" ? `${picked.length} / ${pickMost || TOP} sawaal` : `${weightN} sawaal · ${weightN * MARK} marks`}
        small={way === "pick" ? (picked.length ? `${picked.length * MARK} marks` : "Tap karke sawaal chuno") : `${ticked.length} chapters${more.length ? ` · ${more.length} Zyada ×2` : ""}`}
        label="Review dekho" disabled={!asked} onPress={() => { setSheet(true); void look(ask); }} /> : null}
      <DSheet testID="hc-cwm-sheet" visible={sheet} onClose={() => { if (!busy || !review) setSheet(false); }} title="Aapka chapter-wise mock">
        {fresh ? <Notice testID="hc-cwm-fresh" tone="warning">{fresh}</Notice> : null}
        {review ? <ReviewBox testID="hc-cwm-review" review={review} /> : busy ? <View testID="hc-cwm-review-loading" style={styles.gap}><Skeleton h={60} /><Skeleton h={60} /></View> : null}
        {error ? <Notice testID="hc-cwm-sheet-error" tone="error">{error}</Notice> : null}
        {error && !review ? <Pill testID="hc-cwm-retry" kind="outline" label="Dobara try karo" onPress={() => asking.current && void look(asking.current)} /> : null}
        <Pill testID="hc-cwm-make" size="lg" icon="bullseye-arrow" label="Haan, mock banao" busy={busy && !!review} disabled={!review || busy || stale} onPress={() => void make()} />
        <Pill testID="hc-cwm-sheet-back" kind="outline" label={way === "pick" ? "Aur sawaal chuno" : "Ginti badlo"} disabled={busy && !!review} onPress={() => setSheet(false)} />
      </DSheet>
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.surface },
  top: { gap: space.md, paddingBottom: space.xs },
  gap: { gap: space.md },
  gapSm: { gap: space.sm },
  head: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: space.sm },
  row: { flexDirection: "row", alignItems: "center", gap: space.sm },
  caps: { letterSpacing: 1.3 },
  lh: { lineHeight: 18 },
  grow: { flex: 1, minWidth: 0 },
  dot: { width: 8, height: 8, borderRadius: 4 },
  moreRow: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 52, paddingVertical: 6, borderTopWidth: 1, borderTopColor: colors.custom_cardLine },
  chapterHead: { flexDirection: "row", alignItems: "center", gap: space.sm, paddingTop: space.sm },
  full: { paddingHorizontal: space.lg, paddingBottom: space.sm },
});
