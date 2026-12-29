// Phase 120b (REQ-12012, REQ-12013, Q-12001): the founder's request card. The owner's copy is used exactly as written
// (phase120b/requirement.md); a light/dark-aware glass card with a soft warm gradient accent, the app's own type (no new
// font files) plus the system serif for the title, pull line and signature, and one tiny drawn flourish (the only
// decorative asset). "Doston ko bhejo" opens the native share sheet; "Rating do" shows only once PLAY_STORE_URL is set
// on the server (/api/app/config).
import Constants from "expo-constants";
import { LinearGradient } from "expo-linear-gradient";
import { useEffect, useState } from "react";
import { Linking, Share, StyleSheet, View } from "react-native";
import Svg, { Circle, Path } from "react-native-svg";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { SERIF } from "@/src/jl/rank/tones";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { bootPart } from "@/src/net/bootstrap";

// eslint-disable-next-line @typescript-eslint/no-require-imports
const PKG: string = Constants.expoConfig?.android?.package || require("../../app.json").expo.android.package; // web has no android config at runtime
let cfgP: Promise<{ play_store_url: string | null }> | null = null;
const appConfig = () => (cfgP ??= bootPart<{ play_store_url: string | null }>("config").then((b) => b ?? fetch(`${process.env.EXPO_PUBLIC_BACKEND_URL}/api/app/config`).then((r) => r.json())).catch((e) => { cfgP = null; throw e; })); // P133b: bootstrap first

export function FounderCard() {
  const { colors, scheme } = useTheme();
  const [store, setStore] = useState<string | null>(null);
  useEffect(() => { void appConfig().then((c) => setStore(c.play_store_url || null)).catch(() => {}); }, []);
  const link = store ?? `https://play.google.com/store/apps/details?id=${PKG}`;
  const share = () => void Share.share({ message: `Main Wit Cards se JEE/NEET ki taiyaari kar raha hoon. Bilkul free hai! Tum bhi try karo: ${link}` }).catch(() => {});
  const dark = scheme === "dark";
  const warm = dark ? ["rgba(226,194,124,0.20)", "rgba(255,92,118,0.08)", "rgba(226,194,124,0)"] as const : ["rgba(154,116,40,0.16)", "rgba(242,68,92,0.06)", "rgba(154,116,40,0)"] as const;
  const B = ({ children }: { children: string }) => <T variant="body" style={[styles.bold, { color: colors.onSurface }]}>{children}</T>;
  const P = ({ children, testID }: { children: React.ReactNode; testID: string }) => <T testID={testID} variant="body" style={[styles.p, { color: colors.textSecondary }]}>{children}</T>;
  return (
    <GlassCard testID="mission-founder-card" radius={28} style={styles.card}>
      <LinearGradient pointerEvents="none" colors={warm} start={{ x: 0, y: 0 }} end={{ x: 0.9, y: 0.75 }} style={StyleSheet.absoluteFill} />
      <View pointerEvents="none" style={[styles.rule, { backgroundColor: colors.gold }]} />
      <Flourish color={colors.gold} />
      <T testID="mission-founder-title" accessibilityRole="header" style={[styles.title, { color: colors.onSurface }]}>Ek chhoti si guzaarish</T>
      <P testID="mission-founder-p1">Wit Cards poori tarah <B>free</B> hai, aur hamesha free rahega.</P>
      <P testID="mission-founder-p2">Ise <B>Abhishek Pushp</B> ne din-raat ki mehnat aur <B>apne kharche</B> se banaya hai, taaki har student, chahe woh kisi bhi shehar ya gaon se ho, bina ek rupaya diye padh sake aur JEE/NEET crack kar sake.</P>
      <P testID="mission-founder-p3">Agar yeh app aapke kaam aa raha hai, toh bas do kaam kijiye: <B>roz thoda padhiye</B>, aur <B>ek dost ko bhi bataiye</B>.</P>
      <View style={[styles.quote, { borderLeftColor: colors.gold }]}>
        <T testID="mission-founder-quote" style={[styles.quoteText, { color: colors.onSurface }]}>Aapki selection hi hamari fees hai.</T>
      </View>
      <View testID="mission-founder-signature" accessible accessibilityLabel="— Abhishek Pushp, Founder, Wit Cards" style={styles.sign}>
        <View style={[styles.signLine, { backgroundColor: colors.gold }]} />
        <T style={[styles.signText, { color: colors.textSecondary }]}>
          — <T style={[styles.signName, { color: colors.onSurface }]}>Abhishek Pushp</T>, Founder, Wit Cards
        </T>
      </View>
      <View style={styles.actions}>
        <PressScale testID="mission-share-button" accessibilityRole="button" accessibilityLabel="Doston ko bhejo" onPress={share}
          style={[styles.btn, { backgroundColor: colors.ctaFill, borderColor: colors.ctaRim }]}>
          <Icon name="share" size={18} color={colors.ctaLabel} /><T variant="label" style={{ color: colors.ctaLabel }}>Doston ko bhejo</T>
        </PressScale>
        {store ? (
          <PressScale testID="mission-rate-button" accessibilityRole="link" accessibilityLabel="Rating do" onPress={() => void Linking.openURL(store)}
            style={[styles.btn, { backgroundColor: colors.goldFill, borderColor: colors.gold }]}>
            <Icon name="star" size={18} color={colors.gold} /><T variant="label" style={{ color: colors.onSurface }}>Rating do</T>
          </PressScale>
        ) : null}
      </View>
    </GlassCard>
  );
}

