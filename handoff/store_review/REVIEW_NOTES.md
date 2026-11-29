# JEELIVE.AI — notes for the App Store and Google Play reviewers

Made 30 Nov 2026. **No phone number or PIN is written in this file.** The owner fills the four `[...]` blanks from the
private list the app agent gave in chat (also in `/app/memory/test_credentials.md`).

There are three review logins. Each is an ordinary student account on jeelive.ai, made through the app's own sign-up.
Their names start with "TEST", so they are never counted as students.

| Login | Use it for | What it cannot do |
|---|---|---|
| **A** "TEST Review Demo" | Both stores: the main sign-in for the whole review | Its PIN cannot be changed or reset, and it cannot be deleted, so it keeps working for every review |
| **B** "TEST Apple Delete" | Apple only: testing account deletion | Its PIN cannot be reset with Forgot PIN |
| **C** "TEST Google Delete" | Google only: testing account deletion | Its PIN cannot be reset with Forgot PIN |

What A already has: 3 finished chapter tests (one each in Physics, Chemistry and Maths) with Results, Analysis and
Misfire (wrong and skipped questions to practise again), 3 Rapid Fire rounds and a dream college (IIIT Allahabad).
B and C each have their name and 1 finished chapter test.

After a reviewer deletes B or C, that login cannot sign in again, like any student. To use it for the next review,
open the owner panel's deletion list and press **Cancel request** on it. Its website account is never deleted for this.

---

## 1. App Store Connect → App Review Information

- **Sign-in required:** Yes
- **User name:** `[A mobile number]`
- **Password:** `[A PIN]`
- **Notes** (paste this):

```
Sign in: on the first screen enter the mobile number above and the 4-digit PIN above, then tap Continue. There is no OTP or SMS code.

This main review account cannot have its PIN changed or reset and cannot be deleted, so it keeps working for every review. If you try, the app says: "This is the review demo account. Its PIN cannot be changed and it cannot be deleted. To test account deletion, use the second login in the review notes."

To test account deletion, please use this second account:
Mobile number: [B mobile number]
PIN: [B PIN]
Sign in with it, tap the Account button at the top of the Home screen, then Delete account. Enter the same mobile number and PIN, type DELETE and confirm. Game data is erased at once and the account is signed out; the website account is deleted by the JEELIVE team within 30 days. Account deletion also works without the app: https://jeelive-mobile.emergent.host/api/legal/delete-account

Privacy policy: https://jeelive-mobile.emergent.host/api/legal/privacy
Support: Abhishek@billpe.com
```

## 2. Google Play Console → App content → App access

- Choose **"All or some functionality is restricted"**, then **Add instructions**.
- **Name:** Review login
- **Username:** `[A mobile number]`
- **Password:** `[A PIN]`
- **Any other information** (paste this):

```
Sign in with the mobile number and the 4-digit PIN above, then tap Continue. There is no OTP or SMS code. This main review account cannot have its PIN changed or reset and cannot be deleted.

To test account deletion, use this second account: mobile number [C mobile number], PIN [C PIN]. Sign in, tap the Account button at the top of the Home screen, then Delete account; enter the same number and PIN, type DELETE and confirm. Deletion also works without the app: https://jeelive-mobile.emergent.host/api/legal/delete-account

Support: Abhishek@billpe.com
```

- Play Console's **Data safety → Data deletion** asks for a link: `https://jeelive-mobile.emergent.host/api/legal/delete-account`

---

### For the next agent
- The rules live on the app's server, keyed by website account id: `backend/review_accounts.json` and
  `backend/review_accounts.py`. Change PIN is refused in `jl_proxy.py`, Forgot PIN in `pin_reset.py` and Delete account in
  `account_deletion.py`. Tests: `backend/tests/test_review_accounts.py`.
- The preview server uses the rules at once. The published app uses them only after the owner presses **Publish**.
- Rapid Fire rounds and dream colleges are kept on the app's own server, and the published server has its own copy. After
  Publish, run `tests/review_accounts_seed.py rapid A` once with `SERVER=https://jeelive-mobile.emergent.host` so A has
  them there too (see `/app/memory/test_credentials.md`). Tests, results and Misfire are on jeelive.ai, so A already has them everywhere.
