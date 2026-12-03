# High Chance 900 + JEE Main के हर practice test में "Solution" बटन (पक्का, बिना जोखिम का plan)

दो बड़े pipelines, 10 phases और 100 से ज़्यादा छोटे pockets में:
- **High Chance 900:** Physics 300, Chemistry 300, Math 300 पर Random, chapter-wise, weightage mock और "मेरे mocks", और ग़लत PDF हटाना।
- **Solution बटन:** JEE Main के हर practice test में (AITS को छोड़कर), हर सवाल पर। जितनी देर solution खुला रहे, उतनी देर time रुके, ताकि बच्चा वहीं सीख सके।

हर pocket अकेला बनेगा, अकेला जाँचा जाएगा, और पहले से बनी किसी चीज़ को नहीं छुएगा। App को website से पूरा pack मिलेगा।

## Who it's for
- **Owner (Super Admin):** सवाल डालता है, ग़लत PDF हटाता है, और हर नई चीज़ अपने switch से पहले सिर्फ़ test account पर, फिर सबके लिए खोलता है।
- **JEE Main students (website, फिर app):** mock ख़ुद बनाते हैं। Practice में अटकें तो उसी सवाल पर solution देखकर सीखते हैं।
- **App वाला project:** website से पक्के doors, नियम, नमूने और screens लेकर वही app में बनाएगा। तब तक app आज जैसा चलता रहेगा।

## Core features and experience

### 1. हर pocket का पक्का तरीका (कोई अपवाद नहीं)
1. **पहले पढ़ो, फिर बदलो।** हर pocket से पहले सिर्फ़ वही code पढ़ा जाएगा जिसे वह छूता है। आज वह हिस्सा कैसे चलता है, यह लिखकर पक्का होगा।
2. **छोटा बदलाव।** एक pocket में 1-3 files बदलेंगी। नया काम नई छोटी files में होगा। बड़े पुराने हिस्सों (जैसे player page, जवाब save करने वाला हिस्सा) में सिर्फ़ जुड़ने की जगह बदलेगी।
3. **पुराना रास्ता नहीं बदलेगा।** App जिन रास्तों से चलता है, उनके जवाब वैसे ही रहेंगे। नई बातें सिर्फ़ जोड़ी जाएँगी, कुछ हटाया या बदला नहीं जाएगा।
4. **पुराने data पर कोई लिखाई नहीं।** पुराने papers, attempts या lists पर कोई बड़ा बदलाव (migration) नहीं होगा। जो गिनना है (जैसे mocks के नंबर), वह पढ़कर गिना जाएगा।
5. **हर नई चीज़ switch के पीछे।** Switch की तीन हालतें होंगी: Off → सिर्फ़ test account → सब students। सब शुरू में Off रहेंगे, और Off करते ही उसी पल सब पहले जैसा हो जाएगा। (ग़लत PDF हटाना सिर्फ़ owner का बटन है, उसे switch नहीं चाहिए।)
6. **जाँच सिर्फ़ अलग test database में।** Preview या live का असली data कभी नहीं छुआ जाएगा।
7. **हर pocket के बाद दो जाँचें:**
   - उस pocket की अपनी जाँच।
   - पुरानी सारी जाँचें दोबारा: attempts, जवाब save, timeline, submit, High Chance, Student Choice, Score 200, AITS, Misfire, results।
   - एक भी पुरानी जाँच फ़ेल हुई तो pocket वहीं रुकेगा और अगला शुरू नहीं होगा।
8. **हर phase के बाद** एक अलग, स्वतंत्र जाँचने वाला पूरी जाँच करेगा। उसकी हर बात ठीक होने के बाद ही आपसे अगले phase की हाँ ली जाएगी।
9. **Live पर कुछ भी सिर्फ़ आपकी हाँ से जाएगा।**

