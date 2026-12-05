# JEELIVE.AI Speed aur 1 Lakh Users Plan

JEELIVE.AI ko bina koi feature, look ya URL badle kam se kam 5 guna tez khulne wala platform banana.
Saath mein ye saabit karna ki ye 1 lakh students ek saath bina atke sambhal sakta hai.

## Kiske liye
- **Students:** sasta Android phone aur 4G par bhi paper, result aur solution turant khulein. Exam ke din bheed mein bhi koi screen atke nahi.
- **Owner:** Super Admin ke desk tez chalein. Koi bhi badlav (paper, guide, switch) kuch hi second mein sab students tak pahunche. Har baat ka naapa hua saboot mile, andaza nahi.

## Mukhya kaam aur anubhav
1. **Pehle naap, phir sudhaar**
   - Aaj ki speed ka report card. Ye naapa jaayega:
     - Pehli baar khulna aur dobara khulna
     - Page badalna
     - Paper khulna
     - Submit se result tak
     - Server ke sabse zyada chalne wale 20 jawab
   - Mobile (4G) aur desktop dono par. Har sudhaar isi report card se tula jaayega.
2. **App files halki aur pehle se taiyaar (pre-loading)**
   - Pehli screen ke liye sirf zaroori code aayega.
   - Agli sambhavit screen ka code pehle hi chupchap aa jaayega, jaise hub se paper.
   - Font aur icon halke honge.
   - Screen bina jhatke (layout jump) ke aayegi.
3. **Server ke jawab tez**
   - Sabse zyada maange jaane wale jawab (exam list, published paper, guides, leaderboard) ek baar bankar yaad rakhe jaayenge, teen parat mein:
     - Server ki memory
     - Sab servers ke beech shared Redis
     - Public pages ke liye Cloudflare edge
   - Har student ka niji data kabhi shared cache mein nahi jaayega.
4. **Database ke best practices**
   - Har dheemi query ki jaanch.
   - Sahi index lagenge.
   - Sirf zaroori fields padhe jaayenge.
   - Badi lists tukdon mein aayengi.
   - Ek hi kaam ke liye baar-baar database ke chakkar band honge.
5. **Shared Redis (aapka apna account)**
   - Redis sirf raftaar ki parat hai. Asli data hamesha MongoDB mein rahega.
   - Redis band ho ya dheema ho, to app seedha database se chalti rahegi.
   - Owner ka badlav aate hi purani yaad turant mit jaayegi.
6. **Code optimisation**
   - Bina wajah ke dobara render band.
   - Bhari lists halki hongi.
   - Ek jaisi maang ek hi baar jaayegi.
   - Bada JSON chhota hoga.
7. **Canonical forms**
   - Har page ka ek hi pakka pata (canonical) rahega, aur sitemap usi se mel khayega.
   - Har server jawab ka ek hi tay roop rahega.
   - Ye jaancha jaayega, badla nahi jaayega jahan pehle se sahi hai.
8. **Regression suraksha**
   - Har pocket ke baad purane saare test chalenge: login, paper, scoring, result, Matched, High chance, Guides, SEO, Android contract.
   - Pocket tabhi poora maana jaayega jab kuch na tootey aur speed badhe.
9. **Load test aur 1 lakh ka saboot**
   - Alag copy par likhne wale kaamon ka bhaari test hoga: login, paper shuru, jawab save, submit.
   - Raat mein live site par chhota test hoga, sirf padhne wale public pages aur jawab, aur koi data nahi banega.
   - Inse naapa jaayega ki ek server kitne students sambhalta hai. Usse 1 lakh ke liye zaroori server aur database ka saaf hisaab niklega.

## User flow
- **Student:** site kholta hai → pehli screen turant → JEE Main hub → paper ek tap mein khulta hai → jawab bina rukawat save → submit → result aur solution turant.
- **Owner:** Super Admin mein paper, guide ya switch badalta hai → kuch second mein har student ko naya dikhta hai → speed report card mein pehle aur baad ka farq dekhta hai.

## UI/UX feel
- Look bilkul wahi rahega: rang, layout, text, button, sab.
- Farq sirf mehsoos hoga:
  - Screen turant aayegi.
  - Skeleton palak jhapakte badlega.
  - Page badalna aur paper khulna "turant" lagega.
  - Purane phone par bhi scroll makkhan jaisa.

