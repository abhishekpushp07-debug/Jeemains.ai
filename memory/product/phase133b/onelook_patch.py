# Phase 133b "one look" pocket (REQ-13336..13340): applied after the "before" shots were taken.
import re
from pathlib import Path

FE = Path("/app/frontend")


def edit(rel, pairs):
    p = FE / rel
    s = p.read_text()
    for a, b in pairs:
        assert a in s, (rel, a[:80])
        s = s.replace(a, b)
    p.write_text(s)


# 1. Rapid Fire / Rank / Dream motion tier: always the still tier (its endless loops rest; their static pictures stay)
edit("src/jl/motion.tsx", [("""export function useLowMotion() {
  const reduced = useReducedMotion();
  const level = useShineLevel();
  return !!reduced || level === STILL;
}""", """export function useLowMotion() {
  // Phase 133b owner decision (REQ-13336): one look for every device - Rapid Fire's endless loops always rest at their
  // static picture (the still tier), whatever the phone. Hooks stay called in the same order.
  useReducedMotion();
  useShineLevel();
  return true;
}""")])

# 2. loading skeletons: no shimmer sweep / breathing (static placeholders)
edit("src/kit/feedback.tsx", [("""  useEffect(() => { if (animate) x.value = withRepeat(withTiming(1, { duration: 1300, easing: Easing.inOut(Easing.quad) }), -1, false); }, [animate, x]);""",
                               """  useEffect(() => { if (animate && LOOPS) x.value = withRepeat(withTiming(1, { duration: 1300, easing: Easing.inOut(Easing.quad) }), -1, false); }, [animate, x]); // P133b: no shimmer""")])
edit("src/jl/components/ui.tsx", [("""    if (WEB_LOOP) return; // web: CSS keyframes
    o.value = withRepeat(withTiming(1, { duration: 700 }), -1, true);""", """    if (WEB_LOOP || !LOOPS) return; // web: CSS keyframes; P133b: no breathing
    o.value = withRepeat(withTiming(1, { duration: 700 }), -1, true);"""),
                                  ("""WEB_LOOP ? SKELETON_WEB : a, style]} />;""", """LOOPS && WEB_LOOP ? SKELETON_WEB : a, style]} />;""")])

# 3. entrance staggers off (Home, Choose, Soon, story jewel)
edit("app/(tabs)/home.tsx", [("""  const enter = (i: number) => (animate ? FadeInDown.duration(420).delay(i * 60) : undefined);""",
                              """  const enter = (i: number) => (animate && LOOPS ? FadeInDown.duration(420).delay(i * 60) : undefined); // P133b: no entrance stagger""")])
edit("app/choose.tsx", [("""  const enter = (i: number) => (animate ? FadeInDown.duration(460).delay(80 + i * 70) : undefined);""",
                         """  const enter = (i: number) => (animate && LOOPS ? FadeInDown.duration(460).delay(80 + i * 70) : undefined); // P133b: no entrance stagger""")])
edit("src/soon/SoonScreen.tsx", [("""entering={animate ? FadeInDown.duration(380) : undefined}""", """entering={animate && LOOPS ? FadeInDown.duration(380) : undefined}""")])
edit("src/stories/SlideCard.tsx", [("""entering={!animate || !front ? undefined : RISE}""", """entering={!animate || !front || !LOOPS ? undefined : RISE}""")])

# 4. functional motion <= 150 ms: toasts, steppers, sheets, the late-tile fade
edit("src/note/Note.tsx", [("""entering={animate ? FadeInDown.springify().damping(16).stiffness(220) : undefined} exiting={animate && !instant ? FadeOut.duration(180) : undefined""",
                            """entering={animate ? FadeIn.duration(150) : undefined} exiting={animate && !instant ? FadeOut.duration(150) : undefined""")])
edit("src/kit/controls.tsx", [("""entering={animate ? FadeIn.springify().damping(14) : undefined} exiting={animate ? FadeOut.duration(200) : undefined}""",
                               """entering={animate ? FadeIn.duration(150) : undefined} exiting={animate ? FadeOut.duration(150) : undefined}""")])
edit("src/kit/WaterKit.tsx", [("""entering={animate ? SlideInDown.duration(260).easing(Easing.out(Easing.cubic)) : undefined}""",
                               """entering={animate ? SlideInDown.duration(150).easing(Easing.out(Easing.cubic)) : undefined}""")])
