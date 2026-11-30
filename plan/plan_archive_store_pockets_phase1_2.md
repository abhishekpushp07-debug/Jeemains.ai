# (PURANA, poora ho chuka) JEELIVE.AI: store build se pehle ke pockets — review login, `class_level`, students ke number; phir notifications aur "Dost ko bulao"

> Yeh pichhla manzoor plan hai, jaisa tha waisa rakha gaya hai. Iska Phase 1 aur Phase 2 ka notifications wala hissa ban chuka hai (dekho memory/PRD.md). Naya plan: plan/plan.md.

Store build ke baad phone July 2027 tak nahi badlega. Isliye jo cheezein phone ke andar ya store review ke liye zaroori hain, woh build se pehle chhote, alag-alag pockets mein banti hain.
Abhi (Phase 1) teen cheezein banti hain: store reviewer ke login, website ka `class_level` padhna, aur app mein aane wale har student ka mobile number CEO dashboard ke liye. Notifications aur "Dost ko bulao" Phase 2 mein bante hain, build se pehle.

## Kiske liye (Who it's for)

- **Owner:** store mein app bhejne ki do kamiyaan band hoti hain (review login, privacy text), aur dashboard mein students ke number aate hain.
- **App Store aur Play Store ke reviewer:** ek chalta hua login, aur account delete dekhne ke liye alag login.
- **Students:** aaj unke liye kuch nahi badalta. Jis din website Class 11 / Class 12 bhejti hai, chapter list apne aap sahi ho jaati hai.
- **CEO dashboard project:** app ke server se students ki list (number ke saath) aur roz ki ginti padhta hai.

## Core features and experience

### 1. Pehle jawab: CEO dashboard ki pipeline hai ya nahi

- **Account banne ki pipeline hai aur chalti hai.** App mein sign-up app ke server se hokar website tak jaata hai. Account website par banta hai. Isliye app se bana har account, number ke saath, website ke paas hai.
- **Number ki list website se isliye maangi gayi thi:** app ka server jaan-boojh kar number nahi rakhta tha (sirf aakhri 4 ank aur ek scramble).
- **Signups ko dashboard tak le jaane ki pipeline aaj kisi taraf nahi hai:**
  - Website ka export bana ya nahi: app side ko pata nahi (dekha nahi ja saka).
  - Sign-up ke saath koi nishaan nahi jaata ki account app se bana. Jahan tak app side jaanti hai, website yeh alag se nahi bata sakti.
  - Dashboard aaj app se sirf use ki ginti padhta hai (active, streak, Rapid Fire, coins). Number nahi.
- **Feature 4 yeh kami app ki taraf se band karta hai.** Jo student sirf website chalate hain aur app mein kabhi nahi aate, unke number sirf website ke paas rahte hain.

### 2. `class_level` padhna (Phase 1)

- **Kahan:** sirf Chapter-wise list (`All | Class 11 | Class 12` tabs).
- **Niyam:**

| Website ki row mein `class_level` | Phone kya karta hai |
| --- | --- |
| 11 ya 12 (number ya text) | chapter usi class mein |
| nahi hai, `null`, ya koi aur value | app ki apni list se, chapter ke naam se (aaj jaisa) |
| app ki list mein bhi nahi | "Other" ke neeche; kabhi chhupta nahi |

- Website ki baat app ki list se upar rehti hai: naam badla hua ya naya chapter bhi sahi class mein aata hai.
- **Doosre exams** (BITSAT, COMEDK): tabs tab khulte hain jab app ke server ki class list us exam ka naam leti hai (ek Publish, phone update nahi) aur website `class_level` bhejti hai.
- **Aaj kuch nahi badlta:** website abhi `class_level` nahi bhejti (81 mein se 0). 81 chapters unhi tabs mein rehte hain.
- Student Choice aur Rapid Fire ke chapter pickers nahi badalte.

### 3. Store reviewer ke login (Phase 1)

