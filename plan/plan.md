# JEELIVE.AI app — aakhri guide (fork ke liye), 8 Dec 2026

JEELIVE.AI ka Android/iPhone app aur browser Rapid Fire arena: papers, Stories, Rank tools, Dream/Mission aur Rapid Fire, sab jeelive.ai ke ek hi account se.
Ye guide batati hai ki is round mein kya ban chuka hai, kya bacha hai, kis kram mein banega, aur "Continue with JEELIVE.AI" (Rapid Fire Phase 2) ki poori pipeline.

## Kiske liye
- **Students:** JEE/BITSAT/COMEDK/WB ke students jo app aur jeelive.ai dono istemaal karte hain.
- **Guests:** bina sign-in Rapid Fire khelne wale ("Guest N").
- **Owner:** jo owner page aur CEO dashboard se Stories, gintiyaan aur Contacts dekhta hai.
- **Website team:** jeelive.ai ki team, jinhe Phase 2 ka apna hissa banana hai.

## Sunehre niyam (har pocket par laagu, owner ke shabdon mein tay)
- Chhote, poore aur alag-alag pockets. Ek pocket ka kaam doosre pocket ko na chhuye.
- Jo bana hai uske saath bahut saavdhaani. Jaldi nahi; har pocket perfect.
- **"Database se kuch delete nahi."** Hatana = band karna ya naam-number mitana, record rehta hai.
- Sirf TEST accounts. Asli student ya owner ka koi record nahi badlega.
- Har pocket ke baad poora gate (`tests/regress_all.sh`) 390 aur 340 par. **"Ek bhi fail hua to kaam wahin rukega"**: pehle asli wajah, phir theek, phir gate dobara.
- Publish sirf owner karta hai. Website ke switches app team nahi chhooti.
- Kaam beech mein nahi rukta. Jo cheez sirf owner de sakta hai, uske liye agla pocket chalta hai aur sawaal owner ke lautne par poocha jaata hai.
- Platform: halka, tez, aur bahut capable.

## Core features aur anubhav

### Is round mein ban chuka (preview, har ek ka gate saaf)
1. **Solution card (Get Ready):** poora card baby pink, toggle royal blue. Sirf ye card badla. Gate 103/0.
2. **Owner ke apne story cards:**
   - Owner page par 8 tak card banta hai: kis story mein, title, ek line, button ke shabd, button kahan jaaye (tay list), aur kab dikhe (har edition / sirf subah 00:00 / sirf shaam 12:00, pehla aur aakhri din).
   - Jis edition mein card dikhta hai, wo us story ki spotlight slide ki jagah leta hai, isliye story mein ab bhi zyada se zyada 4 slides.
   - Ek story mein kai card hon to edition ke saath baari-baari aate hain. Har version history mein rehta hai.
3. **Coming-soon tasveerein:**
   - Owner teeno coming-soon stories (COMEDK, WB, JEE Advanced) ki tasveer upload karta hai: WebP/PNG/JPEG, 3 MB tak.
   - Tasveer 800×600 ki halki WebP (64 KB tak) banti hai. "Use the earlier picture" se pichhli wapas aati hai, aur har purani tasveer rakhi rehti hai.
   - Saath mein ek purani galti theek hui: galat ghadi wale naye phone par, server ka jawab aane se pehle kholi gayi story baad mein phir "nayi" dikhti thi.
4. **Mocks chalu karna:**
   - Owner COMEDK, WB ya JEE Advanced ko "Opens" kare, to website ki catalogue se us exam ke full mocks ki slides banti hain.
   - Website par list na ho (abhi WB aur Advanced) ya 0 mocks hon, to coming-soon story hi dikhti hai. BITSAT pehle jaisa.
