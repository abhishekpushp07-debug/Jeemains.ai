# Paper के बीच Solution बटन: गहरा plan (Phase 1), फिर High Chance chapter-wise और Matched

JEE Main के practice papers में हर सवाल पर Solution बटन आएगा, पर सिर्फ़ वहीं जहाँ website (pack v7) "हाँ" कहे। Solution खुलते ही paper की घड़ी रुकेगी, और उस सवाल का जवाब पक्का हो जाएगा।
सारे नियम, समय और switches website के हैं। App उन्हें phone पर साफ़ और सुरक्षित तरीके से दिखाएगा, ख़ुद कुछ तय नहीं करेगा, और पहले से बना कुछ नहीं बिगड़ेगा।

## Who it's for
- **JEE Main students:** practice paper में अटकें, तो उसी सवाल का solution पढ़कर सीखें। उतनी देर घड़ी रुकी रहे, और result में दिखे कि कहाँ solution देखा।
- **Owner:**
  - Website पर 9 तरह के papers के अलग switches (Off / Test accounts / Everyone)।
  - पहले TEST phones पर जाँच, फिर Play Store, फिर "Everyone"।
  - गड़बड़ हो तो switch Off, और बटन phones से ग़ायब।
- **Website project:** pack v7 दे चुका है: doors, 34 असली JSON नमूने, हर मना का Hinglish वाक्य और phone screens। App की हर बात इसी से मिलाकर बनेगी।

## Core features and experience

### 1. काम का पक्का तरीका (हर pocket पर, कोई अपवाद नहीं)
1. **पहले पढ़ो, फिर बदलो।** हर pocket से पहले वही हिस्सा दोबारा पढ़ा जाएगा जिसे वह छूता है।
2. **छोटा बदलाव।**
   - एक pocket में 1-3 files बदलेंगी, और नया काम नई छोटी files में होगा।
   - Player, जवाब save, घड़ी और submit में सिर्फ़ जुड़ने की जगह बदलेगी।
3. **Website न कहे तो कुछ नहीं।** Solution का खाना न आए, अधूरा हो या अनजाना हो, तो paper हूबहू आज जैसा चलेगा।
4. **पहले अदृश्य, फिर दिखने वाला।**
   - पहले 5 pockets सिर्फ़ अंदर की तैयारी हैं: घड़ी और submit को website के नए नियमों से मिलाना।
   - Switch On होने पर भी इनसे student को कोई नया बटन नहीं दिखेगा।
   - इसके बाद ही दिखने वाले pockets आएँगे।
5. **ये नहीं बदलेंगे:**
   - Manual Submit, जवाब save, Bonus, Get Ready का मिनट, Leave, Resume, palette।
   - Random mock, Student Choice, Score 200, Misfire (offline भी), AITS, Live, Matched, result के बाक़ी हिस्से और analysis।
   - Phase 1 की 00:00 वाली सुरक्षा।
6. **असली data कभी नहीं।**
   - जाँच TEST accounts (…4281 / …4282) पर, और website के 34 नमूनों से सिर्फ़ जाँच वाले browser के अंदर।
   - Database से कुछ delete नहीं होगा, और असली students के records नहीं छुए जाएँगे।
7. **हर pocket के बाद दो जाँचें:**
   - उस pocket की अपनी जाँच।
   - सारी पुरानी जाँचें: attempts, save, घड़ी, 00:00, submit, Resume, result, High Chance, Score 200, Student Choice, Misfire, Matched।
   
   **एक भी फ़ेल हुई तो काम वहीं रुकेगा।**
8. Publish, build और switches सिर्फ़ owner की हाँ से।

