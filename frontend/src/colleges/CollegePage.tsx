// Phase 32 (REQ-821/822): one fixed College page for every college: full-bleed hero, the 3 ranking badges, actions
// (Dream / Compare / Cut off), the 10 section cards with their pictures and credits, then sources. Tap a card: the reader.
import { LinearGradient } from "expo-linear-gradient";
import { router } from "expo-router";
import { ActivityIndicator, Linking, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, PressScale, RoundButton, tapFeedback } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { toggleCollege, useCompareColleges } from "@/src/jl/rank/colleges";
import { Screen } from "@/src/layout/Screen";
import { fonts, radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { College, EXAM_LABEL, NA, SECTION_TITLE, SECTIONS, useCollege, useDream } from "./api";
import { place } from "./CollegesHome";
import { Chip, Cover, CreditLine, Photo, Rise, Tag } from "./parts";

const inr = (v: unknown) => (typeof v === "number" ? `₹${v.toLocaleString("en-IN")}` : NA);
const lpa = (v: unknown) => (typeof v === "number" ? `${v} LPA` : NA);
const NOT_RANKED = "Not ranked";
const SOON = "Jald aa raha hai";
/** A ranking as shown: "#3 · 2025"; "Not ranked" only when the owner's file says exactly that; null when it is "Not found"
 * or missing (shown as "—" with "Jald aa raha hai", never as "Not ranked"). */
const rank = (r?: { rank: unknown; year: unknown }) => (!r || r.rank == null || r.rank === "" || r.rank === NA ? null
  : r.rank === NOT_RANKED ? NOT_RANKED : `#${r.rank}${r.year ? ` · ${r.year}` : ""}`);

/** The few key facts a section card shows (the reader shows everything). */
export function facts(name: string, d: any): string[] {
  if (!d) return [];
  if (name === "rankings") return ["NIRF", "India Today", "QS World"].map((k) => `${k}: ${rank(d[k]) ?? "—"}`); // "—" tiles add "Jald aa raha hai"
  if (name === "fees") return d.by_course
    ? d.by_course.slice(0, 3).map((b: any) => `${b.branch}: ${inr(b.fee_per_year_inr)} / yr`)
    : [`Tuition: ${inr(d.tuition_per_year_inr)} / yr`, `Hostel & mess: ${inr(d.hostel_mess_per_year_inr)} / yr`, `One-time: ${inr(d.one_time_admission_inr)}`];
  if (name === "placements") return [`Median: ${lpa(d.median_lpa)}`, `Highest: ${lpa(d.highest_lpa)}`, `Placed: ${typeof d.percent_placed === "number" ? `${d.percent_placed}%` : NA}`];
  if (name === "cutoffs") {
    const first = d.rows?.[0]?.category;
    return (d.rows ?? []).filter((r: any) => r.category === first).slice(0, 3)
      .map((r: any) => `${r.exam} · ${r.branch}: ${r.closing_rank ?? r.closing_score} (${r.category}, ${r.round} ${r.year})`);
  }
  if (name === "about" && d.facts) return Object.entries(d.facts).map(([k, v]) => `${k}: ${v}`);
  return [];
}

export function CollegePage({ id }: { id: string }) {
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const { c, error, retry } = useCollege(id);
  if (!c) return <Screen testID="college-page" opaque>
    <View style={[styles.center, { paddingTop: insets.top + space.xl }]}>
      {error ? <><T tone="secondary" testID="college-error">{error}</T><Chip testID="college-retry" label="Retry" on onPress={retry} /></> : <ActivityIndicator testID="college-loading" color={colors.iconMuted} />}
    </View>
  </Screen>;
  const r = c.sections.rankings?.data;
  return <Screen testID="college-page" opaque>
    <ScrollView testID="college-scroll" contentContainerStyle={{ paddingBottom: insets.bottom + space.xl }}>
      <View style={styles.hero}>
        <Photo pic={c.hero} size="full" style={StyleSheet.absoluteFill} testID="college-hero" />
        <LinearGradient colors={["rgba(6,10,28,0.15)", "rgba(6,10,28,0)", "rgba(6,10,28,0.78)"]} style={StyleSheet.absoluteFill} />
        <View style={[styles.heroTop, { paddingTop: insets.top + space.sm }]}>
          <RoundButton icon="chevronLeft" testID="college-back" accessibilityLabel="Back" onPress={() => (router.canGoBack() ? router.back() : router.replace("/colleges"))} />
        </View>
        <View style={styles.heroText}>
          <Rise i={0}><T variant="eyebrow" style={styles.whiteSoft}>{c.type.toUpperCase()} · {place(c).toUpperCase()}</T></Rise>
          <Rise i={1}><T style={[styles.name, styles.white]} testID="college-short">{c.short}</T></Rise>
          {c.name !== c.short ? <Rise i={2}><T variant="callout" style={styles.whiteSoft} testID="college-name">{c.name}</T></Rise> : null}
          <CreditLine pic={c.hero} testID="college-hero-credit" onPhoto />
        </View>
      </View>
      <View style={styles.body}>
        <Rise i={2} style={styles.tags}>{c.exams.map((e) => <Tag key={e} label={EXAM_LABEL[e]} testID={`college-exam-${e}`} />)}</Rise>
        <Rise i={3}><View testID="college-badges" style={styles.badges}>
          {(["NIRF", "India Today", "QS World"] as const).map((k) => {
            const shown = r ? rank(r[k]) : null;
            const v = shown && shown !== NOT_RANKED ? shown.split(" · ")[0] : null;
            const slug = k.replace(/\s/g, "-").toLowerCase();
            return <View key={k} testID={`college-badge-${slug}`} style={styles.badge}>
              <View style={[styles.medal, { borderColor: v ? colors.brandPrimary : colors.hairline, backgroundColor: colors.glassTop }]}>
                <View style={[styles.medalInner, { borderColor: colors.rimBright }]} />
                <T testID={`college-badge-${slug}-value`} style={[styles.medalNum, { color: v ? colors.text : colors.textTertiary }]}>{v ?? "—"}</T>
              </View>
              <T variant="eyebrow" tone="secondary" style={styles.center1}>{k.toUpperCase()}</T>
              <T testID={`college-badge-${slug}-note`} variant="caption" tone="tertiary" style={styles.center1}>{v ? String(r?.[k]?.year ?? "") : shown === NOT_RANKED ? NOT_RANKED : SOON}</T>
            </View>;
          })}
        </View></Rise>
        <Rise i={4}><Actions c={c} /></Rise>
        {SECTIONS.map((s, i) => <Rise key={s} i={5 + i}><SectionCard c={c} name={s} index={i} /></Rise>)}
        <View testID="college-footer" style={{ gap: space.sm }}>
          <T variant="eyebrow" tone="secondary">SOURCES</T>
          {c.sources.slice(0, 8).map((u) => <PressScale key={u} onPress={() => Linking.openURL(u)} testID="college-source"><T variant="caption" tone="secondary">{u}</T></PressScale>)}
          <T variant="caption" tone="tertiary">{c.last_updated ? `Last checked ${c.last_updated.slice(0, 10)}. ` : ""}Numbers are previous-year / estimates, guarantee nahi.</T>
        </View>
      </View>
    </ScrollView>
  </Screen>;
}

function Actions({ c }: { c: College }) {
  const { colors } = useTheme();
  const { dream, set } = useDream();
  const list = useCompareColleges();
  const mine = dream.college_id === c.id;
  const ex = (["jee", "comedk", "bitsat"] as const).find((e) => c.rank_ids?.[e]);
  const cmpId = ex ? `${ex}-${c.rank_ids[ex]}` : null;
  const inCmp = !!cmpId && list.some((x) => x.id === cmpId);
  const rx = (["jee", "adv", "comedk", "bitsat", "wb"] as const).find((e) => c.rank_ids?.[e]); // REQ-822: the dream has Rank data
  return <View style={styles.actions}>
    <PressScale testID="college-dream" onPress={() => { tapFeedback(); void set(mine ? null : { ...c, hero: c.hero }); }} accessibilityRole="button" accessibilityState={{ selected: mine }}
      style={[styles.primary, { borderColor: mine ? colors.success : colors.ctaRim }]}>
      {mine ? <View style={[StyleSheet.absoluteFill, { backgroundColor: colors.success }]} />
        : <LinearGradient colors={[colors.ctaFillTop, colors.ctaFill]} style={StyleSheet.absoluteFill} />}
      <Icon name={mine ? "check" : "target"} size={18} color={mine ? colors.onSuccess : colors.ctaLabel} />
      <T variant="headline" style={{ color: mine ? colors.onSuccess : colors.ctaLabel }}>{mine ? "Dream hai ✓" : "Dream banao"}</T>
    </PressScale>
    <View style={styles.actionRow}>
      {cmpId && ex ? <Pill testID="college-compare" icon={inCmp ? "check" : "plus"} label={inCmp ? "In Compare" : "Compare"} on={inCmp}
        onPress={() => toggleCollege({ id: cmpId, exam: ex, key: c.rank_ids[ex], title: c.short, sub: `${c.type} · ${place(c)}` })} /> : null}
      {Object.keys(c.rank_ids ?? {}).length ? <Pill testID="college-open-cutoff" icon="arrowUpRight" label="Cut off" on={false} onPress={() => router.navigate("/rank?tool=cutoff")} /> : null}
    </View>
    {mine && rx ? <PressScale testID="college-branch-dream" accessibilityRole="link" style={styles.link}
      onPress={() => { tapFeedback(); router.navigate(`/rank?tool=college${rx === "jee" ? "" : `&exam=${rx}`}&at=${Date.now()}`); }}>
      <Icon name="star" size={14} color={colors.brandPrimary} />
      <T variant="label" style={{ color: colors.brandPrimary }}>Branch Dream Rank mein set karo</T>
      <Icon name="arrowRight" size={14} color={colors.brandPrimary} />
    </PressScale> : null}
  </View>;
}

/** A secondary action: an outlined glass pill; the pair sits side by side under the primary Dream button. */
function Pill({ label, icon, on, onPress, testID }: { label: string; icon: IconName; on: boolean; onPress: () => void; testID: string }) {
  const { colors } = useTheme();
  return <View style={{ flex: 1 }}><PressScale testID={testID} onPress={() => { tapFeedback(); onPress(); }} accessibilityRole="button" accessibilityState={{ selected: on }}
    style={[styles.pill, { backgroundColor: colors.glassTop, borderColor: on ? colors.brandPrimary : colors.border }]}>
    <Icon name={icon} size={15} color={on ? colors.brandPrimary : colors.text} />
    <T variant="label" numberOfLines={1}>{label}</T>
  </PressScale></View>;
}

/** A section's reading content: summary in a larger reading size, refined bullets, key facts as label / value tiles. */
export function SectionBody({ name, d, points = 99, tiles = 99 }: { name: string; d: any; points?: number; tiles?: number }) {
  const { colors } = useTheme();
  const list: string[] = Array.isArray(d.points) ? d.points.slice(0, points) : [];
  const f = facts(name, d).slice(0, tiles);
  return <View style={styles.sBody}>
    {d.summary && d.summary !== NA ? <T variant="body" style={styles.summary}>{d.summary}</T> : null}
    {list.length ? <View style={styles.points}>{list.map((p) => <View key={p} style={styles.point}>
      <View style={[styles.dot, { backgroundColor: colors.brandPrimary }]} /><T variant="callout" tone="secondary" style={{ flex: 1 }}>{p}</T>
    </View>)}</View> : null}
    {f.length ? <View style={styles.tiles}>{f.map((x) => {
      const k = x.indexOf(": ");
      return <View key={x} style={[styles.tile, { backgroundColor: colors.surfaceSecondary, borderColor: colors.hairline }]}>
        <T variant="caption" tone="tertiary">{k > 0 ? x.slice(0, k) : ""}</T>
        <T variant="label">{k > 0 ? x.slice(k + 2) : x}</T>
        {k > 0 && x.slice(k + 2) === "—" ? <T variant="caption" tone="tertiary">{SOON}</T> : null}
      </View>;
    })}</View> : null}
  </View>;
}

function SectionCard({ c, name, index }: { c: College; name: string; index: number }) {
  const { colors } = useTheme();
  const s = c.sections[name];
  const title = SECTION_TITLE[name];
  const no = String(index + 1).padStart(2, "0");
  if (s?.status !== "published") return <View testID={`college-section-${name}`} style={[styles.soon, { borderColor: colors.hairline }]}>
    <T variant="caption" tone="tertiary" style={styles.soonNo}>{no}</T>
    <T variant="label" tone="secondary" style={{ flex: 1 }}>{title}</T>
    <View style={[styles.soonTag, { borderColor: colors.hairline }]}><T variant="caption" tone="tertiary">Jald aa raha hai</T></View>
  </View>;
  const d = s.data ?? {};
  return <GlassCard style={styles.card}>
    <PressScale testID={`college-section-${name}`} onPress={() => router.push(`/colleges/read/${c.id}?s=${name}`)} accessibilityRole="button" accessibilityLabel={`${title}, padho`}>
      <View style={styles.cardPhoto}>
        {s.picture ? <Photo pic={s.picture} size="full" style={StyleSheet.absoluteFill} /> : <Cover c={{ ...c, hero: null, hero_thumb: undefined }} mono={40} style={StyleSheet.absoluteFill} />}
        <LinearGradient colors={["rgba(6,10,28,0)", "rgba(6,10,28,0.72)"]} style={styles.cardScrim} />
        <View style={styles.cardTitle}>
          <T style={styles.cardNo}>{no}</T>
          <T style={styles.cardName} numberOfLines={2}>{title}</T>
        </View>
      </View>
      <SectionBody name={name} d={d} points={3} tiles={4} />
      <View style={styles.more}><T variant="label" style={{ color: colors.brandPrimary }}>Poora padho</T><Icon name="arrowRight" size={14} color={colors.brandPrimary} /></View>
    </PressScale>
    <View style={styles.cardCredit}><CreditLine pic={s.picture} testID={`college-section-${name}-credit`} /></View>
  </GlassCard>;
}

const styles = StyleSheet.create({
  center: { alignItems: "center", gap: space.md, padding: space.xl },
  hero: { height: 400, justifyContent: "space-between" },
  heroTop: { paddingHorizontal: space.lg },
  heroText: { padding: space.lg, gap: 6 },
  name: { fontFamily: fonts.bold, fontSize: 40, lineHeight: 44, letterSpacing: -1.6 },
  white: { color: "#FFFFFF" }, // on the photo's dark gradient, in both themes
  whiteSoft: { color: "rgba(255,255,255,0.86)" },
  body: { padding: space.lg, gap: space.xl },
  tags: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  badges: { flexDirection: "row", gap: space.sm },
  badge: { flex: 1, alignItems: "center", gap: 4 },
  medal: { width: 72, height: 72, borderRadius: 36, borderWidth: 1.5, alignItems: "center", justifyContent: "center" },
  medalInner: { position: "absolute", top: 4, left: 4, right: 4, bottom: 4, borderRadius: 32, borderWidth: StyleSheet.hairlineWidth },
  medalNum: { fontFamily: fonts.semibold, fontSize: 22, lineHeight: 26, letterSpacing: -0.6 },
  center1: { textAlign: "center" },
  actions: { gap: space.sm },
  primary: { height: 54, borderRadius: radius.pill, borderWidth: 1, overflow: "hidden", flexDirection: "row", alignItems: "center", justifyContent: "center", gap: space.sm },
  actionRow: { flexDirection: "row", gap: space.sm },
  link: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, minHeight: 44 },
  pill: { height: 46, borderRadius: radius.pill, borderWidth: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, paddingHorizontal: space.md },
  soon: { minHeight: 52, flexDirection: "row", alignItems: "center", gap: space.md, paddingHorizontal: space.lg, borderRadius: radius.lg, borderWidth: 1, borderStyle: "dashed" },
  soonNo: { fontFamily: fonts.regular, letterSpacing: 1.5 },
  soonTag: { paddingHorizontal: 10, height: 24, borderRadius: radius.pill, borderWidth: 1, justifyContent: "center" },
  card: { overflow: "hidden" },
  cardPhoto: { height: 210, justifyContent: "flex-end" },
  cardScrim: { position: "absolute", left: 0, right: 0, bottom: 0, height: 120 },
  cardTitle: { padding: space.lg, gap: 2 },
  cardNo: { fontFamily: fonts.regular, fontSize: 13, lineHeight: 16, letterSpacing: 2.4, color: "rgba(255,255,255,0.85)" }, // on the scrim
  cardName: { fontFamily: fonts.semibold, fontSize: 24, lineHeight: 28, letterSpacing: -0.6, color: "#FFFFFF" },
  sBody: { padding: space.lg, paddingBottom: 0, gap: space.md },
  summary: { fontSize: 16, lineHeight: 25 },
  points: { gap: 10 },
  point: { flexDirection: "row", gap: 10 },
  dot: { width: 5, height: 5, borderRadius: 3, marginTop: 8 },
  tiles: { flexDirection: "row", flexWrap: "wrap", gap: space.sm },
  tile: { flexGrow: 1, flexBasis: "46%", paddingHorizontal: space.md, paddingVertical: 10, borderRadius: radius.md, borderWidth: 1, gap: 2 },
  more: { flexDirection: "row", alignItems: "center", gap: 6, paddingHorizontal: space.lg, paddingTop: space.md },
  cardCredit: { paddingHorizontal: space.lg, paddingBottom: space.md, opacity: 0.85 },
});
