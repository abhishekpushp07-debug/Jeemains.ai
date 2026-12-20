// Phase 40 (REQ-971, 972, 974, 977): one tab on screen. Every kind fits one screen: no ScrollView anywhere.
// - photo: full-bleed (720 px on phones), a tiny blurred placeholder first, then a soft fade-in; caption + credit on a scrim.
// - text / points / table / links: one aspect on calm glass over the dimmed backdrop photo, with the sources line.
// - end: Dream / Compare / Cut off dekho / Agla college.
// Links and buttons claim the touch themselves, so pressing one runs it and never changes the tab.
import { Image } from "expo-image";
import { LinearGradient } from "expo-linear-gradient";
import { router } from "expo-router";
import React, { memo, useEffect } from "react";
import { Linking, PixelRatio, Pressable, StyleSheet, View } from "react-native";

import { PrimaryButton } from "@/src/account/ui";
import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { story as S } from "@/src/theme";
import { T } from "@/src/type/Text";
import { College, img, loadSection, nextInList, pageSize, Picture, rankLink, useDream, useStoryCompare } from "../api";
import { GlassError } from "@/src/kit/WaterKit";
import { CreditLine } from "../parts";
import { LeadBody, LeadSkeleton } from "../medical/lazy";
import { NA } from "./format";
import { CutRow, Grid, Segments } from "./Segments";
import { tabFront } from "./seen";
import type { Link, Tab } from "./tabs";

export const photoUri = (pic: Picture, w: number) => img(pageSize(w, PixelRatio.get()) === "mid" ? pic.mid ?? pic.full : pic.full)!;
type Box = { width: number; top: number; bottom: number; active: boolean };

export const TabView = memo(function TabView({ tab, c, box, fade, onClose }: { tab: Tab; c: College; box: Box; fade: boolean; onClose: () => void }) {
  useEffect(() => { if (box.active) tabFront(c.id, tab.id); }, [box.active, c.id, tab.id]); // Phase 42a: its section and the next are fetched
  if (tab.kind === "photo" || tab.kind === "band") return <PhotoTab tab={tab} box={box} fade={fade} />;
  if (tab.kind === "end") return <EndTab c={c} box={box} onClose={onClose} />;
  if (tab.retry) return <RetryTab tab={tab} c={c} box={box} />;
  // Phase 54 polish: a medical section still loading shows the card's skeleton, not an empty card with "Loading…"
  if (c.stream === "medical" && tab.id.endsWith("-loading")) return <InfoTab tab={{ ...tab, kind: "skeleton" }} box={box} />;
  return <InfoTab tab={tab} box={box} />;
});

/** Photo tabs (REQ-985): full-bleed photo, caption, a short note, the credit. Band tabs (REQ-986/987/997): the same photo
 * stays the hero, with the aspect's title and up to 3 points on a soft lower glass band above the credit. */
function PhotoTab({ tab, box, fade }: { tab: Tab; box: Box; fade: boolean }) {
  const pic = tab.pic!;
  const a = box.active;
  const band = tab.kind === "band";
  const cap = tab.caption ?? pic.caption;
  return <View testID={a ? "college-story-photo" : undefined} style={[StyleSheet.absoluteFill, { backgroundColor: pic.colour ?? S.bg }]}>
    <Image source={{ uri: photoUri(pic, box.width) }} placeholder={pic.preview ? { uri: pic.preview } : undefined} placeholderContentFit="cover" contentFit="cover"
      cachePolicy="memory-disk" priority={a ? "high" : "normal"} transition={fade ? 200 : 0} recyclingKey={tab.id} style={StyleSheet.absoluteFill} accessibilityLabel={cap} />
    <LinearGradient colors={[...S.scrim]} style={[styles.scrim, { height: box.bottom + scrimFor(tab, cap) }]} pointerEvents="none" />
    <View testID={a ? "college-story-photo-text" : undefined} style={[styles.caption, { paddingBottom: box.bottom + 20 }]}>
      {band ? <View testID={a ? "college-tab-band" : undefined} style={[styles.band, { backgroundColor: S.panel, borderColor: S.chipRim }]}>
        <T variant="headline" style={{ color: S.palette.text }}>{tab.title}</T>
        <Points points={tab.points} />
        <Sources tab={tab} active={a} />
      </View> : <>
        <T testID={a ? "college-story-caption" : undefined} variant={cap.length <= 60 ? "headline" : "callout"} style={{ color: S.palette.text }}>{cap}</T>
        {tab.text ? <T testID={a ? "college-tab-note" : undefined} variant="callout" style={{ color: S.palette.textSecondary }}>{tab.text}</T> : null}
        {tab.sources?.some((x) => x.official) ? <Sources tab={tab} active={a} onPhoto /> : null /* Phase 43a: the Official website link */}
      </>}
      {pic.fill ? <T variant="caption" style={{ color: S.palette.textTertiary }}>Is college ki aur photos jald</T> : null}
      <View style={styles.credit}><CreditLine pic={pic} testID={a ? "college-story-credit" : `college-story-credit-${tab.id}`} onPhoto /></View>
    </View>
  </View>;
}

