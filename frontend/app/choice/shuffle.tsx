// Student Choice, step 2 of 2, the quick way: "Random sawaal". The chapters are ticked (step 1); here the student only
// says how many questions: a total (shared out equally over the subjects that have a ticked chapter), or so many of
// each subject. jeelive.ai picks them at random from those chapters and makes the paper (door C, mode "shuffle"); its
// page opens, and from there it is an ordinary paper. Open only while the bank says `shuffle` (src/choice/shuffle.ts).
// The ticked chapters stay ticked, so the next random paper from them is one tap away. A subject can be added, and any
// subject's chapters added or taken away, right here in a sheet (src/choice/ChapterSheet.tsx), with no going back.
import React, { useEffect, useMemo, useRef, useState } from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import { Redirect, useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useAuth } from "@/src/auth";
import { ApiError, uuid } from "@/src/api/client";
import { ErrorBox, Icon, Notice, Press, Skeleton, T } from "@/src/components/ui";
import { DCard, DSheet, Pill, ScreenHeader } from "@/src/components/design";
import { RedTabs } from "@/src/components/RedTabs";
import { ScreenMotion } from "@/src/motion";
import { colors, space, subjectColor } from "@/src/theme";
import { Counts, NONE, SHORT, SUBJECTS, Subject, makePaper, paperMinutes, splitMinutes, timeLabel, totalOf } from "@/src/choice/api";
import { ChoiceHero, ON_HERO, heroStyles } from "@/src/choice/looks";
import { Makeup, StepBar, useBank } from "@/src/choice/parts";
import { ChapterList } from "@/src/choice/ShuffleChapters";
import { ChapterSheet } from "@/src/choice/ChapterSheet";
import { Glyph } from "@/src/components/Glyph";
import { marks, setFixed, toggleMore, useMarks } from "@/src/choice/marks";
import { fixedTop, marksFor, planAsk, planOf } from "@/src/choice/plan";
import { bump, fit, quickTotals, spread } from "@/src/choice/shuffle";
import { choiceLoaded, chosenChapters, useChoice } from "@/src/choice/store";

const TINY: Record<Subject, string> = { Physics: "Phy", Chemistry: "Chem", Mathematics: "Maths" };
const STEPS = [-5, -1, 1, 5];
/** "Physics", "Physics aur Maths", "Physics, Chemistry aur Maths" */
const named = (subjects: Subject[]) => subjects.map(s => SHORT[s]).join(", ").replace(/, ([^,]+)$/, " aur $1");
// The website does not make these papers yet (its door does not know the way).
const CLOSED = "Random sawaal abhi jeelive.ai se jud raha hai. Thodi der mein yeh khul jayega; aapke chapters aur ginti yahin rahenge.";

/** − 5, − 1, the number with a short word under it, + 1, + 5. A button rests when nothing can be taken or added that way
 *  (`least` = the count's floor: the questions its chapters were given one by one). */
function Stepper({ id, value, most, least = 0, note, onStep }: { id: string; value: number; most: number; least?: number; note: string; onStep: (by: number) => void }) {
  const button = (by: number) => {
    const off = by < 0 ? value <= least : value >= most;
    return <Press key={by} testID={`${id}-${by < 0 ? "less" : "more"}${Math.abs(by)}`} disabled={off} onPress={() => onStep(by)}
      accessibilityLabel={`${Math.abs(by)} sawaal ${by < 0 ? "kam" : "zyada"}`} style={styles.step}>
      {Math.abs(by) === 1 ? <Icon name={by < 0 ? "minus" : "plus"} size={20} color={colors.onSurface} />
        : <T w="heavy" size={13}>{by < 0 ? "−5" : "+5"}</T>}
    </Press>;
  };
  return <View style={styles.stepper}>
    {STEPS.slice(0, 2).map(button)}
    <View style={styles.value}>
      <T testID={`${id}-value`} w="heavy" size={22}>{value}</T>
      <T testID={`${id}-note`} size={11.5} color={colors.muted} numberOfLines={1}>{note}</T>
    </View>
    {STEPS.slice(2).map(button)}
  </View>;
}

