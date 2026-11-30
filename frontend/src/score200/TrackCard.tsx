// A track's folder card on the Score 200 page: the dark folder with its raised tab ("— Fly to 200"), silk waves and the
// track's mark, the big name with a full stop, the promise line, and the student's progress.
import React, { useState } from "react";
import { StyleSheet, View } from "react-native";
import { Glyph } from "@/src/components/Glyph";
import { Press, T } from "@/src/components/ui";
import { colors } from "@/src/theme";
import { Folder, MovingSilk } from "./art";
import { MOCKS, MOCK_META, Track } from "./tracks";

const H = 216, TAB = 32;

function Chip({ label, testID }: { label: string; testID?: string }) {
  return <View style={styles.chip}><T testID={testID} w="bold" size={11.5} color={colors.custom_s2Ink} numberOfLines={1}>{label}</T></View>;
}

export function TrackCard({ track, done, onPress }: { track: Track; done: number; onPress: () => void }) {
  const [w, setW] = useState(0);
  const tabW = Math.min(176, Math.round(w * 0.47));
  const id = `card-${track.id}`;
  return <Press testID={`s200-card-${track.id}`} onPress={onPress} scaleTo={0.985}
    accessibilityLabel={`${track.name}. ${track.tag}. ${track.promise}. ${MOCKS} mocks${done ? `, ${done} done` : ""}.`}>
    <View style={styles.card} onLayout={e => setW(Math.round(e.nativeEvent.layout.width))}>
      {w ? <>
        <Folder w={w} h={H} look={track.look} tab={TAB} tabW={tabW} id={id} />
        <View pointerEvents="none" style={styles.silk}><MovingSilk w={w} h={H - TAB} track={track} id={id} /></View>
      </> : null}
      <View pointerEvents="none" style={[styles.tab, { width: tabW || 150 }]}>
        <T testID={`s200-card-${track.id}-tag`} w="bold" size={12.5} color={track.look.light} style={styles.tabWord} numberOfLines={1}>— {track.tag}</T>
      </View>
      <View pointerEvents="none" style={styles.body}>
        <T w="bold" size={10} color={colors.custom_s2Muted} style={styles.caps}>{track.caps} · JEE MAIN</T>
        <T testID={`s200-card-${track.id}-title`} w="regular" size={40} color={colors.custom_s2Ink} style={styles.title} numberOfLines={1} adjustsFontSizeToFit>{track.title}</T>
        <T w="semibold" size={13} color={track.look.light} numberOfLines={1}>{track.promise}</T>
      </View>
      <View pointerEvents="none" style={styles.foot}>
        <View style={styles.chips}>
          <Chip label={`${MOCKS} mocks`} />
          <Chip label={MOCK_META} />
          {done ? <Chip testID={`s200-card-${track.id}-done`} label={`${done}/${MOCKS} done`} /> : null}
        </View>
        <View style={[styles.go, { backgroundColor: track.look.action }]}><Glyph name="arrow-right" size={20} color={track.look.onAction} stroke={2} /></View>
      </View>
    </View>
  </Press>;
}

const styles = StyleSheet.create({
  card: { height: H },
  silk: { position: "absolute", top: TAB, left: 0, right: 0, bottom: 0, overflow: "hidden", borderBottomRightRadius: 22 },
  tab: { position: "absolute", top: 0, right: 0, height: TAB, alignItems: "center", justifyContent: "center", paddingLeft: 14 },
  tabWord: { letterSpacing: 0.3 },
  body: { position: "absolute", top: TAB + 16, left: 22, right: 22, gap: 2 },
  caps: { letterSpacing: 2 },
  title: { letterSpacing: -1.2, lineHeight: 48 },
  foot: { position: "absolute", left: 22, right: 16, bottom: 16, flexDirection: "row", alignItems: "flex-end", justifyContent: "space-between", gap: 10 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 6, flex: 1, paddingLeft: 10 },
  chip: { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 999, backgroundColor: colors.custom_s2Glass, borderWidth: 1, borderColor: colors.custom_s2GlassLine },
  go: { width: 44, height: 44, borderRadius: 22, alignItems: "center", justifyContent: "center" },
});
