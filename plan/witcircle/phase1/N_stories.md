# N. Every story, its slides and links (10 Dec 2026)

Home's Stories row as this server answers it today (`GET /api/app/stories`, status 200), then the app's own story parts (`frontend/src/stories/`): the slides' words and the screens their buttons open.

## The row's fields

`version`, `items`, `items[].id`, `items[].name`, `items[].state`, `dates`, `dates.comedk`, `dates.wb`, `dates.advanced`, `art`, `art.advanced`, `art.comedk`, `art.wb`, `cards`, `edition`, `now`, `next_at`

## Stories in the row: 9

| id | name | state |
| --- | --- | --- |
| friends | Friends | live |
| pyq | JEE PYQs | live |
| bitsat | BITSAT | live |
| bloodline | Bloodline | live |
| wingfire | Wing Fire | live |
| chapters | Chapter-wise | live |
| comedk | COMEDK Mocks | soon |
| wb | WB Mocks | soon |
| advanced | JEE Advanced Mock | soon |

## `src/stories/Glow.tsx` (0 texts, 0 links)


## `src/stories/JewelCard.tsx` (0 texts, 0 links)


## `src/stories/Ring.tsx` (1 texts, 0 links)

- L41 · rotate: `${clock.spin.get() * 360}deg`

## `src/stories/SlideCard.tsx` (0 texts, 0 links)


## `src/stories/SoonCard.tsx` (10 texts, 0 links)

- L45: `IT'S TODAY`
- L45: `IT'S COMING SOON`
- L53: `din baaki`
- L55: `Exam:`
- L57: `Aaj exam hai`
- L58: `· All the best!`
- L60: `Exam ho gaya`
- L61: `ko hua. Ab cut off aur colleges dekho.`
- L63: `Tareekh abhi announce nahi hui`
- L64: `Official tareekh aate hi yahan ulti ginti dikhegi.`

## `src/stories/StoriesRail.tsx` (2 texts, 0 links)

- L41 · accessibilityLabel: `${story.name} story${soon ? ", jaldi aa raha" : ""}${seen ? "" : ", nayi"}`
- L45: `JALDI`

## `src/stories/StoryPage.tsx` (0 texts, 0 links)


## `src/stories/Viewer.tsx` (5 texts, 0 links)

- L135: `${story.name}: ${slide?.title ?? ""}`
- L136 · label: `Agli slide`
- L136 · label: `Pichhli slide`
- L147 · accessibilityLabel: `Story band karo`
- L188 · rotateY: `${Math.max(-1, Math.min(1, p)) * 90}deg`

## `src/stories/config.ts` (16 texts, 7 links)

Links: `/(tabs)/mission`, `/(tabs)/rank`, `/(tabs)/rapid`, `/(tabs)/tests`, `/pyq`, `/score200/bloodline`, `/score200/wingfire`

- L18 · name: `JEE PYQs`
- L20 · name: `Wing Fire`
- L21 · name: `COMEDK Mocks`
- L21 · name: `WB Mocks`
- L22 · name: `JEE Advanced Mock`
- L64 · label: `Rapid Fire kholo`
- L65 · label: `Papers dekho`
- L66 · label: `Mocks kholo`
- L67 · label: `Bloodline kholo`
- L68 · label: `Wing Fire kholo`
- L69 · label: `Chapters kholo`
- L77: `stories ${r.status}`
- L132 · label: `Mocks kholo`
- L133 · label: `Mocks kholo`
- L134 · name: `JEE Advanced`
- L134 · label: `Mocks kholo`

## `src/stories/edition.ts` (0 texts, 0 links)


## `src/stories/examDate.ts` (1 texts, 0 links)

- L19 · date: `${d} ${MONTHS[mo - 1]} ${y}`

## `src/stories/parts.ts` (125 texts, 1 links)

Links: `/(tabs)/rapid`

