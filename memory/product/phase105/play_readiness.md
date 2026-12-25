# Play Store readiness: Phase 105 update (delta on phase102/play_readiness.md)

This is a performance phase: **no new permissions, no new SDKs, and no data-collection changes.** The Phase 102
register still stands. The changes below touch only how screens draw and how the server starts.

| Severity | Finding | Policy | Evidence | Fix / status |
| -------- | ------- | ------ | -------- | ------------ |
| Pass | Android vitals: no new ANR risk from startup | Core app quality (ANR) | The backend now builds its route tables before serving (`_warm_routes`), so the first requests after a deploy are not stalled. Over 5 min at 0.25 CPU with 100 students: loop lag max 91 ms and 0 errors (`phase105/load/load_final_5min.json`) | Done |
| Pass | No new permissions or manifest changes | Permissions | `app.json` is unchanged in Phase 105 | — |
| Pass | Hermes, New Architecture, release build | Quality / 16 KB | SDK 58 / RN 0.88.1. Hermes is the default (no `jsEngine` override). The New Architecture is the only architecture. 16 KB alignment is unchanged from Phase 102 | Verify on the Publish build |
| Pass | Animation work stays on the UI thread on native | Quality (jank) | The Phase 105 compositor-CSS changes are web-only (`Platform.OS === "web"`). Native keeps its Reanimated worklets | — |
| Warning | Smooth scrolling on low-end Android not measured on a device | Android vitals (slow frames) | Measured on the web export only. Low-end tier: blur off, decorative loops off. Colleges scrolls at 37–41 FPS on 4× CPU web (see `perf_after.md`) | Owner: check Colleges and Quiz scrolling on the Publish build on a real phone. FlashList for Colleges is the planned fix |
| Manual | Real-device cold start and frame times | Android vitals | Not provable from this container | Install the Publish build, open the app cold, scroll Colleges, and play a Match round |

## Phase 105 part 2

| Severity | Finding | Policy | Evidence | Fix / status |
| -------- | ------- | ------ | -------- | ------------ |
| Pass | No permission, SDK or data changes | Permissions / Data safety | Changes are web-only motion and rendering, plus story prefetch (the same API the viewer already calls) | — |
| Pass | Native animation and rendering untouched | Quality | RF CSS keyframes, tab `content-visibility` and the Colleges meter change are all `Platform.OS === "web"`. On native, the Rank-card AfterPaint and the story press-in warm-up only defer or prefetch | — |
| Warning | Long first mounts (370–560 ms at 6× web) on Home-after-another-tab, the RF arena and the Rank tool | Android vitals (slow frames) | `perf_after.md` part 2 | On a mid phone this is roughly 60–90 ms. Check on the Publish build |
| Manual | Real-device start time and frames | Android vitals | Not provable here | Owner: install the Publish build. Time a cold start to Home, scroll Colleges and the Quiz arena, and open a Formula story |
