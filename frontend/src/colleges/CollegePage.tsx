// Phase 32 (REQ-821/822) → Phase 39b (REQ-941..943): the College cover: full-bleed hero with its credit, name, place and
// type, 3–4 quick facts, the story rings (12-story order, 36b StoryRing) and the actions exactly as before (Dream /
// Compare / Cut off / Branch Dream). Tapping a ring opens the College Story viewer (Story.tsx).
import { LinearGradient } from "expo-linear-gradient";
import { router } from "expo-router";
import { PixelRatio, Pressable, ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassError, GlassSkeleton } from "@/src/kit/WaterKit";
import { PressScale, RoundButton, tapFeedback } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { toggleCollege, useCompareColleges } from "@/src/jl/rank/colleges";
import { Screen } from "@/src/layout/Screen";
import { fonts, radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { StoryRing } from "@/src/objects/StoryRing";
import { RING } from "@/src/chapterstories/Rail";
import { College, EXAM_LABEL, NA, pageSize, rankLink, shownStories, Story, useCollege, useDream, useSeenStories, useStoryCompare } from "./api";
import { place } from "./CollegesHome";
import { Cover, CreditLine, Photo, Rise, Tag } from "./parts";
import { inviteMoment } from "@/src/account/invite/Invite";

const NOT_RANKED = "Not ranked";

export function CollegePage({ id }: { id: string }) {
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions(); // the hero takes the 720 px photo on phones (Q-388)
  const { c, error, retry } = useCollege(id);
  if (!c) return <Screen testID="college-page" opaque>
    {/* Phase 36c: the glass error panel (same words, same Retry) or a glass skeleton of the page */}
    <View style={[styles.state, { paddingTop: insets.top + space.xl }]}>
      {error ? <GlassError textTestID="college-error" text={error} retry={{ label: "Retry", testID: "college-retry", onPress: retry }} /> : <GlassSkeleton shape="college" testID="college-loading" />}
    </View>
  </Screen>;
  const stories = shownStories(c);
  const hero = c.hero ?? stories.find((s) => s.key === "campus")?.pictures[0] ?? null; // a v2 college: its first campus photo
  return <Screen testID="college-page" opaque>
    <ScrollView testID="college-scroll" contentContainerStyle={{ paddingBottom: insets.bottom + space.xl }}>
      <View style={styles.hero}>
        <Cover c={{ ...c, hero }} size={pageSize(width, PixelRatio.get())} mono={64} style={StyleSheet.absoluteFill} testID="college-hero" />
        <LinearGradient colors={["rgba(6,10,28,0.15)", "rgba(6,10,28,0)", "rgba(6,10,28,0.8)"]} style={StyleSheet.absoluteFill} />
        {/* Phase 40 (REQ-975): the photo itself reopens the stories where the student left off */}
        {stories.length ? <Pressable testID="college-hero-open" accessibilityRole="button" accessibilityLabel="Stories dekho" style={StyleSheet.absoluteFill}
          onPress={() => { tapFeedback(); router.push({ pathname: "/colleges/story/[id]", params: { id: c.id } }); }} /> : null}
        <View style={[styles.heroTop, { paddingTop: insets.top + space.sm }]}>
          <RoundButton icon="chevronLeft" testID="college-back" accessibilityLabel="Back" onPress={() => (router.canGoBack() ? router.back() : router.replace("/colleges"))} />
        </View>
        <View testID="college-hero-text" style={styles.heroText}>
          <Rise i={0}><T variant="eyebrow" style={styles.whiteSoft} testID="college-type">{c.type.toUpperCase()} · {place(c).toUpperCase()}</T></Rise>
          <Rise i={1}><T style={[styles.name, styles.white]} testID="college-short">{c.short}</T></Rise>
          {c.name !== c.short ? <Rise i={2}><T variant="callout" style={styles.whiteSoft} testID="college-name">{c.name}</T></Rise> : null}
          <CreditLine pic={hero} testID="college-hero-credit" onPhoto />
        </View>
      </View>
      <View style={styles.body}>
        {c.exams.length ? <Rise i={2} style={styles.tags}>{c.exams.map((e) => <Tag key={e} label={EXAM_LABEL[e] ?? e.toUpperCase()} testID={`college-exam-${e}`} />)}</Rise> : null}
        <Rise i={3}><QuickFacts c={c} /></Rise>
        {stories.length ? <Rise i={3}><Rings c={c} stories={stories} /></Rise> : null}
        <Rise i={4}><Actions c={c} /></Rise>
        <T testID="college-footer" variant="caption" tone="tertiary">{c.last_updated ? `Last checked ${c.last_updated.slice(0, 10)}. ` : ""}Numbers are previous-year / estimates, guarantee nahi.</T>
      </View>
    </ScrollView>
  </Screen>;
}

const story = (c: College, k: string) => c.stories?.find((s) => s.key === k && s.status === "published")?.data;
/** REQ-941: 3–4 quick facts from the stories: NIRF, established, seats, median package / hospital beds. */
export function quickFacts(c: College): [string, string][] {
  const med = c.stream === "medical";
  const out: [string, string][] = [];
  const nirf = (story(c, "rankings")?.items ?? []).find((r: any) => r.type === (med ? "NIRF Medical" : "NIRF Engineering"));
  if (nirf && nirf.rank !== NOT_RANKED) out.push([med ? "NIRF Medical" : "NIRF", `#${nirf.rank}${nirf.year ? ` · ${nirf.year}` : ""}`]);
  const facts = (story(c, "about")?.cards ?? []).reduce((a: any, card: any) => ({ ...a, ...(card.facts ?? {}) }), {});
  const est = facts.Established ?? facts.Founded;
  if (est && est !== NA) out.push(["Established", String(est)]);
  const progs = story(c, "courses")?.programs ?? [];
  const mbbs = progs.find((p: any) => /mbbs/i.test(p.name));
  const seats = med ? mbbs?.seats?.total : progs.reduce((n: number, p: any) => n + (typeof p.seats?.total === "number" ? p.seats.total : 0), 0) || null;
  if (typeof seats === "number") out.push([med ? "MBBS seats" : "Seats", String(seats)]);
  const pl = story(c, "placements"), cl = story(c, "clinical");
  if (!med && typeof pl?.median_lpa === "number") out.push(["Median", `${pl.median_lpa} LPA`]);
  if (med && typeof cl?.beds === "number") out.push(["Hospital beds", cl.beds.toLocaleString("en-IN")]);
  return out.slice(0, 4);
}

function QuickFacts({ c }: { c: College }) {
  const { colors } = useTheme();
  const f = quickFacts(c);
  if (!f.length) return null;
  return <View testID="college-facts" style={styles.tiles}>{f.map(([k, v]) => <View key={k} testID={`college-fact-${k.replace(/\s/g, "-").toLowerCase()}`}
    style={[styles.tile, { backgroundColor: colors.glassTop, borderColor: colors.border }]}>
    <T variant="caption" tone="tertiary">{k}</T><T variant="headline">{v}</T>
  </View>)}</View>;
}

const STORY_ICON: Record<string, IconName> = { campus: "college", campus_life: "sparkle", hostel_life: "home", about: "info", rankings: "trophy", courses: "formula", admission: "target",
  fees: "gem", placements: "rocket", clinical: "plus", opportunities: "star", updates: "bell", contact: "phone" };
/** REQ-942/943: the story rings in plan order (held / absent / no-hostel stories have no ring); seen rings go grey. */
function Rings({ c, stories }: { c: College; stories: Story[] }) {
  const { colors } = useTheme();
  const seen = useSeenStories();
  return <ScrollView testID="college-rings" horizontal showsHorizontalScrollIndicator={false} style={styles.rail} contentContainerStyle={styles.railRow}>
    {stories.map((s, k) => {
      const was = seen.includes(`${c.id}/${s.key}`);
      const pic = s.pictures[0];
      return <PressScale key={s.key} testID={`college-ring-${s.key}`} accessibilityRole="button" accessibilityLabel={`${s.title}${was ? ", dekh li" : ""}`}
        onPress={() => { tapFeedback(); router.push({ pathname: "/colleges/story/[id]", params: { id: c.id, s: s.key } }); }} style={styles.cell}>
        <View testID={`college-ring-${s.key}-${was ? "seen" : "new"}`} style={styles.ringBox}>
          <StoryRing size={RING} seen={was} slot={{ i: k, n: stories.length }} face={[colors.surface, colors.surface]}>
            {pic ? <Photo pic={pic} size="thumb" style={styles.thumb} /> : <View style={[styles.thumb, styles.icon]}><Icon name={STORY_ICON[s.key] ?? "info"} size={24} color={colors.text} /></View>}
          </StoryRing>
        </View>
        <T testID={`college-ring-${s.key}-name`} variant="caption" numberOfLines={2} style={[styles.ringName, { color: colors.textSecondary }]}>{s.title}</T>
      </PressScale>;
    })}
  </ScrollView>;
}

function Actions({ c }: { c: College }) {
  const { colors } = useTheme();
  const { dream, set } = useDream();
  const list = useCompareColleges();
  const cmp = useStoryCompare(c.stream ?? "engineering"); // Phase 39b (REQ-954): the stories Compare, same stream only
  const mine = dream.college_id === c.id;
  const ex = (["jee", "comedk", "bitsat"] as const).find((e) => c.rank_ids?.[e]);
  const cmpId = ex ? `${ex}-${c.rank_ids[ex]}` : null;
  const inCmp = cmp.list.includes(c.id);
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
      <Pill testID="college-compare" icon={inCmp ? "check" : "plus"} label={inCmp ? "In Compare" : "Compare"} on={inCmp}
        onPress={() => {
          cmp.toggle(c.id);
          // As before: a college with Rank data also goes into (or out of) Rank's College Compare
          if (cmpId && ex && list.some((x) => x.id === cmpId) === inCmp) toggleCollege({ id: cmpId, exam: ex, key: c.rank_ids[ex], title: c.short, sub: `${c.type} · ${place(c)}` });
          if (!inCmp && cmp.list.length >= 1) inviteMoment("compare"); // Phase 37b: a Compare made (2 or more colleges)
        }} />
      {Object.keys(c.rank_ids ?? {}).length ? <Pill testID="college-open-cutoff" icon="arrowUpRight" label="Cut off" on={false} onPress={() => router.dismissTo(rankLink("cutoff", c))} /> : null}
    </View>
    {cmp.list.length >= 2 ? <PressScale testID="college-compare-open" accessibilityRole="link" style={styles.link} onPress={() => { tapFeedback(); router.push(`/colleges/compare?stream=${c.stream ?? "engineering"}`); }}>
      <T variant="label" style={{ color: colors.brandPrimary }}>{`Compare dekho (${cmp.list.length})`}</T>
      <Icon name="arrowRight" size={14} color={colors.brandPrimary} />
    </PressScale> : null}
    {mine && rx ? <PressScale testID="college-branch-dream" accessibilityRole="link" style={styles.link}
      onPress={() => { tapFeedback(); router.dismissTo(rankLink("college", c)); }}>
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

const styles = StyleSheet.create({
  state: { paddingHorizontal: space.lg, gap: space.md },
  hero: { height: 400, justifyContent: "space-between" },
  heroTop: { paddingHorizontal: space.lg },
  heroText: { padding: space.lg, gap: 6 },
  name: { fontFamily: fonts.bold, fontSize: 40, lineHeight: 46, letterSpacing: -1.6 },
  white: { color: "#FFFFFF" }, // on the photo's dark gradient, in both themes
  whiteSoft: { color: "rgba(255,255,255,0.86)" },
  body: { padding: space.lg, gap: space.xl },
  tags: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  tiles: { flexDirection: "row", flexWrap: "wrap", gap: space.sm },
  tile: { flexGrow: 1, flexBasis: "46%", paddingHorizontal: space.md, paddingVertical: 10, borderRadius: radius.md, borderWidth: 1, gap: 2 },
  rail: { flexGrow: 0, marginHorizontal: -space.lg },
  railRow: { paddingHorizontal: space.lg, gap: 8, paddingVertical: 2 },
  cell: { width: 82, alignItems: "center", gap: 6, flexShrink: 0 },
  ringBox: { width: RING, height: RING, alignItems: "center", justifyContent: "center" },
  thumb: { width: RING - 10, height: RING - 10, borderRadius: (RING - 10) / 2, overflow: "hidden" },
  icon: { alignItems: "center", justifyContent: "center" },
  ringName: { textAlign: "center", fontSize: 11, lineHeight: 14 },
  actions: { gap: space.sm },
  primary: { height: 54, borderRadius: radius.pill, borderWidth: 1, overflow: "hidden", flexDirection: "row", alignItems: "center", justifyContent: "center", gap: space.sm },
  actionRow: { flexDirection: "row", gap: space.sm },
  link: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, minHeight: 44 },
  pill: { height: 46, borderRadius: radius.pill, borderWidth: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, paddingHorizontal: space.md },
});