### 2. जोखिम और उनका पक्का इलाज
| जोखिम | इलाज |
|---|---|
| Solution से घड़ी रोकते समय पुराना timer या auto-submit गड़बड़ हो | Timer और submit का code नहीं बदलेगा। Solution खुलते ही server paper का अंत-समय उतना आगे करेगा जितना ज़्यादा से ज़्यादा रुक सकता है, और बंद करने पर बचा समय वापस ले लेगा। पुराना सब वैसे ही सही चलेगा। |
| Solution खुला हो और फ़ोन बंद हो जाए या internet चला जाए | सीमा पहले ही अंत-समय में जुड़ी होती है। 10 मिनट बाद server ख़ुद मान लेगा कि solution बंद हो गया। Paper कभी अटका नहीं रहेगा। |
| दो tab या दो device एक साथ | सच सिर्फ़ server की हालत है। एक बार में एक ही solution खुलेगा। हर खोलना और बंद करना "एक ही पल में, एक ही जीते" वाले तरीके से होगा, जैसे आज जवाब save होते हैं। एक ही अनुरोध दोबारा आए तो वही नतीजा। |
| ताला लगने के बाद जवाब बदलना (website, app या किसी और रास्ते से) | ताले की जाँच उसी जगह होगी जहाँ आज जवाब save होता है, उसी एक पल में। मना करने का तरीका वही होगा जो आज "दूसरे device ने बदला" पर होता है, इसलिए पुराना app भी page ताज़ा कर लेगा, अटकेगा नहीं। |
| Solution खुला हो तब दूसरे सवाल हल करना | उस समय server हर जवाब मना करेगा, और screen पर दूसरा सवाल खुलेगा ही नहीं। |
| Solution की pictures पहले से लीक होना | Picture सिर्फ़ उसी सवाल की मिलेगी, सिर्फ़ खोलने के बाद, सिर्फ़ इजाज़त वाले paper में। Paper के साथ पहले से कभी load नहीं होगी। AITS में कभी नहीं। |
| AI का ख़र्च या test के बीच इंतज़ार | Test के दौरान कोई नया AI solution नहीं बनेगा। सिर्फ़ पहले से saved solution दिखेगा। |
| Submit की नई वजह से पुराना app उलझ जाए | Submit की वजह वही पुरानी "time ख़त्म" रहेगी, साथ में एक अलग छोटा निशान "solution का समय पूरा"। |
| App को नए खाने समझ न आएँ | सब नए खाने सिर्फ़ जोड़े जाएँगे। पुराना app उन्हें अनदेखा करके पहले जैसा चलेगा। |
| Analysis में solution का समय सवाल के समय में जुड़ जाए | Server पर solution के खुलने और बंद होने का समय दर्ज होगा, और analysis वह हिस्सा घटा देगा। |
| ग़लत PDF हटाते समय machine बीच में चल रही हो | चलता कदम पूरा होकर रुक जाएगा, उसके बाद उस PDF से कोई नया test या सवाल नहीं बनेगा। |
| High Chance की PDF main JEE Main pages पर भी दिखती हो | Phase 1 का पहला pocket यही जाँचेगा: वह आज कहाँ-कहाँ दिखती है (Upload list, Fix list, Library)। हटाने के बाद वह कहीं नहीं दिखेगी, और वहाँ के बटन उस पर कुछ नहीं बिगाड़ेंगे। |
| PDF हटाने से tags sheet के नंबर खिसकें | Tags sheet download में हर सवाल का id होगा, और upload में id पहले माना जाएगा। सिर्फ़ नंबर वाली पुरानी sheet पर चेतावनी आएगी। |
| Mocks के नंबर या coverage बदलते रहें | नंबर बनने के क्रम से पढ़कर गिने जाएँगे, कोई पुराना record नहीं बदलेगा। Coverage सारे शुरू किए mocks से गिनी जाएगी, इसलिए वह कभी घटेगी नहीं। |
| कोई गड़बड़ live पर पहुँच जाए | Switch Off, उसी पल वापस। Code भी पिछली जगह लौटाया जा सकता है (platform का rollback)। |

### A. High Chance 900
**सवाल कहाँ से (नहीं बदलता):**
- हर subject की एक list है, और हर सवाल पर chapter का नाम होता है।
- PDF chapter-wise हो या mock-wise, यह सिर्फ़ machine के काटने का तरीका है।
- Chapter-wise का मतलब है उन्हीं 300 में से chapters चुनना।

**Owner:**
1. **हर PDF पर "हटाओ":** नई machine वाली PDFs और "Purane uploads", दोनों पर।
   - Confirm box में ठीक गिनती होगी: कितने tests छिपेंगे, list से कितने सवाल जाएँगे।
   - Machine रुक जाएगी, PDF हर जगह से हटेगी, और सिर्फ़ उसी के सवाल list से जाएँगे।
   - Students के बने mock वैसे ही रहेंगे।
   - हर हटाओ और वापस लाओ owner के log में दर्ज होगा।
2. **"हटाए हुए" में "वापस लाओ":** सिर्फ़ उसी "हटाओ" से गए सवाल list के आख़िर में लौटेंगे, अपने chapter, tag और score के साथ।
   - अधूरी PDF वहीं से आगे चलेगी।
   - List 2000 से ऊपर जाती हो तो साफ़ संदेश आएगा।
   - हमेशा के लिए कुछ भी delete नहीं होगा।
3. **"सारे tests list में जोड़ो":** PDF के क्रम में, कोई सवाल दो बार नहीं, नतीजे में गिनती।
4. **Chapters card:** हर chapter की गिनती (MCQ और numerical), "Chapter नहीं दिया" वाले सवाल, और "मिलते-जुलते नाम" की चेतावनी।
5. **Tags sheet download:** id के साथ। सिर्फ़ नंबर वाली पुरानी sheet पर चेतावनी।
6. **नाम:** Physics 300 / Chemistry 300 / Math 300, और owner page पर "~300 sawaal"।

