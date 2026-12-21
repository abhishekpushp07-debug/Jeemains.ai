// Phase 94b: Match play (setup -> play -> results), behind the Match gate (dev preview routes, or the `match.enabled` flag).
import { PlayScreen } from "@/src/match/ui/game/PlayScreen";
import { MatchGate } from "@/src/match/ui/setup/gate";

export default function MatchPlayScreen() {
  return <MatchGate><PlayScreen /></MatchGate>;
}