5. **Stories button-ginti:**
   - Har story ka khulna, pehla button, Rank wala doosra button, aur owner card ka button (card ke hisaab se) din ke hisaab se gina jaata hai.
   - Sirf ginti rakhi jaati hai: na student, na naam. Analytics band karne wale ki ginti nahi jaati. Ek jagah se ek minute mein 60 tak.
   - Owner page par 14 din ki table, har card ke neeche "kitni baar dabaya", aur CEO dashboard par roz ki ginti.
   - App ki apni jaanch saaf hai. **Iska poora gate environment restart mein beech mein ruk gaya tha; pehla kaam yahi gate dobara chalana hai.**
6. **Website ka "Update 8 Dec":** likhit pushti bhej di (`docs/app_reply_rf_v2/MESSAGE_FOR_WEBSITE.md`, sabse upar):
   - Guest ko Cup mein kabhi asli inaam nahi milta (sirf khel ke coins, diamonds aur badge).
   - Store mein kabhi asli paisa nahi (sirf kamaaye coins; app mein paisa lene ka koi code nahi).
   - Result screen ke nyote mein theek ye shabd hain: "Sign up to put your own name on the leaderboard".
   - Friends, gangs, inbox aur duel code guest ke liye band.
   - Website switch Off rahega jab tak app 1–18 ke liye LIVE na kahe.

### 9 Dec: owner ki 4 jaldi wali baatein (Contacts beech mein surakshit roka gaya)
- **Contacts kahan ruka (dobara shuru karne ke liye):**
  - Backend me jud chuka: `backend/contacts.py` (+ `backend/tests/test_contacts.py`, 11 pass), aur `server.py`, `db_setup.py`, `app_switches.py`, `account_deletion.py`, `student_numbers.py`, `rf_access.py` me chhote jod.
  - Abhi staging me (app me nahi): `.lean/staging/fe/*` (Dost dhundo card, contacts.ts, device.ts), `contacts_ceo.py` + test, `a4_privacy.py` (privacy page, version 2026-12-08; asli `content.json` abhi purana 2026-11-30), `STORE_AND_POLICY.md`.
  - Contacts-backend ke saath pehla gate 64 suite par `net::ERR_ABORTED` (Metro reload) se ruka tha; wo suite akele 9/9. Naya gate 9 Dec ko chala (neeche).
- **1. AITS ka lamba bar:** jad mil gayi. `Shine` ka ghoomta square aur glint button ke naap (`onLayout`) se bante the; Android par wo naap ko aur badhate the, isliye "Analysis dekho" button aur Today card bina rukay lambe hote gaye (web par nahi hota). Theek: dono parten ek `absoluteFill` dibbe me, jiska naap sirf kinaron se tay hota hai. Dikhne me koi badlaav nahi. Asli phone par jaanch owner karega.
- **2. Quiz card (sign-in):** frosted glass card (safed rim, upar halki chamak, naram parchhai); andar wahi kaala dock + diamond + QUIZ aur teal tab. Patch: `.lean/staging/pD_quiz_glass.py`.
- **3. Star ke bagal wala button:** "Previous" likha (owner ka chunaav), screen reader ke liye "Previous question". Dono players (AITS/papers aur misfire mock). Patch: `.lean/staging/pB_previous.py`.
- **4. Question fit:** owner: "jabardasti fit kroge toh ganda lagega". Isliye kuch chhota nahi hota; jo options aadhi chaudai me apne naap par aa jaate hain wo 2-2 ki qatar me (A B / C D). Lambe vaakya wale options pehle jaise ek ke neeche ek. Mock 1 par: 390x844 par 49 → 53 sawaal bina scroll, 360x780 par 36 → 47. Review screens nahi badle. Patch: `.lean/staging/pC_grid.py`.
- Har pocket alag lagta hai, apni jaanch (`tests/player_fit_check.py`, `tests/quiz_glass_check.py`) ke saath, phir poora gate.


