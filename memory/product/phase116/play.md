# Wit Cards · Google Play listing kit (P116)

Version: 27 Dec 2026. Package **`com.witcards.app`** (never change it). Version 1.0.0. No OTA updates.

`<PROD>` below means your production address. You see it in **Publish → deployment panel** after the first deploy (for example `https://witcards-jee.emergent.host`). Replace `<PROD>` with it everywhere before you paste.

## 1 · Listing checklist (Q-11602)

| Field | Value | Status |
|---|---|---|
| App name | Wit Cards | ready (§5) |
| Short / full description | English + Hindi | ready (§5) |
| App category | **Education** | ready |
| Tags | Education, Study, Exam prep | ready |
| Contains ads | **No** | ready |
| In-app purchases | **No** (coins and diamonds are earned only; nothing is sold) | ready |
| Contact email | support@witcards.app | ready |
| Website | `<PROD>/` | ready once deployed |
| Privacy policy URL | `<PROD>/api/legal/privacy.html` | ready (opens without login) |
| Terms URL | `<PROD>/api/legal/terms.html` | ready |
| Account deletion URL | `<PROD>/api/legal/delete-account.html` | ready (Play "Delete account" field) |
| Data safety | §2 | ready |
| Content rating (IARC) | §3 | ready |
| Target audience | 13–17 and 18+ (not "children") | ready (§3) |
| App access (reviewer) | §4 | ready |
| Government apps | **No** | ready |
| Financial features | **None** | ready |
| Health apps | **No** | ready |
| News app | **No** | ready |
| Screenshots + graphics | `/app/store-screenshots/v1/` (manifest.json) | ready |
| Target API | 36 (Android 16) | ready (§6) |
| 16 KB page size | supported (RN 0.88, NDK 27) | ready (§6) |

## 2 · Data safety answers

- **Does your app collect or share any of the required user data types?** Yes, it collects data. It shares **nothing** with third parties.
- **Is all data encrypted in transit?** Yes (HTTPS only).
- **Can users request deletion?** Yes: in the app (Me → Delete account) and at `<PROD>/api/legal/delete-account.html`.
- **Is data collection required or optional?** The guest id and app activity are needed for the app to work. Name and phone number are optional (only when the student creates an account).

| Data type (Play name) | Collected | Shared | Purpose | Optional? |
|---|---|---|---|---|
| Personal info → Name | Yes (account only) | No | Account management, App functionality (leaderboards show the display name) | Optional |
| Personal info → Phone number | Yes (account only) | No | Account management (sign-in id) | Optional |
| App activity → App interactions | Yes | No | App functionality (progress, streaks, rounds), Analytics (anonymous card stats) | Required |
| App activity → Other user-generated content | Yes (dream college, rank inputs, friends) | No | App functionality | Optional |
| Device or other IDs | Yes (a random guest id made by the app; **no** advertising id) | No | App functionality, Fraud prevention | Required |
| App info and performance → Crash logs / Diagnostics | Yes (speed beacons, no personal data) | No | Analytics | Required |

**Not collected:** location, contacts, photos/videos, audio, files, SMS, calendar, health, financial info, email, web history, advertising id.
**Security note for the form:** PINs and recovery codes are stored only as salted hashes. IP addresses of sign-in attempts are kept for up to 30 days for abuse prevention ("Fraud prevention, security and compliance").

## 3 · Content rating (IARC questionnaire)

- Category: **Reference, News or Educational**.
- Violence, fear, sexuality, nudity, profanity, drugs, alcohol, tobacco, gambling, simulated gambling: **No** to every question. (Coins/diamonds are earned by answering questions; they cannot be bought or cashed out, so it is not gambling.)
- Users can interact or exchange content: **Yes, limited**. Display names on leaderboards and duels with friends. No free-text chat, no photo sharing.
- Shares user location: **No**. Allows purchases: **No**. Unrestricted internet: **No**.
- Expected rating: **Everyone / PEGI 3 / IARC 3+**.
- Target audience and content: age groups **13–15, 16–17, 18 and over**. Do **not** tick "under 13". Appeals to children: **No** (exam prep for JEE/NEET students).

