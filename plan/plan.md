# Tejas 200 · Bloodline aur Wing Fire — Super Admin, website aur app connection

Do nayi released question bank (Bloodline "Push to 160" aur Wing Fire "Fly to 200", har ek 1,800 sawaal, 24 published mock) website par aati hain. Super Admin me upload, jaanch, crop aur approval hota hai; students 24 asli mock aur weightage se bane naye paper dete hain.
Website hi paper, attempt aur result ki ek sachchai rakhti hai, aur app ke liye ek pack banta hai taaki app wahi paper, wahi time aur wahi result dikhaye.

## Kiske liye
- **Owner / staff (Super Admin):** files upload karna, import report dekhna, galat sawaal rokna, crop check karna, mock Live karna, weightage paper ki recipe aur samples dekhna.
- **Students (website, aur baad me app):** Bloodline ya Wing Fire ka asli mock ya naya weightage paper dena, 180 minute me, phir marks, solution aur chapter analysis.
- **App team:** ek pack jisse app bina andaaze ke wahi paper, attempt aur result dikhaye.

## Core features aur experience

### 1. Bank import (Super Admin)
- Har series ka apna upload slot. Bloodline: PDF + Excel workbook. Wing Fire: PDF + Wing_Fire_Source_Text.txt (text file pehle se mil chuki hai).
- Pehle dry run, phir "Lagao". Har import ek pehchaan wala version banta hai.
- **Import report har series ki:** 1,800 alag Question ID, 24 published form, har subject 600. Har sawaal: matched / held / unresolved, wajah ke saath. Kul aur istemaal-layak ginti alag dikhti hai.
- ID, subject, chapter, score, options, published key aur teen PDF page — teeno source (PDF, Excel/text) me milaye jaate hain. Asli takraar wala sawaal review me jaata hai aur naye paper me nahi aata.
- Figure ginti: Bloodline 599 diye / 576 credited, Wing Fire 597 / 576. Bloodline ki 23 IDs ki list (BL-02-20 … BL-23-36) quota se bahar wale figure ke liye.
- Question ID hamesha text, leading zero ke saath.

### 2. Crop aur sawaal ki jaanch
- Har sawaal ka 3-inch question block (stem + uska figure), har option ka alag 1.2-inch block (A, B, C, D usi order me), numerical ke liye ek 1.2-inch signed-integer jagah.
- Crop me sirf wahi sawaal / wahi option; key, solution, review notes kabhi candidate picture me nahi.
- Solution ka picture PDF se (Concept, Given/required, steps, Check, Answer, Insight, Shortcut, Common mistakes, Exam route — poore 9 hisse).
- Review screen: Question ID → Excel/text record → PDF ka exact page. Staff "rok do / chhodo" kar sakte hain, wajah likh kar (galat key, figure missing, typography, chapter disagreement, score estimate).
- **Crop acceptance gallery** har series se: lamba stem, chaar options, option me picture, numerical sawaal, ghana figure. Real crop check pass hue bina series Live nahi hoti.

### 3. 24 published mock
- Har series ke 24 asli mock, wahi 75 ID, wahi printed order. 6 hisson me dikhte hain: 01–04 Accuracy baseline, 05–08 Fluency, 09–12 Route recognition, 13–16 Timed selection, 17–20 Mixed transfer, 21–24 Readiness check.
- Har subject 25: pehle 20 single-correct MCQ, phir 5 numerical. 75 sawaal, 300 marks, +4 / −1 / 0, 180 minute.
- Numerical: signed integer, zero bhi jawab, published numerical key se marks.
- Draft → Live baaki series jaisa, owner ke haath me. Live hote hi sab students.

### 4. Weightage paper (naya paper, random nahi)
- Student kisi bhi reference mock (01–24) ke saamne "Naya weightage paper" dabata hai. Machine usi mock ki recipe se naya 75 ka paper banati hai:
  - har subject ki ginti, chapter × 5-point level ki ginti (joint), broad band (Bloodline 53/22 ya 52/23; Wing Fire 23/37/15 ya 22/38/15, har subject ke 5 sawaal 80–85 par),
  - 20 MCQ + 5 numerical har subject, har subject me kam se kam 8 credited figure (target 8),
  - Physics me kam se kam 14, Chemistry 16, Maths 16 chapter family; ek route se ek hi sawaal.
