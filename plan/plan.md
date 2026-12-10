# Final plan: database 20 Dec tak padha hua, sab kuch chalu, aur coaching ke baaki hisse

JeeLive ka JEE Main database 20 Dec tak apne aap padh liya jaata hai: aapko kuch dekhna ya dabana nahi padta. Machine khud quality jaanchti hai aur kharche par rok lagati hai.
Deploy hote hi taiyaar hisse sabke liye khul jaate hain, aur coaching mein do naye hisse judte hain: "Chapter Watch List" aur parents ke liye "Ye lecture nahi khole".

## Kiske liye

- **Owner (Super Admin):** sirf "deploy" likhta hai. Baaki sab apne aap chalta hai. Ek card par roz ka haal dikhta hai, par dekhna zaroori nahi.
- **Students:** January 2027 ka paper aate hi Matched turant kaam karta hai. Coaching ke students ko apne lectures ka pura haal dikhta hai.
- **Coaching teachers aur managers:** chapter khol kar dekh sakte hain ki kisne lectures pure dekhe aur kisne nahi, aur ek tap mein yaad dila sakte hain.
- **Parents:** bachche ke is hafte ke lectures mein se kaunse nahi khole, ye unhe dikhta hai.

## Core features aur experience

### 1. Database card padhai, bina haath lagaye (20 Dec tak)
- **Apne aap shuru:** deploy ke baad pehli baar site chalte hi 100 card ka sample padhna shuru ho jaata hai. Sab sections se mile-jule card hote hain: AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire, Mocks.
- **Machine ki jaanch (aapki jagah):** sample tabhi pass hota hai jab paanchon baatein sach hon:
  - har card poora bhara ho: chapter ka raasta, 10 tags aur saare score
  - jin sawaalon ka chapter pehle se pata hai (Chapter-wise aur PYQ), wahan AI ka chapter 10 mein se kam se kam 9 baar mile
  - jahan aapki sheet mein level hai, wahan AI ka level 10 mein se kam se kam 8 baar ek kadam ke andar ho
  - 100 mein se 5 se zyada card na rukein
  - answer key aur subject kabhi nahi badalte; ye pehle se pakka niyam hai
- **Sample fail ho toh:**
  - ek baar aur 100 ka naya sample padha jaata hai, zyada dhyan wali padhai se
  - phir bhi fail ho toh poora run shuru hi nahi hota, aur Super Admin card par wajah likhi milti hai
  - kharcha do sample tak hi rukta hai
- **Poora run:**
  - sample pass hote hi baaki saare card padhne shuru ho jaate hain
  - roz utna padha jaata hai jitna 20 Dec tak khatam karne ke liye chahiye
  - shuru hone ke baad aaye naye sawaal bhi apne aap padh liye jaate hain
- **Kharche ki rok (aapka niyam):**
  - andaza sample ke asli kharche se banta hai: ek card ka kharcha × bache card
  - kul kharcha andaze se 20% upar jaate hi padhai ruk jaati hai, aur card par note aata hai
  - roz ki seema bhi lagti hai
  - pehle se ki gayi suraksha waise hi rehti hai: har card ek hi baar padha jaata hai, bina tasveer wale sawaal par AI ko call nahi jaati, aur 3 bekaar jawab lagatar aayein toh padhai ruk jaati hai
- **Live exam pehle:** AITS ke har live window mein padhai ruki rehti hai. Students ka test, submit aur grading kabhi dheema nahi hota.
- **Ruke card:** har raat ek baar apne aap dobara padhe jaate hain. Phir bhi ruke rahein toh wajah card par likhi rehti hai.
- **Balance khatam ho toh:** Universal Key ka balance khatam hote hi padhai ruk jaati hai, aur balance aate hi wahin se chal padti hai.

### 2. Matched January paper ke liye taiyaar
- **"Naya Matched students ko":** deploy hote hi On. Naye paper ke matches tabhi jaate hain jab paanchon checks hare hon. Koi check fail ho toh students ko purana page dikhta rehta hai.
- **"AI wale level aur tags students ko":** poora run khatam hote hi apne aap On. Ye tabhi hota hai jab sample ki jaanch pass hui ho.
- **"Sirf mera hal dikhao":** deploy hote hi On. Jis sawaal ka apna hal hai, wahan sirf wahi hal dikhta hai. AI ka likha hal chhupa rehta hai, delete nahi hota.

