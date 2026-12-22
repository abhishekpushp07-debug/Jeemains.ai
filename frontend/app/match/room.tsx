// Phase 97: Match group play (room), behind the Match gate.
import { RoomScreen } from "@/src/match/ui/group/RoomScreen";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchRoomScreenRoute() {
  return <MatchGate><RoomScreen /></MatchGate>;
}
