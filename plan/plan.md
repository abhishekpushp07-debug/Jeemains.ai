# JEELIVE.AI: Student Choice ke do Target mock (Bloodline, WingFire) aur 4 chhote badlaav

Student Choice mein ek naya hissa aata hai, "Target mocks". Isme do sundar dabbe hain: **Bloodline (push to 160)** aur **WingFire (fly to 200+)**. Dono ek tap mein poora JEE Main jaisa random mock banate hain, apne-apne niyam se, aur High chance ke sawaal bhi lete hain.
Saath mein 4 chhote badlaav: test shuru hote waqt sirf % dikhe, neeche bar ka naam "ENTER", aur Rapid Fire home par do naam badlein.

(Pichhla plan, jo ban chuka hai, `plan/plan_archive_store_pockets_phase1_2.md` mein jaisa tha waisa rakha hai.)

## Kiske liye (Who it's for)

- **JEE Main ke students jinka target 160+ ya 200+ hai:** ek tap mein apne target ke layak poora mock. Chapter ya ginti chunne ki zaroorat nahi.
- **Har student jo test kholta hai:** download hote waqt pictures ki ginti nahi dikhti, to storage ka darr nahi lagta.
- **Rapid Fire khelne wale students:** naam aasaan aur saaf ho jaate hain.
- **Owner:** naye mock ke niyam aur nakshe (sawaal kahan se aate hain) ek hi jagah tay hain. Website sirf sawaal deti hai.

## Core features and experience

### 1. Test shuru hote waqt sirf % (chhota badlaav)

- Test kholte waqt jo download hota hai, wahan ab sirf % aur ek bar dikhta hai. Jaise: "Paper taiyaar ho raha hai · 45%".
- Pictures ki ginti ab kahin nahi dikhti.
- Download ka kaam waisa hi rehta hai. Sirf dikhne wali line badalti hai.

### 2. Neeche bar ka naam "ENTER" (chhota badlaav)

- Neeche bar mein diamond ke neeche likha "RAPID FIRE" ab "ENTER" ho jaata hai.
- Jin phones par iPhone wala bar dikhta hai, wahan bhi "Rapid" ki jagah "Enter".
- Ye nahi badalte: Home ka "rapid fire" dabba aur Rapid Fire ke andar ka bada "RAPID FIRE" naam.

### 3. Rapid Fire home: "Weak cards" ab "Revision cards" (chhota badlaav)

- Upar wing wale diamond ke bagal mein jo "Weak cards" hai, uska naam "Revision cards" ho jaata hai.
- Dabane par wahi khulta hai jo aaj khulta hai. Wahan upar bhi naya naam dikhta hai.

### 4. Rapid Fire home: beech wale dabbe ka naya naam (chhota badlaav)

- Diamond ke neeche teen dabbe hain: Play Friends, Practice Rival, Solo Sprint.
- Sirf beech wala dabba (Practice Rival) badalta hai. Upar "PHY CHEM MATHS" aur neeche "Revision" likha aata hai.
- Dabane par khel wahi rehta hai jo aaj hai. Baaki do dabbe waise hi rehte hain.

### 5. Student Choice: "Target mocks" hissa (bada kaam)

**Kahan:** Student Choice ke upar wale bade card ke theek neeche, ek naya hissa "Target mocks". Isme do bade dabbe hain. Aaj ke raaste ("Sawaal khud chuno", "Random mock", "Mere papers") waise hi neeche rehte hain.

**Dono mock mein ek jaisa:**

| | Bloodline (push to 160) | WingFire (fly to 200+) |
| --- | --- | --- |
| Sawaal | 75: har subject 25 | 75: har subject 25 |
| Numerical | har subject mein 5 (baaki 20 MCQ) | har subject mein 5 (baaki 20 MCQ) |
| High chance se | har subject 3 (kul 9) | har subject 6 (kul 18) |
| Chapter-wise se | har subject 22 | har subject 19 |
| Kaun se chapter | sirf jin chapters mein 30 se zyada sawaal hain | saare chapters |
| Easy sawaal | aa sakte hain | ek bhi nahi (High chance mein bhi nahi) |
| Chapter ka hissa | chapter ke sawaalon ki ginti ke anupaat mein | Easy hatane ke baad bache sawaalon ke anupaat mein |

