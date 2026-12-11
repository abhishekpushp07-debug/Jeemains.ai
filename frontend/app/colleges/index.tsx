// Colleges page (Revision 2, pocket r2-f): opened from the Home grid. Phases 17 (JEE) and 24 (NEET) fill it.
import { COLLEGES_LINE } from "@/src/explore/explore";
import { GlassMedallion } from "@/src/objects/GlassObjects";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { SoonScreen } from "@/src/soon/SoonScreen";

export default function CollegesPage() {
  const { exam } = usePrefs();
  return <SoonScreen id="colleges" mode="page" title="Colleges" subtitle={COLLEGES_LINE[exam ?? "JEE"]} art={(size) => <GlassMedallion size={size} icon="college" />} />;
}
