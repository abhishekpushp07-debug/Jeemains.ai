// Phase 76: the hidden key-fact face gallery (proof only; dev routes only, like /design-lab). /face-lab?cards=<chapter>~<id>,…&w=276
// draws each card's live face at the given width, on the inner-screen wash, in the app's look; &strip=1 draws the slim
// subject strip instead (Phase 76 v2, the contrast check).
import { Redirect, useLocalSearchParams } from "expo-router";
import { useEffect, useState } from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";

import { DEV_ROUTES } from "@/app/design-lab";
import { faceSpec } from "@/src/keyfact/fit";
import { KeyFactFace, KeyFactStrip } from "@/src/keyfact/KeyFactFace";
import { InnerWash } from "@/src/tint/tint";
import { loadChapterCards, type WitCard } from "@/src/witcards/data";

export default function FaceLab() {
  const { cards = "", w = "276", strip } = useLocalSearchParams<{ cards?: string; w?: string; strip?: string }>();
  const [list, setList] = useState<WitCard[] | null>(null);
  useEffect(() => {
    const want = cards.split(",").filter(Boolean).map((x) => x.split("~"));
    void Promise.all([...new Set(want.map((x) => x[0]))].map((c) => loadChapterCards(c))).then((packs) => {
      const all = packs.flatMap((p) => p?.cards ?? []);
      setList(want.map(([, id]) => all.find((c) => c.id === id)).filter((c): c is WitCard => !!c));
    });
  }, [cards]);
  if (!DEV_ROUTES) return <Redirect href="/" />;
  const fw = Number(w) || 276;
  return <View style={styles.fill}>
    <InnerWash />
    <ScrollView contentContainerStyle={styles.grid}>
      {(list ?? []).map((c) => {
        const spec = faceSpec(c.figure);
        return <View key={c.id} testID={`face-lab-${c.id}`} style={{ width: fw }}>
          {spec && strip ? <KeyFactStrip spec={spec} w={fw} testID={`keyfact-face-strip-${c.id}`} />
            : spec ? <KeyFactFace spec={spec} w={fw} h={Math.round(fw / 1.5)} sheen={false} testID={`keyfact-face-${c.id}`} fallback={<Text>{`fallback: ${c.id}`}</Text>} /> : <Text>{`no spec: ${c.id}`}</Text>}
        </View>;
      })}
    </ScrollView>
    {list ? <View testID="face-lab-ready" /> : null}
  </View>;
}

const styles = StyleSheet.create({
  fill: { flex: 1 },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 18, padding: 20 },
});
