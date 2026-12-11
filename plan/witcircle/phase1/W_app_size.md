# W. The app's size today (10 Dec 2026)

Makes the Android release JS bundle with `expo export` into /tmp (the project is not changed) and sums the bundle and
every file packed with it. The store's own download and installed sizes need a native build, which this machine cannot
make: the owner's next Android build shows them in Play Console (Phase 2 writes them down).

| Part | Size |
| --- | ---: |
| Code (Android JS bundle, bytecode off) | 5,806 KB |
| Files packed with it (141) | 6,164 KB |
| **Together** | **11,970 KB** |

Files by kind:

- `(none)`: 3,640 KB
- `.zip`: 2,524 KB

For comparison, 24 Nov 2026: code 5,058 KB, files 3,604 KB (memory/APP_WEIGHT_REPORT.md). Measured in 33 s.
