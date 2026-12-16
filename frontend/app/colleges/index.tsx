// Colleges page (Revision 2, pocket r2-f): opened from the Home grid. Phase 32: JEE students get Colleges home
// (src/colleges). Phase 39b (REQ-952): NEET students get it too, with the medical colleges.
// Phase 43c (REQ-1087): CollegesHome loads lazily (one Colleges chunk), so Home's first load stays small.
import { lazyScreen } from "@/src/colleges/lazy";

export default lazyScreen("CollegesHome");
