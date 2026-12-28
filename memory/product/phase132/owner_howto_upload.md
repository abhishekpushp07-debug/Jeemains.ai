# Owner how-to: nayi official PDF kaise daalein (andaza ki jagah official)

Jab bhi kisi state ki **official 2025** list mile, jaise UP DGME, Gujarat ACPUGMEC, Karnataka KEA, Rajasthan Round 1–3 ya TN GQ Round 1, yeh karo.

## Step 1: File sahi hai ya nahi, check karo
- File **sarkari site** ki honi chahiye (gov.in / nic.in / state board). Coaching ya blog ki copy nahi chalegi.
- File me **2025** likha ho, round ka naam ho, aur college + category + rank (AIR ya state rank) ho.
- PDF ho to best hai. Screenshot nahi chalega.

## Step 2: Upload karo
- Chat me **Upload** button se PDF bhejo. Saath me likho:
  - State
  - Round
  - File kis page se mili (link)
- Agent file ka **SHA-256** nikaal ke Object Storage me rakhta hai (intake). Original kabhi badla nahi jaata.

## Step 3: Agent kya karega (aapko kuch nahi karna)
1. **Intake:** 2025 cycle, official title aur sarkari domain check karta hai. Fail hua to wajah batata hai.
2. **Parser:** PDF ke apne header se columns padhta hai (andaza se nahi).
3. **Full-row check:** do alag readers har row padhte hain. **0 mismatch** chahiye, warna file serve nahi hogi.
4. **20/20 spot check** aur independent test.
5. **Flip:** official ON. Jis cell ki official value aa gayi, wahan ka andaza **apne aap hat jaata hai**, kyunki official hamesha jeet-ta hai. Baaki andaza cells waise hi rehte hain.

## Step 4: Deploy
- Agent "deploy-ready <commit>" bole, tab **Deploy** dabao.
- `prod_checklist.md` ke steps chala ke dekho.

## Kya nahi karna
- Aggregator site (Shiksha, Careers360, Collegedunia wagairah) ki PDF upload mat karo. Woh official nahi gini jaati.
- Purane saal (2024) ya agle saal (2026) ki file mat bhejo.
- Andaza file me haath se number mat badlo. Nayi research ho to poori nayi file bhejo; agent dobara import karke fidelity check karega.
