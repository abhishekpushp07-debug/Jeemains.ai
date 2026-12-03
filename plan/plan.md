# App में Solution बटन और High Chance 900: पक्की सुरक्षा के साथ (website से)

Website JEE Main के हर practice test में Solution बटन (AITS को छोड़कर) और High Chance 900 बना रही है। App इन्हें website से लेकर phone पर वैसा ही चलाएगा। App ख़ुद कुछ तय नहीं करेगा, और पहले से बना कुछ भी नहीं बिगड़ेगा।

8 phases में 90 से ज़्यादा छोटे pockets हैं। सबसे पहले पुराने app की पक्की सुरक्षा, क्योंकि website का बदलाव आज वाले app पर भी असर डालेगा।

## Who it's for
- **JEE Main students (app पर):**
  - Practice test में अटकें तो उसी सवाल पर solution देखकर सीखें, और उतनी देर घड़ी रुकी रहे।
  - High Chance में chapter-wise और weightage mock ख़ुद बनाएँ।
- **Owner:** सब कुछ website पर चलाते हैं: switches, ग़लत PDF हटाना, chapters, tags। App पर सिर्फ़ students वाला हिस्सा आएगा।
- **Website वाला project:** app की "माँग की list" के हिसाब से पक्का pack देगा: doors, नियम, असली नमूने और screens।

## Core features and experience

### 1. हर pocket का पक्का तरीका (कोई अपवाद नहीं)
1. **पहले पढ़ो, फिर बदलो।** हर pocket से पहले सिर्फ़ वही हिस्सा पढ़ा जाएगा जिसे वह छूता है, और आज वह कैसे चलता है, यह लिखकर पक्का होगा।
2. **छोटा बदलाव।**
   - एक pocket में 1-3 files बदलेंगी, और नया काम नई छोटी files में होगा।
   - Player page, जवाब save करने वाले हिस्से और घड़ी में सिर्फ़ जुड़ने की जगह बदलेगी।
3. **App ख़ुद कुछ तय नहीं करेगा।** ये सब website बताएगी, app सिर्फ़ दिखाएगा:
   - बटन दिखे या नहीं।
   - घड़ी रुके या नहीं।
   - ताला लगा है या नहीं।
   - कितना समय बचा है।
   - Weightage और mocks के नंबर।
4. **कोई बात साफ़ न हो तो बटन नहीं।** Website का खाना न आए, अधूरा हो या अनजाना हो, तो app आज जैसा चलेगा।
5. **अंदाज़े से कोई रास्ता नहीं।** हर door website के pack और live doors से मिलाकर बनेगा। Pack आने तक app में Solution या High Chance 900 का कोई हिस्सा नहीं बनेगा, नक़ली data से भी नहीं।
6. **पुराने रास्ते और पुराना व्यवहार नहीं बदलेंगे।** Manual Submit, जवाब save, Random mock, Student Choice, Score 200, Misfire और AITS वैसे ही रहेंगे।
7. **असली data कभी नहीं।**
   - जाँच सिर्फ़ TEST accounts (…4281 / …4282) पर होगी।
   - Owner का number और students के records नहीं छुए जाएँगे।
   - Database से कुछ delete नहीं होगा।
8. **हर pocket के बाद दो जाँचें:**
   - उस pocket की अपनी जाँच।
   - पुरानी सारी जाँचें दोबारा: attempts, जवाब save, घड़ी, submit, result, Score 200, Student Choice, Misfire, AITS, High Chance।
   - **एक भी फ़ेल हुई तो काम वहीं रुकेगा।**
9. **हर phase के बाद** एक अलग, स्वतंत्र जाँच होगी, फिर आपसे अगले phase की हाँ ली जाएगी। Publish और नई build सिर्फ़ आपकी हाँ से।

