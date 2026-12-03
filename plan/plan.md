# Resume बटन ठीक करना, और Matched को पूरे bank के मिलान के लिए तैयार करना

Leave के बाद test के page पर सही बटन ("Resume attempt") दिखेगा, जो उसी paper में ले जाएगा।
Matched का मिलान website करेगी। हम सिर्फ़ website से नतीजा लाएँगे, और उसे app में हर जगह साफ़ दिखाएँगे।

## Who it's for
- **Students:**
  - Test छोड़कर लौटें तो "Resume attempt" देखें।
  - Matched में देखें कि JEE Main का सवाल हमारे किस हिस्से से मिला: 50 Mocks, Wing Fire, Chapter-wise, High Chance, Student Choice।
  - किसी भी paper में जानें कि यह सवाल "JEE Main 2027 में आया"।
- **Owner:** मिलान और publish पूरा website पर करते हैं।
- **Website वाला project:** पूरे bank का scan और "soul" का मिलान वहीं बनेगा।

## Core features and experience

### 1. कौन क्या करेगा (साफ़ बँटवारा)
| कौन | काम |
|---|---|
| **Website** | NTA और memory-based सवाल upload, पूरे bank का scan, "soul" का मिलान, सबसे क़रीबी 4 चुनना, publish। **मिलान सिर्फ़ यहीं होगा।** |
| **हमारा server** (pipeline) | Website से publish हुआ मिलान हर 2 मिनट में लाकर अपने पास रखना, और app को देना। यह आज बना हुआ है। आगे इसे सिर्फ़ नए खाने साथ लाने हैं। **कोई मिलान नहीं।** |
| **App** | Website से आया मिलान साफ़ दिखाना: Matched page पर, और हर paper में। **कोई मिलान नहीं, कोई गिनती का अंदाज़ा नहीं।** |

### 2. हर pocket का पक्का तरीका
- पहले वही हिस्सा पढ़ा जाएगा जिसे pocket छूता है, फिर छोटा बदलाव। नया काम नई छोटी files में होगा।
- अंदाज़े से कोई खाना नहीं बनेगा: website के पक्के नाम और असली नमूने आने तक नया दिखावा नहीं बनेगा।
- पुराना व्यवहार नहीं बदलेगा: आज का Matched, Matched papers, Solution plan का Phase 1, attempts, जवाब save, घड़ी और submit।
- जाँच सिर्फ़ TEST accounts (…4281 / …4282) पर होगी, या ऐसे बने हुए नमूनों पर जो सिर्फ़ preview में रहें। Database से कुछ delete नहीं होगा।
- हर pocket के बाद उसकी अपनी जाँच और फिर सारी पुरानी जाँचें। एक भी फ़ेल हुई तो काम वहीं रुकेगा।
- हर phase के बाद अलग से पूरी जाँच, और अगले phase के लिए आपकी हाँ। Publish और build सिर्फ़ आपकी हाँ से।

### 3. Resume बटन (पुरानी छोटी गड़बड़ी)
- **आज:** Leave के तुरंत बाद test के page पर "Start attempt" दिखता है।
  - दबाने पर website वही पुराना paper खोल देती है, कुछ नहीं खोता।
  - पर बटन का शब्द ग़लत है, और website तक एक बेकार "start" भी जाता है।
- **बाद में:** उस test का attempt खुला हो, तो बटन "Resume attempt" होगा और सीधे उसी paper में ले जाएगा।
- **पहला कदम पढ़ना है:** खुले attempt को website test की जानकारी में कैसे बताती है।
  - अगर वहाँ नहीं बताती, तो app student की "चल रहे tests" वाली list देखेगा। Home का Continue card यही list पहले से पढ़ता है।