### 3. Deploy par ek baar sab chalu
- **Ek hi baar, sabke liye On** (aapka niyam):
  - Run Your Institute
  - uske saare taiyaar hisse: homework, OMR results, naye roles, reports aur report cards, coaching ka public page, teacher workload, Online classes aur Lecture courses (switch "video")
  - upar wale Matched switches
- **Baad mein aapka control:** ye kaam sirf ek baar hota hai. Baad mein aap koi switch Off karein toh woh Off hi rehta hai, aur agla deploy use dobara On nahi karta.

### 4. Chapter Watch List (coaching)
- **Kahan:** teacher jab chapter kholta hai, wahan ek naya hissa "Students" milta hai.
- **Kaun dikhta hai:** us chapter ke batch ka har student.
- **Har student ke saath:**
  - kitne lecture dekhe ("3 of 5")
  - haalat: Pura dekha / Beech mein ruka (kaunsa lecture aur kahan tak) / Shuru nahi kiya
- **Filter aur kram:** "Jinhone pura nahi kiya" ek tap mein; sabse kam dekhne wale sabse upar.
- **"Yaad dilao":** pura na dekhne walon ko app ke andar notice jaata hai, ek chapter ke liye din mein ek baar.
- **Kaun kya dekhta hai:** teacher apne batch dekhta hai, manager sab. Student kisi doosre ka haal nahi dekhta.

### 5. Parents ke liye "Ye lecture nahi khole" (coaching)
- **Parent ke page par:**
  - "Is hafte ke lecture: 2 of 5 dekhe"
  - jo nahi khole, unke naam
- **Student ke Today par:** "Is hafte 3 lecture nahi khole", aur us par tap karte hi Lectures tab khulta hai.
- **Parents sirf padhte hain:** woh kuch badal nahi sakte, jaise aaj.

## User flow

1. **Aap:** "deploy" likhte ho, AITS ke live window ke bahar.
2. **Deploy ke baad pehle kuch minute:**
   - switches ek baar On ho jaate hain
   - 100 ka sample padhna shuru hota hai
   - machine jaanch karti hai
   - jaanch pass hote hi poora run shuru hota hai
3. **Live site ki read-only jaanch:** deploy ke baad live site ko bina kuch badle jaancha jaata hai ki switches On hain, sample chala, aur jaanch ka natija kya raha. Natija aapko ek line mein milta hai.
4. **Roz:**
   - padhai AITS windows ke bahar chalti hai
   - Super Admin › Matched › Yaad card par aaj ka kharcha, kul kharcha, bache card aur khatam hone ki tareekh dikhti hai
   - aapka kuch karna zaroori nahi
5. **Run khatam hone par:**
   - "AI wale level aur tags students ko" On hota hai
   - Matched January paper ke liye taiyaar rehta hai
6. **Coaching mein:**
   - teacher chapter kholta hai, "Students" dekhta hai aur "Yaad dilao" dabata hai
   - parent apne page par na khole lecture dekhta hai

## UI/UX feel

- **Super Admin:** aaj jaisa hi look aur Hinglish.
  - Yaad card par bade number: kul, poore, baaki, ruke, aaj ka $, kul $, khatam hone ki tareekh
  - ek seedhi status line, jaise "Sample pass: chapter 94%, level 86%. Poora run chal raha hai."
- **Coaching:**
  - "Students" hissa wahi Lectures wala look rakhta hai: progress bar, saaf groups, aur 340 px phone par bhi poora dikhta hai
  - "Yaad dilao" ke baad turant likha aata hai ki kitne students ko gaya
- **Parents aur students:** sirf ek-ek nayi chhoti line. Koi naya page ya sawaal nahi.

## Implementation phases

### Phase 1: 20 Dec ki taiyaari aur sab chalu (abhi banta hai)
Har pocket alag banta hai aur alag jaancha jaata hai. Koi pocket doosre ko ya pehle se bane kaam ko nahi chhedta.
1. **Bina haath lagaye padhai:**
   - deploy ke baad apne aap sample
   - machine jaanch, aur fail hone par ek baar dobara koshish
   - poora run, 20 Dec tak ki raftaar se
   - AITS windows mein rukna
   - raat ko ruke card dobara padhna
   - naye sawaal apne aap padhna
2. **Kharche ki rok:** andaza sample ke asli kharche se; 20% upar jaate hi ruk jaana; balance khatam hone par rukna aur balance aate hi wahin se chalna.
3. **Ek baar switches On:** coaching aur Matched ke switches deploy par ek baar On. Baad mein aap Off karein toh Off hi rehta hai. "AI wale level aur tags" run khatam hone par On.
4. **Yaad card ka status:** saare number aur status line. Saath mein preview ke apne sawaalon par ek baar asli sample aur jaanch, taaki deploy se pehle padhai pakki ho (agar preview mein kaafi sawaal hon).
5. **Chapter Watch List:** "Students" hissa, filter, kram aur "Yaad dilao".
6. **"Ye lecture nahi khole":** parent page aur student ke Today ki line.