### 2. आज का app (code पढ़कर पक्का हुआ)
- **घड़ी:** paper खुलने पर, और app के पीछे से लौटने पर, app website से paper का अंत-समय पढ़ता है, और website की घड़ी से गिनता है। Paper खुला रहे तो बीच में अंत-समय दोबारा नहीं पढ़ा जाता।
- **00:00 पर:** app 0-10 सेकंड रुककर (ताकि सब phones एक साथ न पहुँचें) बचे जवाब भेजता है, फिर paper ख़ुद submit कर देता है।
- **जवाब save मना होने पर:** app paper दोबारा पढ़ता है, फिर "दूसरे device ने नया जवाब save किया" वाला box दिखाता है। उससे page ताज़ा होता है, app अटकता नहीं।
- **Player (सवाल वाली screen):**
  - सवाल के ऊपर बाईं ओर "Q 12 of 75" है, और उसके नीचे "SINGLE CORRECT" और "+4 · −1" के tags।
  - उसी पंक्ति में दाईं ओर तीन गोल बटन हैं: पिछला सवाल, Mark for review का तारा, और अक्षर बड़ा करने वाला।
  - Mark for review दो जगह है: ऊपर तारा, और नीचे की पट्टी में "Mark for review" बटन।
  - "How sure?" (Guess / Unsure / Sure) वाले बटन बाक़ी बटनों की तरह बंद नहीं होते। जवाब दिया हो तो दबाते ही confidence save करने जाते हैं।
  - Bonus में जाने पर main जवाबों पर ताले का एक तरीका आज भी है, जिसमें options बंद होते हैं।
  - Android का back बटन आज "Leave this attempt?" box खोलता है।
- **Code में मिली दो कमज़ोर जगहें:**
  - बचे जवाब भेजने और submit के बीच कोई रोक नहीं है। नया समय आ भी जाए, तो पुरानी submit कोशिश चलती रहती है।
  - App पीछे से लौटे तो घड़ी ताज़ा paper आने से पहले ही 00:00 मान सकती है।