/** The scrim grows with the words on the photo, so long captions and notes stay readable (Q-400, real pixels). */
const scrimFor = (tab: Tab, cap: string) => tab.kind === "band"
  ? 380 + (tab.points ?? []).reduce((h, p) => h + Math.ceil(p.length / 34) * 20, 0)
  : 180 + Math.ceil(cap.length / (cap.length <= 60 ? 24 : 36)) * 26 + Math.ceil((tab.text ?? "").length / 36) * 22;

function Backdrop({ pic }: { pic?: Picture | null }) {
  return <View style={StyleSheet.absoluteFill} pointerEvents="none">
    {pic ? <Image source={{ uri: img(pic.thumb) }} placeholder={pic.preview ? { uri: pic.preview } : undefined} contentFit="cover" cachePolicy="memory-disk" transition={0} style={StyleSheet.absoluteFill} /> : null}
    <View style={[StyleSheet.absoluteFill, { backgroundColor: S.dim }]} />
  </View>;
}

// ---- shared bits (REQ-1000..1002): "Not available" in quiet text, year chips, the source chip ----
const Quiet = ({ v, variant = "label", style }: { v: string | null | undefined; variant?: "label" | "callout" | "title"; style?: object }) =>
  v ? <T variant={variant} style={[{ color: S.palette.text }, style]}>{v}</T> : <T variant="caption" style={[style, { color: S.palette.textTertiary }]}>{NA}</T>;
// the chip in front (the quota whose table this is) is filled, so it reads at a glance even on a photo
const Chip = ({ label, on = false }: { label: string; on?: boolean }) =>
  <View style={[styles.chip, { borderColor: on ? S.palette.text : S.chipRim, backgroundColor: on ? S.palette.text : S.chip }]}><T variant="caption" style={{ color: on ? S.bg : S.palette.textSecondary }}>{label}</T></View>;
function Sources({ tab, active, onPhoto = false }: { tab: Tab; active: boolean; onPhoto?: boolean }) {
  if (!tab.sources?.length && !tab.checked) return null;
  const ink = onPhoto ? S.palette.text : S.link; // on a photo's scrim the link blue is too faint (Phase 43a fit41 contrast)
  return <View testID={active ? "college-story-sources" : undefined} style={styles.sources}>
    {(tab.sources ?? []).map((s) => <Pressable key={s.host} onPress={() => Linking.openURL(s.url)} hitSlop={{ top: 10, bottom: 10, left: 4, right: 4 }} accessibilityRole="link" accessibilityLabel={s.official ? "Official website" : `Source ${s.host}`}
      testID={active ? (s.official ? "college-story-official-site" : "college-story-source") : undefined} style={[styles.chip, { borderColor: S.chipRim, backgroundColor: onPhoto ? S.panel : S.chip /* Phase 44: solid on bright photos (contrast ≥4.5) */ }]}>
      <Icon name="globe" size={12} color={ink} /><T variant="caption" style={{ color: ink }}>{s.official ? "Official website" : s.host}</T>
    </Pressable>)}
    {tab.checked ? <T variant="caption" style={{ color: S.palette.textTertiary }}>{`checked ${tab.checked}`}</T> : null}
  </View>;
}
function Points({ points }: { points?: string[] }) {
  if (!points?.length) return null;
  return <View style={styles.points}>{points.map((pt, i) => <View key={`${pt}${i}`} style={styles.point}>
    <View style={[styles.dot, { backgroundColor: S.palette.text }]} /><T variant="callout" style={[styles.flexText, { color: S.palette.text }]}>{pt}</T>
  </View>)}</View>;
}