**Student:**
1. **दो बड़े बटन:** "Random mock" (आज वाला, वही व्यवहार) और "Chapter-wise"।
2. **Chapter-wise:** chapters tick करो (search, हर subject में "सब चुनो", हर chapter पर गिनती)। फिर:
   - **"Sawaal khud chuno":** तीनों subjects से, 75 तक।
   - **"Weightage mock":** सिर्फ़ गिनती, पूरे paper की या हर subject की।
3. **पक्का weightage:** हर chapter का हिस्सा list में उसके सवालों के अनुपात से। Rounding में सबसे बड़े बचे हिस्से वाले chapter को अगला सवाल मिलेगा।
4. **"Zyada ×2":** उस chapter का हिस्सा दोगुना। वह chapter कम से कम 1 सवाल देगा, और अपने सवालों से ज़्यादा नहीं।
5. **Review box:** हर chapter से कितने सवाल, कितने नए और कितने दोबारा, कुल marks और समय। "Haan, mock banao" के बाद ही paper बनेगा।
6. **नए सवाल पहले:** हर chapter में पहले वे सवाल जो अभी तक नहीं मिले, फिर सबसे पुराने मिले हुए।
7. **"मेरे High Chance mocks":** #1, #2 … क्रम से। हर mock पर तरीका, सवाल, और Start, Resume या Result।
   - ऊपर गिनती: बने, दिए, best (प्रतिशत और marks)।
   - Coverage: "900 में से 412 मिल चुके", और हर box पर "300 में से 137"।

### B. Solution बटन (सिर्फ़ JEE Main)
**कहाँ होगा:** JEE Main के ये tests:
- chapter-wise tests
- owner के mocks (जो Live exam नहीं हैं)
- PYQ और 2027 Jan Attempt
- Student Choice और High Chance
- Bloodline और Wing Fire
- Misfire Mock
- Matched papers
- Mistake retry

**कहाँ कभी नहीं:**
- AITS का हर दिन, live भी और पुराना (Practice archive) भी।
- "Aage ke AITS" की TEST copies।
- Live exam वाले mocks और Competitions।
- BITSAT और JEE Main के अलावा सारे exams।

**कैसे चलेगा:**
1. **Paper शुरू होने से पहले:** "Get ready" वाली screen पर एक छोटा नियम-card होगा (confirm नहीं): "इस paper में Solution बटन है। खोलते ही उस सवाल का जवाब पक्का हो जाएगा और घड़ी रुकेगी। हर सवाल पर 10 मिनट, कुल … मिनट, फिर paper अपने-आप submit।"
2. **बटन की जगह:** सवाल के card में ऊपर दाएँ, "Single correct · +4/−1" वाली पंक्ति में, Mark for review से अलग पंक्ति पर, ताकि दोनों आपस में न टकराएँ। दबाते ही solution खुल जाता है, कोई confirm नहीं।
3. **खोलने से पहले** उस सवाल का आख़िरी जवाब save होता है, फिर ताला लगता है। Save न हो सके या internet न हो, तो solution नहीं खुलेगा: न घड़ी रुकेगी, न ताला लगेगा।
4. **खुलते ही:**
   - Paper की घड़ी रुकी दिखेगी।
   - दूसरा कोई सवाल न खुल सकता है, न बदल सकता है।
5. **ताला:**
   - पहले दिया जवाब (और उसका confidence) वही रहेगा। न बदल सकता है, न हटाया जा सकता है।
   - जवाब नहीं दिया था, तो सवाल "छोड़ा" ही रहेगा।
   - सिर्फ़ Mark for review बदल सकता है।
6. **Solution sheet में वही होगा जो result page पर मिलता है:** सही जवाब, लिखा हुआ या picture वाला solution, और पहले से saved 10-mark AI solution।
7. **Close दबाने पर** उसी सवाल पर लौटेंगे, और घड़ी वहीं से चलेगी।
8. **हर सवाल पर solution का कुल 10 मिनट:**
   - Sheet पर उलटी गिनती दिखेगी।
   - 10 मिनट पूरे होते ही solution बंद होगा और अगला सवाल खुलेगा। आख़िरी सवाल हो तो सवालों की list (palette) खुलेगी।
   - उस सवाल का solution test में दोबारा नहीं खुलेगा। बटन पर लिखा होगा "Solution result में मिलेगा"।
9. **कुल सीमा:**
   - Solution के लिए कुल समय = 5 घंटे − paper का समय (3 घंटे के paper में 2 घंटे)। यह ख़त्म होते ही test उसी पल अपने-आप submit होगा, चाहे paper का अपना समय बचा हो।
   - यह समय 10 मिनट से कम बचा हो तो sheet पर पहले से लिखा होगा: "इस solution के बाद … मिनट में test submit हो जाएगा"।
10. **बिना solution वाला सवाल:** बटन धुंधला, "इस सवाल का solution अभी नहीं है"। न घड़ी रुकेगी, न ताला।
11. **Reload या दूसरा device:** server की हालत से सही दिखेगा। Solution खुला था तो बचे समय के साथ फिर खुलेगा, सीमा पूरी हो गई हो तो बंद मिलेगा, या test submit मिलेगा।
12. **Switch:**
    - On होते ही बटन पहले से चल रहे papers में भी आ जाएगा।
    - Off होते ही हर paper से हट जाएगा। उस पल कोई solution खुला हो तो वह बंद होगा और बचा समय वापस मिलेगा।
