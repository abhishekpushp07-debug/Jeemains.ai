// Phase 39b (REQ-944) / Phase 40 / 42a: a college's stories, full screen over its cover. Phase 43c (REQ-1087): the
// screen itself lives in src/colleges/StoryScreen.tsx and loads lazily with the rest of the Colleges code.
import { lazyScreen } from "@/src/colleges/lazy";

export default lazyScreen("StoryScreen");