### 2. आज का app: code पढ़कर पक्का हुआ (Solution इन्हीं जगहों पर जुड़ेगा)
| हिस्सा | आज कैसे चलता है | Solution के लिए मतलब |
|---|---|---|
| जवाब save की रसीद | रसीद से app सिर्फ़ website का समय (`server_now`) लेता है, अंत-समय (`deadline`) नहीं | अब रसीद में अंत-समय भी आता है। दूसरे device पर solution खुलने से समय बदले, तो phone को यहीं से पता चलेगा। इसे लेना होगा। |
| Save का हर 409 | Paper दोबारा पढ़ता है, फिर "दूसरे device" वाला box (Phase 1: समय ख़त्म हो तो box नहीं) | `answer_locked` और `solution_open` इससे पहले अलग रास्ते जाएँगे: box नहीं, page ताज़ा नहीं |
| Website के मना | App मना का code रखता है, पर उसके साथ आए खाने छोड़ देता है (`deadline`, `server_now`, `question_id`, `open_question_id`) | ये खाने रखने होंगे: हर Solution मना में नया समय आता है |
| 00:00 | 0-10 सेकंड रुककर पूरा paper दोबारा पढ़ता है। Website पर समय बचा हो तो submit नहीं | Website का हल्का "status" रास्ता पहले, पूरा paper सिर्फ़ उसके न चलने पर। Status में खुली sheet भी आती है। |
| Submit | Manual और अपने-आप वाला, दोनों एक ही खाली body (साथ में time record) भेजते हैं | अपने-आप वाला `auto`, student वाला `manual` |
| 00:00 का submit मना हो | एक बार paper पढ़ता है। Completed न हो तो मना का वाक्य दिखता है | `not_yet_ended` पर वाक्य नहीं: घड़ी नए अंत-समय पर, paper आगे चले |
| एक "बंद" नियम | Time's up, conflict या bonus का ताला: options, number का खाना, Clear, ऊपर का तारा और नीचे का Mark, सब एक साथ बंद | Solution के ताले का अलग नियम: जवाब वाले हिस्से बंद, दोनों Mark चालू |
| "How sure?" | "बंद" नियम के नीचे नहीं। जवाब हो तो दबाते ही save | ताले वाले सवाल पर छिपेगा |
| Mark for review | पुराना जवाब साथ भेजकर सिर्फ़ निशान बदलता है | Website यही "सिर्फ़ Mark" मानती है, ताले पर भी चालू (नमूने 09, 15) |
| ऊपर की घड़ी | अंत-समय − website का अभी का समय | Sheet खुलते ही website अंत-समय sheet के समय जितना आगे करती है। घड़ी ऐसे ही चली तो 07:57 की जगह 17:57 दिखेगी। Sheet के समय ऊपर की घड़ी `paper_left` पर रुकी दिखेगी। |
| Android back | हमेशा "Leave this attempt?", दूसरी sheet खुली हो तब भी | Solution sheet खुली हो तो back = Close |
| Player की sheets | Palette, Submit, Leave, Bonus: एक बार में एक | Solution sheet पाँचवीं, पूरी screen की। दूसरी sheet खुली हो तो बटन धुंधला। |
| Card के ऊपर की पंक्ति | "Q n of N" और tags, दाईं ओर तीन गोल बटन (पिछला, तारा, अक्षर) | 340 चौड़ाई पर चौथे बटन की जगह नहीं। बटन अलग पंक्ति में। |
| Get Ready | 6 नियम, घड़ी का घेरा, "Begin now" | Website की Solution lines अलग छोटे card में, सिर्फ़ जब `offered` |
| सीधे खुलने वाले papers | Resume (Home, My Tests, catalogue, Score 200, Series, Test Pass, Misfire, PYQ, Live) और "Galtiyan dobara" (बिना घड़ी) | नियम-card Get Ready न दिखे तो पहले सवाल के ऊपर, उस attempt में एक बार |
| सवाल पर लगा समय | सवाल screen पर हो तब गिनता है। App पीछे जाए तो रुकता है | Sheet खुली रहे तो उस सवाल की गिनती रुकेगी (solution का समय website अलग गिनती है) |
| App पीछे से लौटे | Paper दोबारा पढ़कर बचे जवाब भेजता है | उसी पढ़ाई से Solution की हालत भी आएगी। Sheet खुली थी तो वापस। |
| Result का solution हिस्सा | सवाल, pictures, लिखा solution, AI solution, filters | Sheet इसी के टुकड़े दोबारा इस्तेमाल करेगी। Result में "Solution dekha" जुड़ेगा। |

### 3. Website pack v7: जो पक्का हुआ, और जहाँ app ख़ुद फ़ैसला करेगा
**पक्का (नमूनों से मिलाया):**
- Paper में Solution का खाना (01) और अलग हालत वाला रास्ता (02)।
- खोलना (04): solution, हालत, और नया अंत-समय। अंत-समय = अभी का समय + paper का बचा समय + sheet के 600 सेकंड।
- वही request key दोबारा भेजने पर वही sheet आती है (05)।
- बंद करना (12): बचा समय लौटता है।
- हल्का status (11): उसमें खुली sheet भी आती है।
- Save की रसीद में अंत-समय (03)।
- मना: ताला (14), खुली sheet (07, 08), जल्दी auto submit (17)।
- Result के निशान (19), और आम student के लिए "नहीं" (21)।