### 3. जोखिम और उनका पक्का इलाज
| जोखिम | इलाज |
|---|---|
| Website पर solution खुलने से अंत-समय आगे जाए, और उसी paper वाला app पुराने समय पर submit कर दे | Phase 1: 00:00 के हर auto-submit से पहले app website से paper का समय दोबारा पढ़ेगा। Website का अंत-समय सच में बीता हो, तभी submit होगा। आगे गया हो तो घड़ी नए समय से चलेगी। |
| Solution बंद होने पर अंत-समय पीछे आए | जवाब save मना हो, सवाल खोलना मना हो, या app पीछे से लौटे, तो जब भी app paper दोबारा पढ़े, नया अंत-समय ले लेगा। असली समय पर submit होगा। |
| पुरानी submit कोशिश, नया समय आने के बाद भी चलती रहे | हर कदम के बीच रोक: नया समय आते ही पुरानी कोशिश वहीं ख़त्म। |
| App पीछे से लौटे और ताज़ा paper से पहले 00:00 मान ले | ताज़ा paper आने तक auto-submit शुरू नहीं होगा। |
| समय दोबारा पढ़ते समय internet न हो या website busy हो | Submit नहीं होगा, थोड़ी देर बाद फिर कोशिश। जवाब phone पर safe रहेंगे। |
| AITS के अंत पर हज़ारों phones एक साथ समय पढ़ें | यह पढ़ना आज के 0-10 सेकंड के फैलाव के अंदर, हर कोशिश में एक बार होगा। Website का हल्का "सिर्फ़ समय" वाला door आते ही उसी से होगा। |
| Phase 1 से पहले वाली builds में यह सुरक्षा न हो | ख़तरा सिर्फ़ तब है जब वही paper website और app पर एक साथ खुला हो। Website का Solution switch "सब students" पर तभी जाए जब Phase 1 वाली build Play Store पर आ चुकी हो। |
| पुराना app ताले वाला जवाब बदलने की कोशिश करे | आज का "दूसरे device" वाला box आएगा, page ताज़ा होगा, और website का पक्का जवाब दिखेगा। App अटकेगा नहीं। |
| नए app में solution खुला हो, और दूसरे सवालों के बचे जवाब website मना कर दे | खोलने से पहले **सारे** बचे जवाब save होंगे, सिर्फ़ उसी सवाल के नहीं। खुले रहते जवाब भेजना रुका रहेगा। कोई जवाब बचा हो, box खुला हो या internet न हो, तो solution नहीं खुलेगा। |
| ताले वाले सवाल पर "How sure?" दबे और website मना करे, तो "दूसरे device" वाला box आ जाए | ताले वाले सवाल पर "How sure?" के बटन नहीं दिखेंगे। Options, number वाला खाना और Clear बंद रहेंगे। |
| ताले के साथ Mark for review भी बंद हो जाए (आज एक ही "बंद" नियम दोनों पर लगता है) | ताले के लिए अलग नियम: दोनों Mark for review (ऊपर तारा और नीचे बटन) चालू रहेंगे, सिर्फ़ जवाब वाले हिस्से बंद। |
| 340 चौड़ी screen पर बटन तीन गोल बटनों से टकराए | Solution बटन उस पंक्ति में नहीं जाएगा। सवाल के card के ठीक ऊपर, दाईं ओर, अपनी अलग पंक्ति में रहेगा। |
| जो paper शुरू वाले page के बिना सीधे खुलते हैं (जैसे बने हुए mocks), उनमें नियम-card छूट जाए | ऐसे paper में पहले सवाल के ऊपर एक बार छोटा नियम-card दिखेगा, जिसे बंद किया जा सके। |
| Phase 1 के बाद समय आगे गया हो, तो दोबारा पढ़ने तक "Time's up" दिखे | आज की तरह 0-10 सेकंड रुककर पढ़ाई होगी। समय आगे गया हो तो "Time's up" हटेगा और paper वहीं से खुल जाएगा। जवाब phone पर safe रहेंगे। |
| "Solution खोलो" website तक पहुँच जाए पर जवाब रास्ते में खो जाए | वही request key दोबारा जाएगी और वही नतीजा आएगा। |
| बटन दो बार दबे | एक ही अनुरोध जाएगा, बटन उतनी देर रुका रहेगा। |
| Solution खुला हो और फ़ोन बंद हो जाए या app पीछे चला जाए | Website 10 मिनट पर ख़ुद बंद करेगी। App लौटते ही website से हालत पढ़ेगा। |
| 10 मिनट पर "बंद करो" internet न होने से न पहुँचे | App उसे बंद मानकर आगे बढ़ेगा, और line आते ही हालत दोबारा पढ़ेगा। Website ख़ुद भी बंद कर चुकी होगी। |
| Solution खुले रहते website पर switch Off हो | Website उसे बंद करके समय लौटाएगी। App अगली बात पर हालत पढ़कर बटन हटा देगा। |
| ग़लत paper में बटन दिखे (AITS, TEST copy, Live exam, Competition, BITSAT) | App अपनी कोई list नहीं रखेगा, website का खाना ही मानेगा। हर ऐसे paper पर "बटन नहीं" की अलग जाँच होगी। App के अपने offline papers में बटन कभी नहीं। |
| सवाल पर लगे समय से solution का समय दो बार घटे | Website के pack में लिखे नियम से ही app समय भेजेगा। |
| Solution की picture पहले से load हो या भारी हो | सिर्फ़ खोलने पर, सिर्फ़ उसी सवाल की, आज के निजी picture वाले रास्ते से। |
| Sheet खुली हो और Android का back बटन दबे | वही होगा जो Close से होता है। Paper से बाहर नहीं जाएँगे। |
| Player में बदलाव से पुराने papers बिगड़ें | सिर्फ़ जुड़ने की जगह बदलेगी, बाक़ी नई files में। हर pocket के बाद सारी पुरानी जाँचें। |
| High Chance में app और website की गिनती अलग निकले | App weightage या नंबर कभी ख़ुद नहीं गिनेगा, website के नंबर ही दिखेंगे। |
| Mock बनाते समय दो mocks बन जाएँ | Request key, और बटन एक बार दबता है। |
| बीच में सवाल, chapter या PDF हट जाए | Website का साफ़ वाक्य दिखेगा और गिनती ताज़ा होगी। हटे chapter का tick चुपचाप हटेगा, एक छोटी सी बात के साथ। |
| Live पर कोई गड़बड़ हो जाए | Website switch Off, और app में अगली बात पर बटन ग़ायब। Code भी platform के rollback से पिछली जगह लौट सकता है। |

### 4. App की माँग: website के pack में ये पक्का होना चाहिए
**Solution बटन:**
1. **Paper के साथ एक साफ़ खाना:**
   - इस paper में Solution है या नहीं, और नहीं है तो क्यों।
   - हर सवाल की हालत: solution है या नहीं, ताला लगा है या नहीं, उसके 10 मिनट पूरे हुए या नहीं।
   - अभी कौन सा solution खुला है, उस सवाल का बचा समय, और solution का कुल बचा समय।
   - रुकी हुई घड़ी पर paper का कितना समय बचा दिखाना है।
   - Website का अभी का समय, और एक version नंबर।