- L21 · label: `Rapid Fire kholo`
- L22 · label: `Gang kholo`
- L31 · eyebrow: `TUMHARA FRIEND CODE`
- L31: `Friend Code`
- L31 · subtitle: `Dost ko bhejo: Rapid Fire → Gang → code daalo.`
- L32 · eyebrow: `RAPID FIRE · GANG`
- L32 · title: `Apni Gang banao`
- L32 · subtitle: `Dosto ke saath Gang, Cups aur Match Rooms.`
- L34 · eyebrow: `1V1 CHALLENGE`
- L34 · title: `Dost ko 1v1 challenge karo`
- L34: `${online[0].name} abhi online hai.`
- L34: `Rapid Fire mein kisi bhi dost ko 1v1 bulao.`
- L34 · label: `Challenge karo`
- L35 · eyebrow: `1V1 CHALLENGE`
- L35 · title: `Pehle ek dost jodo`
- L35 · subtitle: `Friend Code bhejo, phir 1v1 challenge karo.`
- L37 · eyebrow: `ONLINE DOST`
- L37 · title: `${online.length} dost abhi online`
- L37 · sub: `Level ${p.level}`
- L40 · eyebrow: `RAPID FIRE · DOST`
- L41: `${online.length} dost online hain`
- L41: `${items.length} dost jude hain`
- L41: `Dost jodo, saath khelo`
- L42: `Kisi bhi dost ko 1v1 Rapid Fire mein challenge karo.`
- L42: `Apna Friend Code bhejo. Jo judenge, woh yahan dikhenge.`
- L44: `Level ${p.level}`
- L51: `${p.exam_date} · Shift ${p.shift}`
- L65 · eyebrow: `SABSE NAYE PAPERS`
- L65: `JEE Main ${years[0]}`
- L65: `Naye papers`
- L65 · sub: `${p.count} sawal · ${p.minutes} min`
- L66 · title: `${years.length} saal ke papers`
- L66 · subtitle: `Har saal ki har shift, asli paper.`
- L69 · eyebrow: `AAJ KA PAPER`
- L69 · subtitle: `${p.count} sawal · ${p.minutes} min · ${p.maximum} marks`
- L71 · eyebrow: `KITNE KIYE`
- L71: `${done} papers kiye`
- L71: `Abhi 0 papers kiye`
- L71: `Baaki papers bhi pakdo.`
- L71: `Pehla paper aaj shuru karo.`
- L75 · eyebrow: `JEE MAIN · ASLI PAPERS`
- L75 · title: `${d.total} asli papers`
- L76: `Pehla paper shuru karo. Har shift ka asli paper.`
- L76: `${years[years.length - 1]} se ${years[0]} tak, har shift ka paper.`
- L76: `Har shift ka asli paper.`
- L79 · eyebrow: `ADHOORA PAPER`
- L79 · subtitle: `Jahan chhoda tha, wahin se shuru.`
- L79 · label: `Wapas shuru karo`
- L101 · eyebrow: `AGLA MOCK`
- L101: `BITSAT Mock`
- L101: `${start.count} sawal, asli BITSAT jaisa.`
- L101 · label: `Shuru karo`
- L102 · eyebrow: `KITNE KIYE`
- L102: `${done} mocks kiye`
- L102: `Abhi 0 mocks kiye`
- L102: `${left} baaki. Agla aaj hi do.`
- L102: `Pehla full mock aaj do.`
- L106 · eyebrow: `FULL MOCK KA PATTERN`
- L106: `${shape.count} sawal · ${mins} min`
- L106: `${shape.count} sawal`
- L107: `Har sahi par ${signed(r.correct)}, har galat par ${signed(r.wrong)}.`
- L112 · eyebrow: `BITSAT · FULL MOCKS`
- L112 · title: `${total} full mocks`
- L112: `Asli BITSAT jaisa paper, asli time ke saath.`
- L112: `Pehla mock shuru karo. Asli BITSAT jaisa paper.`
- L115 · eyebrow: `ADHOORA MOCK`
- L115: `BITSAT Mock`
- L115 · subtitle: `` ${resume.count ? `${resume.count} sawal · ` : ""}jahan chhoda tha wahin se ``
- L115 · label: `Jaari rakho`
- L128 · subtitle: `${t.promise}. Mocks jaldi khulenge.`
- L132 · eyebrow: `AGLA MOCK`
- L132 · title: `Mock ${next.n}`
- L132 · subtitle: `${story.name} ka agla paper tayaar hai.`
- L132 · label: `Shuru karo`
- L133 · eyebrow: `BEST VS TARGET`
- L133: `${bestN} / ${best.max}`
- L133: `Target ${t.target}`
- L134: `Pehla mock do, phir yahan best score dikhega.`
- L134: `Target ${t.target} paar. Ab aur upar.`
- L134: `Target ${t.target} se ${t.target - bestN} marks door.`
- L136 · eyebrow: `WEIGHTAGE PRECISED MOCK`
- L136 · title: `Apna naya paper`
- L136 · subtitle: `Sabse zyada aane wale chapters par, sirf tumhare liye.`
- L136 · label: `Paper banwao`
- L139: `${t.promise}. Pehla mock aaj do.`
- L140 · label: `Mocks kiye`
- L142 · eyebrow: `ADHOORA MOCK`
- L142 · title: `Mock ${next.n}`
- L142 · subtitle: `Jahan chhoda tha, wahin se shuru.`
- L142 · label: `Jaari rakho`
- L161 · label: `Physics chapters`
- L163 · subtitle: `${counts[s] // d.items.length} chapters, har chapter ka apna test.`
- L164 · label: `${short} chapters`
- L166 · eyebrow: `PHYSICS · KITNE BAAKI`
- L166 · title: `${left.length} chapters baaki`
- L166: `Ek-ek karke sab pakdo.`
- L166: `Pehla chapter test aaj do.`
- L170 · eyebrow: `JEE MAIN · CHAPTER-WISE`
- L170 · title: `${sum // d.items.length} chapter tests`
- L170 · subtitle: `Ek chapter, ek test. Kamzor chapter pakdo.`
- L173 · eyebrow: `ADHOORA CHAPTER TEST`
- L173: `Chapter test`
- L173 · subtitle: `Jahan chhoda tha, wahin se shuru.`
- L173 · label: `Jaari rakho`
- L197 · eyebrow: `AGLA MOCK`
- L197: `${name} Mock`
- L197: `${start.count} sawal, asli ${name} jaisa.`
- L197 · label: `Shuru karo`
- L198 · eyebrow: `KITNE KIYE`
- L198: `${done} mocks kiye`
- L198: `Abhi 0 mocks kiye`
- L198: `${left} baaki. Agla aaj hi do.`
- L198: `Pehla full mock aaj do.`
- L202 · eyebrow: `FULL MOCK KA PATTERN`
- L202: `${shape.count} sawal · ${mins} min`
- L202: `${shape.count} sawal`
- L203: `Har sahi par ${signed(r.correct)}, har galat par ${signed(r.wrong)}.`
- L208 · eyebrow: `${name.toUpperCase()} · FULL MOCKS`
- L208 · title: `${total} full mocks`
- L208: `Asli ${name} jaisa paper, asli time ke saath.`
- L208: `Pehla mock shuru karo. Asli ${name} jaisa paper.`
- L211 · eyebrow: `ADHOORA MOCK`
- L211: `${name} Mock`
- L211 · subtitle: `` ${resume.count ? `${resume.count} sawal · ` : ""}jahan chhoda tha wahin se ``
- L211 · label: `Jaari rakho`

