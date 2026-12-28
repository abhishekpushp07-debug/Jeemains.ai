// Phase 96b: a live Match duel (waiting, countdown, play, result) or a friend's duel to watch, behind the Match gate.
import { useRoundActive } from "@/src/trial/trial";
import { DuelScreen } from "@/src/match/ui/duel/DuelScreen";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchDuelScreen() {
  useRoundActive(true); // 120b (iteration 106): a live round screen holds the trial gate (10 s grace after leaving)
  return <MatchGate><DuelScreen /></MatchGate>;
}