- Usi series ke released sawaal hi; pehle wo jo student ne abhi tak nahi dekhe; ek jaisa stem ya ek jaisa raasta ek paper me nahi; poora combination bhi dohraya nahi jaata.
- Paper attempt se pehle ban kar fix ho jaata hai. Same request dobara = wahi paper. Asli mock ko "naya" bata kar kabhi nahi diya jaata.
- Agar sahi paper ban hi nahi sakta: student ko saaf wajah ("Physics, Rotation, 75–80 level me 1 figure wala sawaal kam"); niyam kabhi dheele nahi kiye jaate.
- Har bane paper ka hisaab staff dekh sakte hain: reference mock, version, 75 ID, chapter × level ginti, subject/format ginti, figure credit, naye vs dekhe hue, dusre hisse (phase) se liye gaye sawaal, author ka anumaanit time.

### 5. Staff ki recipe screen
- Series + reference mock chuno → target vs bana hua: subject, chapter × level, band, format, figure, route, workload.
- Feasibility: kaunsa khana (cell) kam pad raha hai aur kitna — jaise "Physics, ek high-band figure sawaal, X chapter".
- "5 sample banao": alag-alag sahi combination dikhte hain, har ek ka hisaab.
- 2025/2026 ki historic frequency vs bank ki allocated ginti ki tulna (frequency ko ek sawaal ki probability nahi maana jaata).
- Workload (author estimate, 190 internal target) sirf jaankari ke liye dikhta hai. Test hamesha 180 minute ka.
- Ek switch har series: "Weightage paper On/Off".

### 6. Student website
- Naya "Tejas 200" hissa: do card — Bloodline · Push to 160, Wing Fire · Fly to 200.
- Series page: 24 mock, 6 hisson me, har mock par "Shuru karo" (asli) aur "Naya weightage paper".
- Test: wahi purana test player — subject blocks, picture wale sawaal aur options, zoom, numerical box (minus, zero, clear), review flag, ek 180-minute timer, time khatam par apne aap submit.
- Exam ke dauraan level, tags, source page, ID kuch nahi dikhta.
- Result: /300, subject-wise, training goal line (Bloodline 160, Wing Fire 200), har sawaal ka printed answer aur 9-hisse wala solution picture, chapter analysis primary chapter se (secondary/third concept alag dimension).
- My Tests me in attempts ki apni pehchaan: "Bloodline · Mock 07" ya "Bloodline · Weightage paper (Mock 07 recipe)".

### 7. Version safety
- Naya import ya kisi sawaal ka sudhaar purane result ya chal rahe attempt ko nahi badalta — wo apna saved version dekhte hain.
- Kisi sawaal ko rokne par: kaunse asli mock aur recipe par asar hai, wo dikhta hai; wo mock naye attempts ke liye ruk jaata hai jab tak sudhaar na ho.
- Ek sawaal ya ek crop ka sudhaar sirf usi tak; baaki series chalti rahti hai.

### 8. App connection pack
- GitHub par ek pack (website ke `handoff/` me): series list, mock list, paper lena (asli / weightage), attempt shuru / jawab save / resume / submit, result aur solution — real namune (JSON) ke saath.
- Kya dono taraf ek jaisa rehna chahiye: bank version, paper (75 ID ka order, options, recipe), attempt (start, deadline, jawab, submit), result.
- Niyam: purana device naye jawab ko nahi mitata; retry se doosra attempt nahi banta; do baar submit = ek hi result; reload/background par time nahi badhta; doosra user attempt nahi khol sakta.
- Responsibility map (kaun kya rakhta hai), 5 sign-off case ki checklist, aur owner ke khule faisle.

## User flow
1. **Owner (subah):** Super Admin › Tejas 200 › Bloodline me PDF + Excel, Wing Fire me PDF + text upload → dry run → import report → "Lagao".
2. Crop gallery aur held list dekhte hain, zaroorat ho to sawaal rokte/chhodte hain.
3. Recipe screen par 2–3 mock ke samples dekhte hain, "Weightage paper" On karte hain.
4. 24 mock Live karte hain → sab students ko dikhne lagte hain.
5. **Student:** Home › Tejas 200 › Wing Fire › Mock 07 › "Shuru karo" ya "Naya weightage paper" → 180 min test → submit → result, solution, chapter analysis.
6. **App:** pack padh kar wahi doors use karti hai; website par shuru kiya attempt app me wahi paper, jawab aur deadline ke saath khulta hai (aur ulta).