function Body({ tab, a }: { tab: Tab; a: boolean }) {
  switch (tab.kind) {
    case "text": return <T testID={a ? "college-tab-text" : undefined} variant="body" style={styles.text}>{tab.text}</T>;
    case "skeleton": return <LeadSkeleton testID={a ? "college-lead-skeleton" : undefined} />;
    case "points": return <Points points={tab.points} />;
    case "tiles": return <View testID={a ? "college-tab-tiles" : undefined} style={styles.tiles}>{(tab.facts ?? []).map((f, i) => <View key={`${f.label}${i}`} style={[styles.tile, { borderColor: S.chipRim, backgroundColor: S.chip }]}>
      <T variant="caption" style={{ color: S.palette.textTertiary }}>{f.label}</T><Quiet v={f.value} />
    </View>)}</View>;
    case "ranks": return <View testID={a ? tab.tid : undefined} style={styles.points}>{(tab.rows ?? []).map((r, i) => <View key={`${r.label}${i}`} style={[styles.rank, { borderColor: S.chipRim, backgroundColor: S.chip }]}>
      <View style={styles.flexText}><T variant="label" style={{ color: S.palette.text }}>{r.label}</T>{r.chip ? <View style={styles.rowChips}><Chip label={r.chip} /></View> : null}</View>
      {r.value ? <T variant="title" style={styles.numeral}>{r.value}</T> : <T variant="callout" style={{ color: S.palette.textTertiary }}>Not ranked</T>}
    </View>)}</View>;
    case "list": return <View testID={a ? tab.tid : undefined} style={styles.points}>
      {tab.head ? <View style={styles.head}><T variant="caption" style={{ color: S.palette.textTertiary }}>{tab.head.label}</T><T variant="title" style={styles.numeral}>{tab.head.value}</T></View> : null}
      {tab.chips ? <View style={styles.rowChips}>{tab.chips.map((q, i) => <Chip key={`${q}${i}`} label={q} on={i === tab.chipOn} />)}</View> : null}
      <View style={[styles.facts, { borderColor: S.chipRim }]}>
        {(tab.rows ?? []).map((r, i) => {
          const inner = <>
            <View style={styles.flexText}><T variant="callout" style={{ color: S.palette.text }}>{r.label}</T>{r.sub ? <T variant="caption" style={{ color: S.palette.textTertiary }}>{r.sub}</T> : null}</View>
            {r.value !== undefined ? <View style={styles.right}><Quiet v={r.value} style={styles.alignR} />{r.chip ? <T variant="caption" style={{ color: S.palette.textTertiary }}>{r.chip}</T> : null}</View> : null}
          </>;
          // Phase 56 (REQ-1228): a JoSAA / BITSAT row opens Rank -> Cut off with this college, branch and category
          return r.link ? <CutRow key={`${r.label}${i}`} r={r} i={i} active={a} first={!i}>{inner}</CutRow>
            : <View key={`${r.label}${i}`} style={[styles.fact, i ? { borderTopWidth: StyleSheet.hairlineWidth, borderColor: S.chipRim } : null]}>{inner}</View>;
        })}
        {(tab.facts ?? []).map((f, i) => <View key={`${f.label}${i}`} style={[styles.fact, i || tab.rows?.length ? { borderTopWidth: StyleSheet.hairlineWidth, borderColor: S.chipRim } : null]}>
          <T variant="callout" style={[styles.flexText, { color: S.palette.textSecondary }]}>{f.label}</T><View style={styles.right}><Quiet v={f.value} style={styles.alignR} /></View>
        </View>)}
      </View>
    </View>;
    case "route": return <View testID={a ? "college-tab-route" : undefined} style={styles.points}>{(tab.steps ?? []).map((st, i) => <View key={`${st}${i}`} style={styles.step}>
      <View style={[styles.stepDot, { borderColor: S.chipRim, backgroundColor: S.chip }]}><T variant="caption" style={{ color: S.palette.text }}>{String(i + 1)}</T></View>
      <T variant="callout" style={[styles.flexText, { color: S.palette.text }]}>{st}</T>
    </View>)}</View>;
    case "big": return <View testID={a ? tab.tid : undefined} style={styles.points}>{(tab.facts ?? []).map((f, i) => <View key={`${f.label}${i}`} style={styles.big}>
      <T variant="caption" style={{ color: S.palette.textTertiary }}>{f.label}</T>
      {f.value ? <T variant="title" style={styles.bigNum}>{f.value}</T> : <T variant="callout" style={{ color: S.palette.textTertiary }}>{NA}</T>}
    </View>)}</View>;
    case "chips": return <View testID={a ? "college-tab-chips" : undefined} style={styles.rowChips}>{(tab.chips ?? []).map((x, i) => <Chip key={`${x}${i}`} label={x} />)}</View>;
    case "seats": { const s = tab.seats!; const part = (n: number | null) => (n ? Math.max(0.04, n / s.total) : 0);
      return <View testID={a ? "college-tab-seats" : undefined} style={styles.points}>
        <T variant="title" style={styles.numeral}>{`${s.total.toLocaleString("en-IN")} seats`}</T>
        <View style={[styles.bar, { backgroundColor: S.chip, borderColor: S.chipRim }]}>
          <View style={{ flex: part(s.aiq), backgroundColor: S.palette.text }} /><View style={{ flex: part(s.state), backgroundColor: S.palette.textTertiary }} />
          <View style={{ flex: Math.max(0, 1 - part(s.aiq) - part(s.state)) }} />
        </View>
        <View style={styles.legend}>
          <T variant="caption" style={{ color: S.palette.textSecondary }}>{`AIQ ${s.aiq ?? NA}`}</T>
          <T variant="caption" style={{ color: S.palette.textSecondary }}>{`State ${s.state ?? NA}`}</T>
        </View>
      </View>; }
    case "links": return <View style={styles.points}>{(tab.links ?? []).map((l) => <LinkRow key={l.testID} l={l} active={a} />)}</View>;
    case "segments": return <View testID={a ? "college-tab-segments" : undefined}><Segments segs={tab.segments ?? []} active={a} /></View>;
    case "grid": return <Grid tiles={tab.grid ?? []} active={a} />;
    case "lead": return <View testID={a ? tab.tid ?? "college-tab-lead" : undefined} style={styles.points}>
      <LeadBody lead={tab.lead!} active={a} />
      {(tab.links ?? []).map((l) => <LinkRow key={l.testID} l={l} active={a} />)}
    </View>;
    default: return null;
  }
}

