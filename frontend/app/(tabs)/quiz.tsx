// The Rapid Fire arena (Phase 23, pocket A): the old app's own arena, ported as it is — the Blood Red Arena stage, the top
// strip, the lobby in its exact order and the illustrated arena bar (src/jl/rapid/ArenaBar.tsx, drawn by the app's tab bar
// while this tab is open). One fixed look in both app themes. Phase 25 (pocket C): Trophy, Gang and Store are the old
// app's own tabs too, under the same top strip (REQ-620, REQ-621).
import { StatusBar } from "expo-status-bar";
import { useFocusEffect, useIsFocused, useRouter } from "expo-router";
import { useCallback, useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { FadeIn, useReducedMotion } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { GangTab } from "@/src/jl/rapid/GangTab";
import { StoreTab } from "@/src/jl/rapid/StoreTab";
import { TrophyTab } from "@/src/jl/rapid/TrophyTab";
import { ArenaBg } from "@/src/jl/rapid/arena";
import { DailyPopup } from "@/src/jl/rapid/DailyPopup";
import { useDaily, useDailyLook } from "@/src/jl/rapid/daily";
import { LobbyTab } from "@/src/jl/rapid/LobbyTab";
import { go } from "@/src/jl/rapid/social";
import { TopStrip } from "@/src/jl/rapid/TopStrip";
import { ScreenMotion } from "@/src/jl/motion";
import { PaletteContext, rapidColors } from "@/src/jl/theme";
import { useAuth } from "@/src/jl/auth";
import { Screen } from "@/src/layout/Screen";
import { AfterPaint } from "@/src/kit/AfterPaint";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { useArenaTab } from "@/src/rapid/arenaTab";
import { syncBank } from "@/src/rapid/bank";
import { sendRounds } from "@/src/rapid/rounds";
import { THEME_TINT } from "@/src/store/StoreTab";
import { rf } from "@/src/jl/api/client";
import { useCached } from "@/src/jl/useCached";

export default function Arena() {
  const tab = useArenaTab();
  const focused = useIsFocused();
  const reduced = useReducedMotion();
  const { exam: ex } = usePrefs();
  const exam = ex ?? "JEE";
  const { token, guestId } = useAccount();
  // Whenever the arena opens: kept offline rounds go up, and the phone's cards are brought up to date (at most every 6 h).
  useFocusEffect(useCallback(() => {
    if (!guestId && !token) return;
    const who = { token, guestId };
    // Phase 106 part 3: after the arena has painted (it used to run inside the reveal)
    const t = setTimeout(() => { void sendRounds(who); void syncBank(exam, who); }, 1200);
    return () => clearTimeout(t);
  }, [exam, token, guestId]));
  return (
    <Screen testID="arena-screen">
      {focused ? <StatusBar style="light" /> : null}
      <ArenaWorld tab={tab} reduced={!!reduced} />
    </Screen>
  );
}

/** The arena in the old app's look: its stage and top strip on every tab, the tab itself, and today's All India offer. */
function ArenaWorld({ tab, reduced }: { tab: string; reduced: boolean }) {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const uid = useAuth().user?.id || "";
  // The Store's arena theme tints the whole arena (Wit Cards, REQ-511): the same /shop read the Store tab shows, so equipping there tints here at once.
  const shop = useCached<any>(uid ? `u.${uid}.rfshop` : null, () => rf("/shop", uid), false);
  const theme = shop.data?.equipped?.theme;
  const tint = theme ? THEME_TINT[theme] : undefined;
  const daily = useDaily(uid), look = useDailyLook();
  const [offer, setOffer] = useState(false);
  // Today's All India round is offered once a day (Phase 19 rule) until it is played. ENTER opens it; EXIT stays here.
  const d = daily.data as (typeof daily.data & { ready?: boolean }) | null;
  const due = tab === "arena" && !!d && d.ready !== false && d.you.status !== "done" && shownOn !== d.day;
  useEffect(() => { if (due && d) { shownOn = d.day; setOffer(true); } }, [due]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <ScreenMotion>
      <PaletteContext.Provider value={rapidColors}>
        <ArenaBg testID="arena-world" style={styles.flex}>
          {tint ? <View testID="arena-theme-tint" pointerEvents="none" style={[StyleSheet.absoluteFill, { backgroundColor: tint, opacity: 0.1 }]} /> : null}
          <View style={[styles.body, { paddingTop: insets.top + 6 }]}>
            <TopStrip />
            {/* Each tab comes in with one soft fade, once: its lists never pop in row by row. */}
            <Animated.View key={tab} entering={reduced ? undefined : FadeIn.duration(200)} style={styles.flex}>
              {/* Phase 105 (Q-10508): the tab's lists mount after the arena's first frame (one long task became two short ones) */}
              <AfterPaint>{tab === "arena" ? <LobbyTab /> : tab === "trophy" ? <TrophyTab /> : tab === "gang" ? <GangTab /> : <StoreTab />}</AfterPaint>
            </Animated.View>
          </View>
        </ArenaBg>
        <DailyPopup visible={offer} d={daily.data} look={look} onExit={() => setOffer(false)} onEnter={() => { setOffer(false); router.push(go.daily()); }} />
      </PaletteContext.Provider>
    </ScreenMotion>
  );
}
let shownOn: string | null = null;

const styles = StyleSheet.create({
  flex: { flex: 1 },
  body: { flex: 1, width: "100%", maxWidth: 560, alignSelf: "center" },
});
