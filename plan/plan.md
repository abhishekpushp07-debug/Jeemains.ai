# JEELIVE.AI — final plan: 4 level, Misfire ka naya button, Random sawaal (Zyada + chapter-wise ginti), 2027 Jan Attempt ke tags

Website sawaalon ke tag aur level banati aur bhejti hai; app unhe sirf dikhata hai, har paper ke result mein aur 2027 Jan Attempt ke shift card par.
Student Choice ke andar student apne tick kiye chapters se random paper banata hai: ginti total, subject-wise ya chapter-wise, aur har chapter par "Zyada" ka button.

## Kiske liye

- **JEE Main ke students**: har mock ke result mein level aur tags; apne chapters se apni ginti ka paper.
- **Owner**: preview mein dekh kar haan ya na kehta hai; Publish aur store build usi ke kehne par hote hain.
- **Website ki team / Super Admin**: tag, level aur sawaal wahi banati aur bhejti hai; unke liye handoff files badalti hain.

## Core features and experience

### 1. App koi calculation nahi karta
- Tag, level, matching, sawaal uthana aur paper banana: sab website ka kaam hai. App aur uska server sirf laate aur dikhate hain.
- Do jagah app sirf **ginta** hai, kuch tay nahi karta:
  - tag ki table mein student ke apne sahi / galat / chhode jawab;
  - Random sawaal mein total ko subjects mein baantna.
- Level ki seema website lagati hai. App ko seema pata hone ki zaroorat nahi.

### 2. Level ab 4 hain
- **Easy, Medium, Hard, Extremely hard.** Purane 7 band hat jate hain.
- Seema (owner ka faisla, website ke 100 mein se score par; website ne 29 Nov ko yahi laga di hai): **Easy 0–37, Medium 38–50, Hard 51–59, Extremely hard 60–100.**
- Kahan dikhte hain: Analysis ka Difficulty hissa, Comparative, Qs by Qs, aur Solutions mein sawaal ke upar. Har tarah ke paper mein: AITS, chapter test, Student Choice, Misfire Mock, PYQ, shift paper, Matched.
- Jis sawaal ka card website par nahi juda, use website **"Medium"** bhejti hai (website ka faisla, 29 Nov): student ko sirf "Medium" dikhta hai, koi alag line nahi.
- "Not rated" app tabhi dikhata hai jab website us sawaal ka level bilkul na bheje.
- **Purane phone (jo build abhi students ke paas hai)** teen hi level dikhate hain: Easy, Medium, Hard. Unme Extremely hard wale sawaal Hard ke andar ginte hain. Galat kuch nahi dikhta, bas chautha level alag nahi dikhta.

### 3. 2027 Jan Attempt: memory based aur NTA paper ke tags
- **Result ke andar**, jaise har paper mein:
  - Analysis mein 4 level, chapter-wise, tag ki tables aur highlight card;
  - Solutions mein tag ke chip, note, aur mila hua JEE Main sawaal.
- **Shift card par nayi patti**: us paper mein Easy, Medium, Hard, Extremely hard ke kitne sawaal hain. Ginti website bhejti hai; na bheje to patti nahi dikhti.
- Card pehle ki tarah batata hai ki paper memory based hai ya NTA official. NTA ka paper aane par card usi ki ginti dikhata hai; memory based paper ka result aur uske tags My Tests mein bane rehte hain.
- Patti paper shuru karne se pehle bhi dikhti hai.

### 4. Misfire ka "Naya mock banao" button
- Blood red hat-ta hai. Naya roop: **baby sky blue aur teal, gloss ke saath.**
- Kinare par milte-julte rang ghoomte rehte hain: aqua, teal, safed, halka peach aur gold.
- Ek halki roshni ki kiran ek kone se saamne wale kone tak tirchhi chalti hai.
- Likhawat gehre teal / navy rang mein, taaki halke button par saaf padhi jaye.
- Wahi rehta hai: size, shabd, neeche ki line "Subject, chapter aur ginti chuno", aur jo screen khulti hai. Mock aur Offline Misfire dono tab par yahi button. "Sab" tab ka button aur ruby-gold Report card nahi badalte.

### 5. Student Choice: Random sawaal
Preview mein bana hua: chapters tick → ginti (total ya subject-wise) → paper. Ab do cheezein judti hain.

**a. "Zyada ×2" har chapter par**
- Zyada wale chapter ke har sawaal ka chance, usi subject ke doosre random chapters se dugna. Ginti pakki nahi hoti, aur screen yeh likhti hai.
- Chip do jagah hai, nishaan ek hi: chapter tick wali screen par aur Random sawaal wali screen par.
- Asar sirf Random sawaal par. "Sawaal khud chuno" par koi asar nahi; yeh ek line mein likha rehta hai.