**जहाँ website ने साफ़ नहीं कहा, app का फ़ैसला:**
- **बिना घड़ी वाला paper** (`per_question_seconds` 0 या खाली): sheet में न उलटी गिनती, न रुकी घड़ी की chip, सिर्फ़ solution और "Band karo"।
- **AI solution:** नमूने में खाली है। लिखा हुआ आए तो दिखेगा, कुछ और या खाली आए तो वह हिस्सा नहीं दिखेगा। Website से AI solution वाला एक नमूना माँगा जाएगा।
- **Pictures:** website रास्ता पूरा `/api/...` भेजती है। App उसे अपने आज के picture रास्ते में बदलेगा, और pictures सिर्फ़ sheet खुली रहते माँगेगा।
- **`answer_locked` पर उस सवाल का phone पर पड़ा जवाब** हटेगा, और website का पक्का जवाब दिखेगा। वरना app उसे बार-बार भेजता रहता।
- **`solution_open`** (दूसरे device ने sheet खोली): phone का जवाब phone पर ही रहेगा। Website से हालत पढ़ी जाएगी, और खुली sheet इसी phone पर भी दिखेगी।

### 4. Solution कहाँ दिखेगा, कहाँ नहीं
- **सिर्फ़ जहाँ website `offered: true` कहे।** Website के 9 switches:
  - Chapter-wise tests
  - Owner के mocks
  - PYQ और 2027 Jan Attempt
  - Student Choice और High Chance
  - Bloodline और Wing Fire
  - Misfire
  - Matched papers
  - Galtiyan dobara
  - बाक़ी practice
- **कभी नहीं:**
  - AITS, TEST copies, Live exam और competitions।
  - Bonus वाले papers, 5 घंटे या ज़्यादा वाले papers, दूसरे exams।
  - App के अपने offline papers (Misfire के offline mocks)।
- `offered: false` पर बटन, नियम-card, कुछ नहीं दिखेगा। App अपनी कोई list नहीं रखेगा।
- **पुराने phones** (आज का build) में बटन कभी नहीं, क्योंकि वे नए रास्ते बुलाते ही नहीं। उन्हें website ख़ुद बचाती है (pack v7 §2.8)।

### 5. नियम-card
- Get Ready पर, आज के 6 नियमों के नीचे, एक अलग छोटा card होगा। उसमें website की lines जैसी की तैसी, minutes website के नंबरों से:
  1. "Har sawaal par 'Solution' button hai. Kholte hi us sawaal ka jawab pakka ho jata hai."
  2. "Solution khula ho tab paper ki ghadi rukti hai. Band karte hi bacha samay wapas."
  3. "Har sawaal ke solution ke liye 10 minute; is paper mein solution ka kul samay … minute."
- बिना घड़ी वाले paper में line 2 होगी "Is paper mein ghadi nahi; solution bas khulta hai.", और line 3 नहीं होगी।
- **Get Ready के बिना खुले papers:** card पहले सवाल के ऊपर उस attempt में एक बार दिखेगा, और बंद किया जा सकेगा। फिर उस attempt में दोबारा नहीं।
- कोई confirm box नहीं होगा।

### 6. बटन
- **जगह:** सवाल के card के ठीक ऊपर, दाईं ओर, अपनी पतली पंक्ति में। "Q 12 of 75", tags और तीन गोल बटनों वाली पंक्ति एक pixel भी नहीं हिलेगी।
- बल्ब का निशान और "Solution", 44 point से छोटा नहीं, screen reader का नाम "Is sawaal ka solution kholo"।
- **हालतें (website के शब्द):**
  | हालत | कब |
  |---|---|
  | **Solution** (चालू) | Website कहे `has` और ताला नहीं, 10 मिनट बाक़ी, कुल समय बाक़ी |
  | धुंधला | Palette, Submit, Leave या Bonus की sheet खुली हो, "दूसरे device" box हो, या Time's up |
  | **Internet chahiye** | Phone offline हो |
  | **Solution result mein milega** | एक बार देख लिया (`locked`), उसके 10 मिनट पूरे (`time_over`), या कुल समय ख़त्म (`total_left` 0) |
  | **Solution nahi** | उस सवाल का solution है ही नहीं (`has: false`) |
- दो बार दबे तो एक ही अनुरोध जाएगा, और बटन उतनी देर रुका रहेगा।

### 7. खोलना
1. **पहले सारे बचे जवाब।**
   - App सारे सवालों के बचे जवाब भेजता है, और website की रसीद आने तक रुकता है।
   - कोई जवाब न पहुँचे (internet नहीं, website busy, या box खुला), तो solution नहीं खुलेगा। एक छोटी line आएगी: "Pehle aapke jawab save ho rahe hain. Thodi der mein dobara dabaiye."
   - इससे पक्का होने वाला जवाब वही होगा जो student ने सच में चुना।
