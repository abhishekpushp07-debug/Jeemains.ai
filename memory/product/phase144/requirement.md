# Phase 144: Play Store readiness fixes + player block/report

Phase version: phase-144 (Jan 2027). Source: Play readiness review (expo-playstore-readiness-review, mobile_dev report). Owner said yes to: fix the share link, turn off test/admin screens, turn off speed samples in the Play app, and add player block/report. He asked for a quick working version.

## Functional requirements
- REQ-14401 [always] The system shall end the Daily and Crown share captions with a real link: EXPO_PUBLIC_SHARE_URL when it is a production https host, otherwise `https://play.google.com/store/apps/details?id=com.witcards.app`. The text "the website" never appears.
- REQ-14402 [always] The system shall keep /crash-lab, /perf-lab and /owner-speed out of release native builds, whatever the env says (they need `__DEV__`, or web only for owner-speed).
- REQ-14403 [always] The system shall not send perf/speed samples (`/api/perf/v1/beacon`) from release native builds. Crash reports stay on.
- REQ-14404 [event] When a signed-in player taps "…" on another player (leaderboard row, duel opponent, friend, gang member), the system shall offer "Report player" and "Block player".
- REQ-14405 [event] When the player reports someone, the system shall ask for a reason (Abusive name, Cheating, Spam, Other + optional note of up to 200 characters), save the report for owner review and show "Report bhej di".
- REQ-14406 [event] When the player blocks someone, the system shall hide that player's name (show "Blocked player") everywhere the blocker sees it, and stop duel challenges, friend requests and gang invites between the two.
- REQ-14407 [always] The system shall list blocked players in Me → Blocked players, with Unblock.
- REQ-14408 [unwanted] If a player sends more than 20 reports in a day or reports the same player twice, then the system shall refuse politely.
- REQ-14409 [unwanted] If a guest (not signed in) taps Report or Block, then the system shall ask them to sign in.
- REQ-14410 [always] The system shall check player display names against the same abuse blocklist as gang names when a name is set or changed (interpreted).
- REQ-14411 [event] When an account is deleted, the system shall erase its blocks and the reports it sent. Reports about it keep only the target id.
- REQ-14412 [always] The system shall give the owner an owner-token API to list the latest reports (no UI needed).