13. **Mistake retry** में घड़ी होती ही नहीं, इसलिए वहाँ solution बस खुलता है। ताला वही रहेगा।
14. **Owner और reviewer के preview** में बटन हमेशा रहेगा, solutions जाँचने के लिए।

**Result और analysis:**
- हर ऐसे सवाल पर "Solution देखा (test के दौरान)" का निशान, और ऊपर "7 सवालों का solution देखा · 23 मिनट"।
- अगर कुल सीमा पूरी होने से submit हुआ, तो साफ़ लिखा होगा: "Solution का समय पूरा होने पर अपने-आप submit"।
- सवाल पर लगा समय solution का समय छोड़कर गिना जाएगा, और solution का समय अलग दिखेगा। Solutions वाले हिस्से में "Solution देखा" का filter होगा।
- Score, rank in class और percentile पहले की तरह बनेंगे, क्योंकि ताले से score ईमानदार रहता है। Misfire में वही जाएगा जो ग़लत या छोड़ा गया।

**Owner page:**
- हर तरह के test का अपना switch (Off / test account / सब), हर एक के आगे एक छोटा वाक्य।
- आज और कुल कितने solution खुले।
- किन सवालों का solution सबसे ज़्यादा खुला, ताकि पता चले बच्चे कहाँ अटकते हैं।

### C. Website पर कैसे दिखेगा, और app तक कैसे पहुँचेगा
- **Website:** High Chance के नए screens अपनी अलग files में बनेंगे। Player में सिर्फ़ तीन जोड़ बदलेंगे:
  - card के ऊपर दाएँ बटन,
  - घड़ी की "रुकी" हालत,
  - ताले वाले सवाल पर options बंद।
  
  Solution sheet और उसकी हालत अलग files में होंगे। Results में सिर्फ़ निशान और filter जुड़ेंगे।
- **App का रास्ता:** app का preview आज live jeelive.ai को बुलाता है। इसलिए app नए doors तभी इस्तेमाल कर सकता है जब website (switches Off के साथ) live पर publish हो, या आपकी इजाज़त से दोनों previews जोड़े जाएँ।
- **App का pack:**
  - हर door और उसके नियम।
  - ग़लती के जवाब और उनके Hinglish वाक्य।
  - Website के code से बने असली JSON नमूने (अलग test database से)।
  - Phone और laptop screens की तस्वीरें।
  - "App को क्या बदलना है, क्या नहीं" की list।
  - नमूने दोबारा बनाने वाली script, ताकि document हमेशा code से मेल खाए।
- **पुराना app बिना बदले चलेगा:**
  - उसमें Solution बटन नहीं दिखेगा।
  - Website पर ताला लगा हो तो app से वह जवाब बदलने पर app वही करेगा जो आज "दूसरे device ने बदला" पर करता है।
  - Solution खुला हो तो app को अंत-समय थोड़ा आगे दिखेगा, इससे कोई नुक़सान नहीं।

## User flow
**Owner, ग़लत PDF:** High chance › subject › PDF पर "हटाओ" › confirm (गिनती पढ़ें) › "हाँ, हटाओ"। ग़लती हो तो "हटाए हुए" › "वापस लाओ"।

**Owner, 300 तैयार करना:**
1. PDF upload करें, machine का काम पूरा होने दें।
2. "Test banao" › "सारे tests list में जोड़ो"।
3. Chapters card देखें, tags sheet (id वाली) download करें, भरें, dry run देखें, फिर "Lagao"।
4. Chapter-wise का switch: test account › जाँच › सब।

**Student, Weightage mock:** JEE Main › High chance › Chapter-wise › chapters tick करें › "Weightage mock" › गिनती, चाहें तो "Zyada ×2" › review › "Haan, mock banao" › paper › result। Mock "मेरे High Chance mocks" में अगला नंबर बनकर जुड़ जाता है।

**Student, Solution:**
1. JEE Main practice paper › "Get ready" पर नियम-card पढ़ें › paper।
2. अटके तो card के ऊपर दाएँ "Solution"। घड़ी रुकती है, solution पढ़ें, फिर Close। जवाब पक्का है, घड़ी फिर चलती है।
3. 10 मिनट पूरे हों तो अपने-आप अगला सवाल खुलता है। Solution का कुल समय ख़त्म हो तो test अपने-आप submit होता है।
4. Result में "Solution देखा" के निशान, और analysis।

**Owner, Solution launch:** Super Admin › Solution बटन › "Chapter-wise tests" को test account पर › अपने test phone से website और app पर जाँचें › "सब" › फिर अगली तरह के test।

