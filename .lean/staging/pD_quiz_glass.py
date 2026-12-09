# Pocket D (9 Dec 2026, the owner: "give the sign-in Quiz a card look, a little glass, after the LiquidGlass shot"):
# the tab bar's Quiz key and the teal line now sit in one frosted glass card. Behaviour, words and testIDs unchanged.
# Applies only if every old line is found exactly once; otherwise changes nothing.
import sys
F = "/app/frontend/"
OLD_JSX = '''  return <View style={styles.wrap}>
    <Press testID="entry-quiz" onPress={play} disabled={busy} accessibilityRole="button" scaleTo={0.96} style={[styles.press, !ready && !wanted && styles.waiting]}
      accessibilityLabel="Quiz. Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts. No pen, only brain. Bina sign-in ke khelo.">
      {/* The tab bar's Quiz key as it stands on Home: the turning diamond and its glowing name on the ink-black dock. */}
      <View testID="entry-quiz-dock" style={styles.dock}>
        <RapidGem size={narrow ? 52 : 60} testID="entry-quiz-gem" />
        {/* Orange-gold with a soft glow, like the fire in the diamond above it (as on the tab bar). */}
        <T testID="entry-quiz-label" w="bold" size={13} numberOfLines={1} color={fx.ember} style={styles.label}>QUIZ</T>
      </View>
      <View testID="entry-quiz-tab" style={styles.tab}>
        <T testID="entry-quiz-line" w="semibold" size={narrow ? 12 : 12.5} color={arena.tealOutline} style={styles.center}>Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts.</T>
        <T testID="entry-quiz-motto" w="heavy" size={narrow ? 12.5 : 13} color={arena.tealOutline} style={[styles.center, styles.motto]}>NO PEN, ONLY BRAIN.</T>
      </View>
      {busy || wanted ? <ActivityIndicator testID="entry-quiz-busy" color={colors.brandPrimary} /> : null}
    </Press>
    <ErrorBox testID="entry-quiz-error" error={error} />
  </View>;
}

const styles = StyleSheet.create({
  wrap: { gap: space.sm },
  press: { alignItems: "center", gap: 8, paddingVertical: space.xs },
  waiting: { opacity: 0.55 }, // the session check is still running: a tap now plays the moment it ends
  dock: {'''
