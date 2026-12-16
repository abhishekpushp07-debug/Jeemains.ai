// Phase 43c (REQ-1087, Q-430): every heavy Colleges screen behind ONE lazy chunk. The route files in app/colleges import
// this module only through `lazyScreen()`, so Home's first load carries none of the Colleges code; the chunk loads once,
// when Colleges or a college is first opened, and every later Colleges screen reuses it.
export { CollegesHome } from "@/src/colleges/CollegesHome";
export { CollegePage } from "@/src/colleges/CollegePage";
export { StoryScreen } from "@/src/colleges/StoryScreen";
export { CompareScreen } from "@/src/colleges/CompareScreen";
