# JEELIVE.AI: PCM picture ki sunehri chamak + website ke liye Rapid Fire guide

Do chhote, alag pockets hain. Pehla: Rapid Fire ke home par beech wali PCM picture ke peeche halki sunehri roshni, jo dheere-dheere saans leti hai.
Doosra: Rapid Fire ka naya look (yeh chamak bhi) website tak pahunchana: chhota guide, screenshots, aur wahi pictures jo app istemaal karta hai.

## Kiske liye

- **Students:** Rapid Fire ke home par nazar pehle PCM picture par jaaye, aur use dabayein.
- **Website team:** ek hi jagah se pata chale ki app mein kya badla, kaisa dikhta hai, aur kaun si picture kahan lagani hai.
- **Owner:** ek download le kar website project ko de sakein, bina kuch samjhaaye.

## Core features and experience

### 0. PCM picture ki sunehri chamak (app mein, owner ne "kar do" kaha)

- **Jagah:** Rapid Fire ke home par teen dabbon mein beech wali PCM picture. Wahi jagah jahan pehle baby-pink dabba tha.
- **Roshni:** picture ke peeche halki sunehri. Lagbhag do second mein dheere-dheere tez hoti hai, phir madhim.
  - Picture ke kinaron se thoda bahar tak dikhti hai, par teeno dabbon ki line se bahar nahi jaati.
- **Kya nahi badlega:**
  - picture khud
  - dabba ka size; teeno ab bhi barabar unche, har phone chaudai par
  - dabane par khulne wala chapter chunne wala hissa
- **Kab ruki rahegi:** "kam animation" setting par, ya jab doosra screen upar khula ho. Tab bhi halki roshni ek jagah tiki dikhti hai.
- Dabaya na ja sake (jaise bina internet) to roshni bhi baaki dabbon ki tarah madhim dikhe.

### 1. Guide (seedhi Hinglish, chhota)

**A. Bahar ka button** (app mein neeche ki patti; website par jahan bhi Rapid Fire ka bahar wala button hai)
- **Naam:** "ENTER" ki jagah **"QUIZ"**, orange-gold rang, halki aag jaisi chamak. Website par bhi "QUIZ" hi likha jaye (owner ka faisla).
- **Gola:**
  - sthir, royal-blue roshni wala, patla neela kinara
  - normal phone par 60, chhote phone par 52
- **Heera:**
  - gole ke andar wahi sabse pehla neela heera, andar timtimati aag ke saath
  - 8 second mein ek chakkar, clockwise, lagatar
  - gola nahi ghoomta, sirf heera
  - itna chhota ki ghoomte waqt kone gole se bahar na jaayein
- **Chuna hua ho to:** button thoda bada dikhe.
- **"Kam animation" setting par:** heera ruka rahe, aag bhi.
- Exact rang, size aur speed guide mein number ke saath likhe honge.

**B. Andar ka Arena home** (website par Rapid Fire ka andar ka hissa abhi khulta nahi; yeh sirf record ke liye hai)
- Teen dabbon mein beech ka "PHY CHEM MATHS · Revision" dabba hata diya gaya hai.
- Uski jagah owner ki PCM picture khud hai (π, atom, flask, kitaab, sunehra frame):
  - kone gol kate hue
  - na peeche dabba, na upar koi shabd
- Teeno ek line mein barabar unche hain, har phone chaudai par.
- Picture ke peeche sunehri roshni dheere-dheere saans leti hai (pocket 0).
- Dabane par pehle jaisa hi chapter chunne wala hissa khulta hai.
- Screen reader ke liye naam wahi rehta hai: "PHY CHEM MATHS. Revision".

**C. Website kya na badle**
- Rapid Fire ka khel, uske niyam aur apni baaki screens waise hi rahein.
- Sirf bahar ka button app jaisa ho.

### 2. Screenshots (app preview se, TEST account par, koi naam ya number nahi dikhta)

- **Home ki neeche ki patti:**
  - pass se, gola aur "QUIZ"
  - teen frame, jisse heere ka ghoomna samajh aaye
- **Poori Home** ka neeche wala hissa, taaki patti mein button ki jagah dikhe.
- **Arena home ke teen dabbe:**
  - normal phone aur chhote phone dono par
  - chamak ke saath, roshni tez aur madhim dono haalat mein