2. **नया अंत-समय हर जवाब में:** खोलना, बंद करना, जवाब save, सवाल खोलना, जो भी अंत-समय बदले, उसके जवाब में नया अंत-समय और website का समय आए।
3. **Doors:**
   - Solution खोलो: request key के साथ, दोबारा भेजो तो वही नतीजा।
   - Solution बंद करो।
   - एक सवाल का solution: सही जवाब, लिखा या picture वाला solution, और saved AI solution।
   - Paper की solution-हालत पढ़ो।
4. **पुराने app के लिए:**
   - एक हल्का "सिर्फ़ समय" वाला door: हालत, अंत-समय और website का समय।
   - Auto-submit का निशान, ताकि website असली समय से पहले आया auto-submit मना कर सके और नया अंत-समय लौटाए।
5. **हर मना का पक्का रूप** (status, खाने और Hinglish वाक्य), इन सब के लिए:
   - ताले वाला जवाब बदलना।
   - दूसरा solution पहले से खुला होना।
   - उस सवाल के 10 मिनट पूरे होना।
   - कुल समय ख़त्म होकर paper submit होना।
   - इस paper में मना होना।
   - Switch Off होना।
   - इस सवाल का solution न होना।
   - Paper पहले ही submit होना।
6. **खुले रहते क्या चलता है:** सवाल के समय वाला door, सवाल खोलना और Mark for review, साफ़ लिखा हो।
7. **ख़ास हालत:**
   - "Get ready" वाले मिनट में बटन।
   - Bonus वाले सवाल।
   - बिना घड़ी वाला Mistake retry।
8. **Pictures:** सिर्फ़ खोलने के बाद, उसी सवाल की, आज के picture रास्ते से। Size और format भी लिखा हो।
9. **Submit और result के खाने:**
   - "solution का समय पूरा" वाले निशान का नाम।
   - हर सवाल पर "test के दौरान देखा"।
   - कुल गिनती और मिनट।
   - Solution का समय छोड़कर सवाल का समय।
   - Filter।
10. **सवाल पर लगा समय:** solution खुला हो तब app उस सवाल को "screen पर" गिने या नहीं।
11. **असली JSON नमूने** हर ठीक और हर मना वाले हालत के, website के code से। साथ में website के phone screens की तस्वीरें।
12. **Live पर दोनों TEST accounts** हर switch की "सिर्फ़ test account" हालत में हों।

**High Chance 900:**
1. **Doors:**
   - हर subject की chapter list और गिनती (MCQ और numerical), list के version के साथ।
   - Paper बनाए बिना review।
   - Weightage mock बनाओ (request key)।
   - "Sawaal khud chuno" (75 तक)।
   - "मेरे mocks": नंबर, तरीका, Start / Resume / Result, पन्नों में।
   - गिनती: बने, दिए, best।
   - Coverage: 900 में से, और हर subject में 300 में से।
   - Chapter-wise switch की हालत।
2. **मना होने के हालत:** सवाल हट गया, chapter बदल गया, PDF हट गई, list बीच में बदल गई। हर एक के Hinglish वाक्य और नमूने।
3. **पक्की बातें:** नाम website से आएँ (Physics 300 / Chemistry 300 / Math 300), और Random mock का व्यवहार न बदलने की बात लिखी हो।

### 5. Solution बटन, app में (कैसा चलेगा)
- **कहाँ:**
  - सिर्फ़ वहाँ, जहाँ website उस student के उस paper के लिए "हाँ" कहे।
  - Website का switch "सिर्फ़ test account" हो तो app में भी सिर्फ़ test account को दिखेगा।
  - Switch "सब" हो तो नए app में सबको। पुराने app में बटन नहीं दिखेगा।
