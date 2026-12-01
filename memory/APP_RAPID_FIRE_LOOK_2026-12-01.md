# App ka Rapid Fire naya look (owner ne 1 Dec 2026, 23:13 IST ka screenshot bheja) — yaad ke liye

## Bahar ka button (app ki neeche ki patti, beech mein)
- Ek sthir royal-blue gola, patla neela kinara, halki neeli roshni. Normal phone par 60, chhote phone (340) par 52.
- Gole ke andar wahi sabse pehla neela heera (andar timtimati aag ke saath). Sirf heera ghoomta hai, gola nahi: 8 second mein ek chakkar, clockwise, lagatar, dheere.
- Heera itna chhota ki ghoomte waqt kone gole se bahar na jaayein. Owner ke screenshot mein heera isliye tircha dikh raha hai kyunki photo ghoomte waqt li gayi.
- Neeche naam "ENTER" ki jagah "QUIZ", orange-gold rang, halki aag jaisi chamak. Owner ka faisla: website par bhi "QUIZ".
- Chuna hua ho to button thoda bada dikhe. "Kam animation" setting par heera aur aag ruke rahein.

## Andar ka Arena home (sirf app mein; website par Rapid Fire andar nahi khulta, yahan kuch banana nahi hai)
- Teen dabbon mein beech ka "PHY CHEM MATHS · Revision" dabba hata kar owner ki PCM picture (π, atom, flask, kitaab, sunehra frame) lagi hai.
- Picture ke kone gol kate hain. Na peeche dabba, na upar koi shabd. Teeno ek line mein barabar unche hain.
- Dabane par pehle jaisa chapter chunne wala hissa khulta hai. Screen reader naam: "PHY CHEM MATHS. Revision".
- App ne beech wali PCM picture ke peeche halki sunehri roshni (dheere tez-madhim) ka idea rakha hai. Owner ki "haan" baaki thi.

## Website ka aaj ka haal (1 Dec)
- BANA DIYA (1 Dec, owner: "Abhi bana do, phone ki neeche wali patti mein"): `BottomTabs.js` ab `RapidFireMark` ko `label="Quiz" orb` deta hai → `<i class="quiz-orb">` (60px, 340px tak ke phone par 52px; andar gehra navy, kinare par royal-blue #4F74FF roshni) ke andar wahi `/brand/rapid-fire.png` heera (50px, chhote phone par 43px) `quiz-spin 8s linear infinite` clockwise; gola sthir; label "QUIZ" #F7A928 aag jaisi chamak; reduce-motion par ruka. Play Store link waisa hi. Desktop header ka "Rapid Fire" nahi badla. Test: tests/ui_quiz313.py via tests/runners/quiz_ui.sh (17/17).
- Pehle: `frontend/src/components/BottomTabs.js` → `RapidFireMark`: `/brand/rapid-fire.png` (neela heera + aag), label "Rapid Fire", Play Store link. CSS `app-theme.css` `.bottom-tab-rapid img` (gem-float animation). Desktop header (`Shared.js`) mein bhi yahi `RapidFireMark` hai.
- App ek guide + screenshots + chhoti pictures (heera, heera + doosri aag, PCM) app ke GitHub handoff folder aur owner zip se bhejegi, exact rang, size aur speed ke saath.