### Phase 2: bina bahar ki service ke agla kaam
- **BITSAT reader, phir NEET UG reader:** wahi tareeka (sample, machine jaanch, poora run), apne exams se pehle (BITSAT April-June 2027, NEET May 2027).
- **Multi-branch aur franchise:** head office apne papers branches ko deta hai, aur sabki group reports dekhta hai.
- **Coaching ke beech question bank share:** sirf jab dono coaching haan kahein.
- **Vimeo lecture ki progress:** YouTube jaisi: resume, 90% par apne aap watched, aur Up next.
- **Naye question types:** multiple-correct, paragraph aur decimal. Pehle JeeLive ke apne player aur scoring mein, phir coaching tests mein.
- **JLive Command Phase 2 ka website wala hissa:** PDF fingerprint ki saajhi jaanch, aur grade sudhaarne ka safe tareeka (naye grade aur rank purane ke saath, sab jud jaaye tabhi pakke).

### Phase 3: bahar ki service ya doosri team ke saath
- **SMS, WhatsApp aur email reminders:** paid provider ke zariye, sirf unhe jinhone haan kaha ho.
- **Online fees:** coaching ke apne payment account mein.
- **Android app mein coaching, parents aur fees:** app team ke saath.
- **JLive Command Phase 3:** turant updates, 1 lakh students ke liye pehle se bane summaries, class se tulna, aur NeetLive ke liye bhi feed.
- **NeetLive launch:** domain aur Play Store app ke saath, jab woh project taiyaar ho.

## Assumptions

- **Kharcha (aapka niyam):**
  - andaza sample ke asli kharche se banta hai
  - kul kharcha andaze se 20% upar jaate hi padhai rukti hai
  - roz ki seema bhi lagti hai
  - deploy se pehle preview par ek sample (lagbhag 100 card ka kharcha) padhai pakki karne ke liye
- **Quality (aapka niyam):** machine khud jaanchti hai, upar likhi paanch baaton par. Fail hone par ek dobara koshish hoti hai, phir run ruk jaata hai.
- **20 Dec:** ye target hai. Deploy der se ho toh raftaar roz ki seema tak badhti hai. Phir bhi na ho paye toh 20 Dec ke baad bhi wahi niyam se chalta rehta hai jab tak poora na ho.
- **Switches (aapka niyam):** deploy par ek hi baar sabke liye On hote hain:
  - Run Your Institute khud bhi, agar abhi Off hai
  - aapke baad mein kiye Off ka hamesha samman hota hai
- **Coaching ki seemaayein jaisi hain waisi:** 2 GB Drive, 0 AI pages har mahine, 50 papers roz.
- **Yaad dilana:** sirf app ke andar notice, ek chapter ke liye din mein ek baar. SMS/WhatsApp Phase 3 mein.
- **Parents:** sirf apne bachche ke pichhle 7 din ke na khole lecture ke naam dekhte hain.
- **Deploy:** sirf jab aap "deploy" likhein, aur kabhi AITS ke live window ke dauraan nahi. AITS 9 Dec 2026 se 27 Jan 2027 tak roz chalta hai, toh deploy ke beech ke ghante chune jaate hain.
- **Universal Key:** padhai ka paisa isi se jaata hai. Balance khatam ho toh padhai rukti hai, toh auto top-up On rakhna behtar hai (Profile › Manage plan › Universal Key).
- **Aapke diye bina nahi hota:** naya naam aur logo, NeetLive ka domain, aur Mock 5/7 ki tasveeren. Tab tak sab aaj jaisa rehta hai.
- **Doosri team ka kaam:** app ka `APP_SERVER_KEY` bhejna aur Rapid Fire ki asli phone par jaanch app team ke hisse hain.
- **Pehle se bana aur bina badlav:** har student feature, AITS, grading, rank, PDF, Matched ki aaj ki screens, Run Your Institute ke saare bane hisse, Online classes aur Lecture courses, JLive Command feed aur Super Admin.
- **Purane plan:** JLive Command feed ka plan ban chuka hai aur uska record docs aur memory mein hai. Run Your Institute aur "Ek sawaal, ek card" ke plan apni files mein bina badlav rehte hain.
