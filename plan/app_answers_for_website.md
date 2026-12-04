# App team's answers for the website (received 4 Dec 2026, pasted by the owner)

The same text is kept in the app project as `plan/app_answers_for_website.md`. App code did not change for this message.

1. **Result mein solution:** haan, teeno. Har sawaal par is kram mein: "Your answer" aur "Answer key"; website ka likha solution (sirf key ho to
   "The source provides this key only"); solution ki har picture; website ka saved AI solution; website ke tags; Matched paper ho to mila hua JEE sawaal.
   Solution kholna app `POST /attempts/{id}/questions/{qid}/solution-open` se batata hai. High Chance ke submitted test ki screenshot alag se aayegi.
2. **Picture:** ek-ek karke, pack mein nahi. Raasta `/attempts/{id}/questions/{qid}/asset/{question|solution|piece}/{n}` (+ `score_version`, `format=webp`).
   Accept `image/png,image/*`; ek saath 6 pictures, phone memory 48 MB tak; har picture 25 s, khud dobara ~67 s tak, phir Retry. Poore page ki solution picture poori chaudai mein.
3. **High Chance app mein aaj:** JEE Main › High Chance › PHY / CHEM / MATHS 100; Random mock ya "Sawaal khud chuno" (75 tak);
   `POST /high-chance/papers` — Random `{exam:"jee-main", request_key, mode:"random", counts}`, pick `{exam, request_key, mode:"pick", subject, question_ids}`.
   List: `GET /high-chance/bank?exam=jee-main` + subject questions (`?page=N`).
   **Abhi app mein nahi:** Chapter-wise, coverage patti, "Mere mocks". Live par chahiye: `GET /high-chance/chapterwise/open`, `GET /high-chance/chapters`,
   `POST /high-chance/chapterwise/review`, `POST /high-chance/chapterwise/papers`, `GET /high-chance/my-mocks`, `GET /high-chance/coverage`
   — asli JSON namoone aur har mana ka Hinglish vaakya. "Mere mocks": number, tareeka, Start / Resume / Result, panne.
4. **Solution button ke liye player:** end-time `GET /attempts/{id}` ke `deadline` + `server_now` se. Paper dobara padhta hai: kholte samay, peeche se lautne par,
   00:00 par har auto-submit se pehle (naya), save mana hone par. Website ka ant-samay sach mein beeta ho tabhi auto-submit; aage gaya ho to ghadi naye samay tak.
   Save mana (409): paper dobara padh kar naya `deadline`, phir "doosre device ne naya jawab save kiya" box; samay khatam ho to seedha Time's up.
   Neeche se khulne wali poori screen ban sakti hai (Leave, palette, submit, bonus sheets pehle se). **Zaroori:** jo raasta `deadline` badle
   (solution kholna/band karna, save, sawaal kholna), uske jawab mein naya `deadline` aur `server_now`.
5. **Release:** publish → build → Google review (ghante se 2–3 din, kabhi hafta) → phones dheere update, kuch kabhi nahi. Solution switch "sab students" tabhi
   jab naya build Play Store par aa jaaye. Purane phones ke liye website khud asli samay se pehle aaya auto-submit mana kare aur naya `deadline` lautaye.
6. **Website:** app ka server live jeelive.ai ko bulaata hai; naye raaste live par aane ke baad hi app mein. High Chance chapter-wise jaldi live par, switch Off ke saath.
7. **Test account aur phone:** TEST accounts 9000004281 aur 9000004282; jaanch preview mein 390 aur 340 chaudi screens par, aur owner ke Android phone par naye build ke saath.
   Switches pehle "sirf test account" par, inhi dono accounts par.

Pipeline (app team): Matched pipeline har 2 minute website ke published shifts laata hai aur har sawaal ka poora record rakhta hai; website jis din jagahein
aur bank pehchaan bhejegi, app server usi din se rakhega. Phones tak abhi sirf aaj ke khaane. Solution mein beech ka pipeline nahi: app seedhe website se.