/** Phase 42a (REQ-980): a section that could not be fetched: the app's glass error; Retry fetches that section again. */
function RetryTab({ tab, c, box }: { tab: Tab; c: College; box: Box }) {
  const a = box.active;
  return <View style={StyleSheet.absoluteFill}>
    <Backdrop pic={tab.pic} />
    <View style={[styles.infoWrap, { paddingTop: box.top, paddingBottom: box.bottom + 16 }]}>
      <GlassError testID={a ? "college-story-section-error" : undefined} textTestID={a ? "college-story-section-error-text" : undefined} text={tab.text ?? NA}
        retry={{ label: "Retry", testID: a ? "college-story-section-retry" : `college-story-section-retry-${tab.id}`, onPress: () => { void loadSection(c.id, tab.id.replace(/-loading$/, ""), true); } }} />
    </View>
  </View>;
}

function InfoTab({ tab, box }: { tab: Tab; box: Box }) {
  const a = box.active;
  return <View style={StyleSheet.absoluteFill}>
    <Backdrop pic={tab.pic} />
    <View style={[styles.infoWrap, { paddingTop: box.top, paddingBottom: box.bottom + 16 }]}>
      <View testID={a ? "college-story-info" : undefined} style={[styles.panel, { backgroundColor: S.panel, borderColor: S.chipRim }]}>
        {tab.title ? <View style={styles.titleRow}>
          <T testID={a ? "college-tab-title" : undefined} variant="headline" style={[styles.flexText, { color: S.palette.text }]}>{tab.title}</T>
          {tab.year ? <Chip label={tab.year} /> : null}
        </View> : null}
        <Body tab={tab} a={a} />
        {tab.note ? <T variant="caption" style={{ color: S.palette.textTertiary }}>{tab.note}</T> : null}
        <Sources tab={tab} active={a} />
      </View>
    </View>
  </View>;
}

