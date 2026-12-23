// Big glass cards under the grid (Revision 3, r3-f/g/h): exam countdown, Dream college, share.
import { useRouter } from "expo-router";
import { useEffect, useId, useState } from "react";
import { StyleSheet, View } from "react-native";
import Svg, { Defs, LinearGradient, Path, Stop } from "react-native-svg";

import { LogoMark } from "@/src/brand/Logo";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { countdownProgress, countdownState } from "@/src/home/countdown";
import type { Countdown, ShareConfig } from "@/src/home/homeConfig";
import { shareInvite } from "@/src/home/share";
import { Icon } from "@/src/icons/Icon";
import { useNote } from "@/src/note/Note";
import { GlassDial, GlassOrb } from "@/src/objects/GlassObjects";
import type { Exam } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { afterPaint } from "@/src/kit/afterPaint";

const polar = (a: number, r: number) => [50 + r * Math.cos((a * Math.PI) / 180), 50 + r * Math.sin((a * Math.PI) / 180)];
const arc = (from: number, to: number, r: number) => {
  const [x1, y1] = polar(from, r);
  const [x2, y2] = polar(to, r);
  return `M${x1.toFixed(2)} ${y1.toFixed(2)} A${r} ${r} 0 ${to - from > 180 ? 1 : 0} 1 ${x2.toFixed(2)} ${y2.toFixed(2)}`;
};

/** The approved glass orb inside a ref3-style ring arc; the arc shows how much of the wait has passed. */
function CountdownArt({ size, progress }: { size: number; progress: number }) {
  const { colors, scheme } = useTheme();
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  const end = -90 + 359.9 * Math.max(0.02, progress);
  return (
    <View style={{ width: size, height: size, alignItems: "center", justifyContent: "center" }} pointerEvents="none">
      <Svg width={size} height={size} viewBox="0 0 100 100" style={StyleSheet.absoluteFill}>
        <Defs>
          <LinearGradient id={`${id}a`} x1="0" y1="0" x2="1" y2="1">
            <Stop offset="0" stopColor={colors.ring?.[0] ?? colors.brandPrimary} stopOpacity={1} />
            <Stop offset="1" stopColor={colors.ring?.[1] ?? colors.brandPrimary} stopOpacity={colors.ring ? 1 : 0.35} />
          </LinearGradient>
        </Defs>
        <Path d={arc(-90, 269.9, 46)} stroke={scheme === "dark" ? "rgba(255,255,255,0.10)" : "rgba(30,36,58,0.08)"} strokeWidth="3.4" fill="none" />
        {progress > 0 ? <Path d={arc(-90, end, 46)} stroke={`url(#${id}a)`} strokeWidth="3.4" strokeLinecap="round" fill="none" /> : null}
      </Svg>
      <View><GlassOrb size={Math.round(size * 0.82)} /></View>
    </View>
  );
}

export function CountdownCard({ countdown, exam, compact }: { countdown: Countdown[]; exam: Exam; compact: boolean }) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 60_000); return () => clearInterval(t); }, []);
  const c = countdown.find((x) => x.exam === exam) ?? countdown[0];
  const st = countdownState(c, now);
  return (
    <GlassCard testID="countdown-card" style={[styles.card, compact && styles.cardCompact]}>
      <View style={styles.words}>
        <T variant="eyebrow" tone="tertiary">EXAM COUNTDOWN</T>
        <T testID="countdown-name" variant="headline">{c.name}</T>
        {c.dateLabel ? <T testID="countdown-date" variant="callout" tone="secondary">{c.dateLabel}</T> : null}
        {st.kind === "days" ? (
          <View style={styles.daysRow}>
            <T testID="countdown-days" variant="display" style={compact ? styles.daysCompact : styles.days}>{st.days}</T>
            <T variant="label" tone="secondary">{st.days === 1 ? "day left" : "days left"}</T>
          </View>
        ) : null}
        {st.kind === "started" ? <T testID="countdown-started" variant="label" style={styles.gap}>Exam shuru ho gaya. All the best!</T> : null}
        {st.kind === "tba" && c.note ? <T testID="countdown-note" variant="callout" tone="secondary" style={styles.gap}>{c.note}</T> : null}
        {c.source && st.kind !== "tba" ? <T testID="countdown-source" variant="caption" tone="tertiary" style={styles.source}>{c.source}</T> : null}
      </View>
      <CountdownArt size={compact ? 92 : 112} progress={countdownProgress(c, now)} />
    </GlassCard>
  );
}

