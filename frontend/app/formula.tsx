// Phase 104 (REQ-10407): the Home ⭐ Formula screen: every formula story ring of the current exam, grouped by subject.
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { FormulaList } from "@/src/stories/FormulaRings";
import { Page } from "@/src/witcards/Page";

export default function FormulaScreen() {
  const exam = usePrefs().exam === "NEET" ? "NEET" : "JEE";
  return (
    <Page testID="formula-screen" title="Formula" subtitle={`${exam} · Class 11 and Class 12 formula stories`} wash="water">
      <FormulaList exam={exam} />
    </Page>
  );
}
