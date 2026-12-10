import React from "react";
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { space } from "@/src/theme";
import type { Look } from "./config";
import { JewelCard } from "./JewelCard";
import type { Slide } from "./slides";
import { SoonCard } from "./SoonCard";

// The body of one slide, between the story's name and its two buttons: a live story's jewel tile
// (src/stories/JewelCard.tsx) or a coming-soon story's picture, gold pill and exam date (src/stories/SoonCard.tsx).
// Drawn (the picture aside), so a slide is ready the moment its numbers are. Its room: below the bars and the name
// (72 + the top inset) and above the two buttons (136 + the bottom inset, the viewer's foot, and 8 to spare).
// front: this story is the one in front (its neighbours are drawn on the cube's turned sides).
export const SlideCard = React.memo(function SlideCard({ slide, look, testID, front = true }: { slide: Slide; look: Look; testID?: string; front?: boolean }) {
  const insets = useSafeAreaInsets();
  return (
    <View testID={testID} style={[styles.body, { paddingTop: insets.top + 72, paddingBottom: insets.bottom + 144 }]}>
      {slide.soon ? <SoonCard slide={slide} look={look} front={front} /> : <JewelCard slide={slide} look={look} front={front} />}
    </View>
  );
});

const styles = StyleSheet.create({
  body: { flex: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: space.xl, gap: space.sm },
});
