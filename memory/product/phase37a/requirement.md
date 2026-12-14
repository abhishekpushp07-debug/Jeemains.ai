# Phase 37a — Every feature works without signing in (audit + fix)

Version: phase-37a. Parent plan: [phase36_37/requirement.md](../phase36_37/requirement.md) · product: [overview.md](../overview.md).

Owner rule (verbatim): "For using any of the features, signing in must not be required. They can just download and use."

## Goal
A student who installs the app and never signs in can use every feature. Guests keep their progress on the device and in server-side guest records, as today. Signing in stays available but is never required, except for the few actions that only make sense with an account.

## Functional requirements
- REQ-861 [always] Before changing anything, the system shall have an audit table in `phase37a/report.md` listing every sign-in gate found in screens, buttons and APIs, with its file, current behaviour and fix.
- REQ-862 [always] The system shall let a guest use Rapid Fire solo sprints, revision, weak topic and practice rival.
- REQ-863 [always] The system shall let a guest play duels, rooms and code duels.
- REQ-864 [always] The system shall let a guest send, receive and accept friend requests.
- REQ-865 [always] The system shall let a guest create, join and leave gangs, and take part in gang wars.
- REQ-866 [always] The system shall let a guest play cups, Cup Night and the All India run.
- REQ-867 [always] The system shall let a guest use the store, their profile and trophies.
- REQ-868 [always] The system shall let a guest use every Rank tool, including PDF download, share and Dream.
- REQ-869 [always] The system shall let a guest use Colleges Dream and Compare.
- REQ-870 [always] The system shall let a guest use Wit Cards favourites, Stories seen state, both streaks and Battles history.
- REQ-871 [always] Wherever another person can see a guest (friends, gangs, rooms, leaderboards), the system shall show the guest by a stable guest handle in the form "Guest · 4F2K" unless the guest has set a display name.
- REQ-872 [always] A guest display name shall pass the same name-safety rules that accounts use.
- REQ-873 [event] When a guest signs up or signs in, the system shall merge every guest record (friends, gang membership, trophies, coins, store items, cup and leaderboard entries, Rank details, Dreams, favourites, seen, streaks, history) into the account exactly once.
- REQ-874 [unwanted] If a guest record conflicts with the account's record during merge (e.g. both in different gangs), then the system shall keep the account's record and report no error to the user. (interpreted)
- REQ-875 [state] While the user is a guest, the system shall keep account-only actions gated: restoring progress on a new phone, changing PIN, resetting PIN.
- REQ-876 [unwanted] If a guest hits a former gate, then the system shall never show a "Sign in to continue" block, an empty screen or a 401 error message. (interpreted)
- REQ-877 [unwanted] If one device or IP makes guests in bulk or spams social actions, then the system shall apply the same rate limits that accounts have to guest friend requests, room joins and gang invites.
- REQ-878 [always] The existing after-game sign-in prompt shall stay as it is in this phase; phase 37b replaces it. (interpreted)
- REQ-879 [always] A guest's data shall stay visible only to that guest, as for accounts; no guest can read another guest's private records.

## Quality requirements
```
Q-364  Tag: Access.NoGate
       Scale: features from REQ-862..870 that a fresh guest cannot complete
       Meter: e2e browser journeys + API calls with a guest token
       Must: 0
       Plan: 0
Q-365  Tag: Data.MergeExactlyOnce (breaks: lost progress / duplicated coins)
       Scale: records lost or duplicated after a guest signs up (and signs up again on retry)
       Meter: backend tests per record type, merge run twice
       Must: 0
       Plan: 0
Q-366  Tag: Privacy.Isolation (breaks: exposure)
       Scale: private records of one guest readable by another guest or account
       Meter: backend tests with two guest tokens
       Must: 0
       Plan: 0
Q-367  Tag: Safety.Abuse
       Scale: friend requests / room joins / gang invites per guest device per hour beyond the account limits
       Meter: backend tests
       Must: 0 over the limit
       Plan: 0
Q-368  Tag: Trust.Regression
       Scale: failing backend tests and broken account flows
       Meter: full backend suite + sign-in/up/PIN e2e
       Must: 0
       Plan: 0
```
