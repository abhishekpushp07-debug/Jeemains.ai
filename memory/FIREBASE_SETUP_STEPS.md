# Notifications: Firebase aur Apple ke steps (owner ke liye)

Notifications seedhe aapke apne Firebase (Android) aur Apple (iPhone) account se jaate hain. Har message par Emergent credits nahi lagte. Google aur Apple bhi har message ka paisa nahi lete.

App ka hissa bana hua hai (preview mein). Notifications tab chalte hain jab yeh do cheezein aati hain, aur phir ek nayi build banti hai.

## Android: Firebase — HO GAYA (1 Dec 2026)

- `google-services.json` app mein lag gayi (`frontend/google-services.json`, app.json `android.googleServicesFile`).
- `FCM_SERVICE_ACCOUNT_JSON` surakshit card se aa gayi; Google ne chaabi maan li ("Check keys" → Android: working, Firebase project jeelive).
- Ab baaki: Publish → nayi Android build → phone par Notifications on → owner page se "Send test".

(Neeche purane steps sirf reference ke liye.)

Package naam, bilkul yahi: `com.emergent.jeelivemobile.kt2g15`

1. https://console.firebase.google.com kholo, apne Google account se.
2. **Create a project** (ya "Add project") → naam `JEELIVE` → Google Analytics ki zaroorat nahi (band kar sakte ho) → **Create project**.
3. Project ke andar **Add app** → **Android** icon.
   - **Android package name:** `com.emergent.jeelivemobile.kt2g15`
   - App nickname: `JEELIVE.AI` (koi bhi)
   - SHA-1: khaali chhod do
   - **Register app**
4. **Download google-services.json** dabao. Yeh file **chat mein attach karke bhejo**. (Is file mein koi password nahi hota; yeh app ke andar jaati hai.)
5. Upar baayein ⚙️ (gear) → **Project settings** → **Cloud Messaging** tab: "Firebase Cloud Messaging API (V1)" **Enabled** dikhna chahiye. Agar "Disabled" ho, to uske menu (⋮) se **Manage API in Google Cloud Console** → **Enable**.
6. Wahin ⚙️ → **Project settings** → **Service accounts** tab → **Generate new private key** → **Generate key**. Ek `.json` file download hogi.
   - **Yeh file chat mein mat bhejna.** Main ek surakshit card dikhaunga; uski poori text wahan daalni hai (naam: `FCM_SERVICE_ACCOUNT_JSON`).
   - Yeh chaabi sirf app ke server par rehti hai, phone mein kabhi nahi.

Iske baad main:
- `google-services.json` ko app mein lagata hoon (app.json mein `android.googleServicesFile`). Yeh build ka hissa hai: **file aane ke baad hi store build banni chahiye.**
- Owner panel ke "Check keys with Google and Apple" se pakka karta hoon ki chaabi kaam kar rahi hai (kisi phone par kuch nahi jaata).

## iPhone: Apple (baad mein, phone update ke bina)

Apple Developer account chahiye (99 USD saal), wahi jo App Store par app daalne ke liye lagta hai.

1. https://developer.apple.com/account → **Certificates, Identifiers & Profiles** → **Keys** → **+**.
2. Naam `JEELIVE Push` → **Apple Push Notifications service (APNs)** tick → Continue → Register.
3. **Download** (`.p8` file; Apple ise sirf ek baar download karne deta hai, sambhal kar rakhna).
4. Wahi page par **Key ID** likha hota hai (10 akshar). **Team ID** upar daayein aapke naam ke neeche (ya Membership page par).
5. Teeno surakshit card mein: `APNS_KEY_P8` (`.p8` file ki poori text), `APNS_KEY_ID`, `APNS_TEAM_ID`. Chat mein kabhi nahi.

iPhone ka phone wala hissa build mein pehle se hai, isliye yeh key aane par sirf server badalta hai, phone update nahi.

## Pehli test notification (build ke baad)

1. Apne phone par nayi build install karo, sign in karo.
2. Home par "Notifications on karo" card → **On karo** → phone ki ijazat → Allow. (Ya Account → Notifications.)
3. Computer par: `<app ka server>/api/owner/notify` → owner email + password se sign in.
4. Title, message, "A tap opens" mein screen chuno → apna mobile number → **Send test**.
5. Phone par notification aata hai; dabane par chuna hua screen khulta hai.
6. Sabko bhejna: wahi message, "Who gets it" (sab, ya ek exam), `SEND` likho → **Send now**. Pehle wahi message test mein kisi phone tak pahunchna zaroori hai (30 minute ke andar).

Preview aur Expo Go mein notifications nahi aate. Jaanch sirf asli build par hoti hai.
