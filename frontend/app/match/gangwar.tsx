// Phase 97: Match group play (gangwar), behind the Match gate.
import { GangWarScreen } from "@/src/match/ui/group/GangWarScreen";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchGangWarScreenRoute() {
  return <MatchGate><GangWarScreen /></MatchGate>;
}
