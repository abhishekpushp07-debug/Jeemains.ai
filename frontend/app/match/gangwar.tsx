// Phase 97: Match group play (gangwar), behind the Match gate.
import { useRoundActive } from "@/src/trial/trial";
import { GangWarScreen } from "@/src/match/ui/group/GangWarScreen";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchGangWarScreenRoute() {
  useRoundActive(true); // 120b (iteration 106): a live round screen holds the trial gate (10 s grace after leaving)
  return <MatchGate><GangWarScreen /></MatchGate>;
}
