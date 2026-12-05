// The Get Ready wait as the student sees it (owner, 5 Dec 2026): 30 seconds on the screen that last 45 real seconds,
// so the phone has 45 s to load the paper; then the app begins the paper itself. The website keeps its own window
// (ready_until, 60 s today) and starts the clock there in any case, so the app's begin is never later than the website's.
export const SHOWN = 30, REAL = 45, WEBSITE = 60;

/** `shown`: seconds on the screen; `total`: what the countdown starts from; `due`: time for the app to begin the paper.
 *  `readyUntil`, `startedAt` and `now` are the website's times in seconds. A shorter website window (a competition)
 *  is shared the same way and never stretched past its end. */
export function readyView(readyUntil: number, startedAt: number, now: number) {
  const window = startedAt > 0 && readyUntil > startedAt ? readyUntil - startedAt : WEBSITE;
  const span = Math.max(1, Math.min(REAL, window)); // real seconds the wait lasts
  const total = Math.min(SHOWN, span); // seconds the screen counts down from
  const left = Math.max(0, readyUntil - window + span - now); // real seconds to the app's own begin
  return { shown: Math.min(total, Math.ceil((left * total) / span)), total, due: left <= 0 };
}