**b. Chapter-wise pakki ginti**
- Random sawaal wali screen par har subject ke neeche uske tick kiye chapters ki list khulti hai. Har chapter ke saath apni ginti (− / +).
- Har tick kiya chapter teen mein se ek haalat mein hota hai:

| Haalat | Matlab |
| --- | --- |
| Random (shuru mein) | subject ki baaki ginti mein barabar chance |
| Zyada ×2 | subject ki baaki ginti mein dugna chance |
| Pakki ginti | theek utne sawaal isi chapter se; is par Zyada nahi lagta |

- Subject ki ginti = uske chapters ki pakki ginti ka jod + baaki random. Yeh pakki ginti ke jod se neeche nahi jati.
- Kisi subject ke sab chapters pakki ginti par hon to subject ki ginti wahi jod hoti hai.
- Total badalne par har subject ko kam se kam uski pakki ginti milti hai; baaki barabar bant-ta hai (bacha hua pehle Physics, phir Chemistry).
- Kisi chapter ki ginti uske sawaalon se zyada nahi ho sakti.

**c. Jo waisa hi rehta hai**
- 75 sawaal tak; +4 / −1 / 0; time 2.4 (Physics), 1.6 (Chemistry), 3.2 (Maths) min per sawaal, upar round.
- "Pehle naye sawaal": pakki ginti aur random dono mein.
- Tick, Zyada aur ginti phone par rehte hain; server par kuch nahi rakha jata. Tick hataya to us chapter ka Zyada aur ginti bhi hat jate hain.
- "Haan, paper banao" hi website se paper maangta hai; ek hi maang ki dobara koshish par doosra paper nahi banta.

### 6. Website ko kya bolna hai (handoff files badalti hain)
- **Random sawaal handoff, naya Part 10**: Zyada (chance dugna), chapter-wise pakki ginti, dono ke switch, "pehle naye" ke saath mel, galat chapter ya ginti par kya ho.
- **Tags pipeline handoff**: 7 band ki jagah 4 level. Seema website khud laga chuki hai (0–37, 38–50, 51–59, 60–100), isliye handoff mein sirf yeh likha jata hai: purane teen level ke naam purane phone ke liye bane rehte hain, aur chautha level ek naye field mein aata hai.
- **2027 Jan Attempt ka note**: har paper ki row par 4 level ki ginti.
- File badalne se purane download link band ho jate hain; naye link diye jate hain.
- Pehle se bola hua, website par baki: Matched ke do door, shift papers ka door, tags ka door, poori series ka leaderboard (9 Dec tak), Random sawaal ka mode, har paper ki analysis mein level aur chapter.

### 7. Jo bilkul nahi chheda jata
Player, time aur marks, entry screen, aam attempt, "Sawaal khud chuno", Random mock, Misfire ke baaki hisse, Rapid Fire, wallet, AITS, Dream College, Matched screen, Rank aur Rank Cards, ruby-gold Report card.

## User flow

**Random sawaal**
1. Home → Student Choice → "Sawaal khud chuno" → chapters tick karo; chaho to yahin "Zyada ×2" lagao.
2. "Random sawaal: bas ginti batao".
3. Ginti do: total, ya subject-wise.
4. Chaho to subject ke neeche chapters ki list kholo: kisi chapter ko pakki ginti do, kisi par Zyada lagao.
5. "Paper banao" → sheet "Aapka paper": subject-wise ginti, time, marks, pakki ginti wale aur Zyada wale chapters.
6. "Haan, paper banao" → jeelive.ai paper banata hai → paper ka page → aam paper ki tarah.

**2027 Jan Attempt**
1. Home ka tile → shift cards. Card par: memory based ya NTA official, sawaal, time, marks, aur level ki patti.
2. Paper do → result → Analysis mein 4 level aur tags, Solutions mein chip, note aur JEE Main sawaal.

**Misfire**
- Misfire → Mock ya Offline Misfire tab → naya sky blue button → wahi setup screen.

## UI/UX feel

- **Halka aur chup**: jo student naye button na chhuye, uske liye har screen pehle jaisi hai. Website ne kuch na bheja ho to kuch naya nahi dikhta.
- **4 level ke rang**: Easy hara, Medium amber, Hard laal, Extremely hard gehra maroon; app ke maujooda rangon se.
- **Shift card ki patti**: ek patli line, chaar chhoti ginti apne rang ke saath; card ki oonchai thodi hi badhti hai.
- **Chapters ki list** Random sawaal screen par band rehti hai aur dabane par khulti hai, taaki screen lambi na ho.
- **"×2" likha hota hai**, taaki matlab ek nazar mein samajh aaye.
- **Misfire button**: thanda, saaf, chamakdar; kiran dheere chalti hai. Jis phone par motion kam rakha gaya hai, wahan button sthir rehta hai.
- **320 chaudi screen** par koi naam ya ginti nahi kat-ti; har button ungli ke laayak (44 pt).
- **Wazan**: koi nayi library, picture, font ya sound nahi; sirf code.

