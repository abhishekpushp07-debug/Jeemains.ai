// Phase 98b, DEV ONLY: /match/lab-traps?chapter=… - the mocked TRAPS results story (DEV_ROUTES builds only).
import { useLocalSearchParams } from "expo-router";

import { DEV_ROUTES } from "@/app/design-lab";
import { TrapsStoryScreen } from "@/src/match/ui/game/TrapsStory";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchLabTraps() {
  const p = useLocalSearchParams<{ chapter?: string }>();
  if (!__DEV__ || !DEV_ROUTES) return null;
  return <MatchGate><TrapsStoryScreen chapter={p.chapter ?? "jee-phy-11-laws-of-motion"} /></MatchGate>;
}