| Login | Kis liye | Is login par kya band hai |
| --- | --- | --- |
| A, "pakka" | dono stores ka poora review | PIN badalna, Forgot PIN, Delete account |
| B, "delete" | App Store ka delete test | Forgot PIN |
| C, "delete" | Play Store ka delete test | Forgot PIN |

- Teeno live jeelive.ai par app ke normal sign-up se bante hain (TEST accounts jaise). Naam "TEST" se shuru hota hai, isliye CEO ki ginti se bahar rehte hain.
- **Login A khaali nahi dikhta:** naam, 2–3 chhote chapter test poore (Results, Analysis, Misfire mein kuch dikhe), kuch Rapid Fire rounds, ek dream college. B aur C: naam aur ek chhota poora test.
- **Login A par Delete ya PIN badlo dabane par** ek saaf English line: "This is the review demo account. Its PIN cannot be changed and it cannot be deleted. To test account deletion, use the second login in the review notes."
- **Roktham app ke server par hoti hai,** account ki id se. Phone app ke andar koi number, PIN ya chhupa raasta nahi judta.
- **B ya C delete hone ke baad** us login se app mein sign in band ho jaata hai (har student jaisa). Dobara chalu karna ho to owner panel ka purana "Cancel request" button. Website par us account ko delete nahi karna.
- **Review note** (English, paste karne layak), App Store Connect ke "App Review Information" aur Play Console ke "App access" ke liye:
  - sign in kaise: mobile number + 4-digit PIN, OTP nahi
  - login A kya nahi kar sakta aur kyun
  - delete ke liye kaun sa login
  - Delete account kahan hai (Account → Delete account)
  - support email
- **Number aur PIN** kaam ke end mein owner ko chat mein milte hain. PIN number ke aakhri ankon jaisa nahi hota.
- Roktham students ke server par owner ke agle Publish ke saath pahunchti hai. Preview par turant.

### 4. Students ke mobile number, CEO dashboard ke liye (Phase 1)

- **Kiska number:** har student jiska session website app ke server ke through pakka karti hai: naya sign-up, sign in, ya khula hua app. Purane students agli baar app kholne par jud jaate hain. Rapid Fire ka browser copy bhi isi server se chalta hai.
- **Har student ke liye kya rakha jaata hai:**
  - account id
  - mobile number
  - naam (jo student ne chuna ho)
  - exam
  - pehli baar app mein kab dikha
  - account app se bana ya nahi, aur kab
- **Suraksha:**
  - Number server par taala laga kar rakha jaata hai. Chaabi wahi CEO secret hai jo pehle se save hai. Owner ko kuch naya nahi karna.
  - Number kisi phone ko nahi bheja jaata, log mein nahi likha jaata, analytics events mein nahi jaata.
- **CEO dashboard ke do naye darwaze** (wahi CEO secret, sirf padhna):
  - `GET /api/ceo/signups`: har student ek row. Pages mein, `since` tareekh ke saath.
  - `GET /api/ceo/signups/daily`: har din (IST) kitne naye students app mein dikhe, kitne account app se bane, exam ke hisaab se.
- **"Pehla dost":** student ne app mein aane ke 7 din ke andar jo pehla Rapid Fire dost banaya (Friend Code ya match link se), agar woh pehle se student tha. Yeh andaza hai ki kisne bulaya, isliye naam "pehla dost" hai, "invited by" nahi. Sirf padha jaata hai: dosti ke code mein kuch nahi badalta.
- **Doston ke number aise aate hain:** dost jis pal JEELIVE par aata hai, uska number aur uska "pehla dost" dashboard mein dikhte hain.
- **Number OTP se pakke nahi hain** (app mein OTP nahi hai). Har row mein yeh likha rehta hai.
- TEST accounts aur review logins nishaan ke saath, ginti se bahar.
- **Delete account** par student ki row usi waqt mit jaati hai.
- **Privacy text** (app ke andar aur public page par) mein nayi lines: app ka server mobile number rakhta hai; sirf JEELIVE team dekhti hai; ginti aur account ki madad ke liye; account delete par mit jaata hai. Yeh text app ke andar hai, isliye store build mein hona zaroori hai.
- **Sign in dheema nahi hota:** likhna peeche hota hai. Likhne mein galti ho to student ko kuch nahi dikhta.
- **Is plan mein nahi:** WhatsApp ya SMS bhejna, aur "haan" lena (owner ka faisla).
- Dashboard project ke liye ek chhota note: dono darwaze, unke fields, ek misaal.

