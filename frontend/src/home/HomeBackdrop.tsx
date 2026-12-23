// Pocket L2 (owner direction, 22 Dec): Home's water-droplet world. Light is "light sky blue" with big droplets (both
// exams); dark is the navy one. One fixed full-screen image behind Home's scroll content: contentFit cover, no scroll, no
// re-layout (absolute), not animated. The app's live gradient stays as the placeholder until it has loaded, then a 200 ms
// fade. It starts only after Home's first paint, first in the art queue (useArtTurn). Once it is in and Home is the focused screen, the
// root backdrop's drifting orbs under it hold still (they would be hidden anyway); they drift on as soon as Home is left.
import { Image } from "expo-image";
import { useIsFocused } from "expo-router";
import { useEffect, useState } from "react";
import { StyleSheet, useWindowDimensions, View } from "react-native";

import { useCoverBackdrop } from "@/src/background/Backdrop";
import { useTheme } from "@/src/theme";
import { useArtTurn } from "@/src/witcards/SubjectArt";
import { HOME_BG, bgShape, small } from "@/src/witcards/subjectArt";

// Phase 103: a tall and a wide variant (subjectArt.ts). Only the one this screen's shape needs is shown; the other is
// warmed into the cache once the first is in. On a fold / unfold / rotate the new one goes on top of the old one, and the
// old one is removed only once the new one has loaded: never a gap, never a flash. Absolute fills, contentFit cover:
// edge to edge at every size.
export function HomeBackdrop() {
  const { scheme } = useTheme();
  const ready = useArtTurn();
  const focused = useIsFocused();
  const { width, height } = useWindowDimensions();
  const [loaded, setLoaded] = useState<string | null>(null); // the last image that finished loading
  const [bad, setBad] = useState(false); // phase 102: the small copies failed - use the originals
  const pick = HOME_BG[scheme === "dark" ? "dark" : "light"];
  const set = bad ? pick : { tall: small(pick.tall, 0), wide: small(pick.wide, 0) };
  const uri = set[bgShape(width, height)];
  useEffect(() => { if (loaded) void Image.prefetch([set.tall, set.wide], "memory-disk").catch(() => undefined); }, [loaded, set.tall, set.wide]);
  if (!ready) return null;
  const under = loaded && loaded !== uri ? loaded : null;
  return (
    <View testID="home-backdrop" pointerEvents="none" style={StyleSheet.absoluteFill}>
      {under ? <Image key={under} source={{ uri: under }} cachePolicy="memory-disk" contentFit="cover" transition={0} allowDownscaling style={StyleSheet.absoluteFill} /> : null}
      <Image key={uri} testID="home-backdrop-image" source={{ uri }} cachePolicy="memory-disk" contentFit="cover"
        transition={under ? 0 : 200} allowDownscaling onLoad={() => setLoaded(uri)} onError={() => setBad(true)} style={StyleSheet.absoluteFill} />
      {loaded === uri && focused ? <Cover /> : null}
    </View>
  );
}

function Cover() {
  useCoverBackdrop();
  return null;
}
