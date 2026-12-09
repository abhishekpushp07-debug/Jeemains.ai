# Pocket B (9 Dec 2026, the owner): the key beside the star in both test players is named "Previous".
# Applies only if every old line is found exactly once; otherwise changes nothing.
import sys
F = "/app/frontend/"
edits = {
    F + "src/components/design.tsx": [
        ("""/** `ink` = the label's colour where the dot's own colour would not read (a label on a soft coloured card). */""",
         """/** The test players' key beside the star (the owner, 9 Dec 2026): the round key's look with its name, "Previous",
 *  written in. Screen readers still hear "Previous question". */
export function PrevButton({ onPress, testID, faded }: { onPress: () => void; testID?: string; faded?: boolean }) {
  return <Press testID={testID} onPress={onPress} accessibilityRole="button" accessibilityLabel="Previous question" style={[styles.prev, faded && styles.faded]}>
    <Glyph name="chevron-left" size={18} color={colors.custom_softText} stroke={1.8} />
    <T testID={testID ? `${testID}-label` : undefined} w="bold" size={12} color={colors.custom_softText} numberOfLines={1}>Previous</T>
  </Press>;
}

/** `ink` = the label's colour where the dot's own colour would not read (a label on a soft coloured card). */"""),
        ("""  round: { width: 44, height: 44, borderRadius: 22, backgroundColor: colors.custom_card, borderWidth: 1, borderColor: colors.custom_cardLineStrong, alignItems: "center", justifyContent: "center" },""",
         """  round: { width: 44, height: 44, borderRadius: 22, backgroundColor: colors.custom_card, borderWidth: 1, borderColor: colors.custom_cardLineStrong, alignItems: "center", justifyContent: "center" },
  prev: { height: 44, borderRadius: 22, flexDirection: "row", alignItems: "center", gap: 1, paddingLeft: 7, paddingRight: 11, backgroundColor: colors.custom_card, borderWidth: 1, borderColor: colors.custom_cardLineStrong },
  faded: { opacity: 0.4 },"""),
    ],
    F + "app/attempt/[id].tsx": [
        ("""import { DSheet, Pill, RoundButton } from "@/src/components/design";""",
         """import { DSheet, Pill, PrevButton, RoundButton } from "@/src/components/design";"""),
        ("""          <RoundButton testID="player-prev-button" icon="chevron-left" label="Previous question" onPress={() => go(-1)} style={idx <= 0 ? { opacity: 0.4 } : undefined} />""",
         """          <PrevButton testID="player-prev-button" onPress={() => go(-1)} faded={idx <= 0} />"""),
    ],
    F + "src/misfire/mock/Player.tsx": [
        ("""import { DSheet, Pill, RoundButton } from "@/src/components/design";""",
         """import { DSheet, Pill, PrevButton, RoundButton } from "@/src/components/design";"""),
        ("""        <RoundButton testID="mock-prev-button" icon="chevron-left" label="Previous question" onPress={() => go(-1)} style={idx <= 0 ? { opacity: 0.4 } : undefined} />""",
         """        <PrevButton testID="mock-prev-button" onPress={() => go(-1)} faded={idx <= 0} />"""),
    ],
}
texts = {p: open(p).read() for p in edits}
bad = [(p, o[:70]) for p, es in edits.items() for o, _ in es if texts[p].count(o) != 1]
if bad:
    print("NOT APPLIED, not found exactly once:", bad); sys.exit(1)
for p, es in edits.items():
    s = texts[p]
    for o, n in es:
        s = s.replace(o, n)
    open(p, "w").write(s)
print("applied", len(edits), "files")
