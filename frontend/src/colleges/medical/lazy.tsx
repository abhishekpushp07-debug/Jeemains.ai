// Phase 51 (Q-502): the medical-only parts (hero chips, Your chance, in-place sections, presented tabs + NEET links)
// in their own chunk, loaded only when a medical page or a medical tab needs them, so an engineering college's first
// open does not download or parse them. One import() = one chunk for all of them.
import React, { ComponentType, Suspense } from "react";
import { StyleSheet, View } from "react-native";

import { story as S } from "@/src/theme";

type Parts = typeof import("./parts");
let chunk: Promise<Parts> | null = null;
export const loadMedical = () => (chunk ??= import("./parts"));

function lazyPart<K extends keyof Parts>(name: K, fallback: React.ReactNode = null): Parts[K] {
  const Lazy = React.lazy(() => loadMedical().then((m) => ({ default: m[name] as unknown as ComponentType<any> })));
  return (function LazyPart(props: any) {
    return <Suspense fallback={fallback}><Lazy {...props} /></Suspense>;
  }) as unknown as Parts[K];
}

// Phase 51 (iteration_68): the chips row always renders (the type chip at least), so while the chunk loads its exact
// height is held and the hero text does not move up when the chips arrive (marginTop 4 + chip height 30)
export const HeroChips = lazyPart("HeroChips", <View style={{ height: 34 }} />);
export const ChanceCard = lazyPart("ChanceCard");
export const InPlaceSections = lazyPart("InPlaceSections");
/** Phase 54 polish: a lead card's skeleton, the size of the final card (headline, a line, two number tiles, the visual), so a
 * medical card never shows as an empty glass card while its section or the medical chunk loads. */
export function LeadSkeleton({ testID }: { testID?: string }) {
  const bar = (w: `${number}%`, h: number) => <View style={[sk.bar, { width: w, height: h, backgroundColor: S.chip }]} />;
  return <View testID={testID} accessibilityLabel="Loading" style={sk.wrap}>
    {bar("92%", 22)}{bar("68%", 22)}{bar("56%", 16)}
    <View style={sk.row}>{[0, 1].map((i) => <View key={i} style={[sk.tile, { borderColor: S.chipRim, backgroundColor: S.chip }]} />)}</View>
    {bar("100%", 36)}
  </View>;
}
const sk = StyleSheet.create({
  wrap: { gap: 8 },
  bar: { borderRadius: 8 },
  row: { flexDirection: "row", gap: 8 },
  tile: { flex: 1, height: 58, borderRadius: 14, borderWidth: 1 },
});

export const LeadBody = lazyPart("LeadBody", <LeadSkeleton />);
