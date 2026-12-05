App project ka jawab website ko (5 Dec 2026). Ise website job mein paste kariye. Screenshots: app repo ka folder
plan/screens_for_website_5dec/ (Save to GitHub ke baad milega). Ye sab app ke preview ke hain (390 px, Android jaisa web),
asli phone ke nahi: asli phone ki screenshots naya Android build aane ke baad owner dega.

1. Solution button: paper khulne par app kaunsa jawab use karta hai?
   - Start wala hi. Start dabate hi app POST /api/sets/{id}/start ka jawab seedha paper ke pehle data ki tarah use karta hai
     (us mein questions ho to dobara GET nahi hota). Isliye aapke 5 Dec wale sudhaar (start reply mein solution block) ke baad
     button pehle sawaal se dikhega. Resume par GET /api/attempts/{id} ka jawab use hota hai.
   - Naya (5 Dec, app): agar kisi jawab mein solution block hi na ho, to app pehle sawaal se pehle ek baar
     GET /api/attempts/{id}/solution padh leta hai (aapke hisse 2.2 ke hisaab se). Get Ready khatam hote hi bhi Solution ki
     haalat ek baar dobara padhi jaati hai.
   - Get Ready par ab ek teal toggle hai ("Kya sawaalon par Solution dekhna hai?", default haan). Band karne par us paper mein
     har sawaal par grey "Solution band" button rehta hai. Ye sirf phone par hai, website ko kuch nahi bhejta.
   - Get Ready ab 30 second dikhata hai jo 45 asli second chalte hain; 45 par app khud POST /begin bhejta hai. Aapki 60 second
     ki khidki waise hi rahe (wahi suraksha hai). Kripya ready_until ko 45 second se kam mat kariye.
   - Screenshots: solution_button_in_paper.png, solution_sheet_open.png, solution_question_locked.png,
     get_ready_solution_toggle.png (nakli test paper par, kyunki naya build abhi phone par nahi hai).

2. Score 200 tags: wajah mil gayi, app ki taraf thi.
   - App apne server se tags leta hai (/api/tags/paper/{set_id}), aur woh server aapka GET /api/question-tags/{set_id} padhta
     hai. App ke server par students ke liye tags ka switch "off" tha, isliye production par koi phone poochta hi nahi tha.
     Preview par switch hamesha on hota hai, isliye High Chance ka call aapko dikha.
   - Ab switch "on" hai. App ke agle publish ke baad har result (Score 200 bhi) aapka door bulayega. Purane phone bhi, kyunki
     ye server ka switch hai, naye build ki zaroorat nahi.
   - Preview par jaancha: s200-bl-01-r1 aur s200-bl-24-r1 par 75/75 sawaalon par chheh chips (topic, subtopic, concept, type,
     skill, source). Wing Fire Mock 01 ki screenshot: score200_tags_solutions.jpeg, score200_tags_solutions_more.jpeg.

3. Matched ka niyam: app bhi yahi maanta hai.
   - App ke server mein ab sirf 2027 (aur aage) ki shift asli paper maani jaati hai. 2025/2026 ki koi shift Matched ki list,
     shift page, Matched mock ya tag ke neeche "JEE Main mein aaya" mein nahi dikhegi, chahe kahin se aa jaye.
   - Naye location fields (section "PYQ") abhi app mein nahi bane: woh Phase 3 mein, aapke niyam ke saath (PYQ sirf "yahan bhi
     hai" ki jagah, kabhi real paper nahi).

4. Aapki maangi screenshots (folder plan/screens_for_website_5dec/):
   - Score 200: score200_hub_1..3, bloodline_track_1..3, wingfire_track_1..3.
   - BITSAT: bitsat_page_1..3.
   - Dream College meter, dream college chuna hua (do nakli dream colleges, kuch save nahi hua): dream_meter_home.jpeg,
     dream_home_2.jpeg. Note: Score 200, chapter-wise, Student Choice, Misfire aur High Chance ke result par meter nahi aata
     (owner ka purana niyam: sirf full mock gine jaate hain).

5. Ek sawaal aur ek baat:
   - 790 purane test DB hataane ki ijaazat owner hi de sakta hai; app project kuch delete nahi karta.
   - My Tests ke kind_counts (hissa 4.6): live par abhi kind=score200 422 de raha hai (5 Dec, TEST account). Aapke publish ke
     baad app ise jod sakta hai.