## UI/UX feel
- **High Chance:** Student Choice जैसा step-by-step: बड़े बटन, नीचे चिपकी पट्टी में गिनती और "आगे"। Mocks की list Score 200 जैसी, नंबर वाली tiles के साथ। High Chance का अपना रंग बना रहेगा।
- **Solution बटन:**
  - Card के ऊपर दाएँ, बल्ब के निशान और "Solution" शब्द के साथ, हल्के अलग रंग में।
  - Phone पर solution नीचे से पूरी screen पर खुलेगा, laptop पर दाईं ओर की पट्टी में।
  - ऊपर "Time रुका है" और "इस सवाल पर 7:42 बाकी" लिखा होगा, और कुल समय कम हो तो वह भी।
- **ताले वाला सवाल:** छोटा ताला, "Solution देखा · जवाब पक्का", options धुंधले। Mark for review चलता रहेगा।
- **Owner pages** आज जैसे ही रहेंगे। "हटाओ" लाल रंग में, "हटाए हुए" नीचे बंद, switches एक सीधी list में।
- Phone पहले, हल्का और तेज़। Solution सिर्फ़ उसी सवाल का आएगा, chapter list एक बार बनकर याद रहेगी, और mocks की list पन्नों में आएगी।

## Implementation phases
हर phase में कम से कम 10 pockets हैं। हर pocket ऊपर के "पक्के तरीके" से बनेगा। Phase 1 अभी बनेगा, बाक़ी हर phase आपकी हाँ के बाद।

**Phase 1 (MVP, अभी): High Chance owner safety, ग़लत PDF हटाना और 300**
1. **जाँच-pocket (कुछ नहीं बदलेगा):** High Chance की PDF और उसके tests आज कहाँ-कहाँ दिखते और बदल सकते हैं (High Chance page, main Upload list, Fix list, Library, delete), यह लिखकर पक्का करना।
2. नई machine की PDF के लिए "हटाओ" का server रास्ता: machine रोकना, tests छिपाना, सवाल हटाना और उन पर "PDF के साथ गए" का निशान।
3. "Purane uploads" के लिए वही।
4. "हटाओ" से पहले की गिनती का रास्ता, जिससे कुछ बदलता नहीं।
5. "वापस लाओ" का server रास्ता: सिर्फ़ निशान वाले सवाल, list के आख़िर में, chapter, tag और score के साथ, 2000 की सीमा के साथ।
6. वापस आई अधूरी PDF का वहीं से आगे चलना।
7. Main JEE Main pages पर हटाई गई High Chance PDF न दिखे, और वहाँ के बटन उस पर कुछ न करें (pocket 1 के नतीजे के हिसाब से)।
8. हर हटाओ और वापस लाओ owner के log में।
9. Owner page: हर PDF पर लाल "हटाओ", गिनती वाले confirm box के साथ।
10. Owner page: नीचे बंद "हटाए हुए" हिस्सा, "वापस लाओ" के साथ।
11. "सारे tests list में जोड़ो": server रास्ता और बटन।
12. नाम Physics 300 / Chemistry 300 / Math 300 और "~300"।
13. बीच में टकराव: student mock बना रहा हो और PDF हट जाए, तो साफ़ संदेश और ताज़ा page।
14. पूरी जाँच: 300 × 3 सवाल, हटाना, वापस लाना, सब जोड़ना, और सारी पुरानी जाँचें।

**Phase 2: High Chance chapters साफ़ (chapter-wise की नींव)**
1. Chapter के नाम मिलाने का नियम (छोटे-बड़े अक्षर, फ़ालतू space)।
2. हर subject की chapter list और गिनती का रास्ता, जो list बदलने पर ही दोबारा बने।
3. "Chapter नहीं दिया" को सही नाम देना, "Physics" जैसा नक़ली chapter नहीं।
4. Owner chapters card।
5. "मिलते-जुलते नाम" की चेतावनी।
6. Tags sheet download (id, नंबर, chapter, tag, score)।
7. Tags sheet upload में id को पहले मानना।
8. सिर्फ़ नंबर वाली पुरानी sheet पर, अगर list बदली हो, तो चेतावनी।
9. Chapter-wise का तीन-हालत वाला switch, शुरू में Off।
10. High Chance tags का Excel नमूना, नए column के साथ।
11. पूरी जाँच।

**Phase 3: High Chance chapter-wise, server**
1. Weightage का हिसाब, अलग और अकेले जाँचा हुआ: पक्का हिस्सा, rounding, "Zyada ×2" कम से कम 1, chapter की सीमा, हमेशा ठीक कुल गिनती।
2. "नए पहले, फिर सबसे पुराने" का chapter के अंदर चुनाव, सारे शुरू किए mocks की याद से।
3. Students के लिए chapter list का रास्ता (सिर्फ़ खुले subjects)।
4. Review का रास्ता: chapter-wise गिनती, नए और दोबारा, marks और समय, paper बनाए बिना।
5. Weightage mock बनाने का रास्ता: वही request key, वही समय-नियम, वही सुरक्षा-सीमा।
6. तीनों subjects से "khud chuno" वाला paper (75 तक)।
7. हर नए mock पर तरीका दर्ज होना (पुराने बिना बदले "Random" या "Subject" गिने जाएँगे)।
8. Switch का पालन: Off या test account पर सिर्फ़ सही लोगों को रास्ते मिलें।
9. सवाल हट जाए या chapter बदल जाए, तो साफ़ ग़लती और ताज़ा गिनती।
10. पूरी जाँच, इस बात के साथ कि आज के Random और pick रास्ते बिना बदले चलें।

