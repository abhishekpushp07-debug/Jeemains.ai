# Play Store Readiness Report (Phase 102 part 2, JRN-10207)

Verdict: 0 blockers, 2 warnings, 6 manual checks. Nothing found in source or config should stop an upload. versionCode and the store-side items have to be confirmed on the built `.aab` and in Play Console.

Checked against source and `app.json` on 23 Dec 2026, before any Android build of this commit. Expo SDK 58 and React Native 0.88.1.

## Risk register

| Severity | Finding | Policy | Evidence | Fix |
| -------- | ------- | ------ | -------- | --- |
| Warning | Build: `android.versionCode` is not set in app.json | Play versioning | `app.json` → `expo.android` has no `versionCode` | The Emergent build flow (Publish) sets and raises it. Check that the `.aab` version code is higher than the last upload. |
| Warning | Permissions: the default permissions merged in by plugins are not listed explicitly. expo-notifications adds `POST_NOTIFICATIONS` (used: the opt-in night reminder) and expo-audio adds `MODIFY_AUDIO_SETTINGS` (used: sounds). Unused risky permissions are blocked. | Play permissions | `android.blockedPermissions` = FOREGROUND_SERVICE, READ/WRITE_CONTACTS, READ/WRITE_EXTERNAL_STORAGE, RECORD_AUDIO, SYSTEM_ALERT_WINDOW; `expo-audio` has `microphonePermission: false` | Check the merged manifest of the `.aab`. Keep only INTERNET, VIBRATE, POST_NOTIFICATIONS and the audio/notification extras. |
| Manual | Data safety form | Play Data safety | Data collected: an account (phone/PIN), a guest id, exam scores and progress, duel and gang activity, client error reports (route and message, `features/telemetry`). There are no ads, no analytics SDK and no location. AI is used only offline to write content; no student data goes to an AI provider. | Fill in the form to match this list. |
| Manual | Content rating and target audience | Play IARC / Families | This is exam prep for students aged about 16–18. It has duels, gangs and names chosen by students (user content). | Answer the questionnaire. Do not target under-13s; that would bring in the Families policy. |
| Manual | App access | Play app access | Guests can use the whole app (a guest id), so reviewers need no login. Accounts use a phone number and PIN. | State in App access that no login is needed. |
| Manual | Closed testing gate (personal accounts created after Nov 2023) | Play testing requirements | Not visible from code | If it applies: 12 testers for 14 days. |
| Manual | Target API 36 and 16 KB pages | Play target API / 16 KB | SDK 58 targets API 36 and its native libraries are 16 KB-aligned by default. There is no `expo-build-properties` override. | Confirm both on the built `.aab`. |
| Manual | Pre-launch report | Quality | Not visible from code | Upload to a testing track and read the report. |

Passed:
- **Package:** `com.witcards.app`.
- **Icons and splash:** adaptive icon present (foreground, background and monochrome); `expo-splash-screen` configured.
- **Privacy and deletion:** privacy policy and account deletion are both reachable in the app (Me → "Privacy policy & account deletion" → `/privacy` and `/delete-account`).
- **User content controls:** blocking (`POST /api/blocks`) and gang reporting (`POST /api/gangs/{gid}/report`).
- **Payments:** none (no Stripe, IAP or RevenueCat), so Play Billing does not apply.
- **Restricted content:** no AD_ID, no foreground services and no restricted permissions.
- **Hermes:** on (SDK default, no `jsEngine` override).
- **Preview-only routes:** `EXPO_PUBLIC_DEV_ROUTES` is ANDed with `__DEV__` everywhere it is used (`app/design-lab.tsx: DEV_ROUTES = __DEV__ && ...`, `src/match/state/portal.ts`), so the dev routes and Match dev tools are off in any store (release) build, whatever the env says.

Inline requires are off: it is the Expo default (`@expo/metro-config` → `inlineRequires: false`), and turning it on means editing `metro.config.js`, a protected file. Native builds use one Hermes bytecode bundle that loads its modules on demand, so the web cold-start costs (download, parse and route chunks) do not apply there.

## Reviewer experience checklist
- Install & launch: pass (not yet run on a device)
- First-run clarity: pass (choose exam, then Home)
- Permission prompts shown in context: pass (notifications are asked for only when the reminder is switched on)
- Core feature reachable: pass
- Purchase / restore path: N/A
- Support & legal links resolve: pass (in-app routes)
- Empty & offline states: pass (offline banner, Retry on every screen)

## Not verified here
On-device crash testing (JRN-10208, the owner's APK checklist), the merged manifest, target API and 16 KB alignment on the built `.aab`, the Play Console forms, closed-testing status, listing metadata.

---
This report is guidance, not a guarantee of approval.