- **Time:** 3 ghante (Physics 60, Chemistry 40, Maths 80 minute), har sawaal ke subject ke hisaab se.
- **Marks:** sahi +4, galat −1, chhoda 0.
- **Din ki seema nahi:** jitne chahe utne mock (Student Choice ka niyam).
- **Rank nahi.** Result, analysis aur solutions har paper ki tarah milte hain.
- **Dream College meter mein ginte hain,** poore mock ki tarah (owner ka faisla).
- **High chance ke sawaal kam pade** (aaj 0 hain), to bacha hissa chapters se bharta hai, usi mock ke niyam se. Mock hamesha 75 ka banta hai.
- **Naye sawaal pehle:** naya mock un sawaalon ko pehle leta hai jo student ke pichhle Bloodline / WingFire mock mein nahi aaye. Sab dekh liye hon, to sabse pehle dekhe gaye sawaal wapas aate hain.
- **"Easy" ka matlab:** website jis sawaal ko `easy` level deti hai. Jis sawaal par level nahi hai, use Medium maana jaata hai (owner ka #8), isliye wo WingFire mein aa sakta hai.

**Pipeline (kaun kya karta hai):**
- **Website sawaal deti hai.** Har JEE Main chapter-wise sawaal aur har High chance sawaal ki list: subject, chapter, prakaar (MCQ ya numerical) aur level. Options, answer ya solution nahi.
- **App ka server mock banata hai.** Wo niyam lagata hai aur 75 sawaal chunta hai.
- **Website paper banati hai.** Wahi 75 sawaal, mock ke naam ke saath (Bloodline ya WingFire), 3 ghante, +4 / −1 / 0. Uske baad ye aam paper hai: shuru karo, do, result.
- **Naam ka nishaan:** paper par Bloodline ya WingFire ka nishaan rehta hai. Isse Dream meter in mocks ko ginta hai, aur baaki Student Choice papers pehle ki tarah nahi ginte.
- **Level chhupa rehta hai:** test se pehle student ko kisi sawaal ka level nahi dikhta. Level sirf app ke server ke kaam aata hai.
- **Jab tak website ye sawaal aur paper ka darwaza nahi deti,** dono dabbe "Jald aa raha hai" dikhate hain. Website taiyaar hote hi dabbe khud khul jaate hain. Phone update nahi chahiye.
- **Website ke liye ek likhit maang** banti hai: kaun si list, kaun se fields, kaun sa paper door, aur mock ka nishaan. Website apna Dream meter bhi ise gine.

## User flow

**Target mock (Bloodline ya WingFire)**
1. Student Home → Student Choice kholta hai.
2. "Target mocks" mein Bloodline ya WingFire ka dabba dabata hai.
3. Neeche se ek chhoti sheet khulti hai. Usme mock ka banawat dikhta hai: har subject 25 sawaal, 5 numerical, High chance se 3 ya 6, aur 3 ghante. Neeche "Mock banao" button.
4. "Mock banao" dabate hi paper ka shuru wala page khulta hai, kisi bhi paper ki tarah. Download sirf % mein dikhta hai.
5. Test dene ke baad result, analysis aur solutions milte hain. Mock Dream College meter mein ginta hai.
6. Wapas aakar wahi dabba dabane par naya mock banta hai, naye sawaalon ke saath.

**Website taiyaar na ho to**
1. Dono dabbe "Jald aa raha hai" dikhate hain. Dabane par ek line batati hai ki mock jald khulega.
2. Website ke sawaal aate hi agli baar dabbe khule milte hain.

**Rapid Fire**
1. Neeche bar mein diamond ke neeche "ENTER". Dabane par Rapid Fire khulta hai, aaj jaisa.
2. Rapid Fire home par "Revision cards" aur "PHY CHEM MATHS / Revision". Dabane par wahi khulta hai jo aaj khulta hai.

## UI/UX feel

- **Do dabbe, upar-neeche, poori chaudai mein.** Dono Student Choice ke halke screen par gehre, chamakdar card hain:
  - **Bloodline:** gehra khooni laal, ek dhadkan ki line ke saath. Bada naam "BLOODLINE", neeche "push to 160".
  - **WingFire:** aag jaisa narangi-sunehra, pankh aur lau ke saath. Bada naam "WINGFIRE", neeche "fly to 200+".
- Har dabbe mein 3 chhote chip: "75 sawaal", "3 ghante", aur "High chance 9" (Bloodline) ya "No Easy · High chance 18" (WingFire). Ek saaf "Mock banao" button.
- Halki, ek hi baar chalne wali chamak. Phone ki "kam animation" setting par chamak ruk jaati hai.
- App ke maujooda rang aur buttons. Bade touch target, ek haath se chalne layak.
- Har likhai Hinglish mein, aaj jaisi.
- **Purana kuch nahi hilta:** baaki Student Choice screen aur Rapid Fire home waise hi rehte hain. Sirf bataye gaye naam aur ek naya hissa.

## Implementation phases

### Phase 1: abhi (sirf preview, store build se pehle zaroori)

Har pocket alag banta hai. Agla pocket tab shuru hota hai jab pichhla jaancha ja chuka ho.
- **Pocket 1:** test download par sirf %.
- **Pocket 2:** neeche bar "ENTER".
- **Pocket 3:** "Revision cards".
- **Pocket 4:** beech wala dabba "PHY CHEM MATHS / Revision".
- **Pocket 5:** "Target mocks" hissa aur do dabbe, sheet aur "Jald aa raha hai" ke saath.
- **Pocket 6:** app ke server ki pipeline (niyam, chunna, paper banwana).
- **Pocket 7:** Dream meter mein ye mock ginna.
- **Pocket 8:** website ke liye likhit maang.
- End mein ek alag (independent) jaanch.
- Phone ka wazan naap kar bataya jaata hai.
- **Is phase mein nahi:** Publish, build, deployment, aur previews jodna.

### Phase 2: website ke sawaal aane par

- Website list aur paper door banaye.
- Owner ki haan par previews jode jaayein. Asli sawaalon se har mock ki jaanch ho: har subject mein 25, 5 numerical, High chance ki ginti, WingFire mein Easy na ho, aur Bloodline mein sirf 30+ wale chapter.
- Website deploy, owner ka Publish, phir store build.

### Phase 3: baad mein (owner ki haan par)

- Har dabbe par apni pragati: pichhle mock ke score, target (160 ya 200) ki line ke saath, aur sabse achha score.
- Target paar karne par share karne wala card.
- Aur target (jaise 250+) sirf owner ke kehne par.
- Ye phone ka kaam hai. Store build mein na jaaye to July 2027 ke update mein jayega.

## Assumptions

- **"ENTER"** sirf neeche bar ke label mein. Bolne wala label (screen reader) "Enter Rapid Fire" kehta hai.
- **"Revision cards"** sticker par, aur jo sheet wo kholta hai uske upar bhi. Rapid Fire ki baaki "Weak" wali patti waisi hi.
- **Beech wala dabba:** naam "PHY CHEM MATHS", neeche "Revision" (aaj ka "No waiting" hat-ta hai). Khel Practice Rival hi rehta hai.
- **Numerical ginti** poore subject ki hai: High chance ke numerical bhi 5 mein gine jaate hain. Numerical kam pade to MCQ se 25 poore hote hain.
- **Bloodline ke 30+ chapter** kisi subject mein kam pad jaayein, to usi subject ke sabse bade baaki chapters se bharta hai.
- **"Kam pade to chapters se bharo"** dono mock par lagta hai, sirf Bloodline par nahi.
- **Chapter ka hissa** poore ank mein nikalta hai. Bachi kami un chapters ko milti hai jinka hissa sabse bada tha.
- **Naye sawaal pehle** sirf Bloodline / WingFire ke apne mocks se gine jaate hain. Doosre papers ke dekhe sawaal ise nahi rokte.
- **Mock naye niyam se banta hai** sirf naye "Mock banao" par. Pehle bane papers aur chalte test nahi badalte.
- **App ke preview par** owner dono dabbe "SAMPLE" sawaalon se chala kar dekh sakta hai, jaisa Student Choice mein aaj hota hai. Live par sample kabhi nahi dikhta.
- **Previews abhi nahi jode jaate** (owner: "abhi nahi").
- **Kaam ke niyam wahi:**
  - chhote, alag pockets
  - purana kuch nahi tootta
  - database se kuch delete nahi
  - website ka code, switch ya data nahi chhua jaata
  - owner ke kahe bina Publish, build ya deployment nahi
