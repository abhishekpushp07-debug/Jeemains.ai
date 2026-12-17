# Phase 106 · Production owner sign-in follows the saved owner email + password

Phase version: phase-106
Context: on 17 Dec 2026 the owner saved new Live values for `ADMIN_EMAIL` / `ADMIN_PASSWORD` in the secure Secrets card. Earlier, PENDING_OWNER P8 recorded that the live slots still held values copied from JeeLive. Today `auth.seed_owner()` only creates the owner account when that email does not exist yet. So:
- a new password for the same email never takes effect;
- a new email creates a second owner account while the old one, with the old password, keeps working.

Production (https://neetlive.ai) gets this fix only after the owner redeploys. Product definition: `../overview.md`.

## Overall goal
After a redeploy, the only owner who can sign in with a password on NeetLive is the one in `ADMIN_EMAIL` / `ADMIN_PASSWORD`, and the old owner sign-in stops working. No data, content, results or student accounts are lost, and JeeLive is unchanged.

## Functional requirements
- REQ-666 [event] When the backend starts on NeetLive and no user has `ADMIN_EMAIL`, the system shall create the owner account exactly as today.
- REQ-667 [event] When the backend starts on NeetLive and the `ADMIN_EMAIL` owner exists but its password hash does not verify `ADMIN_PASSWORD`, the system shall replace the hash and end every session of that owner.
- REQ-668 [event] When the backend starts on NeetLive and the `ADMIN_EMAIL` owner's password already matches, the system shall change nothing and end no session.
- REQ-669 [event] When the backend starts on NeetLive, the system shall turn off password sign-in for any other `role: owner` staff-password account, ending its sessions and recording why. The account and everything it created stay, and no other role or student account is touched.
- REQ-670 [unwanted] If a turned-off owner account tries to sign in, then the system shall refuse it with the same calm wrong-login answer as today, without revealing that the account exists.
- REQ-671 [event] When an owner account that was turned off becomes `ADMIN_EMAIL` again, the system shall turn it back on with the env password.
- REQ-672 [unwanted] If the `ADMIN_EMAIL` owner exists with a role other than owner, then the system shall not change its role or password, and shall log one plain warning without the email or password.
- REQ-673 [always] No password, hash or full email shall appear in any log line.
- REQ-674 [always] Owner sessions shall end within the session-cache window (≤ 20 s) on every worker.
- REQ-675 [always] On JeeLive (profile flag off), owner seeding shall behave exactly as before.
- REQ-676 [always] On the preview, `preview-owner@neetlive.ai` with its current password shall still sign in, and every suite that uses other TEST owner accounts on disposable DBs shall stay green. Such suites may be adjusted only by setting `ADMIN_EMAIL` inside their own isolated process.

## Quality requirements
```
Q-95 Tag: Security.OwnerLogin
     Scale: password sign-ins accepted on NeetLive for any owner account other than ADMIN_EMAIL, or with any password other than ADMIN_PASSWORD, after a restart
     Meter: new suite owner_sync_iso106 on disposable DBs
     Must: 0
     Plan: 0
Q-96 Tag: Safety.NoDataLoss
     Scale: documents removed or changed outside the owner rows/sessions by the sync
     Meter: before/after collection counts + hashes in owner_sync_iso106
     Must: 0
     Plan: 0
Q-97 Tag: Regression.Unchanged
     Scale: failing guards / e1_tests / smoke104 / JeeLive suites
     Meter: full regression
     Must: 0
     Plan: 0
```
