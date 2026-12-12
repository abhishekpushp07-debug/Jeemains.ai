// Phase 32: the full-screen section reader.
import { useLocalSearchParams } from "expo-router";
import { Reader } from "@/src/colleges/Reader";

export default function ReaderRoute() {
  const { id, s } = useLocalSearchParams<{ id: string; s?: string }>();
  return <Reader id={String(id ?? "")} start={s} />;
}
