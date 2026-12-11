# Witcircle MVP, part 9: getting it to students (10 Dec 2026)

Only the owner publishes and makes builds. Every switch below starts off, so publishing changes nothing for any student
until the owner turns a switch on in the control room (`/api/owner/witcircle`, after signing in at `/api/owner/deletions`).

## Rollout order

1. **Publish the server** (Emergent Publish). Old JEELIVE builds keep getting today's answers: no Witcircle mark on
   their calls means JEE, today's name, today's colours and stories (`backend/witcircle.py`).
2. **Build and submit the app** (Emergent Publish → store builds). The app name and store icon stay JEELIVE's until the
   owner decides the store listing; the placeholder icon is ready at `plan/witcircle/part7/witcircle-icon-placeholder.png`.
3. **Turn on in this order, watching App Health after each:**
   - `choose` (first-open exam and class, Home's chip, Meri taiyari), then `confirm` (existing students asked their class).
   - Approve NEET chapters one by one in the control room (all 84 start off; Biology is split Botany 17 / Zoology 15).
   - `neet` (NEET can be chosen and played; NEET students' app restarts in NEET Blue).
   - NEET Rank tables: two different people press "I checked it", then the table can be turned on.
   - `brand` (the Witcircle name and placeholder mark in the app) when the owner is ready.
4. **If anything looks wrong:** `safe` turns every Witcircle change off at once; phones follow within about 30 seconds
   (a NEET-painted phone washes back to JEE and restarts). Nothing is deleted by any switch.

## What needs a real phone build to check

- The restart into the exam's colours uses Expo's `reloadAppAsync` (works in store builds; the web preview reloads the page).
- The kept paint on a phone is a small file in the app's documents folder (`witcircle-paint.txt`).

## The owner's logo (11 Dec 2026)

Made from the owner's picture by `part7/logo/make_logo.py` (the original kept as `part7/logo/owner_logo.jpg`):

| File | Where it goes |
| --- | --- |
| `witcircle-logo.png` (335 × 168) | in the app now: `frontend/assets/images/`, shown by BrandMark only while "brand" is on |
| `witcircle-square.png` (512) | in the app now, for later badges and share cards |
| `icon-1024.png` | the store icon: goes into `app.json` (`icon`, `ios.icon`) in the build the owner publishes with the Witcircle name |
| `adaptive-1024.png` | Android's adaptive foreground, `android.adaptiveIcon.backgroundColor` `#4B0D2C` |
| `splash-1284.png` | the splash picture on `#4B0D2C` |

The icon, splash and store name travel only in a new build, so they change only when the owner publishes; until then
students keep JEELIVE's icon. Inside the app the name and logo follow the "brand" switch and can be turned back.

## Before approving NEET chapters (11 Dec 2026)

59 NEET cards are held back until checked (`part4/HELD_CARDS.md`): an approved chapter plays without them. Check them
chapter by chapter as you approve; releasing a checked card is one line out of `backend/wc_neet_held.json`.
