# Phase 114 · Files on Supabase first, Emergent as the safety net

Phase version: phase-114 (owner, 20 Dec 2026). Context: product/overview.md. The two-store design is in `backend/tejas_storage.py`, the start check in `tejas/required_config.py`.

## Goal
Every new file and photo goes to Supabase Storage first. NeetLive's own buckets are Live `neetlive` and Test `neetlive-test`, in the owner's new Supabase project (ref okhqdqhoxriyfmpdimhn). If Supabase is missing, empty or fails, the file goes to the old Emergent store (`STORAGE_ROOT=neetlive`), so the live site never stops. The service-role key stays on the server only.

Owner words: "File storage ko Supabase Storage se jodo … upload/read/delete … Service role key sirf backend me rahe … Bucket agar nahi bana to create kar lo … Fallback: agar Supabase env keys missing/empty hain ya upload fail ho jaye, to purana local path (STORAGE_ROOT=neetlive) hi use ho, taaki live site …" (the message was cut off there). "Make sure fir phle supabase use ho." Do not redeploy yet.

## Functional requirements
- REQ-775 [always] The backend shall read the Supabase key from `SUPABASE_SERVICE_ROLE_KEY`. If that is empty, it shall read `SUPABASE_SECRET_KEY`.
- REQ-776 [always] The Supabase key shall never reach the browser bundle, any API response, logs or git.
- REQ-777 [always] The bucket shall be `SUPABASE_BUCKET`. The owner's values are Live `neetlive` and Test `neetlive-test`.
- REQ-778 [event] When the bucket does not exist, the system shall create it as a private bucket.
- REQ-779 [state] While Supabase is set up and answering, every new file shall be saved to Supabase. Its reference is `sb://<bucket>/…`.
- REQ-780 [unwanted] If a Supabase upload fails, then the file shall be saved to the Emergent store under `STORAGE_ROOT`. The owner's Storage card counts it as "Emergent par gaya (Supabase fail)", and the work goes on without waiting. (interpreted: replaces the old "wait for Supabase" rule, on NeetLive only)
- REQ-781 [unwanted] If `SUPABASE_URL`, the key or `SUPABASE_BUCKET` is missing or empty, then the system shall start normally with Emergent storage. The Storage card shows "Supabase adhoora: <which setting>". (interpreted: the start must never be refused)
- REQ-782 [unwanted] If `SUPABASE_BUCKET` names a JeeLive bucket, then the system shall not write to it. It shall start with Emergent storage and show a warning on the Storage card. (interpreted: keeps the never-touch-JeeLive rule without stopping the site)
- REQ-783 [always] Every file shall be read from the store its reference names: `sb://` from Supabase, a plain path from Emergent. Files saved before this phase keep opening.
- REQ-784 [event] When the owner deletes content, the system shall delete its Supabase files. Emergent files stay recorded as before, because Emergent has no delete API.
- REQ-785 [always] Under the JeeLive profile, storage behaviour (the wait rule and the start check) shall stay unchanged.
- REQ-786 [always] The Super Admin Storage pill shall say "Storage: Supabase" while Supabase is in use. It shows the bucket name and the counts of files saved to Supabase and to Emergent (with the fallback count).

## Quality requirements
```
Q-128 Tag: Reliability.NoLostFile
      Scale: uploads lost or erroring for the user while Supabase is down, slow, refusing, or unset
      Meter: isolated suite with a stand-in Supabase (down / 500 / hang / 401 / missing env), 50 uploads per case
      Must: 0
      Plan: 0
Q-129 Tag: Exposure.ServiceKey
      Scale: occurrences of the service-role key value in the built frontend, API answers, logs, memory files
      Meter: bundle scan + response scan + log grep
      Must: 0
      Plan: 0
Q-130 Tag: Availability.Start
      Scale: backend starts refused because of any Supabase setting (missing, empty, wrong, JeeLive bucket)
      Meter: real uvicorn start under each case (site_flags_real style)
      Must: 0
      Plan: 0
Q-131 Tag: Correctness.ReadOld
      Scale: files saved before this phase (Emergent refs) failing to open after the switch
      Meter: preview read of existing TEST files + isolated suite
      Must: 0
      Plan: 0
Q-132 Tag: Regression.JeeLive
      Scale: JeeLive storage behaviour changed
      Meter: existing storage suites under the JeeLive profile
      Must: 0
      Plan: 0
```

## Owner's remaining points (20 Dec 2026)
3. Test on the preview only: a test file uploads, lands in the Supabase bucket and reads back; old files open; all tests pass.
4. No redeploy until the owner says so.
5. Never hardcode the bucket name. Read it from `SUPABASE_BUCKET` (Live and Test have different saved values). If it is empty, use local (Emergent) storage.
- REQ-787 [unwanted] If `SUPABASE_BUCKET` is empty, then the system shall use Emergent storage. The derived `jeelive-<host>` default name shall not be used on NeetLive.
- Report to the owner: the files changed, the test results, and whether `SUPABASE_SECRET_KEY` (or the service-role key) is read anywhere outside the backend. If any frontend or browser code reads it, say exactly where, because the owner will then swap it for the anon key.