- Har screenshot ka naam saaf ho, jaise "01_bahar_button_paas_se".

### 3. Pictures (wahi files jo app chalata hai, owner ki badi asli files nahi)

- Neela heera
- Heera, doosri aag ke saath (dono ko baari-baari halka-gehra karne se aag timtimati hai)
- PCM picture (gol kone kate hue)

### 4. Website tak pahunchana (owner ne dono chune)

- **App ki handoff file:** guide aur screenshots app ke website-handoff folder mein. App ka "Save to GitHub" dabane par yeh bhi saath jaata hai.
- **Owner page par ek download (zip):** guide + screenshots + teeno pictures ek file mein. Sirf owner ke login se khulta hai.

## User flow

1. Owner app ke owner page par "Rapid Fire look · website guide" download dabate hain.
2. Zip website project ko dete hain (ya website app ka GitHub padh leti hai).
3. Website apna bahar wala Rapid Fire button badal kar ek screenshot wapas bhejti hai.
4. App ki taraf us screenshot ko app ke saath milaya jaata hai. Farak ho to ek chhoti list jaati hai.

## UI/UX feel

- **Guide:** do minute mein padha jaa sake. Upar ek line mein "kya badla", phir A / B / C, phir ek chhoti "pictures kahan lagengi" table.
- **Screenshots:** saaf, kata hua hissa. Koi student ka naam, number ya score nahi.
- **Zip:** do folder, "screenshots" aur "pictures", aur upar ek guide file.

## Implementation phases

### Phase 1: abhi (MVP). Sirf yahi banta hai.
Do alag pockets. Ek doosre ko nahi chhoota.
- **Pocket 0, chamak:** PCM picture ke peeche sunehri roshni lagana. Phir jaanchna:
  - teeno dabbe ab bhi barabar unche (bade aur chhote phone par)
  - dabane par chapter wala hissa khulta hai
  - "kam animation" par roshni ruki rehti hai
- **Pocket 1, guide:**
  - guide likhna (A, B, C; exact rang, size aur speed ke saath)
  - chamak lagne ke baad app preview se screenshots lena
  - teeno pictures ke saath sab kuch handoff folder mein rakhna
  - owner page par zip download jodna
- Iske alawa app ka koi look, screen ya khel nahi badalta. Website ka code nahi chhua jaata. Koi deploy nahi.

### Phase 2: website ke badlaav ke baad
- Website ka bheja screenshot app ke saath milana.
- Farak ho to ek chhoti jawab file.

### Phase 3: baad mein
- App ka koi aur look badle to isi guide mein naya hissa aur naye screenshots jud jaayein, taaki website hamesha saath rahe.

## Assumptions

- **Chamak ka rang sunehra hai**, PCM picture ke sunehre frame jaisa. Speed: lagbhag do second mein ek baar tez, ek baar madhim. Picture ke peeche koi naya dabba ya kinara nahi aata.
- **Guide mein sirf Rapid Fire ka aaj ka look hai:** bahar ka button (gola, ghoomta heera, "QUIZ") aur andar ka PCM picture dabba, chamak ke saath. Baaki aaj ke kaam is guide mein nahi hain:
  - "Aage ke AITS" pehle ki jawab file mein ja chuka hai.
  - Leave/Back ka sudhaar aur Score 200 app ke andar ke kaam hain.
- **Pehle aazmaaye gaye look** (aag wala gola, PCM badge, gulabi patti) guide mein nahi aate. Sirf aaj ka aakhri look jaata hai.
- **Website par bhi naam "QUIZ" hoga**, app jaisa.
- **Screenshots** app preview se TEST account par liye jaayenge: normal phone (390) aur chhota phone (340). Naam aur number wala hissa kaat diya jaayega.
- **Pictures** wahi chhoti files hain jo app mein lagi hain, taaki dono jagah ek jaisa dikhe aur website halki rahe.
- **Zip download** sirf owner ke login se khulega, owner page ke baaki downloads ki tarah. Kisi student ko nahi dikhega.
- **Kaam ke niyam wahi:**
  - chhote, alag pockets
  - chamak ke siwa app ka bana hua kuch nahi badalta
  - database se kuch delete nahi
  - website ka code nahi chhua jaata
  - owner ke "deploy" ke bina koi deploy ya build nahi