edit("src/explore/ExploreGrid.tsx", [("""entering={animate ? FadeIn.duration(200) : undefined}""", """entering={animate ? FadeIn.duration(150) : undefined}""")])

# 5. the tab bar's liquid QUIZ orb: still water at rest (no slosh / scroll / splash loops)
edit("src/glass/liquid/LiquidOrb.tsx", [("""  const run = animate && appOn && !paused && onScreen;""", """  const run = animate && LOOPS && appOn && !paused && onScreen; // P133b: the orb rests at its still picture"""),
                                        ("""  const [box, onScreen] = useOnScreen(!!autoPause && animate && appOn && !paused);""", """  const [box, onScreen] = useOnScreen(!!autoPause && animate && LOOPS && appOn && !paused);""")])

IMPORT = 'import { LOOPS } from "@/src/motion/MotionProvider";\n'
for rel in ["src/kit/feedback.tsx", "src/jl/components/ui.tsx", "app/(tabs)/home.tsx", "app/choose.tsx", "src/soon/SoonScreen.tsx", "src/stories/SlideCard.tsx", "src/glass/liquid/LiquidOrb.tsx"]:
    p = FE / rel
    s = p.read_text()
    if "{ LOOPS }" in s:
        continue
    m = re.search(r'^import .*useMotion.*\n', s, re.M)
    if m and "MotionProvider" in m.group(0):
        line = m.group(0)
        s = s.replace(line, line.replace("{ useMotion }", "{ LOOPS, useMotion }") if "{ useMotion }" in line else line + IMPORT, 1)
    else:
        last = list(re.finditer(r'^import .*\n', s, re.M))[-1]
        s = s[:last.end()] + IMPORT + s[last.end():]
    p.write_text(s)
for rel in ["src/note/Note.tsx"]:
    p = FE / rel
    s = p.read_text()
    if "FadeIn," not in s and "FadeIn }" not in s and " FadeIn" not in s.split("react-native-reanimated")[0][-200:]:
        s = s.replace("FadeInDown", "FadeIn, FadeInDown", 1) if "FadeInDown" in s else s
    p.write_text(s)
print("applied")

# 6. tab droplet + segmented lens: a 150 ms timing glide instead of springs (functional, <= 150 ms)
edit("src/glass/liquid/Droplet.tsx", [("""    lead.set(withSpring(target, LEAD));
    trail.set(withSpring(target, TRAIL));""", """    lead.set(withTiming(target, { duration: 120, easing: Easing.out(Easing.cubic) })); // P133b: functional motion <= 150 ms
    trail.set(withTiming(target, { duration: 150, easing: Easing.out(Easing.cubic) }));""")])
p = FE / "src/glass/liquid/Droplet.tsx"; s = p.read_text()
s = s.replace('import { ReduceMotion, useAnimatedStyle, useSharedValue, withSequence, withSpring, withTiming } from "react-native-reanimated";',
              'import { Easing, ReduceMotion, useAnimatedStyle, useSharedValue, withSequence, withTiming } from "react-native-reanimated";')
s = s.replace("const LEAD = { damping: 34, stiffness: 520, mass: 0.7 };\nconst TRAIL = { damping: 22, stiffness: 280, mass: 0.8 };\n", "")
p.write_text(s)
edit("src/glass/Glass.tsx", [("""    x.value = animate && !firstLayout ? withSpring(target, { damping: 24, stiffness: 280, mass: 0.8 }) : target;""",
                              """    x.value = animate && !firstLayout ? withTiming(target, { duration: 150, easing: Easing.out(Easing.cubic) }) : target; // P133b: <= 150 ms"""),
                             ("""import Animated, { SharedValue, useAnimatedStyle, useSharedValue, withSpring } from "react-native-reanimated";""",
                              """import Animated, { Easing, SharedValue, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";""")])

# 7. screen transitions: a 150 ms fade everywhere (or none where it was none)
p = FE / "app/_layout.tsx"; s = p.read_text()
s = s.replace('animation: "fade", animationDuration: 220 /* Phase 106 (REQ-10611): native transitions ≤ 220 ms (iOS honours it; Android uses its own short system animation) */',
              'animation: "fade", animationDuration: 150 /* Phase 133b (REQ-13337): every screen transition is a 150 ms fade (iOS honours it; Android uses its own short system fade) */')
for a in ('"slide_from_right"', '"slide_from_bottom"', '"fade_from_bottom"'):
    s = s.replace(f"animation: {a}", 'animation: "fade"')
p.write_text(s)
print("applied 6-7")
