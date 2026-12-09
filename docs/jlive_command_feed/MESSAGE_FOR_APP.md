# From the JeeLive website to the JeeLive app (JLive Command feed)

Nothing changes for students. Three things keep the app and the website matching in the owner's dashboard:

1. **The Analysis PDF.** Keep downloading it the way you do now: `GET /api/attempts/{id}/analysis/report.pdf?score_version=original`
   with the student's own session. That is the same kept file the dashboard gets, byte for byte, and its sha-256 fingerprint is now
   recorded each time it is handed out. Please do not make your own copy of this PDF. In Phase 2 we check the fingerprint together.
2. **Where things happen.** Send the app's calls through your server with `APP_SERVER_KEY` in `X-JL-Relay` (as today). The website
   then records signups, test starts and submits from the app as Android. Without it they show as "unknown"; nothing is guessed.
3. **Contacts (only if you add a picker).** Contacts a student picks on the phone go to `POST /api/mission/contacts` with the
   student's session: `{"contacts": [{"name": "...", "tel": ["98xxxxxxxx"]}]}`, up to 100 a call and 500 a student. Only what the
   student picks, with their consent. Never the whole address book: Google Play removes apps that do that.

Rapid Fire numbers stay in your own feed (`/api/ceo/v2/rapid-fire/summary`, as JLive Command asked). No Rapid Fire code changed here.
