# Website ka jawab: app ke 1 Dec wale message mein jo bacha hai

App ne 1 Dec ko website se kuch cheezein maangi thi. Unme se jo abhi bhi baaki hain, woh website par chhote aur alag pockets mein banengi.
Kaam ke do hisse hain: "Aage ke AITS" ki TEST copy kahin galti se na gine, aur Score 200 ke har sawaal ke saath uske tags jayein.

## Kiske liye
- **Owner (7004186276):** live par aane wale AITS din ki TEST copy aur Score 200 ka test dena.
- **App team:** saaf likha jawab, ki website kya bhejti hai, taaki app ka screen andaze se na bane.
- **Asli students:** inke liye kuch nahi badalta. Schedule, rank, leaderboard aur papers waise hi rehte hain.

## App ki maang aur uska haal

| # | App ne kya maanga | Haal | Is plan mein |
|---|---|---|---|
| 1 | `06_TEST_PASS_AITS.md` GitHub par ho | File website mein ban chuki hai, par GitHub par nahi gayi | Owner "Save to GitHub" dabayenge |
| 2 | Pass na ho to saaf "nahi" | Ho chuka: pass na ho to 404, login na ho to 401 | Sirf jawab file mein likhna |
| 3 | Copy par ek saaf nishaan | Abhi copy ka naam "TEST · …" hai, par paper, attempt aur result ke door mein alag nishaan nahi aata | **Banega** (Pocket 1) |
| 4 | Copy ka attempt My Tests, series history aur streak mein na aaye | Pakka nahi; My Tests aur Dream meter mein aa sakta hai | **Banega** (Pocket 2) |
| 5 | Copy ka result kab khulega, yeh door mein likha ho | Copy practice paper hai, result turant khulta hai | Door aur jawab file mein likha jayega (Pocket 1) |
| 6 | Copy page ka peeche wala link "Aage ke AITS" par le jaaye | Abhi "Back to JEE Main tests" par jata hai | **Banega** (Pocket 3) |
| B-1 | Score 200 ke har sawaal ke tags DNA se (app ne "haan" kaha) | Abhi poore nahi jaate | **Banega** (Pocket 4) |
| B-2 | Alag `bank_id` | App ne kaha zaroorat nahi; `source_evidence.score200.qid` kaafi hai | Nahi banega |
| C-1 | Door ke naam | App website ke naam padhegi (owner ka faisla) | Website ke naam nahi badlenge |
| C-8 | Wing Fire figure 598 / 597 | WF-06-23 ko owner gallery mein dekhenge | Phase 2 |

## Core features aur experience

**1. TEST copy ka saaf nishaan (Pocket 1)**
- Copy ke paper, attempt aur result ke door mein ek saaf `test_pass: true` aayega.
- Saath mein likha hoga ki result turant khulta hai.
- Copy ki pehchaan pehle jaisi rahegi: naam "TEST · …" aur id `testpass-` se shuru.

**2. Copy kahin nahi ginegi (Pocket 2)**
- Copy ke attempt in jagah nahi aayenge:
  - My Tests
  - Dream College meter
  - Misfire Mock ke sawaal
  - All India series history
  - Streak
  - Class ke aankde
- Yeh niyam website aur app dono par ek saath lagega, kyunki dono ko yahi door jawab dete hain.
- Copy ka result sirf "Aage ke AITS" page se khulega.

**3. Peeche ka link (Pocket 3)**
- Copy ke paper page par "Back to Aage ke AITS" dikhega, jo seedha `/test-pass` par le jayega.
- Baaki papers ka link waisa hi rahega.

**4. Score 200 ke tags (Pocket 4)**
Score 200 ke har sawaal ke saath ye jayenge, har ek 40 akshar tak:

| Field | Kahan se aata hai |
|---|---|
| `topic` | Primary chapter |
| `subtopic` | Primary topic |
| `concept` | Primary subtopic |
| `type` | Sawaal ka type |
| `skill` | Cognitive skill |
| `source` | "Bloodline" ya "Wing Fire" |