### 5. Notifications (Phase 2, store build se pehle)

- **Phone ka hissa (build ke andar):**
  - Ijazat tabhi maangi jaati hai jab student "Notifications on karo" dabata hai: Home par ek baar dikhne wala chhota card, aur Account mein ek switch.
  - Mana karne par app poora chalta hai. Ijazat band ho to "Settings kholo" button.
  - Sign in ke baad aur har baar app khulne par phone apna pata app ke server ko deta hai.
  - Notification dabane par usme bataya hua screen khulta hai.
- **Bhejna:** owner panel mein naya page. Title, message, kaun sa screen khule. Sabko, ya ek exam ke students ko. Pehle "test bhejo".
- **Kharcha:** is raaste mein notification Google (Firebase) aur Apple ke through jaate hain. Dono har message ka paisa nahi lete. Har notification par Emergent credits nahi kat-te.
- **Phone ka hissa dono raaston ke saath chalta hai.** Baad mein Emergent ka managed raasta chahiye ho (jo har student par credits kaat-ta hai), to sirf server badalta hai, phone nahi.
- **Owner se chahiye** (inke bina notification nahi chalte):
  1. Firebase se `google-services.json` (Android app, package `com.emergent.jeelivemobile.kt2g15`).
  2. Firebase ki service account key (server ke liye, secure card mein).
  3. iPhone ke liye: Apple Developer account ki push key (.p8), Key ID aur Team ID (secure card mein).
- **Sirf asli build par chalte hain.** Preview aur Expo Go mein inki jaanch nahi ho sakti. QA se pehle ek build chahiye.

### 6. "Dost ko bulao" (Phase 2, store build se pehle)

- **Contacts ki ijazat maangna allowed hai,** aur yahan maangi jaati hai. **Allowed nahi:** us list ke naam aur number server par rakhna (App Store ka niyam 5.1.2), ya JEELIVE ki taraf se un logon ko message bhejna. Isliye:
  - contact list sirf phone par padhi jaati hai
  - koi naam ya number phone se bahar nahi jaata
  - message student khud bhejta hai
- **Ek screen** (Mission tab aur Rapid Fire ke dost wale hisse se khulta hai):
  1. **"WhatsApp par bhejo":** WhatsApp ka apna chooser (groups, status, kai dost ek saath). Koi ijazat nahi chahiye. Message mein student ka Friend Code aur link.
  2. **"Contacts se chuno":** ek saaf line ke baad ijazat. Har naam ke saamne "Bulao": us dost ki WhatsApp chat khulti hai, message taiyaar. "Sab chuno" nahi hota.
  3. **"Kisne bulaya?":** naya student (account ke pehle 7 din) dost ka code daalta hai. Dono Rapid Fire dost bante hain, aur dashboard mein "kisne bulaya" pakka likha jaata hai.
  4. **"Aapke bulaye N dost jude".**
- **Inaam** (coins / diamonds) ka switch server par hai aur shuru mein band hai. Owner bina phone update ke on kar sakta hai. On hone par inaam tabhi milta hai jab bulaya hua dost sach mein khelta hai, aur roz ki had ke saath. Wajah: app mein OTP nahi hai, to inaam ke liye nakli account ban sakte hain aur dashboard mein galat number bhar sakte hain.
- Ijazat mana ho to raasta 1 poora chalta hai. Ijazat band ho to "Settings kholo" button.

