// Phase 97: Match group play (cups), behind the Match gate.
import { CupsScreen } from "@/src/match/ui/group/CupsScreen";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchCupsScreenRoute() {
  return <MatchGate><CupsScreen /></MatchGate>;
}