### 4. Pipeline: आज क्या है, और क्या जुड़ेगा
- **आज (code पढ़कर पक्का):**
  - Website हर JEE shift का मिलान publish करती है।
  - हर JEE सवाल के साथ हमारे 1 से 4 सवाल आते हैं, "कहाँ से" की एक पंक्ति के साथ (जैसे "AITS Day 12 · Q 7")।
  - हमारा server हर 2 मिनट में यह ले आता है।
- **इसलिए:** Website अपना scan पूरे bank पर बढ़ाए, तो Wing Fire या Chapter-wise से मिले सवाल आज भी, बिना किसी बदलाव के, Matched में आ जाएँगे। उन पर "कहाँ से" वाली पंक्ति रहेगी।
- **Pipeline में सिर्फ़ ये चीज़ें जुड़ेंगी:**
  1. हर "हमारे सवाल" की जगहें, तय नामों के साथ (50 Mocks, Wing Fire, Bloodline, Chapter-wise, High Chance, Student Choice), ताकि रंगीन निशान बनें।
  2. हर सवाल की पक्की bank पहचान, ताकि किसी भी paper में वही सवाल पहचाना जाए।
  3. Website से आए इन मिलानों की एक छोटी list, जिसे phone हर बार खुलने पर एक बार पढ़े।
- पुराना "कहाँ से" वाला खाना भी आता रहेगा, ताकि phones पर पहले से पड़ा पुराना app वैसे ही चलता रहे।

### 5. Matched page पर (आपका फ़ैसला: रंगीन निशान और गिनती, अच्छे से)
- एक JEE सवाल पर हमारे 4 तक सवाल, सबसे क़रीबी पहले। 4 कौन से होंगे और उनका क्रम क्या होगा, यह website चुनेगी।
- **हर "HAMARA QUESTION" पर:**
  - जगह का रंगीन निशान, जैसे "WING FIRE"।
  - साथ में ठीक जगह, जैसे "Mock 7 · Q 12"।
  - एक सवाल कई जगह हो, तो वह एक बार दिखेगा, सारे निशानों के साथ।
  - Website कोई नई जगह भेजे, तो उसके अपने शब्द के साथ सादा निशान।
- **Shift के card पर:** "18 of 75 matched", और नीचे "50 Mocks 12 · Wing Fire 4 · Chapter-wise 2"।
- **Shift के page पर:**
  - यही गिनती।
  - छाँटने के chips: "Sab · 50 Mocks · Wing Fire · …"।
- **Matched mocks के card पर भी** यही गिनती।
- **गिनती** हमारा server website के भेजे सवालों से करेगा। किसी जगह की गिनती = वे JEE सवाल जिनका कम से कम एक मिला सवाल वहाँ से है।

### 6. हर paper में "JEE Main 2027 में आया" (आपका फ़ैसला)
- **कहाँ:** Wing Fire, Bloodline, Chapter-wise, High Chance और Student Choice के papers में। सिर्फ़ उन सवालों पर, जिन्हें website ने मिला हुआ बताया।
- **Test के दौरान:**
  - सवाल के नीचे बटन "JEE MAIN 2027 MEIN AAYA"।
  - दबाने पर sheet में JEE 2027 का सवाल और उसके options, साथ में "25 Jan · Shift 1 · Q 12"।
  - Sheet में JEE 2027 का Solution बटन Solution वाले नियमों से चलेगा: घड़ी रुकेगी, हमारे सवाल का जवाब पक्का होगा, 10 मिनट की सीमा रहेगी।
  - यह Solution बटन website का Solution वाला काम live होने के बाद ही खुलेगा। तब तक test में सिर्फ़ सवाल और options दिखेंगे।
- **Submit के बाद, solutions में:** वही बटन। Sheet में JEE 2027 का सवाल, options, सही जवाब और Solution, सब खुले रहेंगे। AITS के result में भी।
- **Test के दौरान बटन नहीं:** AITS, Live exam, competitions और TEST copies में।
- **Matched papers** (shift का paper और Matched mocks) आज जैसे रहेंगे।

