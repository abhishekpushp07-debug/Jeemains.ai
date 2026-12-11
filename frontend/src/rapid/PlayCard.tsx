// One Rapid Fire card (pockets j–l): prompt, formula where present, 4 options, the 20 s CardClock ring.
// Feedback uses the jewel palette quietly: emerald for right, ruby for wrong, sapphire for the picked-but-pending ring.
import { useEffect, useRef, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedProps, useSharedValue, withTiming } from "react-native-reanimated";
import Svg, { Circle } from "react-native-svg";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Breath } from "@/src/kit/feedback";
import { CARD_SECONDS, RfCard } from "@/src/rapid/api";
import { notation as nt } from "@/src/rapid/notation";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const ACircle = Animated.createAnimatedComponent(Circle);
const LETTERS = ["A", "B", "C", "D"];

/** The ring keeps its own time on the UI thread, so a tick never redraws the card. `onExpire` fires once at 20 s. */
export function CardClock({ cardId, running, onExpire, size = 44 }: { cardId: string; running: boolean; onExpire: () => void; size?: number }) {
  const { colors } = useTheme();
  const p = useSharedValue(0);
  const used = useRef({ id: cardId, ms: 0 }); // time already spent on this card: a pause keeps it, a new card resets it
  const r = size / 2 - 3, len = 2 * Math.PI * r;
  useEffect(() => {
    if (used.current.id !== cardId) used.current = { id: cardId, ms: 0 };
    const total = CARD_SECONDS * 1000, left = total - used.current.ms;
    p.value = used.current.ms / total;
    if (!running || left <= 0) return;
    const from = Date.now();
    p.value = withTiming(1, { duration: left, easing: Easing.linear });
    const t = setTimeout(onExpire, left);
    return () => { clearTimeout(t); cancelAnimation(p); used.current.ms += Date.now() - from; };
  }, [cardId, running]); // eslint-disable-line react-hooks/exhaustive-deps
  const props = useAnimatedProps(() => ({ strokeDashoffset: len * p.value }));
  const [urgent, setUrgent] = useState(false); // the last 5 s: the ring breathes (kit "arc breath")
  useEffect(() => {
    setUrgent(false);
    if (!running) return;
    const left = CARD_SECONDS * 1000 - used.current.ms - 5000;
    const t = setTimeout(() => setUrgent(true), Math.max(0, left));
    return () => clearTimeout(t);
  }, [cardId, running]);
  return (
    <View testID="rf-card-clock" style={{ width: size, height: size }}>
      <Breath on={urgent} size={size} color={colors.gold} />
      <Svg width={size} height={size}>
        <Circle cx={size / 2} cy={size / 2} r={r} stroke={colors.hairline} strokeWidth={2.5} fill="none" />
        <ACircle cx={size / 2} cy={size / 2} r={r} stroke={colors.gold} strokeWidth={2.5} fill="none" strokeLinecap="round" strokeDasharray={`${len} ${len}`}
          animatedProps={props} transform={`rotate(-90 ${size / 2} ${size / 2})`} />
      </Svg>
      <View style={StyleSheet.absoluteFill} pointerEvents="none"><View style={styles.clockMid}><Icon name="bolt" size={14} color={colors.gold} strokeWidth={1.6} /></View></View>
    </View>
  );
}

export function PlayCard({ card, choice, reveal, onPick }: { card: RfCard; choice: number | null; reveal: boolean; onPick: (i: number) => void }) {
  const { colors, scheme } = useTheme();
  return (
    <View style={{ gap: 12 }}>
      <GlassCard testID="rf-card" style={styles.card}>
        <T testID="rf-card-topic" variant="eyebrow" tone="tertiary" numberOfLines={2}>{(card.topic || card.chapter).toUpperCase()}</T>
        <T testID="rf-card-prompt" variant="headline" style={{ color: scheme === "dark" ? colors.textSecondary : colors.text }}  /* dark: rose-pearl, never the wrong-answer red */>{nt(card.prompt)}</T>
        {card.formula && (!card.formula_after || reveal) ? (  /* REQ-280: a formula that gives the answer away waits */
          <View style={[styles.formula, { backgroundColor: colors.sapphireFill, borderColor: colors.hairline }]}>
            <T testID="rf-card-formula" variant="title" style={{ color: colors.sapphire }}>{nt(card.formula)}</T>
          </View>
        ) : null}
      </GlassCard>
      {card.options.map((o, i) => {
        const right = reveal && i === card.answer, wrong = reveal && choice === i && i !== card.answer;
        const tone = right ? colors.emerald : wrong ? colors.ruby : null;
        return (
          <PressScale key={i} testID={`rf-option-${i}`} accessibilityRole="button" accessibilityState={{ disabled: reveal, selected: choice === i }} disabled={reveal} onPress={() => onPick(i)}>
            <GlassCard style={[styles.option, tone ? { borderColor: tone, borderWidth: 1.5, backgroundColor: right ? colors.emeraldFill : colors.rubyFill } : null]} radius={18}>
              <View style={[styles.letter, { borderColor: tone ?? colors.hairline }]}>
                {right ? <Icon name="check" size={14} color={colors.emerald} strokeWidth={2.4} /> : wrong ? <Icon name="close" size={13} color={colors.ruby} strokeWidth={2.4} /> : <T variant="caption" tone="secondary">{LETTERS[i]}</T>}
              </View>
              <T variant="body" style={{ flex: 1, color: scheme === "dark" ? colors.textSecondary : colors.text }}>{nt(o)}</T>
            </GlassCard>
          </PressScale>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  clockMid: { flex: 1, alignItems: "center", justifyContent: "center" },
  card: { padding: 18, gap: 10 },
  formula: { borderRadius: 14, borderWidth: StyleSheet.hairlineWidth, paddingHorizontal: 14, paddingVertical: 10, alignSelf: "stretch" },
  option: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 14, paddingVertical: 12, minHeight: 54 },
  letter: { width: 28, height: 28, borderRadius: 14, borderWidth: 1, alignItems: "center", justifyContent: "center" },
});