## 4 · App access: reviewer notes (paste into "App access")

> Phase 120b (28 Dec): every feature works without login for the first 10 minutes of active use (guest trial). After that the app asks for a free account; creating one takes about 30 seconds: Me or the "Free account banao" screen → Create account → any name, any 10-digit mobile number and any 4-digit PIN. No OTP or SMS is sent and nothing is paid; all guest progress is kept. Then everything works again with no limit: Wit Cards, Rapid Fire, Match, Rank and Colleges. Privacy, Terms and Forgot PIN stay open on that screen. To test account deletion: Me (or Settings) → Delete account → enter the PIN → type DELETE. The public deletion page is `<PROD>/api/legal/delete-account.html`. Not affiliated with NTA, MCC, JoSAA or any counselling body.

Choose **"All or some functionality is restricted" = Yes** after the 10-minute guest trial, and paste the note above (any number + PIN, no OTP). If root sets `GUEST_TRIAL_MINUTES=0` on the server, the limit is off and "No" applies again.

## 5 · Store texts

Rule: no "official" claims. Each text carries the line *"Not affiliated with NTA, MCC, JoSAA or any counselling body."* Character counts were checked by script (limits: name 30, short 80, full 4000): English short 74 / full 1,439; Hindi short 77 / full 1,438. The "Not affiliated" line is in both full descriptions and the reviewer note; an 80-character short description cannot hold it.

### English

**App name (9):** Wit Cards

**Short description (74):**
JEE & NEET prep: 1-minute cards, Rapid Fire quizzes, duels and rank tools.

**Full description:**
Wit Cards turns JEE and NEET preparation into short, focused sessions you can do anywhere.

WIT CARDS
Bite-size concept cards for every chapter of Physics, Chemistry, Mathematics and Biology, built around the NCERT syllabus. Swipe, star the ones you want to revise, and pick up where you left off.

RAPID FIRE
Timed multiple-choice rounds by chapter or by subject. Every question has a worked explanation. Play solo, take on a rival, or play the All India daily round where everyone gets the same deck.

MATCH
Pair terms with their meanings, formulas with their uses and reactions with their products. Climb levels, earn diamonds and keep your streak.

DUELS AND FRIENDS
Challenge a friend, play group rooms and cups, and see how you place on weekly leaderboards.

RANK AND COLLEGES
Estimate your rank from your score with past-year data, explore colleges, and compare cut-offs from published counselling data. These are estimates to help you plan, not results.

BUILT FOR STUDENTS
• Try it as a guest first, then a free account in 30 seconds (no OTP)
• Light on data, with low-end phone mode
• Dark and light themes
• Optional night reminder to keep your streak
• No ads, nothing to buy

Your data stays yours: no ads, no advertising id, no contacts or location. You can delete your account at any time from the app.

Not affiliated with NTA, MCC, JoSAA or any counselling body. Exam names belong to their owners. Rank and cut-off figures are estimates from public data.

### हिन्दी (Hindi)

**ऐप का नाम (9):** Wit Cards

**छोटा विवरण (77):**
JEE और NEET की तैयारी: 1 मिनट के कार्ड, Rapid Fire क्विज़, ड्यूल और रैंक टूल।

**पूरा विवरण:**
Wit Cards से JEE और NEET की तैयारी छोटे, फ़ोकस वाले सेशन में करें, कहीं भी।

WIT CARDS
Physics, Chemistry, Mathematics और Biology के हर चैप्टर के लिए छोटे कॉन्सेप्ट कार्ड, NCERT सिलेबस पर आधारित। स्वाइप करें, रिवीज़न के लिए स्टार करें, और वहीं से शुरू करें जहाँ छोड़ा था।

