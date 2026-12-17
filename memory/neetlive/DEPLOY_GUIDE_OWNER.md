# NeetLive deploy guide for the owner (Hinglish, simple steps) · Phase 103e M, 14 Dec 2026

Ye guide aapke liye hai: app ko GitHub par save karna, phir Deploy dabana, phir 3 chhoti jaanch. Kuch bhi delete ya change nahi karna hai.

**Do shabd pehle samajh lijiye:**
- **GitHub:** ek online tijori jahan app ka code save hota hai. Wahan se app kabhi bhi wapas laaya ja sakta hai.
- **Deploy:** app ko asli internet address par chalu karna, jahan students khol sakein.

## Step 1 · GitHub par save karein
1. Emergent mein apna NeetLive project kholiye.
2. Upar **"Save to GitHub"** button dabaiye.
3. Repository **`neetlive`** chuniye (wahi jo pehle use ki thi), aur branch **main** rehne dijiye.
4. **Save** dabaiye. "Saved" likha aaye, to step 1 poora.

## Step 2 · Deploy karein
1. Usi project mein **"Deploy"** button dabaiye.
2. Agar pehle deploy kiya tha, to **"Redeploy"** / "Deploy again" dabaiye.
3. 10–15 minute rukiye. "Live" ya "Deployed" likha aaye, tab aage badhiye.
4. Deploy ke baad jo address dikhe (jaise `https://....emergent.host`), use note kar lijiye. Domain jud jaane ke baad yahi app **neetlive.ai** par khulega.

## Step 3 · Pehli jaanch (sirf dekhna hai, kuch badalna nahi)
1. **Health:** browser mein `<aapka address>/api/health` kholiye. Ek chhoti line dikhni chahiye jisme **"ok"** ho. Iska matlab server chal raha hai.
2. **Sign-in page:** `<aapka address>/login` kholiye. Mobile number aur PIN wala page aana chahiye. Koi number mat daaliye; sirf dekhiye ki page khul gaya.
3. **Super Admin sign-in:** `<aapka address>/owner-login` kholiye. Apna production owner email aur password daaliye (ye preview wala password nahi hai). **Super Admin** khul jaaye, to jaanch poori.

Teeno theek hain? Deploy safal hai.

## Agar kuch theek na lage
- **Health mein "ok" nahi aaya:** 5 minute rukiye aur page dobara kholiye. Phir bhi na aaye, to Emergent Support ko likhiye: "NeetLive deploy ke baad /api/health nahi khul raha."
- **Sign-in page khaali hai:** page ek baar dobara kholiye (refresh). Phir bhi khaali ho, to Support ko address ke saath bataiye.
- **Owner sign-in nahi hua:** dekhiye ki production ka owner email / password wahi hai jo aapne Deploy ki settings mein rakha tha. 10 galat koshishon ke baad 15 minute ki rok lagti hai, isliye dhyaan se daaliye.

## Domain (neetlive.ai) — jab aap taiyaar hon
Ye alag kaam hai. Steps G10_OWNER_SUMMARY.md mein hain: Emergent Deploy → Domain mein neetlive.ai jodiye, phir domain wali company ki settings mein Emergent ke bataaye records daaliye. Domain judne ke baad Deploy settings mein `FRONTEND_URL` ko `https://neetlive.ai` kijiye aur ek baar phir Deploy dabaiye.

**Yaad rakhiye:** TEST wala data (TEST naam wale papers aur students) preview ke liye hai. Production par wo nahi banta, kyunki app start hote waqt koi TEST data nahi banata (Phase 103e mein jaancha gaya).

## Redeploy addendum (Phase 104, 14 Dec 2026): naya kaam production par laana
Production abhi Phase 103e wala code chala raha hai. Phases 105 (Wit Card), 102 (content check + handbook) aur 103b (quality sweep, Hinglish 404) sirf preview par hain. Inhe production par laane ke liye:
1. **Save:** Emergent mein "Save to GitHub" dabao (Step 1 jaisa hi).
2. **Redeploy:** "Deploy" → wahi app → "Redeploy" dabao. 5–10 minute lagte hain. Isse purana data nahi badalta, students ke answers aur results waise hi rehte hain.
3. **Jaanch:** agent ko likho: *"prod_check104 chalao"*. Yeh sirf dekhta hai (sirf GET, koi sign-in nahi, kuch nahi badalta). Sab theek hai to 15 mein se 15 "ok" aayenge. Isse pata chalta hai ki production naya code chala raha hai.
4. Agar koi line "redeploy needed" bole, to Step 2 dobara karo. Agar "Emergent Support" bole, to support ko wahi line bhejo. Agar "owner setting" bole, to woh switch aapke haath mein hai, jaldi nahi hai.

## Owner production checklist (Phase 104 J–O): tick karte jao
- [ ] **1 · Pehla owner sign-in:** https://neetlive.ai/super-admin par apne production email + password se sign in karo (deploy settings ka ADMIN_EMAIL / ADMIN_PASSWORD; preview wala password production par nahi chalta). "Ab kya karna hai" list dikhni chahiye.
- [ ] **2 · Pehla asli paper:** Handbook 01 dekho (Super Admin › Handbook). PDF upload karo, held questions theek karo, phir **Content check**: 180 sawaal, 45-45-45-45, chaaron options, poori answer key, +4 / −1, total 720. Sab green ho tabhi Live karo.
- [ ] **3 · Pehla student test:** ghar ka koi member ya ek asli student phone + PIN se sign up kare, paper de, submit kare. Result /720 aur leaderboard dikhna chahiye. Super Admin › Students mein uska number sirf aakhri 4 digit ke saath dikhega.
- [ ] **4 · Live-day room:** jis din paper live ho, Super Admin › Live day kholo. Kitne bachche paper de rahe hain, saves, submits, sab yahan dikhta hai. Koi dikkat ho to Handbook 03 ka runbook dekho.
- [ ] **5 · Search Console + sitemap:** Google Search Console mein neetlive.ai add karo (DNS TXT se verify), phir `https://neetlive.ai/sitemap.xml` submit karo.
- [ ] **6 · IndexNow key (optional):** apni key chahiye to deploy settings mein INDEXNOW_KEY daalo aur redeploy karo. Nahi daaloge to bhi site chalti rahegi.
- [ ] **7 · Connect day (sirf jab keys aayein):** Witcircle se WITCIRCLE_FEED_KEY + WITCIRCLE_SERVER_URL, Wit Card se WITCARD_FEED_KEY (Witcircle wali key se alag). Deploy settings mein daalo, redeploy karo, phir Super Admin › Witcircle mein switch On karo (Handbook 06). Tab tak feed "503 off" deta hai, aur yahi sahi hai.

**Phase 106:** redeploy ke baad owner sign-in sirf Secrets › Live wale ADMIN_EMAIL + ADMIN_PASSWORD se hota hai. Purana owner login band ho jaata hai, lekin uska account aur saara data rehta hai.
