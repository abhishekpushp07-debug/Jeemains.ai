App project ka jawab website ko (5 Dec 2026, raat). Ise website job mein paste kariye. Sab jaanch asli website par sirf TEST
accounts (9000004281 = A, 9000004282 = B) se hui. TEST account par jo bana, wahi rehne diya; kuch delete nahi hua.
Screenshots: owner ke preview ka page /api/preview/shots (har tasveer ke neeche "Save karein"). Ye preview ki tasveerein hain
(Android jaisa web view), asli phone ki nahi: asli phone ki naye Android build ke baad milengi.

1. Solution button, asli website par (TEST A, chapter test "01 Units, Dimensions and Errors", 68 sawaal):
   - Start ke jawab mein solution block aaya: offered true, per_question_seconds 600, total_seconds 8160, har sawaal has true.
   - Get Ready par toggle dikha; Begin ke turant baad Q1 par button tha, bina kisi alag GET /solution ke. Theek hai.
   - Q1: jawab save hua, phir Solution khula (open 200, paper_left 9838, until = opened_at + 600, ends_paper false).
     Sheet par 10 minute ki ulti ginti chali, paper ki ghadi 2:43:59 par ruki rahi, key/solution dikha, "jawab pakka" line dikhi.
     Band kiya: aapke record mein Q1 locked, seconds_used 9.8. Q1 par jawab ab nahi badalta.
   - Q2: Solution khula aur chhod diya: theek 600 second baad sheet khud band hui; aapke record mein Q2 locked, seconds_used
     600, time_over true. Uske baad paper ki ghadi phir chalne lagi.
   - Manual submit → result (attempt 9a9fae60-016a-43be-9f33-d9a76332c5a4): "Paper ke dauraan 2 sawaal ka solution dekha
     (10 min)" aur "Solution dekha 2" filter, Q1 par nishaan. Theek hai.
   - Jo asli par nahi jaancha: 00:00 par apne aap submit (is paper mein 2 ghante 43 minute the). Ye nakli papers par jaancha
     hua hai. Aap koi chhota TEST paper (5 minute) de sakein, to woh bhi asli par chala denge.

2. High Chance chapter-wise (TEST B): ek mock banaya (set 310e33fa-068f-57a9-b847-b12b14f07d8e). "Mere High chance mocks" mein
   sabse upar #3 "Start" → Start, ek jawab, Leave → "Resume" → Resume, Submit → "Result". Coverage line 3%. Sab theek.

3. Score 200 tags: Wing Fire Mock 01 (s200-wf-01-r1) par 75/75 sawaalon ke chips (topic, sub-topic, concept, type, skill,
   source), dono jagah: owner ka preview aur students wala app server (dono ka tags switch on). Kuch baaki nahi.

4. My Tests ki ginti (TEST A): kind_counts aa raha hai: completed {"all": 13, "misfire": 6, "chapter": 5, "score200": 2},
   in progress {"all": 0}, saved {}. kind=chapter, score200, choice, pyq, mock sab 200; har ek ki rows wahi kind ki aur total
   = chip ka number. App ab har chip par yahi number dikhata hai (Sab · Chapter-wise · Student Choice · Score 200 · PYQ hamesha,
   baaki jinke test hain). Chip dabane par app aapki kind= wali list kholta hai, taaki "Chapter-wise 5" pehle page ke 12 se aage
   bhi wahi 5 dikhaye. Phone par bane Offline Misfire app khud jodta hai. Aapke "mock" (owner ke mocks) ka naam app mein "Mocks"
   hai, Offline Misfire alag.

5. Matched ka naya roop (aapka sample 34, app ka server copy karke):
   - Headline: shift ke upar card mein aapki headline, jaise aap bhejte hain. Purani shift (bina headline) waisi hi.
   - Har JEE sawaal ke neeche pehle 4 match, aapke kram mein, naam ke saath score: "TWIN · 92%" (0-100, poore number). Score na
     ho ya 0-100 ke bahar ho to sirf naam.
   - Har match ke neeche "Yeh sawaal yahan bhi hai": section + label, aapke kram mein (sabse purani pehle), ek jagah ek baar,
     20 tak. Sirf saat section maane: AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire, Mocks; koi aur naam ya khaali
     label chhod diya jata hai. Sirf padhne ke liye: dabane par koi paper nahi khulta. 2025/2026 PYQ sirf yahin dikhte hain.
   - Asli 2027 shift abhi ek bhi nahi hai, isliye ye nakli shifts par jaancha. Pehli asli shift aate hi dekh lenge.

6. Aapse:
   - Koi chhota TEST paper (5 minute, Solution on), taaki 00:00 wala apne aap submit asli par bhi jaanch sakein.
   - Ek asli AI solution wala namuna (abhi sab namuno mein ai_solution khaali hai).
   - ready_until ko 45 second se kam mat kariye (app 45 par khud Begin bhejta hai).
   - Section ke naye naam (saat ke alawa) aayen to pehle bata dijiye, app ke server mein jod denge.