RAPID FIRE
चैप्टर या सब्जेक्ट के हिसाब से टाइम वाले MCQ राउंड। हर सवाल का पूरा हल। अकेले खेलें, किसी राइवल से मुकाबला करें, या All India डेली राउंड खेलें जहाँ सबको एक जैसे सवाल मिलते हैं।

MATCH
शब्दों को उनके अर्थ से, फ़ॉर्मूलों को उनके उपयोग से और रिएक्शन को उनके प्रोडक्ट से मिलाएँ। लेवल बढ़ाएँ, डायमंड जीतें और अपनी स्ट्रीक बनाए रखें।

ड्यूल और दोस्त
दोस्त को चैलेंज करें, ग्रुप रूम और कप खेलें, और साप्ताहिक लीडरबोर्ड पर अपनी जगह देखें।

रैंक और कॉलेज
पिछले साल के डेटा से अपने स्कोर पर अनुमानित रैंक देखें, कॉलेज खोजें, और प्रकाशित काउंसलिंग डेटा से कट-ऑफ़ की तुलना करें। ये प्लानिंग के लिए अनुमान हैं, रिज़ल्ट नहीं।

छात्रों के लिए
• गेस्ट के रूप में चलता है, साइन-अप ज़रूरी नहीं
• कम डेटा, लो-एंड फ़ोन मोड
• डार्क और लाइट थीम
• स्ट्रीक के लिए रात का रिमाइंडर (आपकी मर्ज़ी)
• कोई विज्ञापन नहीं, कुछ ख़रीदना नहीं

आपका डेटा आपका है: कोई विज्ञापन नहीं, कोई ऐडवरटाइज़िंग आईडी नहीं, कॉन्टैक्ट या लोकेशन नहीं। आप ऐप से कभी भी अपना अकाउंट डिलीट कर सकते हैं।

Not affiliated with NTA, MCC, JoSAA or any counselling body. (NTA, MCC, JoSAA या किसी भी काउंसलिंग संस्था से संबद्ध नहीं।) परीक्षाओं के नाम उनके मालिकों के हैं। रैंक और कट-ऑफ़ सार्वजनिक डेटा से अनुमान हैं।

## 6 · Android build facts and permissions (REQ-11604)

From `npx expo config --type introspect` (27 Dec): `compileSdkVersion 36`, `targetSdkVersion 36` (Play rule since 31 Aug 2026: API 36), release minify and resource shrinking on, Hermes on. React Native 0.88.1 builds with NDK 27.1, whose native libraries are 16 KB page-aligned by default, so the **16 KB page size requirement is met**.

| Permission | Why it is needed |
|---|---|
| `INTERNET` | Loads cards, rounds, leaderboards and syncs progress. |
| `VIBRATE` | Haptic feedback on answers (follows the in-app Haptics setting). |
| `MODIFY_AUDIO_SETTINGS` | Added by expo-audio for the short answer sounds (normal permission, no prompt). |
| `POST_NOTIFICATIONS` (Android 13+, from expo-notifications) | Only for the optional night streak reminder; asked only when the student turns it on. |
| `RECEIVE_BOOT_COMPLETED` (from expo-notifications) | Re-arms the local reminder after the phone restarts. No data leaves the phone. |

**Blocked** in `app.json` (`blockedPermissions`, removed from the merged manifest): `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_MEDIA_PLAYBACK` (new in P116, no background audio), `READ_CONTACTS`, `WRITE_CONTACTS`, `READ_EXTERNAL_STORAGE`, `WRITE_EXTERNAL_STORAGE`, `RECORD_AUDIO`, `SYSTEM_ALERT_WINDOW`. With these blocked there is **no foreground-service declaration** to fill in on Play.
After the first build, open Play Console → App bundle explorer → Permissions and check the list matches this table.

## 7 · Owner steps: Publish → Play (simple Hinglish)

**Pehle yeh check karo: aapka Play account kaunsa hai?** Play Console → Settings → Developer account → Account details. Wahan "Personal" ya "Organization" likha hoga.

