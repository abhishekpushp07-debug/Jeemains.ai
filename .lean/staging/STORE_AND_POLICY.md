# Contacts ("Dost dhundo"): words for the website policy and the two stores

Written 8 Dec 2026 (IST) by the app team. It describes what the app does from the release with "Dost dhundo".
Code: backend/contacts.py, backend/contacts_ceo.py, frontend/src/contacts/. The app's own privacy page
(frontend/src/legal/content.json, also the public page /api/legal/privacy) has the same words.

## 1. For the jeelive.ai privacy policy (please add, in your own policy's style)

**Contacts in the JEELIVE app ("Dost dhundo").** On Android and iPhone, the Mission tab offers "Dost dhundo" (find
friends). Nothing is read until the student taps "Haan, contacts do" on a screen that explains what happens, and the
phone then asks for its own Contacts permission.

- **What is sent.** With that yes and permission, the app reads the address book. It sends only Indian mobile numbers
  (10 digits), each with the name the student saved for it, to the JEELIVE app server, over HTTPS, in parts of up to
  500. At most 5,000 a day are accepted. Other numbers and all other contact details stay on the phone.
- **How it is kept and used.**
  - Numbers and names are kept encrypted.
  - They show the student which of their contacts already use JEELIVE, so the student can add them as Rapid Fire
    friends or challenge them.
  - The JEELIVE team can see the numbers shared (without the saved names), how many students have each number, and
    whether a number already belongs to a JEELIVE student.
  - Contacts are never shown to other students, sold, or shared with advertisers.
- **Updates.** New or changed contacts are sent again at most once a week, while the app is open.
- **Stopping.** "Contacts band karo" on the same card stops sending and erases the numbers and names that student
  shared. Deleting the account does the same. The student can also withdraw the permission in the phone's settings.
- **Age.** The student's own yes is asked for, at any age.

## 2. Google Play: Data safety form

- **Data type:** **Contacts** (its own category in the Play form).
- **Collected:** Yes. **Shared:** No (it is not given to third parties; our own hosting processes it for us).
- **Processed ephemerally:** No (kept until the student stops or deletes the account).
- **Required or optional:** Optional (the student chooses "Dost dhundo").
- **Purposes:** *App functionality* (finding friends on JEELIVE) and *Analytics* (the team's counts of how many
  students have a number).
- **Encrypted in transit:** Yes. **Deletion request:** Yes ("Contacts band karo", account deletion, the public
  account-deletion page).

**Prominent disclosure (Play's User Data policy).** The sheet in the app, shown before the system permission, says
what is read, where it goes, who sees it, when it is sent and how to stop. It has "Haan, contacts do" and "Abhi nahi",
and it is shown only after the student taps "Dost dhundo".

**Permission:** `android.permission.READ_CONTACTS` only (no write).

## 3. Apple App Store: App Privacy answers

- **Data type:** *Contacts*. Collected: **Yes**.
- **Linked to the user:** **Yes** (kept with the student's account).
- **Used for tracking:** **No**.
- **Purposes:** *App Functionality* and *Analytics*.
- **Info.plist:** `NSContactsUsageDescription`: "Find your friends who already use JEELIVE".

Notes for Apple's review (guideline 5.1.2):
- Contacts are used only for this feature. They are not used for anything else, and not sold or given to anyone.
- The student can stop at any time.
- If Apple objects, the owner can switch "Dost dhundo" off for iPhone with no new build
  (`backend/app_switches.py`, `CONTACTS["ios"] = "off"`).

## 4. Switches

`backend/app_switches.py` holds `CONTACTS = {"android": "everyone", "ios": "everyone"}`. Each phone can be set to
`"everyone"`, `"test"` (TEST students only) or `"off"`, independently. "Off" hides the card from students who never
said yes. Those who did still see their friends and "Contacts band karo", and nothing new is sent.