## User flow

**Store reviewer**
1. App kholta hai aur login A se sign in karta hai (mobile number + 4-digit PIN).
2. Poora app dekhta hai: tests, results, Analysis, Misfire, Rapid Fire, Rank.
3. Account → Delete account dabata hai. English line batati hai ki yeh demo account hai aur delete ke liye doosra login hai.
4. Sign out karke login B (App Store) ya C (Play Store) se aata hai. Account → Delete account → number, PIN, DELETE → receipt. Phone sign out ho jaata hai.

**Owner (store ke forms)**
1. Chat se teeno number aur PIN leta hai.
2. Review note App Store Connect aur Play Console mein paste karta hai.
3. Review ke baad B ya C dobara chahiye ho to owner panel mein "Cancel request" dabata hai.

**Student (Class 11 / Class 12)**
1. Aaj wahi list dikhti hai.
2. Jis din website `class_level` bhejti hai, phone agli baar list kholte hi use maanta hai. Koi update nahi.

**CEO dashboard**
1. Dashboard ka server CEO secret ke saath dono darwaze padhta hai.
2. Account id se app ki baaki ginti (active, streak, coins) ke saath jodta hai.

**Phase 2**
1. Notification: owner panel mein likhta hai → "test bhejo" → sabko ya ek exam ko → student notification dabata hai → bataya hua screen khulta hai.
2. Dost ko bulao: student WhatsApp par bhejta hai ya contact chunta hai → dost aata hai aur code daalta hai → "N dost jude" badhta hai → dashboard mein dost ka number aur kisne bulaya.

## UI/UX feel

- **Phase 1 mein student ke screen par kuch naya nahi.** Sirf privacy text ki nayi lines, aur login A ki mana karne wali line.
- Reviewer ke liye lines aur review note English mein. Students ke liye Hinglish, aaj jaisa.
- **Phase 2 ke naye screen app ke maujooda roop mein:** wahi rang, wahi buttons, ek haath se chalne layak, bade touch targets.
- Ijazat (notifications, contacts) kabhi app khulte hi nahi maangi jaati: sirf student ke dabane par, ek saaf line ke baad.
- **Purana kuch nahi hilta:** har pocket apni jagah. Purane screens mein zyada se zyada ek line judti hai.

## Implementation phases

### Phase 1: abhi (sirf preview)

- **Pocket 1:** `class_level` padhna (feature 2).
- **Pocket 2:** students ke number, do CEO darwaze, privacy text, delete par mitna (feature 4).
- **Pocket 3:** teen review login, server ki roktham, review note (feature 3).
- **Pocket 4:** dashboard project ke liye note (feature 1 aur 4).
- Har pocket alag banta hai aur agla tab shuru hota hai jab pichhla jaancha ja chuka ho. End mein ek alag (independent) jaanch.
- **Phone ka wazan:** is phase mein phone ka code bahut kam badhta hai aur 2 % ki line ke andar rehta hai (pichhli naap +105.4 KB, line 107.4 KB). Naap kar bataya jaata hai.
- **Is phase mein nahi:** Publish, build, deployment.
- **Owner ko end mein milta hai:** teeno review login ke number aur PIN, review note, dashboard note.

### Phase 2: store build se pehle (owner ki haan par)

- Notifications (feature 5). Shuru mein owner se Firebase ki file maangi jaati hai.
- "Dost ko bulao" (feature 6).
- Phir: health check, Play Store aur App Store ki readiness jaanch, store ke data forms ke liye lines (mobile number, notifications, contacts).
- Owner ka Publish aur build. Review logins aur naye native hisse asli build par dekhe jaate hain.
- **Phone ka wazan:** yeh phase 2 % ki line paar karta hai (naye native hisse aur do screen). Naapa hua size owner ko bataya jaata hai aur nayi line save hoti hai.

