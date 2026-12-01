# JEELIVE app → website: Rapid Fire ka naya look (1 Dec 2026)

**Kya badla, ek line mein:** Rapid Fire ka bahar wala button ab "ENTER" nahi, **"QUIZ"** hai. Uske upar ek gol royal-blue chakra hai jisme wahi pehla neela heera dheere-dheere ghoomta hai. Andar Arena home par beech ka dabba ab owner ki PCM picture hai, jiske peeche sunehri roshni saans leti hai.

Is zip mein:
- yeh guide
- `screenshots/` (app preview, TEST account, koi naam ya number nahi)
- `pictures/` (wahi chhoti files jo app chalata hai)

Owner ke "deploy" ke bina kuch live nahi jaata. App ki taraf yeh sab abhi preview par hai.

---

## A. Bahar ka button (website par jahan bhi Rapid Fire ka bahar wala button hai)

App mein yeh neeche ki 5 wali patti ke beech mein hai, patti se thoda upar utha hua.

| Cheez | Kaisa |
| --- | --- |
| Naam | **QUIZ** (capital). Website par bhi yahi, owner ka faisla. |
| Naam ka rang | `#FFC24D` (orange-gold), bold, 10.5 px (360 px se kam chaudi screen par 10 px), letter-spacing 0.9 px |
| Naam ki chamak | `text-shadow: 0 0 6px #FF7A2F`. Parent par `overflow: visible` rakhein, warna Chrome chamak ko ek dabbe mein kaat deta hai. |
| Gola | 60 × 60 px (360 px se kam chaudai par 52 × 52), poora gol. Sthir, **nahi ghoomta**. |
| Gole ka kinara | 2 px, `#8FA8FF` |
| Gole ke andar | beech mein `#4D7CFF` 55 % se kinare par `#0B0B0D` tak gol (radial) roshni; `overflow: hidden` |
| Jagah | patti mein beech ka khana (baaki chaar se 1.3 guna chauda), gola patti se 22 px upar utha hua, gole aur naam ke beech 4 px |
| Heera | `pictures/neela_heera.webp` (190 × 224). Gole ki chaudai ka 70 % (60 wale gole mein 42 × 50, 52 wale mein 36 × 43), beech mein. |
| Heera ka ghoomna | 0° → 360°, **clockwise**, 8 second mein ek chakkar, ek jaisi speed (linear), lagatar. Kone kabhi gole se bahar nahi jaate. |
| Andar ki aag | `pictures/neela_heera_doosri_aag.webp` (wahi size), heere ke theek upar, heere ke saath hi ghoomti hai. Iski opacity 0 → 0.9 (420 ms) → 0.3 (300 ms) → 0.75 (380 ms) → 0 (520 ms), har kadam ease-in-out, lagatar (1.62 s ka chakkar). Dono picture ke baari-baari halka-gehra hone se aag timtimati hai. |
| Chuna hua ho to | gola 1.08 guna bada |
| Dabate waqt | poora button 0.92 guna |
| "Kam animation" (`prefers-reduced-motion: reduce`) | na ghoomna, na timtimana: sirf pehli picture, sthir |
| Screen reader | "Quiz, Rapid Fire" |

**Website ke liye seedha CSS (React web):**

```html
<button class="rf-quiz" aria-label="Quiz, Rapid Fire">
  <span class="rf-quiz-ring">
    <span class="rf-quiz-gem">
      <img src="neela_heera.webp" alt="" />
      <img class="flicker" src="neela_heera_doosri_aag.webp" alt="" />
    </span>
  </span>
  <span class="rf-quiz-label">QUIZ</span>
</button>
```

```css
.rf-quiz { display: flex; flex-direction: column; align-items: center; gap: 4px; margin-top: -22px; overflow: visible; background: none; border: 0; }
.rf-quiz:active { transform: scale(0.92); }
.rf-quiz[aria-current="page"] .rf-quiz-ring { transform: scale(1.08); }
.rf-quiz-ring { width: 60px; height: 60px; border-radius: 50%; border: 2px solid #8FA8FF; overflow: hidden;
  background: radial-gradient(circle, rgba(77, 124, 255, 0.55) 0%, #0B0B0D 100%);
  display: flex; align-items: center; justify-content: center; }
.rf-quiz-gem { position: relative; width: 70%; aspect-ratio: 190 / 224; animation: rf-turn 8s linear infinite; }
.rf-quiz-gem img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }
.rf-quiz-gem img.flicker { opacity: 0; animation: rf-flicker 1.62s ease-in-out infinite; }
.rf-quiz-label { font-weight: 700; font-size: 10.5px; letter-spacing: 0.9px; color: #FFC24D; text-shadow: 0 0 6px #FF7A2F; }
@keyframes rf-turn { to { transform: rotate(360deg); } }
@keyframes rf-flicker { 0% { opacity: 0 } 25.9% { opacity: 0.9 } 44.4% { opacity: 0.3 } 67.9% { opacity: 0.75 } 100% { opacity: 0 } }
@media (max-width: 359px) { .rf-quiz-ring { width: 52px; height: 52px; } .rf-quiz-label { font-size: 10px; } }
@media (prefers-reduced-motion: reduce) { .rf-quiz-gem, .rf-quiz-gem img.flicker { animation: none; } }
```

