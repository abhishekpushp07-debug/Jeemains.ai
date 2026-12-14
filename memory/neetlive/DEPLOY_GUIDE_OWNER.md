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