### Is round mein banna baaki (Phase 1)
1. **Rapid Fire guest/player ginti (owner ke liye):**
   - Kul guest bane, aur pichhle 1, 7 aur 30 din mein aaye guest.
   - Roz ki ginti: naye guest, khelne wale guest, guest ke match, aur khelne wale asli students (TEST naam alag).
   - Ye owner ke naye page (sign-in ke saath) aur CEO dashboard, dono par dikhegi.
2. **Contacts (owner ka faisla: dono phones par sabke liye):**
   - **Kahan:** Mission tab mein "Dost dhundo" card.
   - **Ijaazat:** pehle poori baat batane wali sheet: kya padha jaata hai, kahan jaata hai, kaun dekhta hai, kaise band ho. Phir "Haan, contacts do", phir phone ki apni ijaazat. Mana ho to ek baar aur, phir "Settings kholo" button. 18 se kam umr: student ki apni haan kaafi.
   - **Uske baad:** contacts chhote hisson mein jaate hain, aage badhne ki pragati dikhti hai. Phir "X dost JEELIVE par" (Add friend / Challenge) aur Invite (student khud WhatsApp/SMS link bhejta hai). Hafte mein zyada se zyada ek baar, sirf badlav.
   - **Kya rakha jaata hai:** sirf bharat ke mobile number. Number aur naam band taale mein rakhe jaate hain.
   - **Band karna:** "Contacts band karo" se bhejna rukta hai aur us student ke number-naam mit jaate hain (record rehta hai). Account delete hone par bhi yahi.
   - **Dashboard:** owner CEO dashboard par kul ginti, roz ki ginti, aur kaunse number zyada students ke paas hain (aur wo pehle se student hain ya nahi) dekhta hai. Number sirf wahin khulte hain.
   - **Switch:** Android aur iPhone ka alag switch (off / TEST / sab), dono "sab" par. Apple ya Play aapatti kare to iPhone ya Android bina naye build ke band ho sakta hai.
   - **Shabd:** app ka privacy page, website ki policy ke liye text, Play Data Safety aur App Store privacy ke jawab.
   - **Build:** Expo Go mein jaanch ho sakti hai, lekin store ke liye naya build chahiye (contacts ki ijaazat aur iPhone ka text).
3. **Rapid Fire ki 4 tasveerein (spark, friends, trophy, coins) aur branding:**
   - **9 Dec jaanch (nateeja):** `/api/brand/*` ke saare 14 raaste (logo, 4 cards, `rapid/spark|friends|trophy|coins`, 5 launch icons) 503 dete hain, kyunki unki files storage mein ab 404 hain (is environment ke storage me nahi). Par app inme se kisi raaste ko nahi bulata: logo app ke code me hai (`src/assets/brandLogo.ts`), Rapid Fire ki tasveerein app ke andar hain (`assets/arena/ic_bolt|ic_friends|ic_trophy|ic_coin` waghaira, `src/rapid/Art.tsx`), launch icons `assets/images/jeelive-*.png`. App me koi tasveer toota nahi dikhta, isliye nayi tasveerein nahi banayi gayi (owner ki shart thi "problem ho toh"). Raaste aur unke record jaise the waise rakhe.
   - Pehle dekha jaayega ki ye aur logo/card/launch tasveerein kahan dikhni chahiye. Inke raaste preview aur live dono par abhi 503 dete hain.
   - Kahin kami ya toota hissa dikhe (owner ka faisla: "problem ho toh naya bana lo"), to 4 nayi tasveerein banengi: aaj ke Rapid Fire jaisi, paardarshi peeche, purani jitni halki.
   - Purani tasveeron ke record rakhe rahenge. Purana naap-check naye naap par sudhrega, hataya nahi jaayega.
   - Logo dobara banaya nahi jaayega: app ke andar jo logo pehle se hai, wahi wapas rakha jaayega. Agar wo bhi na mile to owner ke lautne par poocha jaayega, tab tak baaki pockets chalte rahenge.