## UI/UX feel
- Website ka abhi ka look hi; koi naya theme nahi. Bloodline ka gehra laal accent, Wing Fire ka naarangi-sunehra accent, sirf cards aur headings me.
- Test player bilkul wahi jo students jaante hain; sawaal aur option poori chaudaai me, saaf aur padhne layak, 390 px phone par bhi.
- Super Admin screens Roman Hinglish me, baaki Super Admin jaisi: report tables, chips (matched / held / unresolved), ek click me sawaal → page.

## Implementation phases

### Phase 1 — abhi banega (raat me, chhote alag pockets, har pocket apni nayi files me)
Har pocket alag check hota hai aur pehle bane kisi hisse ko nahi chhoota. Order:
1. Tejas 200 ka ghar: Super Admin section + student page (Live hone tak students ko kuch nahi dikhta).
2. Upload + dry run + import report + "Lagao" + version.
3. Crop reader (3-inch / 1.2-inch blocks, solution picture) + review screen + rok/chhod.
4. Crop acceptance gallery + Live se pehle crop gate.
5. 24 published mock, Draft → Live.
6. Weightage paper engine (saare joint niyam, naye pehle, combination yaad, kami ki saaf wajah, har paper ka hisaab).
7. Staff recipe screen: target vs bana, feasibility, 5 samples, frequency tulna, workload jaankari, On/Off switch.
8. Student pages: series, mock list, weightage paper, test, result, solution, chapter analysis, My Tests naam.
9. Version safety: rokna / sudhaar / purane attempts surakshit.
10. App connection pack.
11. Poora regression (saare purane suites, ek-ek karke) + testing agent; jo toote wahi theek, phir dobara.

Wing Fire ki asli recipe aur weightage (text file se) par engine raat me hi check hoga. PDF crop aur Bloodline Excel ki asli jaanch owner ke upload ke baad hoti hai; tab tak usi layout ke test PDF par check.

### Phase 2 — owner ke upload ke baad
- Asli files ka import report (dono series), har subject se item-to-page namune, asli crop gallery.
- Asli mock Live, weightage paper On.
- App ke saath ek TEST account par shared run: 5 sign-off case (web par asli Bloodline paper → app me resume; app me Wing Fire weightage paper → web par; reconnect/retry par wahi paper; double submit / expiry / held figure; ek crop ka sudhaar purane attempt ko na chhue).

### Phase 3 — baad me, owner ke kehne par
- Rank / leaderboard ya Dream meter me ginti in series ke liye.
- Print export usi 3-inch / 1.2-inch block naap me.
- Timed pilot se score / workload calibration.
- Owner ka recipe badlav, pehle-baad ki tulna aur audit ke saath.

## Assumptions
- Files owner subah Super Admin me khud upload karenge; agent Drive links se nahi uthata. Upload abhi ke upload raaste se (100 MB tak); koi file badi nikli to sirf isi slot ki limit badhegi.
- Live par upload safe hai: Live dabane tak students ko kuch nahi dikhta. Chahein to pehle preview par ek baar dry run dekh sakte hain.
- "Random" ka matlab plain random nahi: weightage paper hamesha chune hue reference mock ki recipe (chapter × level ginti) se banta hai.
- Phase (01–04 … 21–24) students ko sirf mock ke group naam ki tarah dikhta hai; koi phase assign karne wali cheez nahi banti. Weightage paper poori series ke bank se leta hai, dusre hisse se liya sawaal hisaab me likha jaata hai.
- 190 minute sirf andar ka workload anumaan hai; har test 180 minute ka; workload kisi paper ko nahi rokta.
- Weightage paper ki koi daily limit nahi; same request = same paper. Switch "Weightage paper" shuru me Off, owner samples dekh kar On karte hain.
- Rank nahi, Dream meter me ginti nahi (Phase 3 me owner ke kehne par).
- Solution aur printed answer submit ke turant baad, website ke abhi ke niyam jaisa.
- Sawaal, option aur solution PDF ke picture se dikhte hain; Excel/text sirf milane, chapter, level aur analysis ke liye.
- Result ki level analysis bank ke apne level/score se, sirf submit ke baad.
- Kuch bhi purana nahi badalta: LiveSeries.js, Rapid Fire, AITS, Matched, Student Choice, Misfire, High chance waise hi rehte hain. Koi test owner ke asli account ya live database par nahi chalta.
- Deploy sirf jab owner "deploy" likhein.
