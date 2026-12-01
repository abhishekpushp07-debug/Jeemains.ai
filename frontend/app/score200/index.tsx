// Score 200 (Home's old BITSAT tile): the two target mock tracks for JEE Main as folder cards, WingFire (Fly to 200)
// and Bloodline (Push to 160), then a small baby-pink BITSAT tab that opens BITSAT's own page, as its tile did before.
import React from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useAuth } from "@/src/auth";
import { T } from "@/src/components/ui";
import { ScreenHeader, SectionLabel } from "@/src/components/design";
import { ScreenMotion } from "@/src/motion";
import { useListFocus } from "@/src/useListFocus";
import { colors, space } from "@/src/theme";
import { TRACKS, TRACK_ORDER, TrackId } from "@/src/score200/tracks";
import { doneCount, isSample, useTrackMocks } from "@/src/score200/data";
import { TrackCard } from "@/src/score200/TrackCard";
import { BitsatTab } from "@/src/score200/BitsatTab";

function Card({ id, uid, sample }: { id: TrackId; uid: string; sample: boolean }) {
  const router = useRouter();
  const res = useTrackMocks(id, uid, sample);
  useListFocus(res.revalidate);
  return <TrackCard track={TRACKS[id]} done={res.data ? doneCount(res.data.mocks) : 0}
    onPress={() => router.push({ pathname: "/score200/[track]", params: { track: id, ...(sample ? { look: "sample" } : {}) } })} />;
}

export default function Score200Screen() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { user } = useAuth();
  const { look } = useLocalSearchParams<{ look?: string }>();
  const sample = isSample(look);
  return <ScreenMotion>
    <View testID="s200-screen" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
      <ScreenHeader testID="s200-header" title="Score 200" eyebrow="JEE Main · target mocks" backTestID="s200-back"
        onBack={() => (router.canGoBack() ? router.back() : router.replace("/(tabs)"))} />
      <ScrollView testID="s200-scroll" showsVerticalScrollIndicator={false} contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + space.xxl }]}>
        <View style={{ gap: space.md }}>
          <SectionLabel title="Pick your target" testID="s200-tracks-label" />
          <T testID="s200-intro" size={13.5} color={colors.muted}>Two tracks. 24 fixed mocks each, taken in order. Every mock is a full JEE Main paper: 75 questions, 3 hours.</T>
          {TRACK_ORDER.map(id => <Card key={id} id={id} uid={user?.id || ""} sample={sample} />)}
          <BitsatTab />
        </View>
      </ScrollView>
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.surface },
  body: { padding: space.lg, paddingTop: space.sm, gap: space.xxl },
});