- **शुरू से पहले:** paper के शुरू वाले page पर एक बार छोटा नियम-card, website के शब्दों में। कोई confirm नहीं।
- **बटन:**
  - सवाल के card के ठीक ऊपर, दाईं ओर, अपनी अलग पंक्ति में।
  - "Q 12 of 75", tags और तीन गोल बटनों (पिछला, Mark का तारा, अक्षर) वाली पंक्ति अपनी जगह रहेगी, कुछ नहीं खिसकेगा।
  - बल्ब के निशान और "Solution" शब्द के साथ।
  - दबाते ही खुलेगा।
- **जो paper सीधे खुलते हैं** (शुरू वाले page के बिना), उनमें पहले सवाल के ऊपर एक बार छोटा नियम-card दिखेगा, जिसे बंद किया जा सके।
- **खुलने पर:**
  - नीचे से पूरी screen पर sheet खुलेगी।
  - ऊपर "Time रुका है" और "इस सवाल पर 7:42 बाकी"। कुल समय कम हो तो वह भी दिखेगा।
  - नीचे वही solution जो result page पर दिखता है: सही जवाब, लिखा या picture वाला solution, और saved AI solution।
- **Close दबाने पर** उसी सवाल पर लौटेंगे और घड़ी चलेगी। सवाल पर ताला दिखेगा:
  - options और number वाला खाना धुंधले।
  - Clear बंद।
  - "How sure?" नहीं दिखेगा।
  - दोनों Mark for review (ऊपर तारा और नीचे बटन) चालू।
- **10 मिनट पूरे होने पर** solution अपने-आप बंद होगा और अगला सवाल खुलेगा।
  - Subject का आख़िरी सवाल हो तो अगले subject का पहला सवाल।
  - पूरे paper का आख़िरी सवाल हो तो सवालों की list।
  - उस सवाल का बटन फिर "Solution result में मिलेगा" कहेगा।
- **Sheet खुली हो तो Android का back बटन** Close का काम करेगा, "Leave this attempt?" नहीं खुलेगा।
- **कुल समय:** कम बचा हो तो खोलने से पहले चेतावनी दिखेगी। ख़त्म होते ही paper submit होगा और result page खुलेगा।
- **Result में:**
  - हर ऐसे सवाल पर "Solution देखा (test के दौरान)"।
  - ऊपर गिनती और मिनट।
  - कुल समय से submit हुआ हो तो उसका संदेश।
  - "Solution देखा" का filter।
  - Solution का समय छोड़कर सवाल का समय।

### 6. High Chance 900, app में (कैसा चलेगा)
- आज का Random mock और subject pages वैसे ही रहेंगे।
- **दो बड़े बटन:** "Random mock" और "Chapter-wise"। Chapter-wise सिर्फ़ website का switch खुला होने पर दिखेगा।
- **Chapter-wise:**
  - Chapters tick करो: search, "सब चुनो", हर chapter पर गिनती।
  - फिर "Sawaal khud chuno" (75 तक) या "Weightage mock" ("Zyada ×2" के साथ)।
  - Review box में website के नंबर दिखेंगे, और "Haan, mock banao" के बाद ही paper बनेगा।
- **"मेरे High Chance mocks":**
  - #1, #2 … क्रम से, हर mock पर Start / Resume / Result।
  - ऊपर बने, दिए और best की गिनती।
  - Coverage: "900 में से …", और boxes पर "300 में से …"।
- Owner वाले हिस्से app में नहीं आएँगे।

## User flow
**Student, Solution:**
1. JEE Main practice paper खोलें, नियम-card पढ़ें।
2. अटकें तो "Solution" दबाएँ। घड़ी रुकती है।
3. पढ़कर Close दबाएँ। जवाब पक्का हो जाता है और घड़ी फिर चलती है।
4. 10 मिनट पर अगला सवाल अपने-आप खुलता है। कुल समय ख़त्म हो तो paper अपने-आप submit होता है।
5. Result में "Solution देखा" के निशान।

**Student, High Chance:** JEE Main › High chance › Chapter-wise › chapters tick करें › "Weightage mock" या "Sawaal khud chuno" › review › "Haan, mock banao" › paper › result। Mock "मेरे High Chance mocks" में अगला नंबर बनता है।

**Owner:**
1. Phase 1 के बाद Publish और नई Android build बनाएँ।
2. Website live पर आए, सारे switches Off रहें।
3. Website पर switch "सिर्फ़ test account" करें। App की जाँच TEST account पर होगी।
4. App की हर अगली build के बाद website पर एक-एक करके "सब"।