### Phase 3: build ke baad

- Website `class_level` bheje to ek live jaanch TEST account se, aur app ki list se milaan.
- Apne aap jaane wale notifications (AITS ka din khula, result aaya, nayi Matched shift): sirf server, phone update nahi.
- Inaam ka switch, agar owner chahe.
- Website ka export bane to dashboard dono taraf se padhe.
- July 2027 ka update: pehle se likhi list (icon font, Android shrink, aur baaki).

## Assumptions

- **Review login teen hain, do nahi:** har store ke liye apna delete login, taaki ek store ka delete test doosre store ka login na tode.
- **Forgot PIN teeno review logins par band hai:** app mein Forgot PIN bina OTP ke hai, to number jaanne wala koi bhi PIN badal sakta tha.
- **Review login ke number aur PIN** project ke private test notes mein bhi likhe jaate hain (TEST accounts jaise). Phone app aur review note ki file mein nahi.
- **Review accounts live website par likhte hain** (naam, chhote test, Rapid Fire). Owner ka apna account chhua nahi jaata.
- **`class_level`:** sirf 11 ya 12 maana jaata hai. `null` par bhi app ki apni list chalti hai, taaki website ki adhoori bharai se tabs khaali na hon. Kisi chapter ko "bina class" rakhna ho to app ke server ki list badalti hai (Publish).
- **Number kiska:** app mein aane wale sabhi students (owner ka jawab). Jis din yeh students ke server par pahunchta hai, us din se.
- **Number ka istemal:** ginti aur account ki madad. "Haan" nahi li jaati (owner ka jawab), isliye yeh plan WhatsApp ya SMS nahi bhejta. Students tak khabar notifications se jaati hai.
- **Taale ki chaabi CEO secret hai.** CEO secret badalne par purane number tab dobara bharte hain jab student agli baar app kholta hai. Jo student wapas nahi aata, uska number website ke paas rehta hai.
- **Naye darwaze alag hain.** Purane CEO darwaze (overview, users, aur baaki) jaise hain waise rehte hain.
- **"Pehla dost" Phase 1 mein andaza hai.** Pakka "kisne bulaya" Phase 2 ke code box se aata hai.
- **Doston ke number contact list se server par nahi rakhe jaate.** Dost ka number tabhi aata hai jab dost khud JEELIVE par aata hai.
- **"Dost ko bulao" mein "kaun pehle se JEELIVE par hai" nahi dikhta.** Uske liye contact ke number phone se bahar bhejne padte, aur aaj kisi student ko sirf Friend Code se dhoonda ja sakta hai.
- **Inaam shuru mein band:** bina OTP ke nakli accounts ka darr.
- **Notifications ka raasta:** owner ka apna Firebase aur Apple (owner ne Emergent credits ke bina maanga). iPhone ke liye Apple Developer account chahiye (99 USD saal). iPhone ka raasta ek test build par pakka kiya jaata hai.
- **Notifications ka pehla roop:** owner ke likhe message, sabko ya ek exam ko. Apne aap wale Phase 3 mein.
- **Website ki work list is plan mein nahi badalti.** Pichhli baat-cheet ki 8 baatein bhi is plan mein nahi hain.
- **Purane test jo pehle se fail ho rahe hain** (marketing media aur kuch aur) is plan ka hissa nahi. Har pocket apni jaanch aur jin files ko chhuta hai unki jaanch se parkha jaata hai.
- **Kaam ke niyam wahi:** chhote alag pockets; purana kuch nahi tootta; website par likhna sirf TEST / review accounts se; database se kuch delete nahi; owner ke kahe bina Publish, build ya deployment nahi.
- **Kanoon:** mobile number personal data hai. 18 se kam umr ke students ke liye India ke data kanoon (DPDP) mein alag niyam hain. Yeh plan kanooni salah nahi hai; owner apne salahkar se pooch le.
