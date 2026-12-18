# Phase 109 resume note (the app team's answers applied)

**State:** built and regression-green; ready for the independent check. **Not closed.** No commit, push, deploy or production traffic.

- **Packages (private, git-ignored, on disk):**
  - v2 (current): `memory/neetlive/incoming/NEETLIVE_Data_Handover_v2.zip` and `memory/neetlive/incoming/pkg_v2/NEETLIVE_Data_Handover/` (incl. APP_TEAM_REPLY_P108.md);
  - v1 (provenance only): `memory/neetlive/incoming/pkg_20261218/`;
  - details in PACKAGE_20261218.md;
  - no card / quiz feature: "Quiz hi Rapid Fire hai", and Phase 110 is parked.
- **Rank:**
  - `tejas/rank_neet.py` (no key needed; x/neet 4xx → 423);
  - UI `frontend/src/components/rank/RealNeetRank.js`, which uses `XPanel items`;
  - `WITCIRCLE_APP_API` is UNSET on the preview and production (the owner skipped the Secrets card). Never write it into .env.
- **Real-server proof:** `python tests/rank_real_iso109.py`. It sets the testing address in-process only, makes 9 paced calls and writes `memory/neetlive/RANK_REAL_P109.json`. Not in REGRESSION_SET.
- **Crosswalk:** `scripts/neetlive/build_crosswalk108.py` regenerates `chapter_crosswalk_v1.json` (version 1.1, the 11 Experimental Skills rules).
- **App-team files:**
  - edit `memory/neetlive/APP_TEAM_HANDOVER.md` or the contract text in `scripts/neetlive/app_contract107.py`, then run that script;
  - it refreshes `backend/assets/app_team/` (the owner downloads at Super Admin › App connection).
- **Open with the app team (6):** P107 Q2 / Q3 / Q4, P108 Q1 / Q3, P109 Q1 (NEET Rapid Fire arena URL + Play Store link + one sign-in).
