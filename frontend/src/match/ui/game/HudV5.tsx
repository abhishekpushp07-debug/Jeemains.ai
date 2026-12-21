// Phase 94c (UI v5): the composed HUD - the owner's two rows (see Hud5.tsx for the pieces).
import { LinearGradient } from "expo-linear-gradient";
import { StyleSheet, Text, View } from "react-native";
import { useEffect } from "react";
import Animated, { useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";
import Svg, { Defs, LinearGradient as SvgGrad, Path, Stop } from "react-native-svg";

import type { Session } from "@/src/match/engine";
import { fonts } from "@/src/theme";
import { useWorld } from "@/src/match/ui/World";
import { Badge, Heart, Icon, PlusBubble, RoundBtn } from "./Hud5";
import type { useMatchGame } from "./useMatchGame";

type Round = ReturnType<typeof useMatchGame>["round"];
const STAR = "M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z";

export function Star({ on, size, testID }: { on: boolean; size: number; testID?: string }) {
  const w = useWorld();
  return <Svg testID={testID} width={size} height={size} viewBox="0 0 24 24">
    <Defs><SvgGrad id="st" x1="0.2" y1="0" x2="0.6" y2="1"><Stop offset="0" stopColor="#FFF3A6" /><Stop offset="0.45" stopColor={w.star} /><Stop offset="1" stopColor="#E08A00" /></SvgGrad></Defs>
    <Path d={STAR} fill={on ? "url(#st)" : w.starOff} stroke={on ? "#B97300" : "#FFFFFF"} strokeWidth={on ? 0.9 : 1.2} />
    {on ? <Path d="M9.6 9.2l1.6-3.4" stroke="#FFFFFF" strokeWidth={1.5} strokeLinecap="round" opacity={0.9} /> : null}
  </Svg>;
}

export function HudV5({ s, r, width, reduce, anchors, onHint, onUndo, onHelp }: { s: Session; r: Round; width: number; reduce: boolean; anchors: string;
  onHint: () => void; onUndo: () => void; onHelp: () => void }) {
  const w = useWorld();
  const d = width < 360 ? 54 : width < 400 ? 60 : 66, big = width < 360 ? 40 : width < 400 ? 46 : 52, heart = width < 360 ? 17 : width < 400 ? 20 : 22;
  const secs = Math.ceil(r.leftMs / 1000), frac = r.tiles.total ? 1 - r.tiles.left / r.tiles.total : 0;
  const fv = useSharedValue(frac);
  useEffect(() => { fv.set(withTiming(frac, { duration: reduce ? 0 : 420 })); }, [frac, fv, reduce]);
  const bar = useAnimatedStyle(() => ({ width: `${fv.get() * 100}%` }));
  return (
    <View testID="match-hud" style={styles.wrap}>
      <View style={styles.top}>
        <View style={styles.left}>
          <Text testID="match-hud-level" accessibilityLabel={`level ${s.level}`} allowFontScaling={false} style={[styles.level, { color: w.ink, fontSize: width < 360 ? 15 : 17 }]}>LEVEL <Text style={[styles.levelN, { color: w.deep, fontSize: width < 360 ? 19 : 22 }]}>{String(s.level)}</Text></Text>
          <View testID="match-hud-lives" accessible accessibilityLabel={`${r.lives} of 5 lives left`} style={styles.hearts}>
            {Array.from({ length: 5 }, (_, i) => <Heart key={i} on={i < r.lives} size={heart} reduce={reduce} />)}
          </View>
        </View>
        <View style={styles.mid}>
          <Text allowFontScaling={false} style={[styles.small, { color: w.ink }]}>SCORE</Text>
          <Text testID="match-hud-score" accessibilityLabel={`score ${r.score}`} allowFontScaling={false} style={[styles.score, { color: w.deep, fontSize: big, lineHeight: big * 1.08 }]}>{String(r.score)}</Text>
          <Text testID="match-hud-best" allowFontScaling={false} style={[styles.small, { color: w.ink }]}>{`BEST ${r.best.toLocaleString("en-US")}`}</Text>
        </View>
        <View style={styles.right}>
          <Badge testID="match-hud-time" label="TIME" value={`${secs}s`} d={d} tone={w.time} frac running={r.running} leftMs={r.leftMs} limitMs={r.limitMs} a11y={`time ${secs} seconds left`} />
          <Badge testID="match-hud-moves" label="MOVES" value={String(s.moves)} d={d} tone={w.moves} a11y={`moves ${s.moves}`} />
          <PlusBubble k={r.timeouts} reduce={reduce} at={{ left: d / 2 - 32, top: d / 2 - 22 }} />
        </View>
      </View>
      <View style={styles.second}>
        <RoundBtn testID="match-hint" a11y={r.hintLeft ? "Hint: show one match (−10)" : "Hint used"} d={46} accent off={!r.hintLeft} onPress={onHint}><Icon name="bulb" size={24} color="#FFFFFF" /></RoundBtn>
        <View style={styles.prog}>
          <View style={styles.progTop}>
            <Text testID="match-tiles-left" accessibilityLabel={`${r.tiles.left} tiles left`} allowFontScaling={false} style={[styles.left2, { color: w.ink }]}>
              <Text style={{ color: w.accentText }}>{String(r.tiles.left)}</Text>{r.tiles.left === 1 ? " tile left" : " tiles left"}
            </Text>
            <View testID="match-stars" accessible accessibilityLabel={`${r.outcome?.stars ?? 0} of 3 stars`} style={styles.stars}>
              {[1, 2, 3].map((n) => <Star key={n} on={(r.outcome?.stars ?? 0) >= n} size={17} />)}
            </View>
          </View>
          <View style={[styles.track, { backgroundColor: w.track }]}>
            <Animated.View style={[styles.fill, bar]}><LinearGradient colors={w.bar} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={StyleSheet.absoluteFill} /><View style={styles.barGloss} /></Animated.View>
          </View>
        </View>
        <RoundBtn testID="match-undo" a11y={r.canUndo ? "Undo the last move" : "Undo unavailable"} d={44} off={!r.canUndo} onPress={onUndo}><Icon name="undo" size={21} color={w.ink} /></RoundBtn>
        <RoundBtn testID="match-help" a11y="How to play" d={44} onPress={onHelp}><Text allowFontScaling={false} style={[styles.q, { color: w.ink }]}>?</Text></RoundBtn>
      </View>
      <View testID="match-hud-anchors" accessible accessibilityLabel={anchors || "No anchors on the board"} style={styles.a11y} />
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { gap: 10 },
  top: { flexDirection: "row", alignItems: "center", gap: 6 },
  left: { flex: 1.1, gap: 6 },
  level: { fontFamily: fonts.bold, letterSpacing: 0.6 },
  levelN: { fontFamily: fonts.bold, letterSpacing: 0 }, // v5.1: the number bold and rich in the deep accent
  hearts: { flexDirection: "row", gap: 2 },
  mid: { flex: 1, alignItems: "center" },
  small: { fontFamily: fonts.bold, fontSize: 10.5, letterSpacing: 1.6 },
  score: { fontFamily: fonts.bold, letterSpacing: -1.5, fontVariant: ["tabular-nums"], textShadowColor: "rgba(255,255,255,0.9)", textShadowOffset: { width: 0, height: 1.5 }, textShadowRadius: 0.5 },
  right: { flexDirection: "row", gap: 6 },
  second: { flexDirection: "row", alignItems: "center", gap: 10 },
  prog: { flex: 1, gap: 6 },
  progTop: { flexDirection: "row", alignItems: "flex-end" },
  left2: { flex: 1, fontFamily: fonts.bold, fontSize: 15 },
  stars: { flexDirection: "row", gap: 2 },
  track: { height: 11, borderRadius: 6, overflow: "hidden", borderWidth: 1.5, borderColor: "#FFFFFF", shadowColor: "#000", shadowOpacity: 0.06, shadowRadius: 2 },
  fill: { position: "absolute", left: 0, top: 0, bottom: 0, borderRadius: 6, overflow: "hidden" },
  barGloss: { position: "absolute", left: 3, right: 3, top: 1.2, height: 2.5, borderRadius: 2, backgroundColor: "rgba(255,255,255,0.6)" }, // the glossy top line
  q: { fontFamily: fonts.bold, fontSize: 20 },
  a11y: { position: "absolute", width: 1, height: 1, opacity: 0 },
});