### Step A · Build banao (dono account ke liye same)
1. Emergent mein upar right corner pe **Publish** dabao. Deploy hone do.
2. Deployment panel mein jo address dikhe (jaise `https://....emergent.host`), usko copy karo. Is file mein jahan bhi `<PROD>` likha hai, wahan yahi address daalna hai.
3. Wahi panel mein **Android build** banao (AAB file). Package name `com.witcards.app` hi rehna chahiye, change mat karna.
4. AAB download karo.

### Step B · App banao Play Console mein
1. Play Console → **Create app** → naam "Wit Cards", language English (India), App, Free.
2. **Dashboard → Set up your app** mein har item bharo. Saare jawab is file mein hain: App access (§4), Ads = No, Content rating (§3), Target audience (§3), Data safety (§2), Government app = No, Financial features = None, Health = No, Privacy policy URL (§1).
3. **Main store listing**: naam, short aur full description (§5) English mein. Phir "Add translation" → Hindi → §5 ka Hindi text.
4. Graphics: `/app/store-screenshots/v1/` se icon (512), feature graphic (1024×500), phone screenshots, 7-inch aur 10-inch tablet screenshots upload karo. `manifest.json` mein likha hai kaunsi file kahan jaati hai.

### Step C · Internal testing (pehle hamesha yeh)
1. Testing → **Internal testing** → Create new release → AAB upload karo → Release notes: "First test build".
2. Testers tab → email list banao (apna aur 2–3 dost) → Save → **Copy link** → unko bhejo.
3. Phone pe link khol ke app install karo. Guest mode, ek Rapid Fire round, ek Match round, aur Delete account try karo.

### Step D1 · Personal account: Closed testing (zaroori)
Personal account pe Google pehle **12 testers ko 14 din lagatar** app chalane ko bolta hai, tabhi Production khulta hai.
1. Testing → **Closed testing** → Create track → wahi AAB → Countries: India.
2. Testers → email list mein **kam se kam 12 log** (behtar hai 15, koi beech mein chhod de toh bhi 12 bache rahein).
3. Link bhejo. Har tester ko **opt-in** karna hai aur app **14 din tak installed** rakhna hai (roz ek baar kholna best hai).
4. 14 din baad Dashboard → **Apply for production** → sawaalon ke jawab do (testers ne kya feedback diya, kya fix kiya).
5. Approve hone ke baad Step E.

**Tester list template** (Google Sheet ya CSV, Play Console mein email list ke liye):

```
#,Name,Gmail used on phone,Phone model,Opted in (date),Installed (date),Day 7 check,Day 14 check,Feedback
1,,,,,,,,
2,,,,,,,,
3,,,,,,,,
4,,,,,,,,
5,,,,,,,,
6,,,,,,,,
7,,,,,,,,
8,,,,,,,,
9,,,,,,,,
10,,,,,,,,
11,,,,,,,,
12,,,,,,,,
13 (spare),,,,,,,,
14 (spare),,,,,,,,
15 (spare),,,,,,,,
```
Message testers ko bhejne ke liye: *"Bhai, meri JEE/NEET app Wit Cards ka test chal raha hai. Is link se join karo, app install karo aur 14 din tak uninstall mat karna. Roz 2 minute khol lena. Link: …"*

### Step D2 · Organization account: seedha Production
1. Internal testing theek chale toh Release → **Production** → Create new release → wahi AAB (ya promote from internal).
2. Countries: India (baad mein aur add kar sakte ho).
3. **Send for review**. Review mein aam taur pe 1–7 din lagte hain.

### Step E · Live hone ke baad
- Play Console → Policy status mein koi warning ho toh check karo.
- Har naye update ke liye: Emergent pe Publish → naya Android build → Production (ya pehle internal) mein upload. Version code build system khud badhata hai.
- Koi rejection mail aaye toh mail ka text Emergent chat mein paste kar do.
