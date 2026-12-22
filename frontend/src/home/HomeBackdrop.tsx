// Pocket L2 (owner direction, 22 Dec): Home's water-droplet world. Light is "light sky blue" with big droplets (both
// exams); dark is the navy one. One fixed full-screen image behind Home's scroll content: contentFit cover, no scroll, no
// re-layout (absolute), not animated. The app's live gradient stays as the placeholder until it has loaded, then a 200 ms
// fade. It starts only after Home's first paint, first in the art queue (useArtTurn). Once it is in and Home is the focused screen, the
// root backdrop's drifting orbs under it hold still (they would be hidden anyway); they drift on as soon as Home is left.
import { Image } from "expo-image";
import { useIsFocused } from "expo-router";
import { useState } from "react";
import { StyleSheet, View } from "react-native";

import { useCoverBackdrop } from "@/src/background/Backdrop";
import { useTheme } from "@/src/theme";
import { useArtTurn } from "@/src/witcards/SubjectArt";
import { HOME_BG } from "@/src/witcards/subjectArt";

export function HomeBackdrop() {
  const { scheme } = useTheme();
  const ready = useArtTurn();
  const focused = useIsFocused();
  const [loaded, setLoaded] = useState<string | null>(null);
  const uri = scheme === "dark" ? HOME_BG.dark : HOME_BG.light;
  if (!ready) return null;
  return (
    <View testID="home-backdrop" pointerEvents="none" style={StyleSheet.absoluteFill}>
      <Image testID="home-backdrop-image" source={{ uri }} cachePolicy="memory-disk" recyclingKey="home-bg" contentFit="cover"
        transition={200} allowDownscaling onLoad={() => setLoaded(uri)} style={StyleSheet.absoluteFill} />
      {loaded === uri && focused ? <Cover /> : null}
    </View>
  );
}

function Cover() {
  useCoverBackdrop();
  return null;
}