4. **Rapid Fire Phase 2 ki website ko request:** neeche wali pipeline ka website-hissa ek alag sandesh (`docs/app_request_native_signin/MESSAGE_FOR_WEBSITE.md`) mein likha jaayega. Owner ise website team ko bhejega. App ka hissa Phase 2 mein website ke "taiyaar" kehne ke baad banega.
5. **Stories ki adhoori independent jaanch:** Stories ki har cheez ek alag tester se, 390 aur 340 par: row, viewer, slides, owner cards, tasveerein, mocks, ginti aur "dekha hua". Mile hue sabhi masle theek honge.
6. **Aakhri gehri jaanch:** poore platform ka independent audit. Har masla apne pocket mein theek hoga, aur aakhir mein poora gate saaf.

## Rapid Fire Phase 2: "Continue with JEELIVE.AI" — poori pipeline

**Maqsad:** jo student apne phone ke browser mein jeelive.ai par signed in hai, wo app ki sign-in screen par "Continue with JEELIVE.AI" dabaaye aur bina phone ya PIN likhe poori app mein signed in ho jaaye: papers, Dream, Mission, Rapid Fire, sab.
- Browser mein signed in nahi hai, to website ka apna sign-in page usi sheet mein khulta hai, aur uske baad app signed in.
- Phone + PIN wala tareeka bilkul aaj jaisa rehta hai.
- Browser arena ka bina sign-in khelna (Phase 1) aaj jaisa rehta hai.

**Raasta (ek baar):**
1. App ek naya random `state` aur ek gupt `verifier` banata hai. Verifier sirf app ki memory mein rehta hai, kahin jaata nahi.
2. App phone ki system sign-in sheet kholta hai. iPhone par ye Safari ka sign-in istemaal karti hai, Android par default browser (aksar Chrome) ka.
3. Sheet hamare server se hokar jeelive.ai par jaati hai.
4. Website ek baar chalne wala code hamare registered pate par lautati hai.
5. Hamara server code aur state app ko lauta deta hai.
6. App code aur verifier hamare server ko deta hai.
7. Hamara server gupt chaabi ke saath website se ek naya app sign-in leta hai, aur use waise hi rakhta hai jaise phone + PIN ke baad rakha jaata hai.

### Website ko kya banana hai (request W1–W6)
- **W1 — Registration:**
  - Lautne ka pakka pata: `https://jeelive-mobile.emergent.host/api/app/website-return`. Preview ke liye ek alag pata, sirf TEST ke liye.
  - Gupt chaabi: wahi `APP_SERVER_KEY`, header `X-JL-Relay` mein.
- **W2 — `GET https://jeelive.ai/api/app-signin/connect`:**
  - Query mein `return_to` (registered pata), `state`, `challenge` (PKCE S256), aur `prompt` = `login` (default) ya `signup`.
  - Student signed in ho to 302 `return_to?code=…&state=…`.
  - Koi signed in na ho to website ka normal sign-in ya sign-up page, phir wahi lautna code ke saath.
  - Student chhod de to `error=cancelled&state=…`. Staff ya owner ho to `error=not_student&state=…`.
  - Galat pata, state ya challenge par 400, kabhi redirect nahi. Ek network ki sankhya par seema.
- **W3 — `POST https://jeelive.ai/api/app-signin/exchange`:**
  - Sirf server se server, `X-JL-Relay` ke saath.
  - Body: `{code, verifier, return_to, platform}`.
  - 200 ka jawab: `{session: <naya app sign-in, theek waisa jaisa phone + PIN login app ko deta hai>, student: {id, name, mobile}}`.
  - Code ek hi baar chalega, 60 second tak, aur pehli koshish par kharch ho jaayega, chahe sahi ho ya galat. Galat chaabi par 403, aur code kharch nahi hoga.
