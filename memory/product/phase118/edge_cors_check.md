# REQ-11809 · Edge CORS check after every Deploy (owner or root, 2 minutes)

Why: in the preview, the hosting edge adds its own `Access-Control-Allow-Origin: *` on top of the app's answer.
The app itself only allows its own site in production (P117). This check shows which one wins on the live domain.

Replace `LIVE` with the live address shown in the Deploy panel (for example `https://witcards.emergent.host`).

## Check 1: a stranger site must NOT be allowed
```
curl -s -D - -o /dev/null -H "Origin: https://evil.example" "LIVE/api/health"
curl -s -D - -o /dev/null -X OPTIONS -H "Origin: https://evil.example" -H "Access-Control-Request-Method: POST" "LIVE/api/account/signin"
```
PASS: neither answer has an `access-control-allow-origin` line, OR the line names the app's own site (not `*`, not `https://evil.example`).
FAIL: `access-control-allow-origin: *` or `access-control-allow-origin: https://evil.example`.

## Check 2: the app's own site must still work
```
curl -s -D - -o /dev/null -H "Origin: LIVE" "LIVE/api/health"
```
PASS: status 200 (with or without an allow-origin line naming LIVE).

## Check 3: security headers came through the edge
```
curl -s -D - -o /dev/null "LIVE/api/health" | grep -i -E "strict-transport|x-content-type|content-security|referrer-policy"
```
PASS: all four lines are present.

## Check 4: formula and art files keep their one-year cache through the edge (P119)
```
curl -s -D - -o /dev/null "LIVE/api/stories/svg/9a3ecaa62d037b321e9ccdbf.svg" | grep -i cache-control
```
PASS: `cache-control: public, max-age=31536000, immutable` (the app sends this). In the preview the edge rewrites it to
`no-store`; if the live edge does the same, phones re-download every formula on every open. That is not broken, only slower:
ask support@emergent.sh to pass the app's Cache-Control through for `/api/stories/svg/*` and `/api/art/v1/*`.

## If Check 1 fails
The edge is overriding the app. The app's own rule is correct (tests in `tests/test_phase117_security.py`), so this is a hosting
setting: write to support@emergent.sh with the Check 1 output and ask them to stop adding `Access-Control-Allow-Origin: *` for
`/api/*` on this app. Until fixed, the risk is limited: every write needs the student's session token in a header (not a cookie),
so a stranger site still cannot act as a signed-in student; it could only read public data, which is public anyway.

Hinglish short version: Deploy ke baad Check 1 chalao. Agar `*` ya `evil.example` dikhe to support@emergent.sh ko output bhejo.
