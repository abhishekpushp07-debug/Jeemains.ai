// Phase 32: one college's page. Phase 43c (REQ-1087): CollegePage loads lazily with the rest of the Colleges code.
import { useLocalSearchParams } from "expo-router";

import { prefetchCollege } from "@/src/colleges/api";
import { lazyScreen } from "@/src/colleges/lazy";

const CollegePage = lazyScreen("CollegePage");

export default function CollegeRoute() {
  const { id } = useLocalSearchParams<{ id: string }>();
  if (id) prefetchCollege(String(id)); // Phase 51 (Q-502): ask for the college while its screen's code is still loading
  return <CollegePage id={String(id ?? "")} />;
}