2. **फिर खोलने का अनुरोध।** हर दबाने पर नई request key जाएगी। Internet कटकर दोबारा जुड़े तो वही key, और वही sheet लौटेगी।
3. **Website की हाँ पर:**
   - Sheet खुलेगी।
   - नया अंत-समय घड़ी में लगेगा, और ऊपर की घड़ी `paper_left` पर रुकेगी।
   - उस सवाल पर ताला लगेगा।
4. **Website के मना पर:** उसका वाक्य एक छोटी line में आएगा, और बटन की हालत ताज़ा होगी।

### 8. Sheet (पूरी screen, नीचे से)
- **ऊपर:**
  - "SOLUTION · Question 12" और Close का निशान।
  - Pink chip में उलटी गिनती "Is sawaal ke liye bacha 9:41", sheet के `until` तक।
  - धूसर chip "Paper ki ghadi ruki hai · 07:57"।
  - ताले के साथ line: "Is sawaal ka jawab ab pakka hai. Sirf 'Mark for review' badal sakte hain."
- **`ends_paper` हो** (solution का कुल समय कम बचा): ऊपर साफ़ चेतावनी line, कि इस sheet का समय ख़त्म होते ही paper भी ख़त्म होगा।
- **बीच में** result page का solution हिस्सा, उसी क्रम में:
  1. सही जवाब की हरी पट्टी: "Sahi jawab B" (scanned papers में option का अपना label)।
  2. लिखा solution, या "The source provides this key only"।
  3. हर picture पूरी चौड़ाई में। Result जैसा loading: 6 एक साथ, 48 MB, 25 सेकंड, लगभग 67 सेकंड तक दोबारा कोशिश, फिर Retry।
  4. Saved AI solution (अगर आया हो)।
- **नीचे** चिपका लाल बटन "Band karo · wapas paper par"।
- **खुले रहते:**
  - App कोई जवाब नहीं भेजेगा।
  - सवाल खुलने का हिसाब (visit) चलता रहेगा।
  - उस सवाल पर लगे समय की गिनती रुकी रहेगी।

### 9. बंद करना, और 10 मिनट
- **"Band karo", Close का निशान, Android back, या sheet नीचे खींचना:** चारों एक जैसे।
  - Website को बंद करने का अनुरोध जाएगा।
  - नया अंत-समय घड़ी में लगेगा, और ऊपर की घड़ी फिर चलेगी।
  - Student उसी सवाल पर लौटेगा, ताले के साथ।
- **10 मिनट पूरे होने पर:** sheet अपने-आप बंद होगी, और अगला सवाल खुलेगा:
  - Subject का आख़िरी सवाल हो तो अगले subject का पहला सवाल।
  - पूरे paper का आख़िरी सवाल हो तो सवालों की list।
- **`ends_paper` वाली sheet का समय ख़त्म हो:** sheet बंद होगी, और आज वाला 00:00 रास्ता चलेगा: हल्का status, फिर `auto` submit, फिर result।
- **बंद करते समय internet न हो:** app sheet को बंद मानकर उसी सवाल पर ताले के साथ लौटेगा, और ऊपर की घड़ी रुकी हालत में साफ़ बताएगी "Internet aate hi ghadi theek hogi"। Line लौटते ही हालत पढ़ी जाएगी। Website ख़ुद भी `until` पर बंद कर देती है।
- दो बार बंद करना ग़लती नहीं (`closed: false`)।

### 10. पक्के जवाब वाला सवाल
- Options और number वाला खाना धुंधले, और दबाने पर कुछ नहीं होगा।
- Clear बंद रहेगा।
- "How sure?" नहीं दिखेगा।
- ऊपर हल्की pink पट्टी में website का वाक्य होगा।
- **ऊपर का तारा और नीचे का "Mark for review", दोनों चालू** रहेंगे, website के "सिर्फ़ Mark" नियम से।
- जिसका जवाब नहीं दिया था, वह बिना जवाब के पक्का रहेगा।
- Palette में सवाल अपने आज के रंग में रहेगा।
- Bonus का ताला और "Time's up" आज जैसे रहेंगे।

