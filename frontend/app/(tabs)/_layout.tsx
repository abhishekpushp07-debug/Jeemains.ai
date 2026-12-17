import React from "react";
import { Platform, StyleSheet, View, useWindowDimensions } from "react-native";
import { ScreenMotion } from "@/src/motion";
import { Tabs, useRouter, useSegments } from "expo-router";
import { NativeTabs } from "expo-router/native-tabs";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { IconName, Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { RapidGem } from "@/src/components/RapidGem";
import { colors, fx, space } from "@/src/theme";
import { usesNativeTabs } from "@/src/navigation";
import { ChallengeBanner } from "@/src/rapid/ChallengeBanner";
import { useInbox } from "@/src/rapid/social";
import { arenaTabLayout } from "@/src/arenaGate";
import { guestAllowsTab, useGuestMode } from "@/src/guestMode";

const ITEMS: Record<string, { label: string; icon: IconName }> = {
  index: { label: "Home", icon: "home-variant-outline" },
  rank: { label: "Rank", icon: "podium" },
  rapid: { label: "Rapid Fire", icon: "lightning-bolt" },
  tests: { label: "My Tests", icon: "clipboard-text-outline" },
  mission: { label: "Mission", icon: "compass-outline" },
};
// The bar stays ink-black on every tab (light app, dark dock), like a premium wallet.
const BAR = colors.custom_dock, ON = colors.custom_dockInk, OFF = colors.custom_dockMuted;
// The Quiz key's turning blue diamond lives in src/components/RapidGem.tsx (the sign-in screen shows the same one).

function JeeTabBar({ state, emitter, navigateToTab }: any) {
  const insets = useSafeAreaInsets();
  const narrow = useWindowDimensions().width < 360;
  const labelSize = narrow ? 10 : 10.5;
  const challenged = !!useInbox()?.challenges.length;
  const guest = useGuestMode(), router = useRouter();
  // Inside Rapid Fire the arena shows its own bar (Home, Trophy, Arena, Gang, Store).
  if (state.routes[state.index]?.name === "rapid") return null;
  return (
    <View style={[styles.bar, { paddingBottom: insets.bottom, height: (Platform.OS === "web" ? 70 : 68) + insets.bottom }]}>
      {state.routes.map((route: any, i: number) => {
        const item = ITEMS[route.name];
        if (!item) return null;
        // A guest on Rank (src/guestMode.ts): Sign in where Home is (as in the arena's own bar), Rank and Quiz; tests and
        // Mission need an account.
        if (guest && route.name === "index") return (
          <Press key={route.key} testID="tab-sign-in" onPress={() => router.push({ pathname: "/entry", params: { next: "/rank" } })} accessibilityLabel="Sign in" accessibilityRole="button" style={styles.item} scaleTo={0.94}>
            <Glyph name="account-circle-outline" size={24} color={OFF} stroke={1.5} />
            <T w="bold" size={labelSize} numberOfLines={1} color={OFF} style={styles.label}>SIGN IN</T>
          </Press>
        );
        if (guest && !guestAllowsTab(route.name)) return null;
        const focused = state.index === i;
        const onPress = () => {
          const e = emitter?.emit?.({ type: "tabPress", target: route.key, canPreventDefault: true });
          if (!focused && !e?.defaultPrevented) navigateToTab(route.key);
        };
        if (route.name === "rapid") {
          return (
            <View key={route.key} style={styles.rapidCol}>
              <Press testID="tab-rapid" onPress={onPress} accessibilityLabel="Quiz, Rapid Fire" accessibilityState={{ selected: focused }} style={styles.rapidPress} scaleTo={0.92}>
                {/* The blue diamond with a soft fire inside, turning slowly in its circle, rising out of the dock. */}
                <RapidGem size={narrow ? 52 : 60} style={focused && styles.gemOn} />
                {challenged ? <View testID="tab-rapid-dot" accessibilityLabel="A challenge is waiting" style={styles.dot} /> : null}
                {/* Orange-gold with a soft glow, like the fire in the diamond above it. */}
                <T testID="tab-rapid-label" w="bold" size={labelSize} numberOfLines={1} color={fx.ember} style={[styles.label, styles.rapidGlow]}>QUIZ</T>
              </Press>
            </View>
          );
        }
        return (
          <Press key={route.key} testID={"tab-" + route.name} onPress={onPress} accessibilityLabel={item.label} accessibilityRole="tab" accessibilityState={{ selected: focused }} style={styles.item} scaleTo={0.94}>
            <Glyph name={item.icon} size={24} color={focused ? ON : OFF} stroke={focused ? 1.9 : 1.5} />
            <T w="bold" size={labelSize} numberOfLines={1} color={focused ? ON : OFF} style={styles.label}>{item.label.toUpperCase()}</T>
          </Press>
        );
      })}
    </View>
  );
}

export default function TabsLayout() {
  // While a match, a test or any other screen covers the tabs, their endless decoration rests.
  return <ScreenMotion><TabsBody /></ScreenMotion>;
}

function TabsBody() {
  // A challenge can arrive while the student is on Home.
  const onHome = (useSegments() as string[]).length === 1;
  const guest = useGuestMode(); // a guest's native bar: Rank and Quiz only (Rank's page has the Sign in link)
  if (usesNativeTabs) {
    return (
      <NativeTabs tintColor={colors.brandPrimary}>
        <NativeTabs.Trigger name="index" hidden={guest}><NativeTabs.Trigger.Icon sf="house.fill" /><NativeTabs.Trigger.Label>Home</NativeTabs.Trigger.Label></NativeTabs.Trigger>
        <NativeTabs.Trigger name="rank"><NativeTabs.Trigger.Icon sf="trophy.fill" /><NativeTabs.Trigger.Label>Rank</NativeTabs.Trigger.Label></NativeTabs.Trigger>
        <NativeTabs.Trigger name="rapid"><NativeTabs.Trigger.Icon sf="bolt.fill" /><NativeTabs.Trigger.Label>Quiz</NativeTabs.Trigger.Label></NativeTabs.Trigger>
        <NativeTabs.Trigger name="tests" hidden={guest}><NativeTabs.Trigger.Icon sf="list.clipboard.fill" /><NativeTabs.Trigger.Label>Tests</NativeTabs.Trigger.Label></NativeTabs.Trigger>
        <NativeTabs.Trigger name="mission" hidden={guest}><NativeTabs.Trigger.Icon sf="safari" /><NativeTabs.Trigger.Label>Mission</NativeTabs.Trigger.Label></NativeTabs.Trigger>
      </NativeTabs>
    );
  }
  return (
    <View style={styles.root}>
      <Tabs screenLayout={arenaTabLayout} screenOptions={{ headerShown: false, sceneStyle: { backgroundColor: colors.surface } }} tabBar={(p) => <JeeTabBar {...p} />}>
        <Tabs.Screen name="index" />
        <Tabs.Screen name="rank" />
        <Tabs.Screen name="rapid" />
        <Tabs.Screen name="tests" />
        <Tabs.Screen name="mission" />
      </Tabs>
      {onHome ? <ChallengeBanner floating /> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  dot: { position: "absolute", top: 0, right: 6, width: 12, height: 12, borderRadius: 6, backgroundColor: colors.brandPrimary, borderWidth: 2, borderColor: BAR },
  bar: { flexDirection: "row", overflow: "visible", backgroundColor: BAR, borderTopLeftRadius: 0, paddingTop: 2 },
  item: { flex: 1, minWidth: 0, alignItems: "center", justifyContent: "center", gap: 6, paddingTop: space.xs },
  label: { letterSpacing: 0.9 },
  rapidGlow: { textShadowColor: fx.fire, textShadowOffset: { width: 0, height: 0 }, textShadowRadius: 6 },
  rapidCol: { flex: 1.3, alignItems: "center" },
  rapidPress: { alignItems: "center", marginTop: -22, gap: 4 },
  gemOn: { transform: [{ scale: 1.08 }] },
});
