# Supply chain ki jaanch, 1 Dec 2026 (raat) · website → app ka server → phone → wapas website

Plan: `/app/plan/plan.md`. Sirf TEST accounts (…4281 likhne ke liye, …4282 Misfire ke liye). Owner ka number nahi chhua. Live jeelive.ai, app ka preview server (`/api/jl` proxy) — wahi rasta jo phone leta hai. Kuch delete nahi, koi deploy nahi.
Saboot: `tests/supply_chain_probe.py`, `tests/supply_chain_attempt.py` (API, phone ke hi door), testing agent iteration 183 (phone ka UI, 390×844), `test_reports/iteration_183.json`.

## Ek nazar mein

| Hissa | Live par aaj kya hai | Kadiyan | Haal |
| --- | --- | --- | --- |
| AITS | 50 din, 9 Dec – 27 Jan; **kisi din ka paper abhi laga nahi** (`ready: false`, `set_id: null` sab 50) | list ✓, "Starts 9 Dec" ✓, streak/history khaali (sahi), "Aage ke AITS" bina pass 404 ✓ | 🔴 owner / website: 9 Dec se pehle papers lagne chahiye |
| Matched | 0 shifts, 0 mocks | khaali haalat: Home par All India card (sahi) | 🟢 pehli JEE Main shift par (Phase 3) |
| Misfire | …4282: 64 open, 6 fixed, 6 mocks | list ✓, mock maangna ✓ (same key = same mock), paper ✓, jawab (0, −1) ✓, result ✓, list ka badlaav result se mel ✓ | ✓ |
| Wing Fire | Mock 1–5 Live, 6–24 nahi; Weightage switch **On** | poori kadi ✓ (neeche) | ✓ (Mock 6–24 owner ka kaam) |
| Bloodline | 24 mocks ki list, **0 Live**; Weightage Off | list ✓ (6 phase, 1–24 kram, sab "Coming soon") | 🟠 owner: bank Live karna baaki |

## Wing Fire Mock 1, poori kadi (TEST …4281)

1. **Website bhejti hai:**
   - Paper page: 75 sawaal, mcq 60 + integer 15, har subject 25, 180 min, +4/−1/0, max 300, `test_kind: score200`.
   - Yahi Mock 2–5 ke liye bhi sach hai.
2. **App ka server:** attempt mein 75 sawaal, har subject mein theek 20 MCQ + 5 numerical, kram Physics → Chemistry → Mathematics. Sab 75 source-picture sawaal hain, kuch kata ya ruka nahi.
3. **Phone dikhata hai:**
   - Sawaal ki picture aur A–D option cards load hote hain (9 sawaal jaanche).
   - Zoom chalta hai.
   - Timer website ke deadline se (2:55:56 jab deadline − ab utna tha).
4. **Jawab wapas jaate hain:**
   - API se bheje: A, B (+ review mark), −3, 0, "−2" (Unicode minus). Phone ne yahi dikhaye.
   - Phone se bheje: C, −15, 0. Website par shabd-ba-shabd pahunche.
   - Chhod kar lautne par wahi attempt mila, saare 8 jawab ke saath.
5. **Website jaanch kar lautati hai:**
   - Phone par −8 / 300 (0 sahi, 8 galat, 67 chhode). Website par bhi yahi.
   - Website ki apni key se +4/−1/0 dobara ginne par bhi −8 aaya.
   - Solution (pictures ke saath) aur subject/chapter analysis khule.
   - Track par Mock 1 = Result −8/300.
6. **Dream meter:** nahi gina (0/5), server par koi Dream record nahi.
7. **Weightage Precised Mock** (switch On mila, ek maanga):
   - Mila "Wing Fire · Weightage Precised Mock #1 · Mock 02 recipe": 75 sawaal, har subject 20 MCQ + 5 numerical, 180 min.
   - Wahi key dobara bheji to wahi paper mila.
   - Website ki list mein aa gaya. Shuru nahi kiya.

## Problem list

| # | Hissa | Kya | Student ko kya dikhega | Kiski | Gambhirta |
| --- | --- | --- | --- | --- | --- |
| 1 | AITS | 50 mein se kisi din ka paper live par laga nahi | 9 Dec ko "Start" nahi khulega agar tab tak na lage | owner / website | 🔴 9 Dec se pehle |
| 2 | Bloodline | 0 / 24 mock Live | sab "Coming soon" | owner (upload → gallery → Live) | 🟠 |
| 3 | Wing Fire | Mock 6–24 Live nahi | "Coming soon" | owner (WF-06-23 wala Mock 06 gallery bhi) | 🟢 |
| 4 | Wing Fire | Weightage switch On hai | "Create WingFire mock" box dikhta hai | owner tay kare: jaan-boojh kar On hai? | 🟢 poochhna |
| 5 | Paper page (saanjha screen) | Paper seedha link / reload / notification se khula ho to "Leave (keep attempt)" aur Back kuch nahi karte (`app/attempt/[id].tsx` 84, 162) | student paper par hi atka rehta hai, attempt safe hai | app ka phone | 🟠 saanjha screen: owner ki haan ke baad |
| 6 | Paper page | Option pictures apne asli size ke aadhe par dikhte hain | chhote jawab theek, lambe expression chhote | app ka phone (design) | 🟢 |
| 7 | Score 200 track | BEST mein minus score bhi "−8/300" dikhta hai | sahi hai, bas ajeeb lag sakta hai | design | 🟢 |

**Is baar nahi jaancha:**
- khatam paper ki offline copy
- asli phone (Android build)
- High Chance (plan ke hisaab se sabse aakhir mein, owner se poochh kar)

**Test accounts par kya likha gaya:**
- **…4281:** Wing Fire Mock 1 attempt `647bc043-…` (8 jawab, submit) aur ek Weightage Precised Mock `s200w-wf-2bab965243e44a66` (bana, shuru nahi).
- **…4282:** Misfire Mock #6 `66a8d9b6-…` (2 Chemistry numerical, dono galat, submit; Misfire 64 / 6 waisa hi).
