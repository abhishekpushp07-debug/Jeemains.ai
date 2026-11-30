// The glass note under a track's hero, in the same folder shape as the cards, its tab on the left ("— Why WingFire").
import React, { useState } from "react";
import { StyleSheet, View } from "react-native";
import Svg, { Path } from "react-native-svg";
import { T } from "@/src/components/ui";
import { colors } from "@/src/theme";
import { folderPath } from "./art";
import { Track } from "./tracks";

const TAB = 30;

export function NoteTab({ track }: { track: Track }) {
  const [box, setBox] = useState({ w: 0, h: 0 });
  const tabW = Math.min(196, Math.round(box.w * 0.56));
  return <View testID={`s200-note-${track.id}`} style={styles.wrap} onLayout={e => setBox({ w: Math.round(e.nativeEvent.layout.width), h: Math.round(e.nativeEvent.layout.height) })}>
    {box.w ? <Svg pointerEvents="none" width={box.w} height={box.h} style={StyleSheet.absoluteFill}>
      <Path d={folderPath(box.w, box.h, TAB, tabW, "left")} fill={colors.custom_s2Glass} stroke={colors.custom_s2GlassLine} strokeWidth={1} />
    </Svg> : null}
    <View style={[styles.tab, { width: tabW || 170 }]}>
      <T w="bold" size={12.5} color={track.look.gold} numberOfLines={1}>{track.noteTab}</T>
    </View>
    <View style={styles.copy}>
      <T testID={`s200-note-${track.id}-title`} w="heavy" size={19} color={colors.custom_s2Ink}>{track.noteTitle}</T>
      <T testID={`s200-note-${track.id}-body`} size={14} color={colors.custom_s2Muted} style={{ lineHeight: 21 }}>{track.note}</T>
    </View>
  </View>;
}

const styles = StyleSheet.create({
  wrap: { paddingTop: TAB },
  tab: { position: "absolute", top: 0, left: 0, height: TAB, justifyContent: "center", paddingLeft: 18 },
  copy: { paddingHorizontal: 20, paddingTop: 16, paddingBottom: 24, gap: 8 },
});