### 11. Website के सारे मना, और app क्या करेगा
| code | app क्या करेगा |
|---|---|
| `answer_locked` (save) | वाक्य line में। उस सवाल का phone वाला जवाब हटेगा और website का पक्का जवाब दिखेगा। Box नहीं, page ताज़ा नहीं। |
| `solution_open` (save या दूसरा खोलना) | वाक्य line में। जवाब phone पर रहेगा। हालत पढ़कर खुली sheet इसी phone पर। |
| `question_time_over`, `already_seen`, `total_time_over` | वाक्य, और बटन "Solution result mein milega" |
| `submitted` | वाक्य, फिर result |
| `not_ready` | वाक्य (Get Ready के मिनट में बटन होता ही नहीं) |
| `not_in_paper`, `switch_off` | वाक्य, और बटन ग़ायब (switch बीच में Off हुआ) |
| `no_solution`, `unknown_question` | वाक्य, और बटन "Solution nahi" |
| `changed` | वाक्य, हालत दोबारा पढ़ना, फिर student दोबारा दबाए |
| `closed` (बंद sheet का solution माँगना) | Sheet बंद, सवाल पर ताला |
| `request_key_reused` | नई key से एक बार फिर, न हो तो वाक्य |
| `not_yet_ended` (00:00) | कोई वाक्य नहीं। घड़ी नए अंत-समय पर, paper आगे |

हर मना के साथ आया अंत-समय और website का समय घड़ी में लगेगा। Website के वाक्य कभी बदले नहीं जाएँगे।

### 12. घड़ी और 00:00
- **घड़ी:** सिर्फ़ website की। जिस भी जवाब में नया अंत-समय और website का समय आए, उससे घड़ी ताज़ा होगी:
  - जवाब save की रसीद।
  - सवाल खुलने का हिसाब (visit)।
  - Status।
  - Solution खोलना, बंद करना और पढ़ना।
  - हर मना।
  - Paper का पढ़ना।
- **00:00 पर:**
  - 0-10 सेकंड का फैलाव, फिर हल्का status।
  - समय सच में ख़त्म हो तो बचे जवाब, फिर `auto` submit।
  - Website कहे "samay baaki" (`not_yet_ended`), तो कुछ सेकंड "Time's up" (owner का फ़ैसला), फिर paper वहीं से।
- **Status न चले** (पुराना रास्ता, कोई गड़बड़): पूरा paper पढ़ा जाएगा, Phase 1 जैसा।
- **Student का Submit बटन** `manual` भेजेगा। समय की वजह से वह कभी मना नहीं होता। सफल submit (202) पर result आज जैसा।
- **Phase 1 की सुरक्षा वैसी ही रहेगी:** नया समय आते ही पुरानी कोशिश रुकना, internet न हो तो submit नहीं, और ताज़ा पढ़ाई से पहले 00:00 न मानना।

### 13. App फिर से खुलना, दूसरा device
- **App पीछे से लौटे या दोबारा खुले:** हालत पढ़ी जाएगी।
  - Sheet खुली है तो वही sheet, बची गिनती के साथ लौटेगी, और उसका solution दोबारा माँगा जाएगा।
  - Sheet का समय पीछे रहते ख़त्म हो चुका हो, तो student उसी सवाल पर ताले के साथ रहेगा, website के वाक्य के साथ। अपने-आप अगला सवाल नहीं खुलेगा, ताकि लौटने पर student भटके नहीं।
- **दूसरे device पर (website पर) खोली sheet** अगली पढ़ाई पर इस phone पर भी दिखेगी।

### 14. Result
- जिन सवालों का solution test के दौरान देखा, उन पर छोटा pink निशान "Solution dekha" होगा।
- ऊपर line होगी: "Paper ke dauraan 1 sawaal ka solution dekha (0 min). Un sawaalon ka jawab wahi gina gaya jo solution kholne se pehle tha."
- Kul समय से paper ख़त्म हुआ हो (`solution_time_over`), तो उसका वाक्य भी।
- Solutions के filters में "Solution dekha"।
- Phone पर रखी result की copy में भी यही निशान रहेंगे।
- Score, rank, percentile, analysis, Misfire और Dream: कोई बदलाव नहीं।

