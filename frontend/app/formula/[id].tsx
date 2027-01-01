// Phase 142 (REQ-14203..14217): one chapter's Formula page (/formula/<chapter id>).
import { useLocalSearchParams } from "expo-router";

import { FormulaPage } from "@/src/formula/FormulaPage";

export default function FormulaChapterScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  return <FormulaPage id={String(id ?? "")} />;
}
