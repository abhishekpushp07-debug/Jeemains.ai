// Mission tab (Revision 2, pocket r2-h): built last (Phase 32). "Jald aa raha hai" until then.
import { EmptyArt } from "@/src/kit/WaterKit";
import { SoonScreen } from "@/src/soon/SoonScreen";

export default function Mission() {
  // Phase 36c: the Water Glass finish and a refined vector illustration; same words, no new actions.
  return <SoonScreen id="mission" water title="Mission" art={(size) => <EmptyArt kind="mission" size={size} testID="mission-art" />} />;
}
