import React from "react";
import { StyleSheet, View } from "react-native";
import { Image } from "expo-image";
import { T } from "./ui";
import { rapidColors as colors, radius } from "@/src/jl/theme";

export type RapidPictureSpec = { url: string; w?: number; h?: number; credit?: string; marks?: { letter: string; fx: number; fy: number }[] };
const BASE = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";

/** Phase 33b: a question picture (Wikimedia Commons, served by our backend) with the app-drawn letters and its credit line. */
export function RapidPicture({ picture, sourceLabel, testID = "rf-card-picture" }: { picture?: RapidPictureSpec | null; sourceLabel?: string; testID?: string }) {
  if (!picture && !sourceLabel) return null;
  const ratio = picture?.w && picture?.h ? Math.max(0.5, Math.min(2.4, picture.w / picture.h)) : 1.4;
  return (
    <View style={{ gap: 4 }} testID={testID}>
      {picture ? (
        <View style={[styles.frame, { aspectRatio: ratio }]}>
          <Image source={{ uri: BASE + picture.url }} style={StyleSheet.absoluteFill} contentFit="contain" transition={150} accessibilityLabel="Question picture" testID={`${testID}-image`} />
          {(picture.marks || []).map((m) => (
            <View key={m.letter} style={[styles.mark, { left: `${m.fx * 100}%`, top: `${m.fy * 100}%` }]} testID={`${testID}-mark-${m.letter}`}>
              <T w="heavy" size={12} color={colors.onInfo}>{m.letter}</T>
            </View>
          ))}
        </View>
      ) : null}
      {picture?.credit ? <T size={11} color={colors.muted} numberOfLines={2} testID={`${testID}-credit`}>{"Picture: " + picture.credit}</T> : null}
      {sourceLabel ? <T size={11} color={colors.muted} numberOfLines={1} testID={`${testID}-source`}>{sourceLabel}</T> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  frame: { width: "100%", maxHeight: 260, borderRadius: radius.md, overflow: "hidden", backgroundColor: "#FFFFFF" /* pictures are drawn on white in every theme */, alignSelf: "center" },
  mark: { position: "absolute", width: 22, height: 22, marginLeft: -11, marginTop: -11, borderRadius: 11, alignItems: "center", justifyContent: "center", backgroundColor: colors.brand },
});