export default function RandomFromChapters() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { user } = useAuth();
  const res = useBank(user?.id);
  const version = useChoice(user?.id);
  const bank = res.data?.ready ? res.data : null;
  // What the ticked chapters can give, subject by subject (only chapters the bank still has count).
  const marked = useMarks();
  const plan = useMemo(() => planOf(bank || { subjects: [], max_questions: 0, max_per_subject: null }, chosenChapters(), marks(), { more: !!bank?.shuffle_more, exact: !!bank?.shuffle_exact }), [bank, version, marked]); // eslint-disable-line react-hooks/exhaustive-deps
  const pool = plan.pool, floor = plan.floor; // floor = each subject's chapters' own counts added up
  const [shown, setShown] = useState<Partial<Record<Subject, boolean>>>({}); // the subjects whose chapter list is open
  const [counts, setCounts] = useState<Counts>({ ...NONE });
  // A chapter unticked (or a smaller bank) can leave fewer questions than were asked for, and a chapter's own count
  // can ask for more than its subject had: the counts follow.
  useEffect(() => { setCounts(c => { const next = fit(c, pool, floor); return SUBJECTS.every(s => next[s] === c[s]) ? c : next; }); }, [pool, floor]);
  const [review, setReview] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  // The subject whose chapters are open in the sheet; `edited` = chapters were changed here, so even with none left
  // the screen stays (to add some back) instead of sending the student to step 1.
  const [sheet, setSheet] = useState<Subject | null>(null);
  const [edited, setEdited] = useState(false);
  const openSheet = (s: Subject) => { setEdited(true); setSheet(s); };
  const asked = useRef({ sig: "", key: "" });

  const total = totalOf(counts);
  const mine = SUBJECTS.filter(s => pool.room[s] > 0);
  const chapters = SUBJECTS.reduce((n, s) => n + pool.ids[s].length, 0);
  const quick = quickTotals(pool, floor);
  // The marks that count for this paper, as the sheet names them: the chapters with their own count, the "Zyada ×2" ones.
  const said = marksFor(counts, plan);
  const pakke = SUBJECTS.flatMap(s => (said.exact[s] || []).map(r => `${r.title} (${r.fixed})`));
  const zyada = SUBJECTS.flatMap(s => (said.more[s] || []).map(r => r.title));
  const lists = !!bank && (!!bank.shuffle_more || !!bank.shuffle_exact);
  async function make() {
    if (!bank || !total || busy) return;
    const ask = planAsk(counts, plan), sig = JSON.stringify(ask);
    if (asked.current.sig !== sig) asked.current = { sig, key: uuid() }; // the same key for every retry of this one paper
    setBusy(true); setError("");
    try {
      const paper = await makePaper(ask, asked.current.key);
      setReview(false);
      router.dismissTo("/choice");
      router.push(`/set/${paper}`);
    } catch (e: any) {
      // The owner's preview look: whatever the website's door says today (it does not know this way yet), say the plain truth.
      const shut = e instanceof ApiError && (e.status === 404 || e.status === 405 || (!!bank.shuffle_look && e.status >= 400 && e.status < 500 && e.status !== 401));
      setError(shut ? CLOSED : e?.message || "Paper ban nahi paaya. Dobara try karo.");
      setBusy(false);
    }
  }

  // Opened without a ticked chapter (a refreshed page), or while the website does not make these papers: back to step 1.
  if (res.data && choiceLoaded() && (!bank || !bank.shuffle || (!pool.most && !edited)) && !busy) return <Redirect href={bank ? "/choice/pick" : "/choice"} />;
  const share = bank ? splitMinutes(counts, bank.minutes) : NONE;
  const note = typeof bank?.shuffle_note === "string" ? bank.shuffle_note.trim().slice(0, 240) : "";
  const others = SUBJECTS.filter(s => !mine.includes(s)); // subjects that can be added
  const adder = bank ? <DCard testID="choice-shuffle-add" style={{ gap: space.md }}>
    <T w="heavy" size={10.5} color={colors.brandText} style={styles.kicker}>{mine.length ? "AUR SUBJECT JODO" : "SUBJECT CHUNO"}</T>
    <T testID="choice-shuffle-missing" size={12.5} color={colors.muted} style={{ lineHeight: 18 }}>{named(others)} ka koi chapter nahi chuna hai{mine.length ? ", isliye wahan se sawaal nahi aayenge" : ""}. Chahein to yahin jod lo:</T>
    <View style={others.length > 2 ? styles.addsCol : styles.adds}>
      {others.map(s => <Pill key={s} testID={`choice-shuffle-add-${s.toLowerCase()}`} kind="outline" icon="plus" label={SHORT[s]} ink={subjectColor(s)}
        accessibilityLabel={`${SHORT[s]} jodo: uske chapters chuno`} onPress={() => openSheet(s)} style={others.length > 2 ? null : styles.add} />)}
    </View>
  </DCard> : null;
  return <ScreenMotion>
    <View testID="choice-shuffle-screen" style={{ flex: 1, backgroundColor: colors.surface, paddingTop: insets.top + space.sm }}>
      <ScreenHeader testID="choice-shuffle-header" title="Random sawaal" eyebrow="Student Choice · Step 2 of 2" backTestID="choice-shuffle-back"
        onBack={() => (router.canGoBack() ? router.back() : router.replace("/choice/pick"))} />
      <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: space.lg, paddingBottom: space.xl, gap: space.md }}>
        <ErrorBox testID="choice-shuffle-bank-error" error={res.error} retry={res.reload} />
        {!bank || (!pool.most && !edited) ? (res.error ? null : <View testID="choice-shuffle-loading" style={{ gap: space.sm }}><Skeleton h={150} /><Skeleton h={170} /><Skeleton h={120} /></View>) : !pool.most ? <>
          <Notice testID="choice-shuffle-none" tone="info">Abhi koi chapter nahi chuna. Neeche subject chuno aur uske chapters tick karo: sawaal unhi se random aayenge.</Notice>
          {adder}
        </> : <>
          <ChoiceHero testID="choice-shuffle-hero">
            <T w="heavy" size={11} color={ON_HERO.soft} style={heroStyles.kicker}>CHUNE HUE CHAPTERS SE</T>
            <T w="heavy" size={22} color={ON_HERO.ink}>Bas ginti batao.</T>
            <T testID="choice-shuffle-intro" size={13} color={ON_HERO.soft} style={{ lineHeight: 19 }}>Aapke chune {chapters} chapter{chapters === 1 ? "" : "s"} mein se sawaal random aayenge. Yahan sawaal nahi dikhte: seedha paper banta hai.</T>
            <View style={heroStyles.counts}>
              {mine.map((s, i) => <View key={s} style={[heroStyles.count, i > 0 && heroStyles.countLine]}>
                <T testID={`choice-shuffle-room-${s.toLowerCase()}`} w="heavy" size={18} color={ON_HERO.ink}>{pool.room[s]}</T>
                <T size={11} color={ON_HERO.soft} numberOfLines={1}>{SHORT[s]} · {pool.ids[s].length} ch.</T>
              </View>)}
            </View>
          </ChoiceHero>
          {bank.shuffle_look ? <Notice testID="choice-shuffle-look" tone="warning">PREVIEW: yeh screen abhi sirf dekhne ke liye khuli hai. Paper jeelive.ai banayega, jab website ka yeh hissa ban jayega.</Notice> : null}

          <DCard testID="choice-shuffle-total" style={{ gap: space.md }}>
            <View style={styles.head}>
              <T w="heavy" size={10.5} color={colors.brandText} style={styles.kicker}>POORA PAPER · KITNE SAWAAL</T>
              <T testID="choice-shuffle-most" size={12} color={colors.muted}>Max {pool.most}</T>
            </View>
            {quick.length ? <RedTabs prefix="choice-shuffle-quick" value={String(total)} onChange={k => setCounts(spread(Number(k), pool, floor))} items={quick.map(n => ({ key: String(n), label: String(n) }))} /> : null}
            <Stepper id="choice-shuffle-all" value={total} most={pool.most} least={totalOf(floor)} onStep={by => setCounts(spread(total + by, pool, floor))} note="sawaal" />
            {total ? <T testID="choice-shuffle-time" w="bold" size={13} style={styles.time}>{timeLabel(paperMinutes(counts, bank.minutes))} · {total * bank.marks.correct} marks</T> : null}
            {mine.length > 1 ? <T testID="choice-shuffle-total-hint" size={12} color={colors.muted} style={{ lineHeight: 17 }}>Yeh total {named(mine)} mein barabar bant-ta hai. Neeche har subject ki ginti alag se badal sakte ho.{totalOf(floor) ? " Kisi subject ko uski pakki ginti se kam nahi milta." : ""}</T> : null}
          </DCard>

          <DCard testID="choice-shuffle-subjects" style={{ gap: 0, paddingVertical: space.xs }}>
            {mine.map((s, i) => <View key={s} testID={`choice-shuffle-${s.toLowerCase()}`} style={[styles.subject, i > 0 && styles.line]}>
              <View style={styles.head}>
                <View style={styles.name}>
                  <View style={[styles.dot, { backgroundColor: subjectColor(s) }]} />
                  <T w="heavy" size={15}>{SHORT[s]}</T>
                  <T size={12} color={colors.muted} numberOfLines={1} style={{ flexShrink: 1 }}>· {pool.ids[s].length} chapter{pool.ids[s].length === 1 ? "" : "s"}</T>
                </View>
                <T testID={`choice-shuffle-${s.toLowerCase()}-most`} size={12} color={colors.muted}>Max {pool.room[s]}</T>
              </View>
              <Stepper id={`choice-shuffle-${s.toLowerCase()}`} value={counts[s]} most={Math.min(pool.room[s], pool.most - (total - counts[s]))} least={floor[s]} onStep={by => setCounts(c => bump(c, s, by, pool, floor))}
                note={counts[s] ? timeLabel(share[s]) : "sawaal"} />
              <Press testID={`choice-shuffle-${s.toLowerCase()}-edit`} onPress={() => openSheet(s)} scaleTo={0.98} haptic={false}
                accessibilityLabel={`${SHORT[s]} ke chapters jodo ya hatao`} style={styles.edit}>
                <Glyph name="pencil-outline" size={17} color={colors.brandText} stroke={1.9} />
                <T w="bold" size={13} color={colors.brandText} style={{ flex: 1 }}>Chapters jodo ya hatao</T>
                <Glyph name="chevron-right" size={18} color={colors.brandText} stroke={1.9} />
              </Press>
              {lists ? <ChapterList subject={s} rows={plan.rows[s]} open={!!shown[s]} onOpen={() => setShown(o => ({ ...o, [s]: !o[s] }))} onMore={toggleMore}
                exact={!!bank.shuffle_exact} top={r => fixedTop(r, s, counts, plan, bank)} onFixed={setFixed} /> : null}
            </View>)}
          </DCard>
          {bank.shuffle_exact ? <T testID="choice-shuffle-exact-hint" size={12.5} color={colors.muted} style={{ lineHeight: 18 }}>Pakki ginti: subject ke neeche Chapters kholo aur kisi chapter ko − / + se apni ginti do. Theek utne sawaal usi chapter se aayenge; subject ke baaki sawaal sirf uske random chapters se aate hain.</T> : null}
          {bank.shuffle_more ? <T testID="choice-shuffle-more-hint" size={12.5} color={colors.muted} style={{ lineHeight: 18 }}>“Zyada ×2”: subject ke neeche Chapters kholo aur kisi random chapter par lagao. Us chapter ke har sawaal ka chance, usi subject ke doosre random chapters se dugna ho jata hai. Ginti pakki nahi hoti.</T> : null}
          {others.length ? adder : null}
          {note ? <T testID="choice-shuffle-note" size={12.5} color={colors.custom_softText} style={{ lineHeight: 18 }}>{note}</T> : null}
        </>}
      </ScrollView>
      {bank && pool.most ? <StepBar testID="choice-shuffle-bar" big={total ? `${total} sawaal · ${timeLabel(paperMinutes(counts, bank.minutes))}` : "Ginti chuno"}
        small={total ? SUBJECTS.filter(s => counts[s]).map(s => `${TINY[s]} ${counts[s]}`).join(" · ") : "Upar ginti chuno"}
        label="Paper banao" disabled={!total} onPress={() => { setError(""); setReview(true); }} /> : null}
      {bank ? <DSheet testID="choice-shuffle-sheet" visible={review} onClose={() => { if (!busy) setReview(false); }} title="Aapka paper">
        <Makeup testID="choice-shuffle-makeup" counts={counts} bank={bank} />
        {pakke.length ? <T testID="choice-shuffle-sheet-exact" size={13} color={colors.custom_softText} style={{ lineHeight: 20 }}><T w="heavy" size={13}>Pakki ginti: </T>{pakke.join(", ")}</T> : null}
        {zyada.length ? <T testID="choice-shuffle-sheet-more" size={13} color={colors.custom_softText} style={{ lineHeight: 20 }}><T w="heavy" size={13}>Zyada ×2 (dugna chance): </T>{zyada.join(", ")}</T> : null}
        <T testID="choice-shuffle-rule" size={13} color={colors.custom_softText} style={{ lineHeight: 20 }}>
          Poore {total * bank.marks.correct} marks. Sahi jawab +{bank.marks.correct}, galat {bank.marks.wrong}, chhoda hua 0. Sawaal aapke chune chapters se random aayenge; paper Physics, Chemistry, Maths ke order mein banega. Result, analysis aur solutions har paper ki tarah milenge.
        </T>
        {error ? <Notice testID="choice-shuffle-error" tone="error">{error}</Notice> : null}
        <Pill testID="choice-shuffle-make" size="lg" icon="shuffle-variant" label="Haan, paper banao" busy={busy} onPress={make} />
        <Pill testID="choice-shuffle-edit" kind="outline" label="Ginti badlo" disabled={busy} onPress={() => setReview(false)} />
      </DSheet> : null}
      {bank ? <ChapterSheet bank={bank} subject={sheet} onClose={() => setSheet(null)} /> : null}
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  head: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: space.sm },
  kicker: { letterSpacing: 1.4 },
  name: { flexDirection: "row", alignItems: "center", gap: 8, flex: 1, minWidth: 0 },
  dot: { width: 8, height: 8, borderRadius: 4 },
  subject: { gap: space.sm, paddingVertical: space.md },
  line: { borderTopWidth: 1, borderTopColor: colors.custom_cardLine },
  stepper: { flexDirection: "row", alignItems: "center", gap: 6 },
  step: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_card, alignItems: "center", justifyContent: "center" },
  value: { flex: 1, minWidth: 0, alignItems: "center" },
  time: { textAlign: "center" },
  edit: { flexDirection: "row", alignItems: "center", gap: 8, minHeight: 44 },
  adds: { flexDirection: "row", gap: space.sm },
  addsCol: { gap: space.sm }, // all three to add (nothing chosen): one under the other, so "Chemistry" is never cut
  add: { flex: 1, minWidth: 0, paddingHorizontal: 10 },
});