### 7. Website से क्या चाहिए (App की माँग, Matched वाला हिस्सा)
1. हर "हमारे सवाल" पर जगहों की list। हर जगह में:
   - तय नाम।
   - दिखाने वाला शब्द।
   - paper या chapter।
   - सवाल नंबर।
2. हर सवाल की पक्की bank पहचान। हर paper (Wing Fire, Chapter-wise, High Chance, Student Choice, AITS) के सवालों में भी वही पहचान।
3. पुराना "कहाँ से" वाला खाना भी, पुराने app के लिए।
4. हर JEE सवाल पर 4 तक, सबसे क़रीबी पहले। एक सवाल एक ही बार, सारी जगहों के साथ।
5. Solution वाले doors में साफ़ लिखा हो कि "मिले हुए JEE सवाल का solution" खोलना भी solution खोलना गिना जाएगा।
6. असली JSON नमूने: कई जगहों वाला एक shift, और दो जगह वाला एक सवाल।

## User flow
**Resume:** Test page › Start › paper › Leave › वही test page › "Resume attempt" › उसी paper में वापस।

**Owner:** Website पर पूरे bank का scan › मिलान पक्का › shift publish › लगभग 3 मिनट में app में।

**Student, Matched:**
1. Home › Matched › shift।
2. ऊपर गिनती: "50 Mocks 12 · Wing Fire 4"।
3. Chip "Wing Fire" दबाएँ, तो सिर्फ़ Wing Fire वाले सवाल।
4. हर card पर JEE सवाल, और नीचे "HAMARA QUESTION · WING FIRE · Mock 7 · Q 12"।

**Student, किसी paper में:**
1. Chapter-wise test में "JEE MAIN 2027 MEIN AAYA" दबाएँ, तो JEE का सवाल और options दिखें।
2. Close दबाकर अपना जवाब दें।
3. Submit के बाद solutions में वही बटन, अब सही जवाब और Solution के साथ।

## UI/UX feel
- **Matched:** अपने आज के पीले-नारंगी रंग में।
  - जगह के निशान छोटे गोल chips होंगे, हर जगह का अपना रंग, जैसे Wing Fire का अपना और Bloodline का लाल।
  - 340 चौड़ी screen पर निशान अगली पंक्ति में जाएँगे, कुछ कटेगा नहीं।
- **गिनती:** एक नज़र में पढ़ी जा सके, बड़े अक्षरों पर भी साफ़।
- **"JEE MAIN 2027 MEIN AAYA":**
  - छोटा नारंगी बटन, 44 point से छोटा नहीं।
  - सवाल, options और ऊपर के तीन गोल बटनों से अलग।
- **Sheet:**
  - नीचे से खुलेगी, ऊपर "JEE MAIN 2027 · 25 Jan · Shift 1 · Q 12"।
  - Android का back बटन sheet बंद करेगा, paper से बाहर नहीं ले जाएगा।
- **Resume:** बटन की जगह और रंग आज जैसे, सिर्फ़ सही शब्द।

## Implementation phases
सिर्फ़ Phase 1 अभी बनेगा। हर अगला phase आपकी हाँ के बाद होगा।

**Phase 1 (MVP, अभी): Resume, memory, आज के दिखावे की जाँच, website की माँग**
1. **पढ़ना:** खुला attempt होने पर website test की जानकारी में उसे कैसे बताती है। TEST account पर, सिर्फ़ पढ़कर।
2. **Resume ठीक:** खुला attempt हो तो "Resume attempt" और उसी paper में वापसी।
3. **जाँच:** TEST account पर एक बार Start › Leave › Resume › वही paper, फिर सारी पुरानी जाँचें।
4. **Memory में save:**
   - आपका विचार: मिलान पूरे bank से, website करेगी, हम सिर्फ़ दिखाएँगे।
   - आपके फ़ैसले: 4 तक, सबसे क़रीबी पहले; रंगीन निशान और गिनती; हर paper में बटन, test के दौरान Solution वाले नियमों से।
   - Solution वाला पुराना plan अपनी अलग file में।