**Phase 4: High Chance chapter-wise, website screens**
1. High Chance page पर दो बड़े बटन।
2. Chapter tick वाला कदम: search, "सब चुनो", गिनती।
3. "Sawaal khud chuno" वाला कदम: चुने chapters के सवाल, बिना options।
4. "Weightage mock" गिनती वाला कदम: कुल और subject-wise, "Zyada ×2"।
5. Review box।
6. Browser में याद, हर student की अलग और Student Choice से अलग।
7. हटे chapter का tick चुपचाप हटना, एक छोटी सी बात के साथ।
8. Phone और laptop पर रूप।
9. हर बटन पर पहचान (testid) और पढ़ने में आसानी।
10. पूरी जाँच।

**Phase 5: "मेरे High Chance mocks" और coverage**
1. Mocks के नंबर, बनने के क्रम से पढ़कर (कोई पुराना record नहीं बदलेगा)।
2. "मेरे mocks" की list का रास्ता: पन्नों में, Start / Resume / Result, score।
3. गिनती का रास्ता: बने, दिए, best।
4. Coverage का रास्ता: 900 और हर subject, सारे शुरू किए mocks से, आज की list पर।
5. List का screen, Score 200 जैसा।
6. ऊपर गिनती और coverage की पट्टी।
7. Boxes पर "300 में से 137"।
8. My Tests बिना बदले चलता है, इसकी जाँच।
9. App से बने mocks भी list में आते हैं, इसकी जाँच।
10. पूरी जाँच।

**Phase 5A (owner, 4 Dec, पहले यह): High Chance "पूरी PDF, AI से"**
Owner के शब्द: "It uploads physics, chemistry, or math, and it becomes the database ... just ask AI to read the complete paper."
Live की जाँच (4 Dec): तीनों list ख़ाली (0 सवाल)। Physics 502 में से 100 page पर रुकी (chapter का निशान solution page पर था); Maths 436 page पढ़ी पर सिर्फ़ 5 page पर सवाल मिले, 3 test "held" (key नहीं मिली); Chemistry "uploading" में अटकी (upload पूरा नहीं हुआ)।
1. **एक बटन:** subject पर "PDF डालो (पूरी पढ़ी जाएगी)"। Chapter-wise / Mock-wise का सवाल नए upload में नहीं।
2. Upload वही पक्का रास्ता (टुकड़ों में, बीच में रुके तो वही PDF दोबारा चुनने पर वहीं से)। अधूरा upload साफ़ दिखे।
3. PDF मिलते ही नया AI reader: हर page की तस्वीर AI पढ़ता है (सवाल, options, MCQ/numerical, छपा नंबर, चित्र का हिस्सा)। Main upload machine और बाकी site की किताबें बिना बदले।
4. Answer key और solution के page पहचानकर नंबर से सवाल से जोड़ना।
5. हर सवाल का chapter AI देगा, NTA JEE Main 2026 syllabus के unit के नाम में (Physics 20 / Chemistry 20 / Maths 14)।
6. जवाब वाले सवाल सीधे subject की list में। जवाब नहीं या साफ़ नहीं, तो "ठीक करो" में page के साथ। कुछ भी चुपचाप नहीं छूटेगा।
7. AI का अपना रोज़ का page budget (owner तय करे), students के AI solution वाले budget से अलग। रुके तो वहीं से आगे।
8. Owner को साफ़ गिनती: "Page 120/502 पढ़े · 340 सवाल मिले · 300 list में · 12 में जवाब नहीं"।
9. "हटाओ" / "वापस लाओ" (Phase 1) इन PDFs पर भी।
10. पूरी जाँच: नकली PDF (सवाल, आख़िर में key, solution), अलग test database, AI की नकली जगह, फिर 2 page असली AI पर।
**हाल (3 Dec, preview में बना, live पर अभी नहीं):** 1–6, 8, 9, 10 बने और जाँचे गए। 7: रोज़ 600 page तय है (owner के बदलने का बटन अभी नहीं)। "ठीक करो" अभी सिर्फ़ दिखाता है (page, नंबर, कारण); वहीं जवाब भरने का बटन अगला pocket। Live की पुरानी 3 PDFs दोबारा "पूरी PDF" से डालनी होंगी (publish के बाद)।