### 15. जोखिम और उनका इलाज
| जोखिम | इलाज |
|---|---|
| Sheet खुलने पर ऊपर की घड़ी 07:57 की जगह 17:57 दिखाए | Sheet के समय ऊपर की घड़ी `paper_left` पर रुकी दिखेगी, उलटी गिनती sheet की chip में |
| खुली sheet के समय 00:00 वाली submit कोशिश चल पड़े | अंत-समय आगे होने से 00:00 आता ही नहीं। Status में खुली sheet हो तो auto submit नहीं। |
| `ends_paper` पर sheet और paper एक साथ ख़त्म हों | Sheet बंद, फिर आज का 00:00 रास्ता, फिर result |
| खोलने से पहले का बचा जवाब न पहुँचे और ग़लत जवाब पक्का हो | सारे बचे जवाब पहले, रसीद के बाद ही खोलना। न पहुँचे तो खोलना नहीं। |
| `answer_locked` पर "दूसरे device" box आ जाए | 409 का code पहले देखा जाएगा। ये दो code कभी box तक नहीं जाएँगे। |
| ताले वाले सवाल का phone वाला जवाब बार-बार भेजा जाए | `answer_locked` पर वह जवाब phone से हटेगा, website वाला दिखेगा |
| ताले के साथ Mark for review भी बंद हो जाए | ताले का अलग नियम, आज के "बंद" नियम से अलग |
| "How sure?" दबे और website मना करे | ताले पर "How sure?" छिपा |
| दो बार दबाने से दो अनुरोध | एक ही उड़ान, और बटन रुका |
| जवाब रास्ते में खो जाए | वही request key दोबारा, website वही sheet देती है |
| Sheet खुले हुए Android back से paper छूट जाए | Back = Close |
| दूसरी sheet के ऊपर Solution खुले | दूसरी sheet खुली हो तो बटन धुंधला |
| बंद करने का अनुरोध internet से न पहुँचे | Phone पर बंद माना जाए, line लौटते ही हालत। Website ख़ुद `until` पर बंद करती है। |
| App पीछे गया और sheet का समय वहीं ख़त्म | लौटते ही हालत पढ़ी जाएगी: उसी सवाल पर ताला और वाक्य |
| दूसरे device ने sheet खोली और phone पुराना समय चलाए | हर रसीद या पढ़ाई का अंत-समय लिया जाएगा, और खुली sheet यहाँ भी दिखेगी |
| Website का मना आया पर समय पुराना रह जाए | मना के साथ आया अंत-समय रखा जाएगा |
| Switch बीच में Off हो | अगली पढ़ाई या मना पर बटन ग़ायब, खुली sheet website बंद करती है |
| ग़लत paper में बटन (AITS, TEST copy, Live, BITSAT) | App की अपनी list नहीं, सिर्फ़ `offered`। हर ऐसे paper की "बटन नहीं" जाँच। |
| App के offline papers में बटन | उनमें Solution का रास्ता है ही नहीं |
| बिना घड़ी वाले paper में 10 मिनट या घड़ी दिखे | वहाँ न chip, न उलटी गिनती |
| Sheet की pictures पहले से load हों या भारी हों | सिर्फ़ खुलने पर, उसी सवाल की, result वाले नियमों से |
| Solution का समय सवाल के समय में जुड़ जाए | Sheet खुली रहे तो सवाल की गिनती रुकी |
| 340 चौड़ी screen पर बटन टकराए | अलग पंक्ति, 340 और 390 दोनों पर जाँच |
| Get Ready के बिना खुले paper में नियम छूटें | पहले सवाल के ऊपर एक बार card |
| Player में बदलाव से पुराने papers बिगड़ें | हर pocket के बाद सारी पुरानी जाँचें, Solution वाला सब नई files में |
| पुराने builds | बटन कभी नहीं, website उन्हें बचाती है। "Everyone" सिर्फ़ Play Store build के बाद। |
| Live पर गड़बड़ | Website switch Off, और platform के rollback से code भी पीछे जा सकता है |

## User flow
**Student:**
1. JEE Main chapter test › Get Ready पर Solution वाला card › Begin।
2. अटके तो "Solution" दबाए। बचे जवाब save होते हैं, sheet खुलती है, और ऊपर की घड़ी रुकती है।
3. पढ़कर "Band karo" दबाए। उसी सवाल पर लौटता है, जवाब पक्का (ताला), और घड़ी फिर चलती है।
4. 10 मिनट हो जाएँ तो sheet अपने-आप बंद होती है और अगला सवाल खुलता है।
5. Submit, या 00:00 पर अपने-आप submit।
6. Result में "Solution dekha" के निशान, ऊपर की line और filter।

**Owner:**
1. Website पर Solution के switches "Test accounts" पर करें (…4281 / …4282)।
2. App की जाँच TEST phones पर, 390 और 340 चौड़ाई पर, हर तरह के paper पर।
3. Publish और नई Android build, फिर owner के Android phone पर जाँच (कदम लिखकर दिए जाएँगे)।
4. Build Play Store पर आने के बाद "Everyone", एक-एक तरह के paper पर, सबसे पहले Chapter-wise tests पर।
5. गड़बड़ हो तो website पर switch Off।

## UI/UX feel
- Player आज जैसा रहेगा। नया सिर्फ़ card के ऊपर की पतली पंक्ति, जिसमें दाईं ओर हल्के अलग रंग का बल्ब वाला बटन होगा।
- **Sheet:** website के phone screen जैसी:
  - सफ़ेद, ऊपर गोल किनारे।
  - लाल "SOLUTION"।
  - Pink उलटी गिनती, धूसर "ghadi ruki hai" chip।
  - हरी सही-जवाब पट्टी, pictures पूरी चौड़ाई में।
  - नीचे चिपका लाल बटन।
  - Safe area का ध्यान, ताकि notch और नीचे की पट्टी में कुछ न छिपे।
