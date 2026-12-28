// Phase 97: Match group play (room), behind the Match gate.
import { useRoundActive } from "@/src/trial/trial";
import { RoomScreen } from "@/src/match/ui/group/RoomScreen";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchRoomScreenRoute() {
  useRoundActive(true); // 120b (iteration 106): a live round screen holds the trial gate (10 s grace after leaving)
  return <MatchGate><RoomScreen /></MatchGate>;
}