## Implementation phases

**Phase 1 — abhi banta hai, sirf preview mein.** Chhote alag pockets, ek poora hone ke baad agla:
1. Misfire button ka naya roop.
2. 4 level: Analysis aur Solutions mein (preview mein namoone ke saath).
3. 2027 Jan Attempt ke shift card par level ki patti (preview mein namoone ke saath).
4. Random sawaal: "Zyada ×2", dono screens par.
5. Random sawaal: chapter-wise pakki ginti.
6. Teeno handoff files ke badlav aur naye download link.

Students ko kuch naya nahi dikhta. Publish, deployment ya store build nahi hota.

**Phase 2 — website ke baad, aur release (owner ke kehne par).**
- Website apne hisse banati hai. Phir TEST account se live par ek-ek run:

| Kya | Run mein kya dekha jata hai |
| --- | --- |
| Shift paper (memory based, phir NTA) | card, level ki patti, paper, result, Rank Card |
| Matched shift | mile hue sawaal, paper, result |
| Tag wala paper | 4 level, tables, chip, note, JEE sawaal; phir tags ka switch on |
| Random sawaal | total, subject-wise, chapter-wise, Zyada; shuru se result tak |
| Khud chuna paper | shuru se result tak (abhi sirf paper banne tak dekha gaya hai) |
| AITS | 9 Dec se asli live din |

- Dugna chance ek-do paper se saabit nahi hota; uski ginti website apni taraf se dikhati hai.
- Uske baad: health check, Play Store readiness, Publish, ek store build, asli Android phone par jaanch.
- **Store build ke baad July 2027 tak koi app update nahi.** Phase 1 ke phone wale badlav usi build mein jaane chahiye; jo reh gaya woh July tak rukta hai.

**Phase 3 — July 2027 ka update, owner ke kehne par.**
- Bade size ke bachat (icon font, Android code shrink), test build ke saath.
- Tags ke naye roop, agar zaroorat ho.
- Result par "Wahi ginti, naye sawaal"; pasandeeda chapters aur ginti save karna; feature book mein yeh sab.

## Assumptions (jo bina pooche tay kiya gaya)

- **Chautha level naye field mein**: website purane teen naam (Extremely hard ko Hard mein gin kar) bhejti rehti hai, taaki purane phone sahi dikhayein; naya phone naya field padhta hai.
- **Level ke naam** Easy, Medium, Hard, Extremely hard hi dikhte hain; "Moderate" aur "Tough" shabd hat jate hain.
- **Shift card ki ginti website bhejti hai**; app use tags se khud nahi ginta.
- **Patti paper se pehle bhi dikhti hai**, kyunki woh paper ho chuki pariksha ka hai.
- **Chapter-wise ginti sirf Random sawaal wali screen par**; chapter tick wali screen par sirf "Zyada" ka chip.
- **Pakki ginti wale chapter par Zyada nahi lagta**; baaki random sirf un chapters se aata hai jinki pakki ginti nahi hai.
- **Ek hi random chapter wale subject mein Zyada ka chip nahi dikhta**; sab random chapters Zyada hon to barabar maana jata hai.
- **Do alag switch**: website Zyada aur chapter-wise ginti ko alag-alag khol sakti hai; Random sawaal band ho to dono nahi dikhte.
- **Preview look** teeno ko ek saath kholta hai, "PREVIEW" likh kar; students ke server par yeh kabhi nahi padha jata.
- **Website galat Zyada id ko chhod deti hai**; pakki ginti chapter ke sawaalon se zyada ho to ek saaf vaakya ke saath mana karti hai, jo student ko waisa hi dikhta hai.
- **Misfire button**: size 106 pt hi rehta hai; kinare ke rang aqua, teal, safed, peach, gold; likhawat gehri.
- **Random sawaal ke pehle se tay default**: "pehle kiya hua" = jo Student Choice paper student ne shuru kiya; poore chapter test ke sawaal nahi gine jate; purane mein sabse pehle dekhe gaye pehle aate hain.
- **Store build abhi nahi bana hai.**
- **Tags ka switch** students ke liye band rehta hai jab tak ek TEST paper live par pass na ho.
- **Kaam ke niyam**: chhote alag pockets; pehle se bani cheez nahi chhedi jati; website par likhne wala har kaam sirf TEST account se; owner ka account sirf padhne ke liye; database se kuch delete nahi hota; bina kahe koi Publish, build ya deployment nahi.
