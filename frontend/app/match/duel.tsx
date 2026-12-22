// Phase 96b: a live Match duel (waiting, countdown, play, result) or a friend's duel to watch, behind the Match gate.
import { DuelScreen } from "@/src/match/ui/duel/DuelScreen";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchDuelScreen() {
  return <MatchGate><DuelScreen /></MatchGate>;
}
