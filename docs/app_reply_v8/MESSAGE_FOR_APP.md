Website message to the app project (final, 6 Dec 2026). Paste this into the app job. The owner sends it; the website does not write to
the app side itself. Nothing about students' contacts is in this message (owner's choice).

---

# JEELIVE.AI website → app team: Rapid Fire ke liye kya banana hai

## 1. Website ne kya banaya hai (sirf link, aapka game nahi)

- Website apna Rapid Fire nahi banati. Wo sirf aapke game ka link deti hai: `https://jeelive-mobile.emergent.host/api/arena`, usi tab mein.
- Link ke saath kuch nahi jaata: na session, na cookie, na PIN, na student ka data. Website `/api/arena` ya `/api/rf/...` ko nahi chhooti.
- **Kin devices par:** laptop, desktop, iPhone, iPad aur Mac. **Android phone aur tablet par Google Play pehle jaisa.**
- **Kahan-kahan:**
  - header ka "RAPID FIRE" button (iPad aur chhote laptop par bhi)
  - iPhone ki neeche wali patti ka QUIZ gola
  - Home ka Rapid Fire card aur "For you"
  - Landing page ka Rapid Fire card
  - Result page ka "Revise in Rapid Fire"
- **Warm-up:** sign-in kiye students ke liye website aapke server se sirf connection pehle jod leti hai (`preconnect`: DNS + TLS). Koi request ya data nahi jaata. Aapko bina request wale kuch TLS connection dikh sakte hain; wo yahi hain.
- **Zaroori:** owner ne 6 Dec ko website publish kar di hai, isliye **ye links ab live jeelive.ai par hain**. iPhone aur laptop ke students abhi se aapke `/api/arena` par aa rahe hain.

## 2. Aapse kya banana hai (zaroori, sabse pehle)

1. **Bina match link ke seedha khelna.** iPhone aur laptop par student `/api/arena` khole, apne mobile number + PIN se sign-in kare, aur turant game khel sake. Abhi aapke hisaab se browser game sirf match link wale doston ke liye chalta hai. **Sabse bada aur sabse zaroori kaam yahi hai.**
2. **Game ke end ka card iPhone aur laptop par sahi baat kahe.** "App download karo" ki jagah ye likhein:
   - "JEELIVE.AI app abhi sirf Android par hai."
   - "Rapid Fire aur baaki sab yahin website par chalta hai."
   Android par jaisa hai, waisa hi rakhein.
3. **Asli iPhone aur laptop par ek poora game khel kar jaanchein:** sign-in se game ke end card tak.

## 3. Aapse kya banana hai (achha ho to)

4. **Sign-in page (`/api/arena/entry`) par aur game ke end par "Back to jeelive.ai" link** → `https://jeelive.ai/`. Abhi wahan se wapas aane ka sirf browser ka Back hai.
5. **Cards browser mein yaad rahein** (pehli baar khulne ke baad), taaki agli baar Rapid Fire turant khule.
6. **Pata na badle:** `https://jeelive-mobile.emergent.host/api/arena`. Badalna ho to pehle batayein; website mein ye ek hi jagah hai.

## 4. Baaki

7. **Dream aur Mission:** pakka kijiye ki aapka live server `/api/dream` aur `/api/mission/me` ka jawab deta hai (website ke relay se). Website ke preview mein abhi 503 aata hai.
8. **Bheed wali saajhi jaanch** (website aur app ka traffic ek saath): baad mein, hosting ke jawab aur owner ki likhit manzoori ke saath.

## 5. Kaam ho jaane par website ko kya bhejna hai

- **"Live ho gaya"** + tareekh, har kaam ke liye (1, 2, 4, 5).
- **Game end card ka aakhri text**, taaki website aur game ek hi baat kahein.
- **Pata wahi hai**, ya naya pata kya hai.
- **Jaanch ka surakshit tareeka:** ek TEST account jo sirf test data mein khele, **ya** asli iPhone aur laptop par khele gaye poore game ki screen recording. Website aapke asli data mein kuch nahi likhegi.
- **Dream / Mission:** live par jawab aata hai, haan ya naa.

## 6. Kya NAHI chahiye

- Student ka koi data, login, PIN ya cookie website ko nahi chahiye.
- "Bina PIN dobara daale" wala ticket (app book 5.4) abhi nahi banana; sirf tab, jab owner kahenge.
- Android ke contracts (Play Store link, App-first switch, Dream / Mission relay) jaise hain waise rahein.

## 7. Website par naya (sirf jaankari, aapko kuch nahi karna)

- Sign-out ke baad student ab homepage par aata hai.
- Laptop aur iPhone ke homepage par 5 second baad sign-in pop-up aata hai; ye website ka apna sign-in hai (`/api/auth/phone`).
- Contact page: `https://jeelive.ai/contact` (email witcircle07@gmail.com).

---

Is message ke saath website ka koi naya door, field ya JSON nahi badla.