Dekhiye: `screenshots/01_bahar_button_paas_se_1/2/3.png` (heera teen alag jagah par, ghoomna samajh aaye) aur `screenshots/02_home_neeche_ki_patti.png` (patti mein button ki jagah).

---

## B. Andar ka Arena home (sirf record ke liye)

Website par Rapid Fire ka andar ka hissa abhi nahi khulta. Kabhi banaye to aisa ho:

- **Beech ka dabba hata diya:** teen dabbon mein beech wala "PHY CHEM MATHS · Revision" ab nahi hai.
- **Uski jagah owner ki PCM picture khud hai:** `pictures/pcm_picture.webp`, 360 × 363 (π, atom, flask, kitaab, sunehra frame).
  - Kone pehle se gol kate hue hain (transparent).
  - Na peeche dabba, na upar koi shabd.
- **Size:**
  - Chaudai dabbe jitni, par 132 px se zyada nahi. Oonchai = chaudai × 363 / 360. Dabbe ke beech mein.
  - Teeno dabbe ek line mein (beech mein 10 px), hamesha barabar unche, har phone chaudai par: 390 / 412 par 123 px, 340 par 113 px.
- **Sunehri roshni (picture ke peeche):**
  - Teen gol-kone wali parat, rang `#FFD75E`:
    - picture se 6 px bahar, taaqat 0.10
    - 4 px bahar, taaqat 0.16
    - 2 px bahar, taaqat 0.26
  - Har parat ka kona: picture ki chaudai ka 18.6 % + jitni bahar hai.
  - Poori roshni ki opacity 0.35 ↔ 1, 1.1 s ease-in-out, aage-peeche (ek saans ≈ 2.2 s), lagatar.
  - "Kam animation" par roshni 0.6 par ruki rehti hai.
  - Dabba band ho (jaise bina internet) to poora dabba roshni samet 0.5 opacity, baaki dabbon jaisa.
- **Dabane par:** pehle jaisa chapter chunne wala hissa ("Choose your battleground").
- **Screen reader:** "PHY CHEM MATHS. Revision".

Dekhiye: `screenshots/03_…_roshni_tez.png`, `04_…_roshni_madhim.png` (390 px), `05_…_340_chhota_phone.png`.

---

## C. Website kya na badle

- Rapid Fire ka khel, uske niyam, score aur apni baaki screens waise hi rahein.
- Sirf bahar ka button app jaisa ho (A).
- Pehle aazmaaye gaye look (aag wala gola, PCM badge, gulabi patti) ab kahin nahi hain. Sirf yahi aakhri look.

---

## Pictures kahan lagengi

| File | Size | Kahan |
| --- | --- | --- |
| `pictures/neela_heera.webp` | 190 × 224, 15 KB | Bahar ka button: gole ke andar ghoomta heera |
| `pictures/neela_heera_doosri_aag.webp` | 190 × 224, 15 KB | Wahi heera, doosri aag ke saath; pehli ke theek upar, timtimahat ke liye |
| `pictures/pcm_picture.webp` | 360 × 363, 37 KB | Arena home ka beech ka dabba (B) |

## Screenshots

| File | Kya dikhata hai |
| --- | --- |
| `01_bahar_button_paas_se_1.png` … `_3.png` | Gola aur QUIZ paas se, heera teen alag ghumav par (3× tez) |
| `02_home_neeche_ki_patti.png` | Home ka neeche ka hissa, patti mein button ki jagah (390 px phone) |
| `03_arena_teen_dabbe_390_roshni_tez.png` | Teen dabbe, roshni sabse tez (390 px) |
| `04_arena_teen_dabbe_390_roshni_madhim.png` | Teen dabbe, roshni sabse madhim (390 px) |
| `05_arena_teen_dabbe_340_chhota_phone.png` | Chhota phone (340 px), teeno barabar |

**Badlaav ke baad:** apne bahar wale button ka ek screenshot owner ko bhejiye. App ki taraf use is guide se milaya jayega; farak hua to ek chhoti list jayegi.