export function DreamCollegeCard({ compact }: { compact: boolean }) {
  const router = useRouter();
  const { colors } = useTheme();
  return (
    <PressScale testID="dream-college-card" accessibilityRole="button" accessibilityLabel="Dream college. Apne 5 dream colleges chuno" onPress={() => afterPaint(() => router.push("/colleges"))}>
      <GlassCard style={[styles.card, compact && styles.cardCompact]}>
        <View style={styles.words}>
          <T variant="eyebrow" tone="tertiary">COLLEGES</T>
          <T testID="dream-college-title" variant="title" style={compact ? styles.titleCompact : undefined}>Dream college</T>
          <T testID="dream-college-line" variant="callout" tone="secondary">Apne 5 dream colleges chuno</T>
          <View style={[styles.go, { borderColor: colors.hairline, backgroundColor: colors.surfaceSecondary }]}>
            <Icon name="arrowUpRight" size={16} color={colors.onSurface} />
          </View>
        </View>
        <GlassDial size={compact ? 92 : 112} />
      </GlassCard>
    </PressScale>
  );
}

export function ShareCard({ share, exam, compact }: { share: ShareConfig; exam: Exam; compact: boolean }) {
  const { colors } = useTheme();
  const note = useNote();
  const [busy, setBusy] = useState(false);
  const onShare = async () => {
    if (busy) return;
    setBusy(true);
    const r = await shareInvite(share, exam);
    setBusy(false);
    if (r === "copied") note("Link copied");
  };
  return (
    <GlassCard testID="share-card" style={[styles.card, compact && styles.cardCompact]}>
      <View style={styles.words}>
        <T variant="eyebrow" tone="tertiary">INVITE</T>
        <T testID="share-title" variant="title" style={compact ? styles.titleCompact : undefined}>Share it with your friends.</T>
        <PressScale testID="share-button" accessibilityRole="button" accessibilityLabel="Share" onPress={onShare} style={[styles.cta, { backgroundColor: colors.ctaBg, borderColor: colors.hairline, borderWidth: 1 }]}>
          <Icon name="share" size={16} color={colors.ctaText} />
          <T variant="label" style={{ color: colors.ctaText }}>Share</T>
        </PressScale>
      </View>
      <View style={styles.mark}><LogoMark size={compact ? 64 : 78} /></View>
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { flexDirection: "row", alignItems: "center", padding: 20, gap: 12, minHeight: 156 },
  cardCompact: { padding: 16, gap: 8, minHeight: 140 },
  words: { flex: 1, gap: 5 },
  daysRow: { flexDirection: "row", alignItems: "baseline", gap: 6, marginTop: 4 },
  days: { fontSize: 36, lineHeight: 40 },
  daysCompact: { fontSize: 32, lineHeight: 36 },
  gap: { marginTop: 6 },
  source: { marginTop: 4, fontFamily: "Geist-400" },
  titleCompact: { fontSize: 21, lineHeight: 27 },
  go: { marginTop: 8, width: 34, height: 34, borderRadius: 17, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  cta: { marginTop: 10, alignSelf: "flex-start", height: 44, paddingHorizontal: 20, borderRadius: 22, flexDirection: "row", alignItems: "center", gap: 8 },
  mark: { paddingRight: 6 },
});
