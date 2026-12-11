// Mission tab (Revision 2, pocket r2-h): built last (Phase 32). "Jald aa raha hai" until then.
import { GlassMedallion } from "@/src/objects/GlassObjects";
import { SoonScreen } from "@/src/soon/SoonScreen";

export default function Mission() {
  return <SoonScreen id="mission" title="Mission" art={(size) => <GlassMedallion size={size} icon="mission" />} />;
}
