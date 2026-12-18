# Witcircle app on NeetLive: go-live checklist (Phase 107 H · REQ-694)

| # | Step | Who | Where |
|---|---|---|---|
| 1 | **Staging address:** the preview `https://neet-live-ai--0nm0jzod.preview.emergentagent.com`. **Not an always-on server** (it can sleep or restart); use it for testing only | agent / app team | NEETLIVE_APP_API_V1.md |
| 2 | **Staging key:** the owner makes it on the PREVIEW (steps below) and sends it to the app team separately (not in chat or email with other text) | owner | preview › Super Admin › App connection |
| 3 | The app team tests with the 3 staging TEST accounts (new / partway / finished) | app team | test_credentials.md › Staging TEST accounts (run `scripts/neetlive/seed_staging107.py` first) |
| 4 | **Redeploy production** so that the App connection screen, X-JL-Surface and class_level reach it | owner | DEPLOY_GUIDE_OWNER.md › Redeploy addendum |
| 5 | **Live key:** the owner makes it on PRODUCTION (steps below) and sends it separately. A staging key never works on live (separate databases) | owner | https://neetlive.ai › Super Admin › App connection |
| 6 | **Live address:** `https://neetlive.ai` | app team | — |
| 7 | **WEBSITE_CEO_TOKEN** (an owner setting, at least 24 characters) if the app should read `/api/ceo/signups`; otherwise that door answers 503 | owner | deploy settings › Secrets › Live, then redeploy |
| 8 | **Uptime contact = the owner.** The app team writes to the owner when something is down; the owner asks the agent / Emergent Support | owner | — |

## Owner: app key kaise banana hai
1. Super Admin mein sign in karo, phir **App connection** kholo.
2. **"Naya app key banao"** dabao. Key **sirf ek baar** dikhegi: **Copy** dabao.
3. Key app team ko alag se bhejo (sirf key, aur kuch nahi; WhatsApp ya email mein doosri baaton ke saath mat bhejo). Phir "Ho gaya, chhupao" dabao.
4. Screen par baad mein sirf key ka fingerprint, kab bani aur aakhri baar kab use hui, yahi dikhta hai. Key khud dobara nahi dikhti. Kho jaaye to nayi banao.
5. Preview (staging) aur neetlive.ai (live) dono par alag-alag key banao. Ek ki key doosre par nahi chalti.

## Rotation (key badalna)
1. Nayi key banao (do keys ek saath chal sakti hain).
2. App team se nayi key lagwao.
3. Jab "Aakhri use" sirf nayi key par dikhe, tab purani key **Retire karo**.
- Aakhri chalti key retire nahi hoti. Teesri key tab tak nahi banti jab tak do chal rahi hain.

## Rate limits the app's server must respect
- Wrong PIN: 10 per number and 100 per student IP in 15 minutes.
- Sign-ups: 600 per student IP per 15 minutes.
- Test start: 10 a minute per student.
- Answer batches: 240 a minute per student.
- Report PDF: 5 a minute per student.
- On `429` wait `Retry-After`. On `503 capacity_busy` retry after 2 s.
- **Always send `X-JeeLive-Student-IP`**, otherwise every student shares the server's limit.