**Phase 6: Solution बटन, server की नींव (students को अभी कुछ नहीं दिखेगा)**
1. **जाँच-pocket (कुछ नहीं बदलेगा):** अंत-समय (deadline) आज किन-किन जगहों पर पढ़ा जाता है (जवाब save, visit, submit, My Tests, app), यह लिखकर पक्का करना।
2. एक ही नियम कि बटन किस paper में होगा: सिर्फ़ JEE Main, और कभी नहीं AITS, TEST copy, Live exam, Competitions।
3. Owner switches हर तरह के test के लिए (Off / test account / सब), शुरू में Off, और नियम हर बार switch की आज की हालत से।
4. एक सवाल का solution देने वाला रास्ता: सही जवाब, solution, saved AI। कभी नया AI नहीं।
5. Solution की picture सिर्फ़ उसी सवाल की, सिर्फ़ खुलने के बाद।
6. "Solution खोलो": आख़िरी जवाब पर ताला, अंत-समय आगे (10 मिनट या कुल बचा समय, जो कम हो), एक बार में एक, दोबारा अनुरोध पर वही नतीजा।
7. "Solution बंद करो": बचा समय वापस, लगा समय दर्ज, 10 मिनट पर अपने-आप बंद, उस सवाल का solution test में दोबारा नहीं।
8. जवाब save पर ताले का पहरा, उसी एक पल में: ताले वाला जवाब या confidence न बदले, सिर्फ़ mark बदले, और solution खुला हो तो कोई जवाब नहीं। मना आज के "दूसरे device" वाले तरीके से।
9. कुल सीमा: समय ख़त्म होते ही उसी पल submit। वजह "time ख़त्म", साथ में "solution का समय पूरा" का निशान।
10. Switch Off होते ही खुला solution बंद और बचा समय वापस।
11. खुलने और बंद होने के समय server पर दर्ज (analysis के लिए)।
12. हर तरह के JEE Main test में अकेली जाँच, और पुरानी attempts, answers, timeline और submit जाँचें बिना बदले।

**Phase 7: Solution बटन, website player**
1. Solution की हालत रखने वाला अलग छोटा हिस्सा।
2. "Get ready" पर नियम-card।
3. Card के ऊपर दाएँ बटन, उसकी हालतों के साथ: चालू, धुंधला, "Internet चाहिए", "Solution result में मिलेगा"।
4. Solution sheet: phone पर पूरी screen, laptop पर दाईं पट्टी।
5. रुकी घड़ी, "Time रुका है", और सवाल की उलटी गिनती।
6. 10 मिनट पर अपने-आप बंद होकर अगला सवाल (आख़िरी सवाल पर palette)।
7. कुल समय कम होने की पहले से चेतावनी, और ख़त्म होते ही submit होकर result page।
8. ताले वाला सवाल: ताला, धुंधले options, Clear बंद, mark चालू।
9. खोलने से पहले बचा जवाब save करना, और save न हो तो solution न खोलना।
10. Reload, दूसरा device, या switch Off: server की हालत से सही दिखना।
11. Mistake retry और owner preview।
12. हर तरह के JEE Main test में browser जाँच, और यह कि AITS और दूसरे exams में बटन बिल्कुल नहीं।

**Phase 8: Solution, result, analysis और owner page**
1. Result में हर सवाल पर "Solution देखा (test के दौरान)"।
2. ऊपर गिनती और समय।
3. "Solution का समय पूरा होने पर अपने-आप submit" का संदेश।
4. सवाल के समय से solution का समय अलग करना, और अलग दिखाना।
5. Solutions में "Solution देखा" का filter।
6. Analysis के रास्ते में नए खाने (सिर्फ़ जोड़े गए, app के लिए)।
7. Misfire में ताले से छोड़ा सवाल सही गिना जाए, दोहराव के बिना।
8. Rank in class, percentile और AITS बिना बदले चलते हैं, इसकी जाँच।
9. Owner switches का page, हर switch के साथ एक छोटा वाक्य।
10. Owner page पर गिनती, और सबसे ज़्यादा खोले गए solutions वाले सवाल।
11. पूरी जाँच।

**Phase 9: App को पूरा pack (website की तरफ़ से)**
1. High Chance 900 का document: doors, खाने, नियम, ग़लतियाँ और Hinglish वाक्य।
2. Solution बटन का document: doors, ताला, 10 मिनट, कुल समय और submit, अंत-समय का व्यवहार, ग़लतियाँ।
3. हर door के असली JSON नमूने, अलग test database में।
4. ग़लती वाले नमूने: ताले वाला जवाब मना, एक के ऊपर दूसरा solution, उस सवाल का 10 मिनट पूरा, AITS में मना, कुल समय पूरा होकर submit।
5. "App को क्या बदलना है, क्या नहीं" की list।
6. Website screens की तस्वीरें (phone और laptop)।
7. Feature sync checklist और README का update।
8. App server की चाबी वाले रास्ते से नए doors की जाँच।
9. App job में चिपकाने के लिए आपका एक छोटा संदेश।
10. नमूने दोबारा बनाने वाली script।