/** The one decorative asset: a tiny drawn laurel-dot flourish at the card's top-right. */
function Flourish({ color }: { color: string }) {
  return (
    <Svg pointerEvents="none" width={64} height={28} viewBox="0 0 64 28" style={styles.flourish}>
      <Path d="M4 20c10-12 22-14 28-14s18 2 28 14" stroke={color} strokeWidth={1.2} fill="none" strokeLinecap="round" opacity={0.7} />
      <Circle cx="32" cy="6" r="2.2" fill={color} opacity={0.85} />
      <Circle cx="18" cy="11" r="1.2" fill={color} opacity={0.55} />
      <Circle cx="46" cy="11" r="1.2" fill={color} opacity={0.55} />
    </Svg>
  );
}

const styles = StyleSheet.create({
  card: { padding: 24, paddingTop: 28, gap: 14, overflow: "hidden" },
  rule: { position: "absolute", left: 0, top: 28, width: 3, height: 44, borderTopRightRadius: 3, borderBottomRightRadius: 3, opacity: 0.85 },
  flourish: { position: "absolute", right: 18, top: 18 },
  title: { fontFamily: SERIF, fontSize: 28, lineHeight: 34, letterSpacing: -0.3, paddingRight: 64 },
  p: { lineHeight: 24 },
  bold: { fontFamily: "Geist-600", lineHeight: 24 },
  quote: { borderLeftWidth: 2, paddingLeft: 14, paddingVertical: 2, marginTop: 2 },
  quoteText: { fontFamily: SERIF, fontStyle: "italic", fontSize: 19, lineHeight: 26 },
  sign: { marginTop: 4, gap: 10 },
  signLine: { width: 36, height: 1, opacity: 0.7 },
  signText: { fontFamily: SERIF, fontStyle: "italic", fontSize: 15, lineHeight: 22 },
  signName: { fontFamily: SERIF, fontStyle: "italic", fontWeight: "700", fontSize: 16 },
  actions: { flexDirection: "row", flexWrap: "wrap", gap: 10, marginTop: 6 },
  btn: { flexDirection: "row", alignItems: "center", gap: 8, minHeight: 46, paddingHorizontal: 18, borderRadius: 23, borderWidth: 1 },
});