NEW_JSX = '''  return <View style={styles.wrap}>
    <Press testID="entry-quiz" onPress={play} disabled={busy} accessibilityRole="button" scaleTo={0.96} style={[styles.press, !ready && !wanted && styles.waiting]}
      accessibilityLabel="Quiz. Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts. No pen, only brain. Bina sign-in ke khelo.">
      {/* One frosted glass card (the owner, 9 Dec 2026, after the LiquidGlass look): a white rim, a soft light on its upper
          half and a wide soft shadow under it. The shadow is on the key itself, whose base is solid (no dark patch through
          the glass on Android); the glass layers are drawn on top and never take a tap. */}
      <View testID="entry-quiz-card" style={styles.glass}>
        <LinearGradient pointerEvents="none" colors={[colors.custom_quizGlassFrom, colors.custom_quizGlassTo]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
        <LinearGradient pointerEvents="none" colors={[colors.custom_quizGloss, colors.custom_clear]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.gloss} />
        <View style={[styles.content, narrow && styles.contentNarrow]}>
          {/* The tab bar's Quiz key as it stands on Home (the turning diamond and its glowing name on the ink-black dock),
              set in a thick soft rim of glass. */}
          <View style={styles.halo}>
            <View testID="entry-quiz-dock" style={styles.dock}>
              <RapidGem size={narrow ? 52 : 60} testID="entry-quiz-gem" />
              {/* Orange-gold with a soft glow, like the fire in the diamond above it (as on the tab bar). */}
              <T testID="entry-quiz-label" w="bold" size={13} numberOfLines={1} color={fx.ember} style={styles.label}>QUIZ</T>
            </View>
          </View>
          <View testID="entry-quiz-tab" style={styles.tab}>
            <T testID="entry-quiz-line" w="semibold" size={narrow ? 12 : 12.5} color={arena.tealOutline} style={styles.center}>Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts.</T>
            <T testID="entry-quiz-motto" w="heavy" size={narrow ? 12.5 : 13} color={arena.tealOutline} style={[styles.center, styles.motto]}>NO PEN, ONLY BRAIN.</T>
          </View>
          {busy || wanted ? <ActivityIndicator testID="entry-quiz-busy" color={colors.brandPrimary} /> : null}
        </View>
      </View>
    </Press>
    <ErrorBox testID="entry-quiz-error" error={error} />
  </View>;
}

const GLASS_RADIUS = 32;
const styles = StyleSheet.create({
  wrap: { gap: space.sm },
  press: { borderRadius: GLASS_RADIUS, backgroundColor: colors.custom_quizGlassTo, shadowColor: colors.custom_quizShadow, shadowOpacity: 1,
    shadowRadius: 24, shadowOffset: { width: 0, height: 12 }, elevation: 6 },
  waiting: { opacity: 0.55 }, // the session check is still running: a tap now plays the moment it ends
  glass: { borderRadius: GLASS_RADIUS, borderWidth: 1.5, borderColor: colors.custom_quizRim, overflow: "hidden" },
  gloss: { position: "absolute", top: 0, left: 0, right: 0, height: "55%" },
  content: { alignItems: "center", gap: space.md, padding: space.lg + 2 },
  contentNarrow: { padding: space.md + 2 },
  halo: { padding: 6, borderRadius: radius.lg + 6, borderWidth: 1, borderColor: colors.custom_quizHaloLine, backgroundColor: colors.custom_quizHalo },
  dock: {'''
edits = {
    F + "src/components/auth/QuizDoor.tsx": [
        ('''import { useRouter } from "expo-router";''', '''import { useRouter } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";'''),
        (OLD_JSX, NEW_JSX),
    ],
    F + "src/theme.ts": [
        # The dark palette (the light one spreads it and overrides below).
        ('''  custom_chipFrom: "#FFFFFF", custom_chipTo: "#F3F3F6",
''', '''  custom_chipFrom: "#FFFFFF", custom_chipTo: "#F3F3F6",
  // Sign-in Quiz glass card (9 Dec 2026, after the LiquidGlass look): frosted base, the soft light on its upper half,
  // the white rim, the wide soft shadow, and the thick glass rim round the ink-black dock.
  custom_quizGlassFrom: "#1E1F25", custom_quizGlassTo: "#131418", custom_quizGloss: "rgba(255,255,255,0.08)", custom_quizRim: "rgba(255,255,255,0.16)",
  custom_quizShadow: "rgba(0,0,0,0.45)", custom_quizHalo: "rgba(255,255,255,0.07)", custom_quizHaloLine: "rgba(255,255,255,0.10)",
'''),
        ('''  custom_bar: "#F6F6F8", custom_barLine: "#ECECF0",
''', '''  custom_bar: "#F6F6F8", custom_barLine: "#ECECF0",
  custom_quizGlassFrom: "#FFFFFF", custom_quizGlassTo: "#ECEEF3", custom_quizGloss: "rgba(255,255,255,0.85)", custom_quizRim: "#FFFFFF",
  custom_quizShadow: "rgba(16,24,40,0.10)", custom_quizHalo: "rgba(255,255,255,0.78)", custom_quizHaloLine: "rgba(16,24,40,0.06)",
'''),
    ],
}
texts = {p: open(p).read() for p in edits}
bad = [(p, o[:70]) for p, es in edits.items() for o, _ in es if texts[p].count(o) != 1]
if bad:
    print("NOT APPLIED, not found exactly once:", bad); sys.exit(1)
for p, es in edits.items():
    s = texts[p]
    for o, n in es:
        s = s.replace(o, n)
    open(p, "w").write(s)
print("applied", len(edits), "files")
