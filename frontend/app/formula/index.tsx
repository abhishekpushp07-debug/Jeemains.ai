// Phase 142 (REQ-14201, 14202, 14214): the Home "Formula" ring opens this chapter chooser for the current exam; a chapter
// opens its Formula page (/formula/<id>). Phase 104's ring-per-subject Formula list is superseded.
import { router } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { FormulaChooser } from "@/src/formula/FormulaChooser";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { Page } from "@/src/witcards/Page";

export default function FormulaScreen() {
  const exam = usePrefs().exam === "NEET" ? "NEET" : "JEE";
  const insets = useSafeAreaInsets();
  return (
    <Page testID="formula-screen" title="Formula" subtitle={`${exam} · har chapter ke saare formulas`} scroll={false}>
      <FormulaChooser testID="formula-chooser" exam={exam} bottomPad={insets.bottom + 24}
        onPick={(id) => router.push({ pathname: "/formula/[id]", params: { id } })} />
    </Page>
  );
}