## UI/UX feel
- Player आज जैसा रहेगा।
- **बटन:** हल्के अलग रंग में, बल्ब के साथ, 44 point से छोटा नहीं। 340 चौड़ी screen पर भी Mark for review से नहीं टकराएगा।
- **Solution sheet:** पूरी screen पर, ऊपर "Time रुका है" की पट्टी और उलटी गिनती।
- **ताले वाला सवाल:** छोटा ताला, "Solution देखा · जवाब पक्का", options धुंधले।
- **High Chance:** अपने आज के रंग में। Steps Student Choice जैसे, mocks की list Score 200 जैसी।
- Website के Hinglish वाक्य जैसे के तैसे दिखेंगे। Screen reader के नाम और बड़े अक्षरों पर भी साफ़।

## Implementation phases
सिर्फ़ Phase 1 अभी बनेगा। हर अगला phase आपकी हाँ के बाद। Phase 2 से आगे का काम website का pack आने और website के live होने (switches Off) के बाद ही शुरू होगा।

**Phase 1 (MVP, अभी): पुराने app की पक्की सुरक्षा, जाँच और माँग**
1. **जाँच (कुछ नहीं बदलेगा):** player में जुड़ने की हर जगह लिखकर पक्का करना:
   - घड़ी, 00:00 का submit, save, सवाल खोलना, box।
   - Get-ready, bonus का ताला, शुरू वाला page।
   - Card के ऊपर की पंक्ति, दोनों Mark for review, "How sure?", Android का back बटन, palette।
   - कौन से papers शुरू वाले page के बिना सीधे खुलते हैं।
2. **जाँच:** app में अंत-समय कहाँ-कहाँ पढ़ा या दिखाया जाता है: player, My Tests, शुरू वाला page, Live, offline।
3. **जाँच:** website के हर मना पर app आज क्या करता है: save, सवाल खोलना, submit, सवाल का समय, begin, bonus।
4. **जाँच:** सवाल पर लगे समय की गिनती, और result page का solution वाला हिस्सा व आज के High Chance screens, जो आगे reuse होंगे।
5. **सुरक्षा:** auto-submit से पहले website से समय दोबारा पढ़ना, और सच में बीता हो तभी submit।
6. **सुरक्षा:** नया समय आते ही पुरानी submit कोशिश वहीं ख़त्म।
7. **सुरक्षा:** app पीछे से लौटे तो ताज़ा paper आने तक auto-submit नहीं।
8. **सुरक्षा:** जवाब save मना होने पर जो paper दोबारा पढ़ा जाता है, उसका अंत-समय भी लेना।
9. **सुरक्षा:** समय न पढ़ पाए तो submit नहीं, फिर कोशिश, जवाब phone पर safe।
10. **जाँच:** manual Submit और AITS का अंत पहले जैसा, सिर्फ़ एक हल्की पढ़ाई ज़्यादा।
11. **नई जाँच** (TEST account पर, समय सिर्फ़ जाँच के अंदर बदला जाएगा):
    - समय आगे गया तो submit नहीं।
    - समय पीछे आया तो सही समय पर submit।
    - Internet गया तो submit नहीं, लौटने पर होगा।
    - पुरानी कोशिश रुकती है।
12. **सारी पुरानी जाँचें।**
13. **"App की माँग" document:** Solution वाला हिस्सा।
14. **"App की माँग" document:** High Chance 900 और पुराने app वाला हिस्सा।
15. **आपके लिए website job में चिपकाने वाला छोटा संदेश।**
16. **स्वतंत्र पूरी जाँच,** फिर आपसे Publish और नई Android build की हाँ।

