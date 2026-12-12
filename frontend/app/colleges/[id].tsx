// Phase 32: one college's page.
import { useLocalSearchParams } from "expo-router";
import { CollegePage } from "@/src/colleges/CollegePage";

export default function CollegeRoute() {
  const { id } = useLocalSearchParams<{ id: string }>();
  return <CollegePage id={String(id ?? "")} />;
}
