Website message to the app project (6 Dec 2026). Paste this into the app job. The owner sends it; the website does not write to the app
side itself. Nothing about students' contacts is in this message (owner's choice).

---

## 1. Aapka sawaal: kya website apna Rapid Fire bana rahi hai?

Nahi. Website apna Rapid Fire nahi bana rahi, aur banayegi bhi nahi. Website sirf ek button aur ek link deti hai, jaisa aapne khud app book
(Part 5.3, "a link, nothing else") mein likha tha. Rapid Fire ke cards, rules, coins, friends aur data sab aapke paas hi rehte hain. Website
`/api/arena` ya `/api/rf/...` ke neeche kuch nahi chhooti.

- **Link:** `https://jeelive-mobile.emergent.host/api/arena`, usi tab mein khulta hai.
- **Link mein kuch nahi jaata:** na session, na cookie, na PIN. Website koi data nahi bhejti. "Bina PIN dobara daale" wala ticket (book 5.4)
  nahi bana; wo sirf tab banega jab owner kahenge, aur tab aap apna hissa saath mein banayenge.
- **Kin devices par:** laptop, desktop, iPhone aur iPad. **Android phone aur Android tablet par Google Play pehle jaisa** (naya tab), har jagah.
- **Kahan-kahan:**
  - header ka "RAPID FIRE" button (1024 px aur upar pehle se; ab 768-1023 px par bhi: iPad, chhota laptop; 768-819 px par sirf icon).
    Android tablet par ye button Google Play kholta hai; Android phone ka header, seedha ya tircha, bilkul pehle jaisa.
  - iPhone ki neeche wali patti ka QUIZ gola
  - Home ka Rapid Fire card ("20-second formula duels with friends. Same account." + "Play now") aur "For you" item
  - Landing page (bina sign-in) ka Rapid Fire card
  - Result page ka "Revise in Rapid Fire"
- **Halka warm-up:** sign-in kiye laptop / desktop / iPhone / iPad students ke liye website page khulne ke thodi der baad, aur Rapid Fire
  button par ungli / mouse aate hi, aapke server se sirf connection pehle jod leti hai (`<link rel="preconnect">`: DNS + TLS). Isme koi
  request, koi card, koi data nahi jaata. Aapke server par bina request wale kuch TLS connection dikh sakte hain; wo yahi hain.

## 2. Website ne kya jaancha (6 Dec 2026, Safari ka engine WebKit, sirf dekha, kuch type ya submit nahi)

- iPhone 15, naya iPad (iPadOS "Mac" wala) aur Mac Safari par `/api/arena` -> `/api/arena/entry` khulta hai: "RAPID FIRE · ONE ACCOUNT",
  Sign in / Create account, mobile number (`type=tel`) aur 4-digit PIN (`inputmode=numeric`). Page errors nahi, sideways scroll nahi.
- Bina sign-in ke `GET /api/jl/auth/refresh` 401 deta hai; ye theek lagta hai.
- **Nahi jaancha ja saka:** game khelna (iske liye aapka account chahiye aur ye aapke live data mein likhta), aur asli iPhone (yahan sirf
  Safari ka engine hai; notch, asli keyboard, Safari toolbar nahi).

## 3. Rapid Fire ke liye aapse maang

1. **Sign-in page par "Back to jeelive.ai" link.** Abhi `/api/arena/entry` par jeelive.ai wapas jaane ka koi link nahi hai (sirf browser ka Back).
2. **iPhone aur laptop par Rapid Fire seedha khule, match link ki zaroorat na ho.** Owner ke mutabik aapne bataya hai ki browser Rapid Fire
   abhi sirf match link wale doston ke liye chalta hai, aur ise aapne apna bacha kaam bataya hai. Owner website ka Rapid Fire tabhi publish
   karna chahte hain jab ye live ho jaaye.
3. **Game ke end ka "app download karo" card** iPhone aur laptop par sahi baat kahe. Website ka apna sandesh: "JEELIVE.AI app abhi sirf
   Android par hai." Aur: "Rapid Fire aur baaki sab yahin website par chalta hai."
4. **Cards pehli baar khulne ke baad browser mein rahein**, taaki agli baar Rapid Fire turant khule. Asli tezi yahi hai; website ka warm-up
   sirf second ka ek hissa bachata hai.
5. **Asli iPhone aur laptop par ek poora game khel kar jaanch**, sign-in se game ke end tak.
6. **Rapid Fire ka pata na badle.** Badle to website ko pehle bata dein; website mein ye ek hi jagah (`frontend/src/lib/rapidFire.js`) hai.
7. **Inke live hone par owner ko bata dein**, taaki website sirf dekhne wali dobara jaanch kare (bina match link ke seedha khulna, Back link,
   end ka card).

## 4. Baaki features ke liye aapse maang

1. **Dream aur Mission:** pakka kijiye ki aapka server live par `/api/dream` aur `/api/mission/me` (website ke relay se) ka jawab deta hai.
   Website ke preview mein abhi 503 aata hai.
2. **Bheed wali jaanch** (website aur app ka traffic ek saath): hosting ka jawab aane ke baad milkar, owner ki likhit manzoori ke saath.

---

Is message ke saath website ka koi naya door, field ya JSON nahi badla. Android ke saare contracts (Play Store link, App-first switch,
Dream / Mission relay) pehle jaise hain.