5. **आज के दिखावे की जाँच (कोई बदलाव नहीं):** एक बना हुआ shift, सिर्फ़ जाँच के अंदर, जिसमें Wing Fire, Chapter-wise और High Chance के सवाल हों। पक्का करना कि आज का server और app उन्हें बिना ग़लती दिखाते हैं: 4 की सीमा, "कहाँ से" वाली पंक्ति, shift का paper और Matched mocks।
6. **"App की माँग" document** का Matched वाला हिस्सा, और website job में चिपकाने वाला छोटा संदेश।
7. **स्वतंत्र पूरी जाँच,** फिर आपसे Publish की हाँ (सिर्फ़ Resume वाला बदलाव phone तक जाएगा)।

**Phase 2: Matched में निशान और गिनती** (website के पक्के खाने आने के बाद)
1. Pipeline नए खाने साथ लाए। पुराने app को कुछ अलग नहीं जाएगा।
2. हर "हमारे सवाल" पर रंगीन निशान और ठीक जगह। एक सवाल कई जगह हो तो एक बार, सारे निशानों के साथ।
3. Shift के card, shift के page और Matched mocks पर गिनती।
4. Shift के page पर छाँटने के chips।
5. जाँच 340 और 390 चौड़ी screens पर, फिर पुरानी और स्वतंत्र जाँच, फिर आपसे Publish और build की हाँ।

**Phase 3: हर paper में "JEE Main 2027 में आया"**
1. Pipeline website के मिलानों की छोटी list phone तक लाए, एक बार हर बार app खुलने पर।
2. Test में बटन और sheet: JEE 2027 का सवाल और options।
3. Solutions में बटन और sheet: सवाल, options, सही जवाब और Solution।
4. Test में JEE 2027 का Solution, Solution वाले नियमों से। यह Solution plan के Phase 4 के साथ जुड़ेगा।
5. AITS, Live, competitions और TEST copies में test के दौरान बटन नहीं। Matched papers आज जैसे।
6. TEST account पर हर तरह के paper की जाँच, फिर पुरानी और स्वतंत्र जाँच, फिर आपसे Publish और build की हाँ।

## Assumptions
- **मिलान सिर्फ़ website करेगी (आपका फ़ैसला)।** हमारा server और app कभी मिलान नहीं करेंगे, सिर्फ़ लाएँगे और दिखाएँगे।
- **जगहों की list:** 50 Mocks, Wing Fire, Bloodline, Chapter-wise, High Chance, Student Choice। Bloodline मैंने अपनी ओर से जोड़ा है, क्योंकि वह Wing Fire जैसा ही track है।
- **गिनती:** किसी जगह की गिनती में वे JEE सवाल आएँगे, जिनका कम से कम एक मिला सवाल वहाँ से है। इसलिए जगहों का जोड़ कुल matched से ज़्यादा हो सकता है।
- **Matched papers** (shift का paper और Matched mocks) आज जैसे रहेंगे: हर सवाल के नीचे JEE सवाल अपने-आप, बिना बटन।
- **Test के दौरान बटन** AITS, Live exam, competitions और TEST copies में नहीं होगा। Submit के बाद AITS के result में भी दिखेगा।
- **PYQ papers** में यह बटन नहीं होगा, क्योंकि उनके सवाल ख़ुद JEE के हैं।
- **Test में JEE 2027 का Solution** website के Solution नियमों के बिना कभी नहीं खुलेगा।
- **Phase 2 और 3** website के पक्के खाने और असली नमूने आने के बाद ही बनेंगे।
- **Solution वाला plan** (8 phases) वैसा ही रहेगा, और Phase 1 में अपनी अलग file में रखा जाएगा।