- **ताले वाला सवाल:** हल्की pink पट्टी और धुंधले options। Mark for review साफ़ चालू दिखेगा।
- **Result:** छोटा pink "Solution dekha" निशान और filter chip।
- Website के Hinglish वाक्य जैसे के तैसे होंगे।
- Screen reader के नाम होंगे, उलटी गिनती हर सेकंड नहीं बोली जाएगी, और बड़े अक्षरों पर भी कुछ नहीं कटेगा।
- 340 चौड़ी screen पर भी कुछ नहीं टकराएगा।

## Implementation phases
सिर्फ़ Phase 1 अभी बनेगा। Phase 2 और 3 owner की अगली हाँ के बाद।

**Phase 1 (MVP, अभी): Solution बटन, 18 छोटे pockets**

*Stage A: अंदर की तैयारी (student को कुछ नया नहीं दिखेगा, switch On हो तब भी)*
1. **Website के मना पूरे रखना:** code के साथ आए अंत-समय, website का समय और सवाल का नाम भी।
2. **Solution का खाना पढ़ना:** अनजाना या अधूरा खाना हो तो "नहीं"। नमूनों 01, 02, 04, 12, 21, 22 से जाँच।
3. **घड़ी हर रसीद से:** save की रसीद, visit, status और मना, सबका अंत-समय लिया जाए।
4. **00:00:** हल्का status, फिर `auto` submit, और `not_yet_ended` पर paper आगे। Student का Submit `manual`। Phase 1 की 29 जाँचें दोबारा।
5. **Save के दो नए मना** (`answer_locked`, `solution_open`) अलग रास्ते जाएँ। "दूसरे device" box सिर्फ़ पुराने conflict पर।

*Stage B: दिखने वाला (सिर्फ़ जब website `offered: true` कहे)*

6. Get Ready पर नियम-card।
7. Get Ready के बिना खुले papers में पहले सवाल के ऊपर एक बार card।
8. बटन की अलग पंक्ति और उसकी पाँच हालतें। 340 और 390 पर ऊपर की पंक्ति बिना हिले।
9. **खोलना:** सारे बचे जवाब पहले, request key, एक ही उड़ान, मना का वाक्य।
10. **Sheet का ढाँचा:** ऊपर की chips, उलटी गिनती, ऊपर की रुकी घड़ी, ताले की line, `ends_paper` चेतावनी, नीचे का बटन, safe area।
11. **Sheet का solution:** सही जवाब, लिखा solution, pictures और AI solution।
12. **बंद करना:** बटन, Close का निशान, Android back और नीचे खींचना। Internet न हो तो वाली हालत।
13. 10 मिनट पर अपने-आप बंद, और अगला सवाल या सवालों की list। `ends_paper` पर 00:00 रास्ता।
14. **ताले वाला सवाल:** options, number का खाना और Clear बंद, "How sure?" छिपा, दोनों Mark for review चालू।
15. App लौटे या दोबारा खुले तो sheet वापस। दूसरे device की खुली sheet यहाँ भी।
16. Sheet खुली रहे तो उस सवाल की समय-गिनती रुके।
17. **Result:** "Solution dekha" निशान, ऊपर की line, kul समय वाला वाक्य और filter।

*Stage C: पूरी जाँच और launch की तैयारी*

18. पूरी स्वतंत्र जाँच:
    - Website के 34 नमूनों से, browser के अंदर।
    - फिर TEST phones पर, switches "Test accounts" होने के बाद, हर तरह के paper पर।
    - AITS, TEST copies, BITSAT और offline papers में बटन नहीं।
    - फिर owner के phone के लिए जाँच के कदम।
    - फिर Publish और build की हाँ।

**Phase 2: High Chance chapter-wise, Mere mocks, coverage** (सिर्फ़ जब website `open: true` कहे; Random mock और 75 तक "Sawaal khud chuno" वैसे ही)
- **"Chapter-wise":** High Chance पर Random mock के साथ दूसरा बड़ा बटन।
  - Subject के हिसाब से chapters: search, "Sab chuno", और हर chapter पर MCQ और numerical की गिनती।
  - Ticks हर student के लिए याद रहें, website की list बदले तो ताज़ा हों।
- **दो तरीके:**
  - **Weightage:** पूरे paper की गिनती, या हर subject की अलग गिनती, "Zyada ×2" के साथ।
  - **"Sawaal khud chuno":** 75 तक।
  
  फिर review box, website के नंबरों के साथ: नए, दोबारा, कुल, marks और मिनट। फिर "Haan, mock banao"। गिनती बदली हो तो ताज़ा review। App कभी 75 से ज़्यादा नहीं माँगेगा।