- Bloodline ke tags DNA Excel se aayenge, Wing Fire ke source text file se.
- Tags "Lagao" ke waqt lagte hain. Isliye jo bank is badlav ke baad upload hoga, uske har paper mein tags honge.

**5. Jawab file (Pocket 5)**
App ke liye website ki taraf se ek file banegi. Usme yeh hoga:
- C list ka haal.
- B-1 haan, B-2 nahi.
- "Aage ke AITS" ki chhe baaton ka jawab.
- Copy ka nishaan, aur pass band hone ki pehchaan: id `testpass-` aur jawab 404. Isse app khud "Yeh TEST pass ab band hai" dikha sakti hai.
- Score 200 ke tags ke field.
- Live upload ke waqt logs kaise dekhe jayenge.

Phir owner "Save to GitHub" dabayenge, taaki app team ko `06` aur yeh nayi file mil sake.

## User flow
1. Owner 7004186276 par "Test account lagao" dabate hain, phir "Aage ke AITS".
2. Owner `/test-pass` kholte hain (app mein patti, app ke apne kaam ke baad).
3. Aane wale din par "TEST copy kholo" dabate hain, phir paper → Start → Resume → Submit.
4. Result turant khulta hai.
5. "Back to Aage ke AITS" dabane par wapas list par aate hain.
6. Copy My Tests, Dream meter aur streak mein kahin nahi dikhti.
7. "Aage ke AITS hatao" dabane par list aur copy dono band ho jaate hain.

Score 200 mein owner upload → dry run → "Lagao" karte hain. Uske baad har sawaal ke saath tags app aur website dono ko jaate hain.

## UI/UX feel
- Nayi screen nahi banegi. Sirf copy page ka peeche wala link badlega, aur My Tests mein TEST copy nahi dikhegi.
- Har likhai Hinglish mein, seedhi. Rang ya design mein koi badlav nahi.

## Implementation phases

**Phase 1 (abhi, sirf preview):** Pocket 1 se 5 tak, har pocket alag:
1. Copy ka nishaan aur "result turant".
2. Copy ki ginti har jagah se bahar.
3. Peeche ka link.
4. Score 200 ke tags.
5. Jawab file.

Har pocket alag test database par jaancha jayega, aur uske saath purane features ki jaanch bhi chalegi. Isme deploy nahi hoga aur live par kuch nahi likha jayega.

**Phase 2 (owner ke "deploy" likhne ke baad, live):**
- Owner "Save to GitHub" dabate hain aur 7004186276 par dono nishaan lagate hain.
- Owner Score 200 ke banks upload karte hain. Upload ke waqt live ke logs dekhe jayenge.
- Owner WF-06-23 ko Mock 06 gallery mein dekh kar pass karte hain, phir mocks Live karte hain.
- App ke saath milkar test: website par shuru, phone par Resume, dono jagah ek hi score.

**Phase 3 (baad mein, sirf owner ke kehne par):**
- Score 200 ka upload bhi asli machine se karna.
- Score 200 ki rank aur Dream meter ginti.

## Assumptions
- Jo message aapne bheja, woh app ka 1 Dec ka message hai. Yeh plan sirf usme se bachi website ki cheezon ke liye hai.
- App website ke door ke naam hi padhegi (aapka faisla). Website par naye ya badle naam nahi aayenge.
- TEST copy practice paper hai, isliye uska result turant khulta hai. Asli din jaisa 11:59 PM tak band nahi rehta.
- TEST copy ke attempt sirf "Aage ke AITS" page par dikhenge. Website aur app ki baaki har ginti se bahar rahenge.
- Alag `bank_id` nahi banega. Printed id `source_evidence.score200.qid` mein hi rahegi.
- Score 200 ke tags naye upload ke "Lagao" par lagte hain. Live par banks abhi nahi daale gaye, isliye live ke saare papers mein tags honge. Preview ka purana bank dobara "Lagao" karne par tags paayega.
- Score 200 ka upload raasta waisa hi rahega jaisa abhi hai.
- GitHub par bhejna owner ka "Save to GitHub" se hoga.
- Owner ke "deploy" likhne tak deploy nahi hoga, live par kuch nahi likha jayega, aur database se kuch delete nahi hoga.