**Phase 2: Pack का मिलान (सिर्फ़ पढ़ना, app में कुछ नया नहीं)**
1. Pack को app की माँग से मिलाना। जो कमी हो, वह website को वापस भेजी जाएगी।
2. Switch Off पर TEST paper में खाना "नहीं" आए।
3. Switch "test account" पर खाना "हाँ" आए।
4. हर तरह के paper में "हाँ" आए: chapter-wise, owner mocks, PYQ, Student Choice, High Chance, Bloodline, WingFire, Misfire, Matched, Mistake retry।
5. "नहीं" आए: AITS (live और पुराने दिन), TEST copies, Live exam, Competitions, BITSAT।
6. खोलो और बंद करो: दोबारा अनुरोध पर वही नतीजा, और हर जवाब में नया अंत-समय।
7. हर मना का असली रूप नमूनों से मिलाना।
8. 10 मिनट पर अपने-आप बंद होना और कुल सीमा, TEST paper पर।
9. Phase 1 वाला app TEST account पर: website पर solution खोलने से phone पर कोई जल्दी submit नहीं।
10. पुराने app से ताले वाला जवाब: box, ताज़ा page, अटकना नहीं।
11. Picture और सवाल के समय का नियम पक्का।
12. मिलान की report, फिर Phase 3 की हाँ।

**Phase 3: Solution की नींव (अभी कोई screen नहीं, students को कुछ नहीं दिखेगा)**
1. Website का खाना पढ़ने वाला अलग हिस्सा। अनजाना या अधूरा खाना आए तो "नहीं"।
2. Solution की हालत, website की घड़ी से।
3. "खोलो": request key और एक ही अनुरोध।
4. "बंद करो": 10 मिनट पर बंद होना, और न पहुँचे तो हालत दोबारा पढ़ना।
5. खोलने से पहले सारे बचे जवाब save।
6. खुले रहते जवाब भेजना रुका रहे।
7. घड़ी: खुले रहते थमी, बंद होते ही नया अंत-समय। खुले रहते app का अपना auto-submit कभी नहीं, पर website का submit माना जाए।
8. सवाल के समय की गिनती pack के नियम से।
9. App पीछे जाए, फ़ोन बंद हो या दूसरा device हो: लौटते ही हालत पढ़ना।
10. Switch बीच में Off हो जाए।
11. Get-ready, bonus और Mistake retry के नियम।
12. जाँच TEST account पर live doors से, फिर सारी पुरानी जाँचें।

**Phase 4: Solution के screens, player में**
1. शुरू वाले page और get-ready वाले मिनट में नियम-card। सीधे खुलने वाले papers में पहले सवाल के ऊपर एक बार।
2. बटन की जगह: card के ठीक ऊपर, अपनी अलग पंक्ति में। 340 और 390 चौड़ी screens पर जाँच कि ऊपर की पंक्ति में कुछ न खिसके।
3. बटन की हालतें: चालू, धुंधला, "Internet चाहिए", "Solution result में मिलेगा"।
4. Sheet: "Time रुका है", उलटी गिनती, कुल समय।
5. Sheet में result page वाला solution हिस्सा।
6. Picture: सिर्फ़ खुलने पर, load होने और ग़लती की हालत के साथ।
7. Close के बाद ताले वाला सवाल: ताले का अलग नियम, जिसमें options, number वाला खाना और Clear बंद, "How sure?" छिपा, और दोनों Mark for review चालू। Bonus वाला ताला और "Time's up" वैसे ही रहें।
8. 10 मिनट पर अगला सवाल: subject के अंत पर अगला subject, और paper के अंत पर सवालों की list।
9. कुल समय की चेतावनी, फिर submit और result।
10. Android back बटन और swipe पर वही, जो Close पर।
11. Screen reader के नाम, 44 point, बड़े अक्षर।
12. हर paper type पर TEST account जाँच, और AITS, TEST copies, BITSAT में बटन नहीं। फिर पुरानी और स्वतंत्र जाँच।

**Phase 5: Result और analysis**
1. हर सवाल पर "Solution देखा (test के दौरान)"।
2. ऊपर गिनती और मिनट।
3. कुल समय से submit का संदेश।
4. Solutions में filter।
5. Solution छोड़कर सवाल का समय, और solution का समय अलग।
6. Phone पर रखी result की copy में भी निशान।
7. Series analysis और Performance pages बिना बदले।
8. Misfire में ताले वाला छोड़ा सवाल सही गिना जाए।
9. Rank, percentile और AITS बिना बदले।
10. पूरी और स्वतंत्र जाँच।

