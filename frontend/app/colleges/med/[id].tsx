// Phase 130 (REQ-13015): names-only medical college page for a state-quota college without its own college page.
import { useLocalSearchParams } from "expo-router";

import { NamesOnlyCollege } from "@/src/jl/rank/NamesOnlyCollege";

export default function MedNamesRoute() {
  const { id } = useLocalSearchParams<{ id: string }>();
  return <NamesOnlyCollege id={String(id ?? "")} />;
}
