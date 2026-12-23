/** Phase 102 part 2 (P1): run `f` once the current frame has painted. A tap that opens a screen first paints its own
 *  pressed state (under 100 ms even at 6x CPU), then starts mounting the next screen - instead of the press waiting
 *  behind the new screen's first render. Only for navigation; never for actions that need the tap itself on web
 *  (opening a link, share, clipboard, audio). */
export function afterPaint(f: () => void) {
  requestAnimationFrame(() => setTimeout(f, 0));
}