**Phase 6: High Chance chapter-wise**
1. High Chance doors का TEST account पर मिलान।
2. दो बड़े बटन, और Random mock वैसा ही।
3. Chapter-wise सिर्फ़ website के switch पर।
4. Chapter tick: search, "सब चुनो", गिनती।
5. Chapter list याद रहे, और website का version बदले तो ताज़ा हो।
6. "Sawaal khud chuno" (75 तक)।
7. Weightage mock और "Zyada ×2", गिनती website से।
8. Review box।
9. "Haan, mock banao": request key, और बीच में list बदले तो साफ़ वाक्य।
10. हटे chapter का tick हटना।
11. Tick की याद हर student की अलग, और Student Choice से अलग।
12. जाँच, साथ में Random mock, subject pages और Student Choice बिना बदले।

**Phase 7: "मेरे High Chance mocks" और coverage**
1. List, पन्नों में।
2. Score 200 जैसी नंबर वाली tiles, तरीके के साथ।
3. Start / Resume / Result।
4. ऊपर गिनती की पट्टी।
5. Coverage: 900 में से।
6. Boxes पर "300 में से …"।
7. App और website, दोनों से बने mocks list में।
8. खाली, load होने और ग़लती की हालत।
9. My Tests बिना बदले।
10. पूरी और स्वतंत्र जाँच।

**Phase 8: सुरक्षित launch (हर कदम आपकी हाँ से)**
1. Publish से पहले की list।
2. Publish और नई Android / iOS build (Publish बटन से)।
3. आपके असली phone पर TEST account से जाँच (मैं कदम लिखकर दूँगा)।
4. Website पर switch "test account", और app वाली जाँच।
5. Build Play Store पर आने के बाद ही "सब", सबसे पहले chapter-wise tests पर।
6. फिर एक-एक तरह के test पर "सब"।
7. High Chance chapter-wise पर "सब"।
8. पहले दिन की गिनती website के owner page पर देखना।
9. गड़बड़ हो तो website switch Off, और app में अगली बात पर बटन ग़ायब।
10. Memory और PRD का update।

## Assumptions
- **Switch:** सिर्फ़ website का switch चलेगा (आपका फ़ैसला)। App का अपना switch नहीं होगा।
- **क्रम:** पहले Solution, फिर High Chance 900, क्योंकि आपने Solution को सबसे बड़ी चीज़ कहा। यह फ़ैसला आपने मुझ पर छोड़ा था।
- **जाँच कहाँ होगी:** website live पर आएगी (switches Off), फिर TEST account से (आपका फ़ैसला)।
- **Phase 1 की जाँच में** website का समय आगे या पीछे होने की हालत सिर्फ़ जाँच के अंदर बनाई जाएगी, TEST account के paper पर। App में कुछ नक़ली नहीं डाला जाएगा, और website पर TEST account के सिवा कुछ नहीं लिखा जाएगा।
- **00:00 का दोबारा पढ़ना** आज के paper वाले door से होगा, जब तक website हल्का "सिर्फ़ समय" वाला door न दे। इससे AITS के अंत पर हर phone की एक हल्की पढ़ाई बढ़ेगी, आज के 0-10 सेकंड के फैलाव के अंदर।
- **पुरानी builds** में यह सुरक्षा नहीं होगी। इसलिए "सब students" तभी, जब Phase 1 वाली build Play Store पर आ चुकी हो।
- **Owner के हिस्से** (PDF हटाना, chapters card, tags sheet, switches, owner preview) सिर्फ़ website पर रहेंगे।
- **10 मिनट और 5 घंटे** के नियम website से आएँगे, app उन्हें नहीं बदलेगा।
- **Solution sheet** phone और tablet, दोनों पर पूरी screen पर खुलेगी।
- **बटन की जगह:** website पर बटन "Single correct · +4/−1" वाली पंक्ति में है। App में उस पंक्ति के साथ पहले से तीन गोल बटन हैं, इसलिए छोटे phones पर जगह नहीं है। इसलिए app में बटन card के ठीक ऊपर, दाईं ओर, अपनी अलग पंक्ति में रहेगा। यह Mark for review से अलग है और website की जगह के सबसे पास है।
- **"How sure?"** ताले वाले सवाल पर नहीं दिखेगा, क्योंकि website के नियम में confidence भी पक्का हो जाता है।
- **नियम-card:** जो papers सीधे खुलते हैं, उनमें पहले सवाल के ऊपर एक बार दिखेगा, ताकि हर student नियम एक बार ज़रूर देखे।
- **High Chance** app में अपने आज के रंग में रहेगा।
