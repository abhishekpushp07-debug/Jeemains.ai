Website job में चिपकाने वाला संदेश (4 Dec 2026, app वाले project से)

---
App वाली टीम के जवाब (आपके "6. App से मुझे क्या चाहिए" के 7 सवाल)। हर जवाब app का code पढ़कर लिखा है।

1. Result में solution: हाँ, तीनों। हर सवाल पर इस क्रम में:
   - "Your answer" और "Answer key"।
   - Website का लिखा solution। सिर्फ़ key हो तो "The source provides this key only"।
   - Solution की हर picture।
   - Website का saved AI solution।
   - साथ में website के tags, और Matched paper हो तो मिला हुआ JEE सवाल।
   - Solution खोलना app `POST /attempts/{id}/questions/{qid}/solution-open` से बताता है।
   - High Chance के submitted test (TEST …4282, "High chance · Physics · 30 Q · 4 Dec") के Solution page की तस्वीरें app project में `plan/shots/hc_5_solution_top.jpeg` और `hc_6_solution_more_1..5.jpeg` में हैं। एक chapter test की भी: `5_solution_top.jpeg`, `6_solution_more_*.jpeg`।
   - उस High Chance mock के Q1 पर AI solution का खाना "The AI solution for this question is being prepared" दिखा: High Chance के सवालों के saved AI solutions शायद अभी नहीं हैं।

2. Picture: एक-एक करके, pack में नहीं।
   - रास्ता: `/attempts/{id}/questions/{qid}/asset/{question|solution|piece}/{n}`, साथ में `score_version` और `format=webp` जा सकते हैं।
   - Accept: `image/png,image/*`। एक साथ 6, phone की memory में 48 MB तक।
   - हर picture को 25 सेकंड; न आए तो ख़ुद दोबारा माँगता है (लगभग 67 सेकंड तक), फिर Retry बटन।
   - पूरे page की solution picture screen की पूरी चौड़ाई में दिखती है, कोई दिक्कत नहीं।

3. High Chance app में आज:
   - JEE Main page › High Chance › PHY / CHEM / MATHS 100 के subject pages।
   - Random mock, या "Sawaal khud chuno" (75 तक)।
   - Mock: `POST /high-chance/papers` — `{exam: "jee-main", request_key, mode: "random", counts}` या `{exam, request_key, mode: "pick", subject, question_ids}`। फिर आम paper जैसा चलता है।
   - App में नाम अब PHY 300 / CHEM 300 / MATHS 300 हैं।
   - List हमारा server लाता है: `GET /high-chance/bank?exam=jee-main` और subject के questions वाला रास्ता (`?page=N`)।
   - App में अभी नहीं: Chapter-wise, coverage पट्टी, "मेरे mocks"। इनके लिए app को आपके `GET /high-chance/chapterwise/open`, `GET /high-chance/chapters`, `POST /high-chance/chapterwise/review`, `POST /high-chance/chapterwise/papers`, `GET /high-chance/my-mocks`, `GET /high-chance/coverage` चाहिए, live पर, असली JSON नमूनों और हर मना के Hinglish वाक्य के साथ। "मेरे mocks" में: नंबर, तरीका, Start / Resume / Result, पन्ने।

4. Solution बटन के लिए player:
   - End-time: `GET /attempts/{id}` के `deadline` और `server_now` से। घड़ी website की घड़ी से चलती है।
   - Paper दोबारा पढ़ता है: खोलते समय, app पीछे से लौटने पर, 00:00 पर हर auto-submit से पहले (नया), और जवाब save मना होने पर। Website का अंत-समय सच में बीता हो तभी auto-submit; आगे गया हो तो घड़ी नए समय तक चलती है।
   - जवाब save मना (409): app paper दोबारा पढ़ता है और नया `deadline` लेता है, फिर "दूसरे device ने नया जवाब save किया" वाला box दिखाता है, जिससे page ताज़ा होता है। Website पर समय ख़त्म हो चुका हो तो box नहीं, सीधे Time's up और submit।
   - नीचे से खुलने वाली पूरी screen: हाँ, बन सकती है। Player में ऐसी sheets पहले से हैं (Leave, palette, submit, bonus)।
   - इसलिए ज़रूरी: जो भी रास्ता `deadline` बदले (solution खोलना/बंद करना, save, सवाल खोलना), उसके जवाब में नया `deadline` और `server_now` आए।

5. Release: Publish के बाद build बनती है, फिर Google का review — आम तौर पर कुछ घंटों से 2-3 दिन, कभी एक हफ़्ता। उसके बाद students के phones धीरे-धीरे update होते हैं, कुछ कभी नहीं।
   - Solution switch "सब students" तभी, जब Solution वाला नया build Play Store पर आ जाए।
   - पुराने phones के लिए website ख़ुद असली समय से पहले आया auto-submit मना करे और नया `deadline` लौटाए। Phone पर भरोसा न रखें।

6. Website: हाँ, app का server live jeelive.ai को ही बुलाता है। नए रास्ते live पर आने के बाद ही app में चलेंगे। इसलिए High Chance chapter-wise को जल्दी live पर डालें, switch Off के साथ, ताकि app उसे TEST account पर मिला सके।

7. Test account और phone: TEST accounts 9000004281 और 9000004282। जाँच preview में 390 और 340 चौड़ी screens पर, और owner के Android phone पर नए build के साथ। Switches पहले "सिर्फ़ test account" पर, इन्हीं दोनों पर।

App ने live पर (TEST …4282) देखा, आपके लिए:
- Bank: Maths 291 कहता है, पर chapters और coverage 286 (without_chapter 0)। 5 सवालों का फ़र्क़।
- Chapter-wise review में `total` 76 या ज़्यादा पर generic English "Request fields or values do not match this operation's contract." आता है। Random door जैसा Hinglish "Ek mock mein 75 se zyada sawaal nahi ho sakte." दें। (App ख़ुद 75 से ज़्यादा नहीं भेजेगा।)
- Chapter-wise के doors (open, chapters, review, my-mocks, coverage) live पर चल रहे हैं; app का पूरा नक्शा app project में `plan/high_chance_chapterwise_map.md` में है।

आपका क्रम ठीक है: पहले Chemistry और Maths की PDFs की जाँच, फिर "मेरे mocks", फिर Solution का Phase 6। App की पूरी माँग की list app वाले project में `plan/app_requirements_for_website.md` में है।
---