- **W4 — Naya sign-in phone + PIN wale jaisa:**
  - Utni hi umr.
  - App ke sign-out, PIN badalne, Forgot PIN, owner ke PIN reset, block aur delete se khatam.
  - Website par jahan sign-ins ki list hoti hai, wahan dikhe.
  - Browser ka apna website sign-in isse khatam nahi hota, aur ulta bhi nahi.
- **W5 — Switch:** "App: Continue with JEELIVE.AI" Off rahe jab tak app LIVE na kahe.
- **W6 — Saaf pate:** URL mein code aur state ke alawa kuch nahi. Na phone, na PIN, na naam, na session. Code aur state logs mein bhi nahi.

### App ko kya banana hai (website ke taiyaar hone ke baad)
- **A1 — Server ke teen darwaze:**
  - **Shuru:** state, challenge aur app ka lautne ka pata 10 minute ke liye rakhta hai, phir website ki taraf bhejta hai. App ka pata sirf store build ka, aur preview mein Expo Go ka.
  - **Wapsi:** state ek hi baar maanta hai aur code app ko deta hai. URL kahin log nahi hota.
  - **Sign-in:** code, verifier aur state leta hai, website se naya sign-in leta hai, aur ise phone + PIN jaise hi set karta hai.
- **A2 — Sign-in screen:**
  - "Continue with JEELIVE.AI" button, sirf Android aur iPhone par. Web preview aur browser arena mein nahi.
  - Student chhode to wapas sign-in screen, kuch nahi badalta.
  - Staff ko saaf sandesh. Website na mile to sandesh, aur PIN ka raasta khula.
  - Ek waqt mein ek hi koshish.
- **A3 — App switch:** Android aur iPhone alag, off / TEST / sab. Shuru mein off.
- **A4 — Jaanch:**
  - Preview mein nakli website ke saath har raasta: safal, chhod diya, dobara wahi code, galat verifier, staff, purana code, website down.
  - Phir asli website par TEST accounts.
  - Phone + PIN aur browser ke bina sign-in khelne ki purani jaanch saaf rahe.
  - Asli iPhone aur Android par build se jaanch (Expo Go mein poori nahi hoti, kyunki app ka apna pata build mein hi banta hai).
  - Phir IST samay aur screenshots ke saath LIVE note.
- **Dhyaan dene wali baatein:**
  - iPhone pehli baar ek system sawaal dikhata hai ("JEELIVE wants to use jeelive.ai to sign in"). Ye normal hai.
  - iPhone par student Chrome istemaal kare, to Safari mein website sign-in nahi hota. Tab website ka sign-in page aata hai; aap se aap nahi hota.

## User flow
- **Owner:**
  - Owner page par sign-in karta hai.
  - Stories mein card banata hai, tasveer badalta hai, ya mocks "Opens" karta hai. Ek minute mein phones par dikh jaata hai.
  - Stories ki table mein kholne aur dabane ki ginti dekhta hai. Rapid Fire page par guest aur student ki ginti.
  - CEO dashboard par contacts aur saari roz ki gintiyaan.
- **Student:**
  - Home ki Stories kholta hai, button dabata hai, aur seedha us screen par pahunchta hai.
  - Mission mein "Dost dhundo": poori baat padhta hai, haan karta hai, phir dost dekhta hai aur nyota bhejta hai.
  - Phase 2 ke baad: sign-in screen par "Continue with JEELIVE.AI", ek tap mein andar.
- **Guest:** bina sign-in Rapid Fire khelta hai. Result par "Sign up to put your own name on the leaderboard".

## UI/UX ka andaaz
- App ka aaj ka andaaz waisa hi rahega: Stories Instagram jaisi chikni, aur Rapid Fire ka chamakdaar game look.
- Naye hisse aaspaas ke rangon aur shabdon se mel khaayenge. Owner page saaf, angrezi mein, aur 340 width par bhi bina bahar khiske.
- Contacts ki sheet seedhi aur imaandaar: kya, kahan, kaun, kaise band ho.
- Har button aangoothe se aaraam se dabe.