## `src/stories/rankSlide.ts` (27 texts, 1 links)

Links: `/(tabs)/rank`

- L14 · jee: `JEE Main`
- L14 · adv: `JEE Advanced`
- L28 · name: `RANK WORLD`
- L28 · label: `Rank predict karo`
- L28 · title: `Marks se rank jaano`
- L28: `${e} ke marks daalo, expected rank turant.`
- L29 · name: `CUT OFF`
- L29 · label: `Cut off dekho`
- L29 · title: `Kis college ka kitna cut off?`
- L29: `${e} ke har round ka cut off, college ya branch se.`
- L30 · name: `TARGET MARKS`
- L30 · label: `Target marks dekho`
- L30 · title: `Dream seat ke liye kitne marks?`
- L30: `College chuno, dekho ${e} mein kitne marks chahiye.`
- L31 · name: `COLLEGE WORLD`
- L31 · label: `Colleges dekho`
- L31 · title: `Apne score se colleges dekho`
- L31: `${e} score se Safe, Likely aur Borderline seats.`
- L32 · name: `COLLEGE COMPARE`
- L32 · label: `Colleges compare karo`
- L32 · title: `Do colleges, side by side`
- L32: `Branch, cut off aur seats ek saath milao.`
- L33 · name: `DREAM COLLEGE`
- L33 · label: `Dream college chuno`
- L33 · title: `Dream college kitna door?`
- L33: `Dream college chuno, dekho kitne marks door hai.`
- L58 · eyebrow: `RANK · ${c.name}`

## `src/stories/seen.ts` (0 texts, 0 links)


## `src/stories/slides.ts` (7 texts, 0 links)

- L39: `${state.days} din baaki`
- L39: `Aaj exam hai`
- L40: `Exam ho gaya`
- L40: `Tareekh abhi announce nahi hui`
- L42 · title: `${exam} · ${said}`
- L50 · subtitle: `Ek tap mein seedha wahin.`
- L71 · eyebrow: `JEELIVE SE`

## `src/stories/taps.ts` (0 texts, 0 links)


## `app/stories/[id].tsx` (0 texts, 0 links)


## Taps counted so far (story, button: taps)

- `advanced` · `main`: 185
- `advanced` · `open`: 587
- `advanced` · `second`: 40
- `bitsat` · `card`: 44
- `bitsat` · `main`: 201
- `bitsat` · `open`: 922
- `bitsat` · `second`: 20
- `bloodline` · `main`: 80
- `bloodline` · `open`: 487
- `chapters` · `main`: 80
- `chapters` · `open`: 433
- `comedk` · `main`: 104
- `comedk` · `open`: 662
- `comedk` · `second`: 40
- `friends` · `main`: 80
- `friends` · `open`: 330
- `pyq` · `card`: 1
- `pyq` · `main`: 203
- `pyq` · `open`: 1174
- `pyq` · `second`: 43
- `wb` · `open`: 444
- `wingfire` · `main`: 80
- `wingfire` · `open`: 416
