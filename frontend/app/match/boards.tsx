// Phase 97: Match group play (boards), behind the Match gate.
import { BoardsScreen } from "@/src/match/ui/group/BoardsScreen";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchBoardsScreenRoute() {
  return <MatchGate><BoardsScreen /></MatchGate>;
}
