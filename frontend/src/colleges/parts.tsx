// Phase 32: the Colleges screens' small parts, in the Wit Cards premium-glass look (theme tokens only).
import { GlossOverlay, LiquidMaterial } from "@/src/glass/liquid";
import { Image } from "expo-image";
import { LinearGradient } from "@/src/kit/Gradient";
import { getLinearGradientBackgroundImage } from "expo-linear-gradient/build/NativeLinearGradient.web";
import { useEffect, useState } from "react";
import { Linking, Platform, Pressable, StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { Easing, useAnimatedStyle, useSharedValue, withDelay, withTiming } from "react-native-reanimated";

import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { useMoves } from "@/src/kit/motion2";
import { fonts, radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { img, Picture } from "./api";

/** motion2's restrained entrance (Pocket 2): fade + 10 pt rise, 260 ms, staggered 55 ms per step (max 6 steps).
 * Transform and opacity only; under Reduce Motion / Smooth Mode (useMoves) it renders still and at once. */
export function Rise({ i = 0, children, style }: { i?: number; children: React.ReactNode; style?: StyleProp<ViewStyle> }) {
  const moves = useMoves();
  const t = useSharedValue(moves ? 0 : 1);
  useEffect(() => { if (moves) t.value = withDelay(Math.min(i, 6) * 55, withTiming(1, { duration: 260, easing: Easing.out(Easing.cubic) })); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const st = useAnimatedStyle(() => ({ opacity: t.value, transform: [{ translateY: 10 * (1 - t.value) }] }));
  return <Animated.View style={[style, st]}>{children}</Animated.View>;
}

// A college's own tone when it has no photo: fixed in both themes (it is a picture, like a photo), deep enough for
// white type. The photo's preview colour wins when there is one.
const TYPE_TONE: Record<string, string> = { IIT: "#22336E", NIT: "#145257", IIIT: "#4E2C66", GFTI: "#33405A", "State Govt": "#29513A", Private: "#6B3A30", Deemed: "#6A5226", BITS: "#6E2236" };
const mix = (hex: string, to: number, t: number) => "#" + [1, 3, 5].map((k) => Math.round(parseInt(hex.slice(k, k + 2), 16) * (1 - t) + to * t).toString(16).padStart(2, "0")).join("");
const toneOf = (type: string, preview?: string | null) => (preview && /^#[0-9a-f]{6}$/i.test(preview) ? mix(preview, 0, 0.35) : TYPE_TONE[type] ?? "#2A3550");
/** "IIT (BHU) Varanasi" → "BV", "NIT Trichy" → "Tr", "R V College of Engineering" → "RV". */
/** Phase 108 (REQ-10805/10806): colleges show names only - no cover, monogram or photo anywhere. The cover/photo code is
 *  kept, behind this flag (off). */
export const COLLEGE_PHOTOS = false;

export function monogram(short: string, type: string) {
  const w = short.replace(/[()\-,.&'‘’`"]/g, " ").split(/\s+/).filter((x) => x && !/^(of|and|the|for|in|at)$/i.test(x));
  const rest = w.length > 1 && /^(IIT|NIT|IIIT|BITS)$/i.test(w[0]) && type !== "Private" ? w.slice(1) : w;
  return rest.length > 1 ? (rest[0][0] + rest[1][0]).toUpperCase() : (rest[0] ?? "?").slice(0, 2).replace(/^./, (x) => x.toUpperCase());
}
type CoverOf = { short: string; type: string; hero?: Picture | null; hero_thumb?: string; preview?: string };
/** The college's picture: its hero photo when it has one, otherwise an elegant generated cover — a soft gradient in its
 * colour, its monogram in fine type and a hairline glass rim. Never a plain grey box. */
/** `monoTop` (Phase 51, medical hero only): the monogram sits high, clear of a long name + chips at the bottom. */
export function Cover({ c, size = "thumb", mono = 22, style, testID, monoTop }: { c: CoverOf; size?: "thumb" | "mid" | "full"; mono?: number; style?: StyleProp<ViewStyle>; testID?: string; monoTop?: number }) {
  const pic = c.hero ?? (c.hero_thumb ? { kind: "real" as const, thumb: c.hero_thumb, full: c.hero_thumb, preview: "", colour: c.preview ?? "", width: 0, height: 0, caption: c.short, credit: null } : null);
  if (pic) return <Photo pic={pic} size={size} style={style} testID={testID} />;
  const tone = toneOf(c.type, c.preview);
  const shades = [mix(tone, 255, 0.22), tone, mix(tone, 0, 0.3)] as const;
  // Phase 102 part 2 (Q-10207): on web a fixed-size cover (the list thumbs) paints the very CSS gradient expo-linear-gradient
  // would, computed from its known size - the library measures every instance after mount and renders it again, which
  // made each list row cost twice while flinging. Covers of unknown size keep the component.
  const f = Platform.OS === "web" ? StyleSheet.flatten(style) : undefined;
  const fixed = f && typeof f.width === "number" && typeof f.height === "number";
  return <View testID={testID} style={[{ overflow: "hidden" }, style]} accessibilityLabel={`${c.short} cover`}>
    {fixed ? <View style={[StyleSheet.absoluteFill, { backgroundImage: getLinearGradientBackgroundImage(shades, null, [0, 0], [1, 1], f.width as number, f.height as number) } as ViewStyle]} />
      : <LinearGradient colors={shades} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />}
    <View style={[StyleSheet.absoluteFill, styles.rim, { borderRadius: StyleSheet.flatten(style)?.borderRadius ?? 0 }]} />
    <View style={monoTop ? [styles.monoBox, { justifyContent: "flex-start", paddingTop: monoTop }] : styles.monoBox}>
      <T style={[styles.mono, { fontSize: mono, lineHeight: Math.round(mono * 1.15), letterSpacing: mono * 0.06 }]} numberOfLines={1}>{monogram(c.short, c.type)}</T>
      {mono >= 30 ? <T variant="eyebrow" style={monoTop ? [styles.monoType, styles.monoTypeTop] : styles.monoType} numberOfLines={monoTop ? 2 : undefined}>{c.type.toUpperCase()}</T> : null}
    </View>
  </View>;
}

/** A picture: its tiny preview first (or its colour), then the WebP from our server, kept in the disk cache.
  *  Phase 50: an inline LQIP (in the cover) wins; else Phase 49 (REQ-1152): a big variant shows the (already cached, 8 KB) thumb as its placeholder, so a photo is on screen at once. */
export function Photo({ pic, size = "thumb", style, testID }: { pic?: Picture | null; size?: "thumb" | "mid" | "full"; style?: StyleProp<ViewStyle>; testID?: string }) {
  const moves = useMoves();
  const { colors } = useTheme();
  const uri = (size === "mid" ? pic?.mid ?? pic?.full : pic?.[size]) ?? ""; // "mid": 720 px (Phase 39b), the 1080 px until a picture has one
  return <View testID={testID} style={[{ backgroundColor: pic?.colour ?? colors.surfaceSecondary, overflow: "hidden" }, style]}>
    {pic ? <Image source={{ uri: img(uri) }} placeholder={pic.preview ? { uri: pic.preview } : size !== "thumb" && pic.thumb ? { uri: img(pic.thumb) } : undefined} placeholderContentFit="cover" contentFit="cover" cachePolicy="memory-disk"
      priority={size === "thumb" ? "normal" : "high"} transition={moves ? 160 : 0} style={StyleSheet.absoluteFill} accessibilityLabel={pic.caption} recyclingKey={uri} /> : null}
  </View>;
}

/** The small credit under a picture: representative photos always say so; drawings claim nothing. Tap "i" for the rest. */
export function CreditLine({ pic, testID, onPhoto = false }: { pic?: Picture | null; testID: string; onPhoto?: boolean }) {
  const [open, setOpen] = useState(false);
  if (!pic || pic.kind === "drawing") return null;
  const c = pic.credit;
  const tone = onPhoto ? { color: "#FFFFFF" } : undefined; // white on a dark photo scrim in both themes
  // Phase 55 (owner order): college photos are removed, so the representative-image labels are gone too
  if (pic.generated || pic.kind === "representative") return null;
  return <View testID={testID} style={styles.credit}>
    <Pressable onPress={() => { tapFeedback(); setOpen(!open); }} hitSlop={10} accessibilityRole="button" accessibilityLabel="Photo credit" testID={`${testID}-toggle`} style={styles.creditRow}>
      <Icon name="info" size={12} color={onPhoto ? "#FFFFFF" : undefined} />
      <T variant="caption" tone="tertiary" numberOfLines={open ? undefined : 1} style={[styles.quiet, tone]}>
        {c ? `${c.author} · ${c.license}` : ""}{open && c?.source_page ? "  ·  source ↗" : ""}
      </T>
    </Pressable>
    {open && c?.source_page ? <Pressable onPress={() => Linking.openURL(c.source_page!)} testID={`${testID}-source`} hitSlop={8}>
      <T variant="caption" tone="secondary" style={tone}>Wikimedia Commons · {c.title.replace(/^File:/, "")}</T>
    </Pressable> : null}
  </View>;
}

export function Chip({ label, on, onPress, testID, caret, icon }: { label: string; on: boolean; onPress: () => void; testID: string; caret?: boolean; icon?: IconName }) {
  const { colors } = useTheme();
  const fg = on ? colors.onBrandPrimary : colors.text;
  return <PressScale testID={testID} hitSlop={4} onPress={() => { tapFeedback(); onPress(); }} accessibilityRole="button" accessibilityState={{ selected: on }}
    style={[styles.chip, on ? { backgroundColor: colors.brandPrimary, borderColor: colors.brandPrimary } : { borderColor: colors.border }]}>
    {/* Phase 63c: a clear glass chip; the chosen one a glossy brand droplet */}
    {on ? <GlossOverlay radius={18} strong /> : <LiquidMaterial radius={18} shadow={false} />}
    {icon ? <Icon name={icon} size={13} color={fg} /> : null}
    <T variant="label" style={{ color: fg }} numberOfLines={1}>{label}</T>
    {caret ? <T variant="caption" style={{ color: fg, opacity: 0.8 }}>▾</T> : null}
  </PressScale>;
}

/** A quiet hairline divider + caption pair used above lists ("SAB COLLEGES · 379"). */
export function Eyebrow({ text, testID }: { text: string; testID?: string }) {
  const { colors } = useTheme();
  return <View style={styles.eyebrow}><T testID={testID} variant="eyebrow" tone="secondary">{text}</T><View style={[styles.line, { backgroundColor: colors.hairline }]} /></View>;
}

export function Tag({ label, testID }: { label: string; testID?: string }) {
  const { colors } = useTheme();
  return <View testID={testID} style={[styles.tag, { borderColor: colors.border, backgroundColor: colors.surfaceSecondary }]}>
    <T variant="caption" tone="secondary">{label}</T>
  </View>;
}

const styles = StyleSheet.create({
  credit: { gap: 2, paddingTop: space.xs },
  creditRow: { flexDirection: "row", alignItems: "center", gap: 5, minHeight: 24 },
  rep: { fontStyle: "italic", fontSize: 11, lineHeight: 14 },
  quiet: { flexShrink: 1, fontSize: 11, lineHeight: 14 },
  chip: { height: 36, paddingHorizontal: 14, borderRadius: radius.pill, borderWidth: 1, flexDirection: "row", alignItems: "center", gap: 6, flexShrink: 0 },
  rim: { borderWidth: StyleSheet.hairlineWidth, borderColor: "rgba(255,255,255,0.38)" }, // glass rim on a fixed-tone cover
  monoBox: { flex: 1, alignItems: "center", justifyContent: "center", gap: 2 },
  mono: { fontFamily: fonts.regular, color: "#FFFFFF" }, // white on the fixed dark cover gradient, both themes
  monoType: { color: "rgba(255,255,255,0.78)" },
  monoTypeTop: { textAlign: "center", paddingHorizontal: 24 },
  eyebrow: { flexDirection: "row", alignItems: "center", gap: space.md },
  line: { flex: 1, height: StyleSheet.hairlineWidth },
  tag: { paddingHorizontal: 8, height: 22, borderRadius: radius.pill, borderWidth: 1, justifyContent: "center" },
});