## Implementation phases
**Phase 1 (abhi banega): naap aur sabse bade sudhaar, sab preview par**
- Baseline report card.
- App files halki aur pre-loading.
- Server ke top jawab memory + Redis + edge cache ke saath. Redis band hone par bhi sab chalega.
- Database index aur query sudhaar.
- Code optimisation.
- Canonical jaanch.
- Har pocket ke baad poora regression aur speed ka naya naap.

**Phase 2: bheed mein saboot**
- Alag copy par bada load test (likhne wale kaam bhi), phir raat ka chhota live test (sirf padhna).
- Dheemi jagahon ki dobara tuning.
- Dobara khulne par app files phone mein yaad rakhne wala sudhaar, jo naye version par apne aap update ho.
- 1 lakh ke liye server aur database ka capacity report.

**Phase 3: ek baar live**
- Aapki ek "haan" ke baad sab ek saath production par.
- Live par phir se speed ka naap, SEO ki jaanch (canonical, noindex, sitemap, Google verification) aur sab flows ki jaanch.
- Pichhle version par waapas jaane ka rasta taiyaar.

## Assumptions (bina pooche liye gaye faisle)
- **5 guna ka matlab:** aaj ke naape gaye samay ka paanchwa hissa. Ye sasta Android + 4G aur desktop, dono par naapa jaayega. Jo screen pehle se lagbhag turant hai (jaise SEO pages), wahan 5 guna sambhav na ho to asli number saaf bataya jaayega.
- **1 lakh ka saboot:** naapi gayi per-server capacity aur cache se bache kaam ka hisaab. Asli 1 lakh ke liye kitne server aur kaunsa database tier chahiye, ye report mein likha jaayega. Wo hosting ki taraf se set hota hai, code se nahi.
- **Redis ka account:** Upstash, aapka apna account, jo aap baad mein doge. Fixed plan (lagbhag $10 mahina se shuru), taaki bheed mein bill achanak na badhe. Per-command billing nahi.
  - Region wahi jahan app ke server hain.
  - Redis ka pata aur token surakshit card se maange jaayenge, chat mein kabhi nahi.
- **Redis ki 100% taiyaari, account aane se pehle:**
  - Redis wala poora hissa Phase 1 mein banega aur jaancha jaayega. Jaanch ek nakli (stand-in) Redis se hogi, kyunki preview ke andar asli Redis server nahi chalaya ja sakta.
  - Ye haalatein bhi jaanchi jaayengi: Redis band, dheema, galat token, aur seema poori.
  - Tab tak Redis apne aap band rahega aur app memory cache se chalegi.
  - Token aate hi bina code badle chalu hoga, aur ek chhoti asli jaanch hogi: jud gaya, sab servers ek hi yaad baant rahe hain, owner ka badlav sab jagah mit raha hai.
  - Agar token aakhri live se pehle na mile, to live bhi Redis ke bina hi jaayega. Baad mein Redis chalu karne ke liye bas secret jod kar ek baar re-publish karna hoga, code nahi badlega.
- **Redis kam bulaya jaayega:** har request par nahi. Pehle server memory, phir Redis. Isse 1 lakh users par bhi Redis ki seema (10,000 command/second) aur kharch dono kabu mein rahenge. Rate-limit jaisi har-request cheezein Redis par nahi jaayengi.
- **Taazgi:** owner ka badlav sab jagah 10 second ke andar. Leaderboard 15 second tak purana ho sakta hai. Student ka apna data hamesha taaza.
- **Raat ka live test:**
  - Samay 2 se 4 baje ke beech (IST), lagbhag 15 minute, zyada se zyada lagbhag 2,000 ek saath nakli visitor.
  - Sirf public pages aur padhne wale jawab.
  - Error 1% se upar jaaye ya jawab 2 second se dheema ho, to test turant ruk jaayega.
  - Koi account, paper ya result nahi banega, isliye kuch delete karne ki zaroorat nahi padegi. Phir bhi koi TEST nishaan mile to wo hata diya jaayega.
- **Likhne wale bhaari test** (login, submit) sirf alag copy par honge, asli students ke data par kabhi nahi.
- **Kya nahi badlega:** koi feature, look, URL, scoring, login, mock flow, Matched, High chance, Guides ya Android ka contract. SEO ki maujooda cheezein nahi chhuengi: canonical, noindex pages, `robots.txt`, sitemaps, Google verification tag.
- **Paid AI** (Yaad/Abhyaas) kisi bhi test mein nahi chalega.
- **Live kab:** sab kaam preview par. Production par sirf aapki aakhri haan ke baad, ek baar.
- **Purane test DB:** website ke 790 purane test database nahi chhuye jaayenge.
