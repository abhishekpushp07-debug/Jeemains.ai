# M. The app builds still in use (10 Dec 2026)

**App Health keeps no build numbers.** Its page (`/api/owner/health`) counts server routes, response times, jobs and the website's answers, not which build asked (`backend/health_stats.py`). The app's analytics (`src/jlTracker.ts`, the website's JLive Command) send the platform and the screen, not the build either. So today the only record of builds is the phones that turned notifications on (`push_devices.app`, written by `backend/push_devices.py`), on this preview:

| Platform | Build (as the phone says) | Notifications on | Phones |
| --- | --- | :-: | ---: |
| android | `` |  | 1 |
| android | `1.0.0` |  | 3 |

**What a build sends today:** no build number on its calls. The only marks are `X-JL-Surface` (`ios`, `android` or `web`, `src/api/client.ts`; the server passes it on for sign-up, test start and submit) and the app version in the notification sign-up (`src/push/push.ts`, from `app.json` `version`, today `1.0.0`). So Phase 2 gives every Witcircle build its own mark on every call, and a call without it is an old JEELIVE build.

Production has its own database: the same count there needs the owner's live data (Phase 2, pocket P, adds a build count to App Health). Until then every build in use is a JEELIVE build, and Phase 2 treats every build without the Witcircle mark as old.
