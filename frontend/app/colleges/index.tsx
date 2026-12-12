// Colleges page (Revision 2, pocket r2-f): opened from the Home grid. Phase 32: JEE students get Colleges home
// (src/colleges); NEET keeps "Jald aa raha hai".
import { COLLEGES_LINE } from "@/src/explore/explore";
import { GlassMedallion } from "@/src/objects/GlassObjects";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { SoonScreen } from "@/src/soon/SoonScreen";
import { CollegesHome } from "@/src/colleges/CollegesHome";

export default function CollegesPage() {
  const { exam } = usePrefs();
  if (exam !== "NEET") return <CollegesHome />;
  return <SoonScreen id="colleges" mode="page" title="Colleges" subtitle={COLLEGES_LINE[exam ?? "JEE"]} art={(size) => <GlassMedallion size={size} icon="college" />} />;
}
