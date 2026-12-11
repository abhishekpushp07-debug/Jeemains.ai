# O. Every notification type and text (10 Dec 2026)

## Push notifications

Only the owner sends them, from `/api/owner/notify` (`backend/push_panel.py`, delivered by `backend/push_send.py` through the owner's Firebase and Apple keys). The app itself schedules none (no `scheduleNotificationAsync` anywhere in `frontend`). Kinds in the code: `test` (to one number), `all` (every phone that turned them on), `exam` (the phones of one exam's students). The words are the owner's own, typed each time.

Sent so far on this preview (kind, audience, title, body):

- `test` · number ending 4282 · `TEST_ push QA` · `TEST_ message from the testing agent`
- `test` · number ending 4282 · `TEST_ UI push QA` · `TEST_ UI message from testing agent`

## The app's own words about notifications (`frontend/src/push/`)

### `src/push/PushCard.tsx`

- L34: `Is phone par abhi chalu nahi ho sake. Baad mein Account → Notifications se try karo.`
- L37: `Internet nahi mila. Line aane par dobara dabao.`
- L37: `Abhi nahi ho saka. Thodi der baad dobara dabao.`
- L45: `Notifications on karo`
- L46: `AITS ka naya din, aapka result aur Cup Night: sabse pehle aapke phone par. Sirf JEELIVE ki zaroori khabar.`
- L48: `Abhi nahi`
- L54: `On karo`
- L55: `Abhi nahi`

### `src/push/PushGroup.tsx`

- L12: `On · AITS, results aur Cup Night ki khabar is phone par aati hai`
- L13: `Off · On karne par phone ek baar ijazat maangega`
- L14: `Ijazat nahi mili · dabao to phone ek baar aur poochega`
- L15: `Phone ki Settings mein band hain · wahan JEELIVE.AI ke Notifications on karo`
- L16: `Is phone par abhi chalu nahi ho sake · thodi der baad dabao`
- L17: `Dekh rahe hain…`
- L33: `Internet nahi mila. Line aane par dobara dabao.`
- L33: `Abhi nahi ho saka. Thodi der baad dobara dabao.`
- L42: `Notifications`
- L48: `Settings kholo`

### `src/push/PushKeeper.tsx`


### `src/push/push.ts`

- L54: `JEELIVE updates`

### `src/push/push.web.ts`


## Store settings for notifications (`frontend/app.json`)

- expo-notifications plugin: `[["expo-notifications", {"icon": "./assets/images/jeelive-notification.png", "color": "#D91222", "defaultChannel": "default", "mode": "production", "enableBackgroundRemoteNotifications": false}]]`
- Android notification colour/icon: `"not set"`

## In-app notices (inside the arena, not push)

`rf_notices` by kind: `friend_added` 2
Challenges waiting (`rf_challenges`) show as the red dot on the Quiz key and the Home banner (`src/rapid/ChallengeBanner.tsx`).
