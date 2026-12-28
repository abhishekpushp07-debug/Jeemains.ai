# Rollback note (P132 rank release)

Previous release before the P130–P131 rank work: `b4452a85 MP Mop-up: the 129 two-row seat groups shown as printed (never combined), fit band = larger closing; served full-row check 0` (MP Mop-up two-value fix; P129 states ON).

## Fastest rollback (no code change): switch the flags OFF
- `data/rank/neet_state/release_p131.json`: remove it (or set "on": false). "Meri chances" disappears and the State quota card loses its button.
- `data/rank/neet_state/release_p130c.json`: remove it. Names-only college pages and the row links switch off.
- `data/rank/neet_state/release_p130.json`: remove it. Delhi, Rajasthan, andaza, rank-type engine and marks table switch off. The P129 picture comes back
  byte for byte (tests/test_phase130.py::test_official_snapshot_diff_zero).
Then Deploy again.

## Full rollback
Use the platform **Rollback** to the checkpoint of commit `b4452a85`. Do not use git reset.

## Data copy
Backup in Object Storage: `research-cache/backups/rank_p132/20261228T085447Z.tar.gz` (sha256 12a5b950c9c4290a…, 420,463 bytes, read back and verified: True).
It holds every file in `data/rank/neet_state/` as released. Their checksums are in `release_manifest_p132.json`.