function LinkRow({ l, active }: { l: Link; active: boolean }) {
  const inner = <>
    <Icon name={l.icon} size={18} color={l.url ? S.palette.text : S.palette.textTertiary} />
    <View style={styles.flexText}>
      {l.chip ? <View style={styles.rowChips}><Chip label={l.chip} /></View> : null}
      {l.url ? <T variant="label" style={{ color: S.palette.text }}>{l.label}</T> : <T variant="label" style={{ color: S.palette.textSecondary }}>{l.label}</T>}
      {l.sub ? <T variant="caption" style={{ color: S.palette.textTertiary }}>{l.sub}</T> : !l.url ? <T variant="caption" style={{ color: S.palette.textTertiary }}>{NA}</T> : null}
    </View>
    {l.url ? <Icon name="arrowUpRight" size={16} color={S.palette.textSecondary} /> : null}
  </>;
  // a missing row takes the touch and does nothing (it must not move the story either)
  if (!l.url) return <View testID={active ? l.testID : undefined} onStartShouldSetResponder={() => true} accessibilityState={{ disabled: true }} style={[styles.row, { borderColor: S.chipRim, backgroundColor: S.chip }]}>{inner}</View>;
  return <PressScale testID={active ? l.testID : undefined} onPress={() => { tapFeedback(); void Linking.openURL(l.url!); }} accessibilityRole="link" style={[styles.row, { borderColor: S.chipRim, backgroundColor: S.chip }]}>{inner}</PressScale>;
}

/** REQ-977: after the last section: Dream, Compare (same stream), Cut off dekho (preselected) and the next college. */
function EndTab({ c, box, onClose }: { c: College; box: Box; onClose: () => void }) {
  const { dream, set } = useDream();
  const cmp = useStoryCompare(c.stream ?? "engineering");
  const mine = dream.college_id === c.id, inCmp = cmp.list.includes(c.id);
  const next = nextInList(c.id);
  const a = box.active;
  return <View testID={a ? "college-story-end" : undefined} style={[styles.end, { paddingTop: box.top, paddingBottom: box.bottom + 24 }]}>
    <View style={[styles.endCard, { borderColor: S.chipRim, backgroundColor: S.chip }]} pointerEvents="none">
      <Icon name="sparkle" size={26} color={S.palette.text} />
      <T variant="title" style={styles.center}>{c.short}</T>
      <T variant="callout" style={[styles.center, { color: S.palette.textSecondary }]}>Saari stories dekh li</T>
    </View>
    <PrimaryButton testID={a ? "college-story-dream" : "college-story-dream-next"} label={mine ? "Dream hai ✓" : "Dream banao"} onPress={() => { tapFeedback(); void set(mine ? null : { ...c, hero: c.hero }); }} glow={!mine} />
    <PressScale testID={a ? "college-story-compare" : undefined} onPress={() => { tapFeedback(); cmp.toggle(c.id); }} accessibilityRole="button" accessibilityState={{ selected: inCmp }} style={[styles.cta2, { borderColor: S.chipRim, backgroundColor: S.chip }]}>
      <Icon name={inCmp ? "check" : "plus"} size={18} color={S.palette.text} /><T variant="label">{inCmp ? "In Compare" : "Compare mein daalo"}</T>
    </PressScale>
    {Object.keys(c.rank_ids ?? {}).length ? <PressScale testID={a ? "college-story-cutoff" : undefined} onPress={() => { onClose(); router.dismissTo(rankLink("cutoff", c)); }} accessibilityRole="button" style={[styles.cta2, { borderColor: S.chipRim, backgroundColor: S.chip }]}>
      <Icon name="arrowUpRight" size={18} color={S.palette.text} /><T variant="label">Cut off dekho</T>
    </PressScale> : null}
    {next ? <PressScale testID={a ? "college-story-next" : undefined} onPress={() => router.replace(`/colleges/${next}`)} accessibilityRole="button" style={[styles.cta2, { borderColor: S.chipRim, backgroundColor: S.chip }]}>
      <T variant="label">Agla college</T><Icon name="arrowRight" size={18} color={S.palette.text} />
    </PressScale> : null}
  </View>;
}