**Phase 10: सुरक्षित launch (आपकी हाँ के साथ)**
1. Publish से पहले की list: सारे switches Off। Students को सिर्फ़ नए नाम दिखें, owner को "हटाओ"।
2. आपकी हाँ पर website का live publish।
3. Live पर owner की छोटी जाँच (आप करेंगे, मैं कदम लिखकर दूँगा)।
4. Live पर ग़लत PDF हटाना (आप)।
5. App वाला project live doors पर app बनाए, switches Off रहें।
6. Test account पर Chapter-wise और पहला Solution switch On।
7. आपके test phone से website और app, दोनों पर जाँच।
8. एक-एक करके "सब students" पर On, सबसे पहले chapter-wise tests।
9. एक दिन की गिनती देखना (owner page)।
10. गड़बड़ हो तो switch Off, उसी पल वापस। फिर memory और PRD का update।

**आगे (इन 10 के बाद, अलग से):** High Chance में "Pakki ginti", Easy/Medium/Hard mix, chapter के दो नाम एक करना, दोहराए सवाल की चेतावनी और हमेशा के लिए delete। Analysis PDF report में "Solution देखा"। आपको Live exam और Competitions समझाना। NEET Life में यही ढाँचा।

**आख़िरी phase (owner, 3 Dec, अभी नहीं): Matched में database के सारे सवाल।** Owner के शब्द: "Dumar cross. We'll take it up in the last phase, not now."
- PYQ, AITS, Student Choice, Bloodline, Wing Fire और High Chance, database का हर सवाल Matched के लिए गिना जाए, सही source (कहाँ से, कौन सा paper, कौन सा सवाल) के साथ।
- Matched का दावा: "इस सवाल की आत्मा पहले से हमारे app पर थी", कुछ guidelines के videos के साथ। जिन सवालों पर दावा होगा, वे memory-based या NTA JEE Main 2027 के January और April attempt से आएँगे, जब भी हों।
- आज Matched सिर्फ़ AITS के question records ("Jod") से जुड़ता है। इसलिए chapter-wise High Chance PDFs JEE Main question records में source बनी रहेंगी (owner, 3 Dec)।

## Assumptions
- **Phases:** आपने 8-10 phases, हर phase में कम से कम 10 pockets माँगे थे, इसलिए 10 phases हैं। सिर्फ़ Phase 1 अभी बनेगा, हर अगला phase आपकी हाँ के बाद।
- **"क्रम से mocks"** का मतलब है student के अपने बनाए mocks, #1, #2 … क्रम से। Owner कोई mock नहीं बनाएगा।
- **High Chance:**
  - Random mock और subject page का व्यवहार नहीं बदलेगा। उनकी "नए पहले" वाली याद आज जैसी (आख़िरी 200 mocks) रहेगी। नए तरीके सारे शुरू किए mocks की याद से चलेंगे। आम student के लिए दोनों एक ही हैं।
  - Weightage mock में किसी chapter के नए सवाल कम पड़ें तो उसी chapter के पुराने सवाल आएँगे, दूसरे chapter से नहीं।
  - "Zyada ×2" यहाँ हिस्सा पक्का दोगुना करता है, Student Choice की तरह सिर्फ़ chance नहीं।
  - बिना chapter वाले सवाल chapter-wise में नहीं दिखेंगे।
  - Chapter के नाम वही रहेंगे जो PDF या tags sheet से आए।
  - PDF के "हटाओ" पर गिनती वाला confirm box आएगा (DELETE टाइप नहीं करना होगा), क्योंकि वहाँ यह बताना ज़रूरी है कि कितने सवाल हटेंगे।
  - "Math 300" आपके शब्दों में रहेगा। "300" नाम का हिस्सा है, असली गिनती अलग दिखती है।
- **Solution:**
  - Solution बटन पर कोई confirm नहीं होगा। "Get ready" पर एक बार नियम दिखेंगे, और बटन card के ऊपर दाएँ Mark for review से अलग पंक्ति पर रहेगा।
  - "20 मिनट" वाली बात हर सवाल के 10 मिनट में आ जाती है, इसलिए अलग से लागू नहीं होगी।
  - Test के दौरान solution में peer की गिनती (कितनों ने सही किया) नहीं दिखेगी, सिर्फ़ result में।
  - Test के दौरान देखे गए solution, result के बाद देखे गए solution से अलग गिने जाएँगे।
- **Switches की तीन हालतें:** Off / सिर्फ़ test account / सब। यह मैंने सुरक्षित launch के लिए जोड़ा है। Test account वही है जो "Aage ke AITS" में इस्तेमाल होता है।
- **Live exam और Competitions** समझाने की बात सारे phases के बाद होगी।
- **Publish:** सब पहले preview पर बनेगा और जाँचा जाएगा। Live पर publish सिर्फ़ आपकी हाँ से होगा। App नए doors तभी इस्तेमाल कर पाएगा जब website live पर हो, या आप दोनों previews जोड़ने की इजाज़त दें।
- मैं app वाले project को सीधे बदल नहीं सकता। उसके लिए pack और आपका चिपकाने वाला संदेश यहाँ से जाएगा।