## Implementation phases
- **Phase 1 — abhi (MVP, is fork mein):**
  1. Stories button-ginti ka gate dobara.
  2. Rapid Fire guest/player ginti.
  3. Contacts, dono phones par sabke liye.
  4. 4 tasveerein aur branding: jaanch, phir zaroorat ho to nayi.
  5. Phase 2 ki website request (W1–W6) likhna.
  6. Stories ki independent jaanch.
  7. Aakhri gehri jaanch.

  Har pocket ke baad poora gate. Aur kuch nahi.
- **Phase 2 — owner ke publish aur website ke jawab ke baad:**
  - Browser ka bina sign-in khelna live par TEST accounts se: asli laptop (Chrome) aur asli iPhone (Safari), points 1, 4, 7, 8, 9, 12, 13, 14, 17, aur bookmark aur Guest N ka wapas aana. IST samay aur screenshots ke saath website ko LIVE note.
  - "Continue with JEELIVE.AI" ka app-hissa A1–A4 banana. Contacts aur iska naya store build owner Publish se banayega.
- **Phase 3 — baad ka backlog:**
  - Arena ke sign-out ka hamesha ka niyam.
  - Solo Sprint ka aakhri card.
  - Owner ki Android jaanch.
  - Dream/Mission ki TEST jaanch.
  - Bade paimane ke lakshya.
  - Saajha Chip ka screen-reader ke liye "chuna hua" batana.
  - 340 par Gang tab ka Friend Code katna.
  - Auto-Begin wale kabhi-kabhi ke fail ki asli wajah.
  - Rapid Fire ke contests ki naye aadmi ki shuruaat.

## Assumptions (bina pooche liye gaye faisle)
- **Stories ginti:**
  - Sirf ginti, na student, na naam, na pata.
  - Ek jagah se ek minute mein 60 se zyada nahi gini jaati.
  - Analytics band ho to kuch nahi jaata.
  - Owner page 14 din dikhata hai.
- **Rapid Fire ginti:**
  - "Khela" = din mein kam se kam ek poora inaam wala match.
  - Asli students mein TEST naam nahi gine jaate.
  - Preview ki gintiyon mein test ke guest bhi hote hain.
- **Mocks:** website par slug `comedk`, `wbjee`, `jee-advanced`. Khaali ya 404 par coming-soon.
- **Owner cards:** 8 tak. Spotlight ki jagah lete hain. Button sirf app ki tay screens par jaata hai.
- **Tasveerein:** 800×600 WebP, 64 KB tak. Har purani rakhi jaati hai.
- **Nayi Rapid Fire tasveerein:** Emergent ki apni chaabi se Gemini Nano Banana (`gemini-3.1-flash-image-preview`) se, ek baar. Aaj ke Rapid Fire jaisa andaaz. Logo nahi banaya jaata.
- **Contacts:**
  - Dono phones par sabke liye. Apple 5.1.2, DPDP aur Play "prominent disclosure" ka khatra owner ne maana hai ("Apple reject kare to hata denge").
  - Switch se bina build band ho sakta hai.
  - Sirf bharat ke mobile number. 500 ek baar mein, ek student ke ek din mein 5,000 tak.
- **Phase 2:**
  - Website ke nayi pipeline (W1–W6) dene se pehle app ka hissa nahi banega.
  - Purani `APP_SERVER_KEY` hi gupt chaabi.
  - App ka sign-in website ka apna naya sign-in hoga, browser wale se alag.
- **Website switches:** sab Off rahenge jab tak app LIVE na kahe.
- **Saajha Chip:** screen-reader wali kami sirf darj hai, badli nahi gayi, kyunki wo poori app mein lagta hai.
- **Bhasha:** student ko dikhne wale shabd app jaise Hinglish mein. Owner page aur website ke sandesh angrezi mein.