// Phase 63c: the liquid-glass edge on the story-style viewer panels (inner top light, lower glow, soft drop shadow)
const GLASS_EDGE = "inset 0 1px 0 rgba(255,255,255,0.32), inset 0 -10px 18px -12px rgba(255,255,255,0.14), 0 8px 24px -14px rgba(0,0,0,0.45)";

const styles = StyleSheet.create({
  repBadge: { position: "absolute", left: 16, paddingHorizontal: 12, paddingVertical: 6, borderRadius: 999, borderWidth: 1 },
  scrim: { position: "absolute", left: 0, right: 0, bottom: 0 },
  credit: { alignSelf: "flex-start", maxWidth: "100%" }, // only the credit itself is a button; the rest of the row steps
  caption: { position: "absolute", left: 0, right: 0, bottom: 0, paddingHorizontal: 18, gap: 4 },
  infoWrap: { flex: 1, paddingHorizontal: 16, justifyContent: "center" },
  panel: { borderRadius: 24, borderWidth: 1, padding: 18, gap: 14, alignSelf: "center", maxWidth: 560, width: "100%", boxShadow: GLASS_EDGE },
  text: { fontSize: 15, lineHeight: 22, color: S.palette.text },
  points: { gap: 10 },
  point: { flexDirection: "row", gap: 10 },
  dot: { width: 5, height: 5, borderRadius: 3, marginTop: 8 },
  flexText: { flex: 1, flexShrink: 1 },
  facts: { borderWidth: 1, borderRadius: 16, overflow: "hidden" },
  fact: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 14, paddingVertical: 11, minHeight: 44 },
  row: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 52, paddingHorizontal: 14, paddingVertical: 10, borderRadius: 16, borderWidth: 1, boxShadow: GLASS_EDGE },
  sources: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 8 },
  chip: { flexDirection: "row", alignItems: "center", gap: 4, minHeight: 26, paddingHorizontal: 10, borderRadius: 13, borderWidth: 1, alignSelf: "flex-start" },
  rowChips: { flexDirection: "row", flexWrap: "wrap", gap: 6, marginTop: 4 },
  titleRow: { flexDirection: "row", alignItems: "center", gap: 10 },
  band: { borderRadius: 22, borderWidth: 1, padding: 16, gap: 10, marginBottom: 6, boxShadow: GLASS_EDGE },
  tiles: { flexDirection: "row", flexWrap: "wrap", gap: 10 },
  tile: { width: "47%", flexGrow: 1, borderRadius: 16, borderWidth: 1, paddingHorizontal: 12, paddingVertical: 10, gap: 2, boxShadow: GLASS_EDGE },
  rank: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 64, borderRadius: 16, borderWidth: 1, paddingHorizontal: 14, paddingVertical: 10, boxShadow: GLASS_EDGE },
  numeral: { color: S.palette.text, fontVariant: ["tabular-nums"] },
  head: { gap: 2 },
  right: { alignItems: "flex-end", maxWidth: "48%", flexShrink: 1 },
  alignR: { textAlign: "right" },
  step: { flexDirection: "row", alignItems: "center", gap: 12 },
  stepDot: { width: 28, height: 28, borderRadius: 14, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  big: { gap: 0 },
  bigNum: { color: S.palette.text, fontSize: 30, lineHeight: 34, fontVariant: ["tabular-nums"] },
  bar: { height: 12, borderRadius: 6, borderWidth: 1, overflow: "hidden", flexDirection: "row" },
  legend: { flexDirection: "row", justifyContent: "space-between" },
  end: { flex: 1, justifyContent: "center", paddingHorizontal: 20, gap: 12 },
  endCard: { borderRadius: 26, borderWidth: 1, paddingVertical: 28, paddingHorizontal: 20, alignItems: "center", gap: 8, marginBottom: 12, boxShadow: GLASS_EDGE },
  center: { textAlign: "center" },
  cta2: { minHeight: 48, borderRadius: 24, borderWidth: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, paddingHorizontal: 24, boxShadow: GLASS_EDGE },
});