- **"Mere mocks":**
  - Mocks नए पहले, हर एक पर #नंबर और तरीका।
  - हर mock पर Start / Resume / Result। बने पर शुरू न हुए mocks भी दिखेंगे।
  - ऊपर पट्टी में बने, दिए और best।
- **Coverage:** "48% list dekh li", और हर subject की अलग गिनती।
- "Mere High chance mocks" वाली line switch खुला हो तो यह screen खोलेगी, नहीं तो My Tests, आज की तरह।
- High Chance papers में Solution website के "Student Choice और High Chance" switch से अपने-आप आएगा (Phase 1)।

**Phase 3: Matched पूरे database से** (website का पहला असली shift आने के बाद)
- हमारा server नए खाने phone तक भेजे: shift की headline, और हर match का नाम, score और जगहें। पुराने phones इन्हें अनदेखा करते हैं।
- Shift पर headline। जिस shift में headline न हो, वहाँ आज वाला AITS वाक्य।
- हर JEE सवाल पर 4 तक matches, सबसे क़रीबी पहले, हर एक पर उसका नाम: Same question, Twin, Mirror, Close variant, Same concept, Same subtopic, Same topic या Same chapter।
- "Yeh sawaal yahan bhi hai": हर जगह की list, सबसे पुरानी पहले, जैसे AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire, Mocks। List पढ़ने के लिए होगी।
- पुराने तरीक़े से बने AITS shifts आज जैसे रहेंगे।

## Assumptions
- **Phase 1 में सिर्फ़ Solution** (owner का फ़ैसला)। High Chance chapter-wise Phase 2 में, Matched Phase 3 में।
- **Switch सिर्फ़ website का** (owner का पुराना फ़ैसला)। App का अपना कोई switch नहीं।
- **बटन की जगह:** card के ठीक ऊपर, अपनी अलग पंक्ति में। Website पर बटन "Single correct" वाली पंक्ति में है, पर app की उस पंक्ति में तीन गोल बटन पहले से हैं।
- **10 मिनट पूरे होने पर** अगला सवाल, और paper के अंत पर सवालों की list (owner का फ़ैसला, website भी यही कहती है)।
- **App पीछे रहते sheet का समय ख़त्म हो**, तो लौटने पर उसी सवाल पर रहना, अपने-आप आगे नहीं।
- **00:00 पर website "samay baaki" कहे**, तो कुछ सेकंड "Time's up", फिर paper वहीं से (owner का फ़ैसला)।
- **खोलने से पहले कोई confirm या चेतावनी box नहीं** (website का नियम)। `ends_paper` की बात sheet के अंदर।
- **बचा जवाब न पहुँचे** तो solution नहीं खुलेगा।
- **Sheet नीचे खींचना, Close का निशान और Android back**, तीनों "Band karo" जैसे।
- **Refusal** एक छोटी line में, box में नहीं। Website का वाक्य जैसा का तैसा।
- **`answer_locked` पर phone वाला जवाब हटेगा**, और website का पक्का जवाब दिखेगा।
- **Sheet खुली रहे तो सवाल की समय-गिनती रुकेगी** (website solution का समय अलग गिनती है)।
- **बिना घड़ी वाले paper** में sheet में कोई घड़ी या गिनती नहीं।
- **AI solution** सिर्फ़ तब, जब खोलने के जवाब में लिखा हुआ आए। Website से उसका एक नमूना माँगा जाएगा।
- **Result में** सिर्फ़ निशान, ऊपर की line, kul समय वाला वाक्य और filter। "Solution का समय छोड़कर सवाल का समय" जैसी नई गिनती नहीं, क्योंकि website उसे अलग से नहीं देती।
- **Stage A (pockets 1-5)** अकेले भी publish के लायक़ है, क्योंकि वह student को कुछ नया नहीं दिखाता। पूरा Phase 1 एक ही build में जाएगा।
- **पुराने phones** में बटन कभी नहीं आएगा। "Everyone" सिर्फ़ Play Store build के बाद।
- **Phase 3 की जगहों की list** सिर्फ़ पढ़ने के लिए होगी। "JEE MAIN 2027 MEIN AAYA" वाला बटन हर paper में नहीं आएगा, क्योंकि website ने उसके लिए phones वाली छोटी list नहीं दी।
- Website का pack `plan/website_pack_v7/` में है, और पुराने plans `plan/plan_solution_button.md` और `plan/plan_v7.md` में।
