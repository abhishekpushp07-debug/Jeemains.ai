# Phase 107 · Rollback runbook

1. **Something is broken after Publish?** First run `python3 scripts/p107_smoke_api.py https://<prod-host>` to see what fails.
2. **Code rollback:** in Emergent chat, use **Rollback** and choose the checkpoint before the release, then **Publish** again. (Never use git reset by hand.)
3. **Data rollback (preview DB):** the archive is at `/tmp/backups/<db>-<UTC>.archive.gz` (mongodump --gzip).
   - Drill (never touches live): `mongod --dbpath /tmp/drilldb --port 27019 --fork --logpath /tmp/drill.log`, then
     `mongorestore --uri mongodb://127.0.0.1:27019 --archive=<file> --gzip`, compare counts, then `mongod --dbpath /tmp/drilldb --shutdown`.
   - Real restore of a single collection: `mongorestore --uri "$MONGO_URL" --archive=<file> --gzip --nsInclude "<db>.<collection>" --drop`.
   - `/app` has only ~10 GB, so **never restore a full copy into the live mongod** (the disk fills up; seen in the P107 drill).
4. **Colleges photos back:** set `COLLEGE_PHOTOS = true` in `frontend/src/colleges/parts.tsx`, and the client asks for `v=1`. The server still serves v=1.
5. **Speed meter off:** remove `startPerfMeter()` from `_layout.tsx`. The beacon endpoint never errors, so it can stay.
6. After any rollback: `/api/health/deep` must give `ok: true`, and `/api/openapi.json` must give 200.

## Off-machine copy (Phase 109, REQ-10912)
- The latest backup is in **Emergent Object Storage** (private bucket; reads need the app's storage key, there is no public URL):
  `witcards/backups/<name>/part-0000 … part-NNNN` (24 MB each) + `manifest.json` (sha256 per part and for the whole file).
  The current copy is `test_database-20261226T1748`: 46 parts, 1,153,938,737 bytes.
- **Restore:** `cd /app/backend && python3 /app/scripts/p109_backup_offsite.py fetch <name> /tmp/restore.archive.gz` (it checks every sha256), then follow the drill above.
  To prove it without touching anything: `/app/scripts/p109_offsite_drill.sh <name>`. It uses a throwaway mongod on /tmp with a 0.25 GB cache, then shuts it down and deletes the file.
- **New copy:** `mongodump --uri "$MONGO_URL" --db "$DB_NAME" --archive=/tmp/backups/<db>-<UTC>.archive.gz --gzip`, then `python3 /app/scripts/p109_backup_offsite.py upload`.
- **Lessons (P107/P109):**
  - never restore into the live mongod, and never write bulk data onto /app (it has only about 1.8 GB free);
  - a second mongod with its default cache plus the live one ran the pod out of memory, so it restarted and **/tmp was wiped**. /tmp is scratch only, and the Object Storage copy is the one that survives;
  - after a pod restart, if the preview gives 502, check that `/tmp/.frontend_deps_ready` exists.
