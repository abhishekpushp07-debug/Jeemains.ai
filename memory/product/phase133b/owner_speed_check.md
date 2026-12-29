# Owner speed check (Phase 133b) - apne phone pe speed kaise dekhein

## 1. Pehle samjho: Expo Go asli app nahi hai
- Expo Go ek **dev build** hai. Usme saara code bina optimise kiye chalta hai, aur har screen dev-checks ke saath banti hai.
- Isliye Expo Go mein app hamesha slow lagegi (30/100 jaisa score normal hai). **Ye students wala app nahi hai.**
- Asli phone speed sirf **release APK / iOS build** se pata chalegi (jab Android build chalne lagega, P133b-native).
- Abhi ke liye asli number = **live web link** (Deploy ke baad) phone ke Chrome mein.

## 2. Deploy ke baad phone pe kaise naapein (Galaxy Fold + doosra Android)
1. Deploy karo (Publish button). Phir phone ke **Chrome** mein live link kholo.
2. **Pehli baar** khulega to thoda time lega (sab download hota hai). Ye "first visit" hai.
3. App band karo (tab close), 10 second ruko, **phir se kholo**. Ye "repeat visit" hai - ab app phone ke cache se khulni chahiye.
   - Agar screen pe upar ek line aaye **"Naya version aa gaya · Refresh"**, to tap karo. Ye tabhi aata hai jab naya deploy hua ho.
   - App khud se reload nahi karti (koi reload loop nahi).
4. 2-3 minute normal use karo: Subject, ek chapter, Formula/Stories, Quiz (Rapid Fire), Match, Rank / Meri chances, Colleges, Battles, Me, Settings.
5. Ab owner page kholo: live link ke aage **`/owner-speed`** likho (example: `https://<aapka-link>/owner-speed`).
6. Admin token daalo (OWNER_ADMIN_TOKEN, Deployment panel → Secrets mein hai) aur **Dekho** dabao.
   - Token galat ho to page kuch nahi dikhata ("Token sahi nahi hai").
7. Page pe dikhega:
   - **Web / Phone** ka Speed Score (median).
   - **Screen-wise table**: har screen ka open time, network wait, render time aur KB. Jo screen sabse upar hai wahi sabse slow hai.
   - Errors (7 din).
8. Ye readings production ke **asli students** ki bhi hongi (naam, phone, guest id kuch save nahi hota - sirf timing).

## 3. Ek hi look, sab phones pe (koi Settings toggle nahi)
- Aapke kehne pe: "Same look me simple kr do, animations hta do" - ab har phone pe **ek hi look** hai.
- Glass wahi dikhta hai (same rang, gradient, border, upar ki chamak, soft shadow) - bas **live blur** ki jagah static layers, jo GPU pe bhaari nahi.
- Ghoomne/chamakne/tairne wale saare decorative animations band (∞ bubble rotation, shimmer, droplets, pulse, entrance stagger). Har cheez apne **sabse sundar frame** pe ruki hai (jaise QUIZ orb ke chamakte bubbles).
- Kaam ke animations rahe, 150 ms ke andar: button dabana, Match drag/snap, RF sahi/galat flash, timer, sheets. Screen badalna = 150 ms fade.
- Before/after photos: `memory/product/phase133b/shots/index.md` (root ne dekh ke approve kiya).

## 4. Production mein ek check (edge cache)
- Server ab public data (catalog, chapters, cards, formulas, rank data, colleges) pe `Cache-Control: public, s-maxage=...` + `ETag` bhejta hai,
  taaki India ke paas wala CDN edge usse serve kar sake, aur phone dobara download na kare (304, 0 bytes).
- **Preview link pe ye edge cache kaam nahi karta**: preview ka Cloudflare har API answer ko `cf-cache-status: DYNAMIC` aur
  `cache-control: no-store` bana deta hai (humne check kiya). ETag phir bhi pahunchta hai.
- Deploy ke baad ek baar ye check karna (laptop terminal ya kisi "HTTP header checker" website se):
  `https://<aapka-link>/api/stories/rings?exam=JEE` ke headers mein dekho:
  - `cache-control` mein `public` aur `s-maxage` hai? 
  - `cf-cache-status` (ya `x-cache` / `age`) kya hai? `HIT` aaye to edge cache chal raha hai. `DYNAMIC` / `BYPASS` aaye to hosting edge API cache nahi karta - tab bhi phone ka apna cache aur service worker kaam karte hain.
  - Personal data (profile, coins) hamesha `private, no-store` rahega - ye sahi hai.

## 5. Kyun "Redis / Supabase" se speed nahi badhti
- Server pe kaam pehle se fast hai (p95 ~17 ms). Student ka time teen jagah jaata hai: phone se server ki doori (har call 0.6-1.5 s),
  phone ka CPU (bada JS + glass effects), aur cache ki kami. Redis/Supabase in teeno mein se kuch nahi badalte.
- Is phase ne yahi teen cheezein theek ki: service worker (app shell + JS + data phone pe), Home ka data ek hi call mein (3 ki jagah 1),
  phone pe screens ka cache (7 din tak turant dikhe, phir background mein fresh), idle mein agli screens ki background download
  (data-saver / offline mein nahi), aur ek simple static look (animations/blur band).
