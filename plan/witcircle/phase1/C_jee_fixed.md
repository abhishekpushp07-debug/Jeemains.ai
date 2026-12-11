# C. Every place the exam is fixed to JEE (10 Dec 2026)

Three lists: texts a student reads that name JEE, PCM, Maths, an IIT/NIT, a JEE-side exam (BITSAT, COMEDK, WBJEE, JEE Advanced), NTA or a year; the server's own texts of the same kind; and code values fixed to JEE (`"JEE"`, `"jee_main"`, `"PCM"`...). BITSAT, COMEDK, WBJEE and JEE Advanced stay on the JEE side (plan); they are listed so Phase 19 sees every one.

## On screens: 349 texts in 131 files

### `app/(tabs)/index.tsx` (2)

- L72 · prefetch(): `rf.catalog.JEE.portrait`
- L141 · title: `Matched with JEE Main`

### `app/(tabs)/mission.tsx` (1)

- L66: `200+ marks ek practice target hai, guarantee nahi. “PYQ DNA”, “institute se better” aur “100% made by AI Astra” creator ka design approach aur daava hai, koi independent audit nahi. Supplied solutions hi original source hain. NTA se affiliated nahi.`

### `app/(tabs)/rank.tsx` (6)

- L212: `JoSAA · CSAB · JAC Delhi · BITSAT · COMEDK · JEE Advanced · WBJEE, 2026 cutoffs`
- L227 · label: `JEE Main`
- L227 · label: `BITSAT`
- L227 · label: `COMEDK`
- L255: `2026 ke data par estimate. Asli cutoff har saal badalta hai.`
- L256: `Data: NTA JEE Main 2026, JoSAA 2026 Round 1–5, CSAB Special 2026 Round 1–2, JAC Delhi 2026 Round 1–4. Trend: JoSAA 2025 final round.`

### `app/(tabs)/rapid.tsx` (1)

- L50 · prefetch(): `u.${uid}.rfboard.JEE`

### `app/(tabs)/tests.tsx` (1)

- L125: `JEE Main · AITS`

### `app/attempt/[id].tsx` (3)

- L163: `+${rule.correct} · ${Number(rule.wrong) < 0 ? "−" + Math.abs(rule.wrong) : rule.wrong ?? 0}`
- L253 · width: `${(counts.answered / Math.max(1, questions.length)) * 100}%`
- L285 · label: `Text size ${Math.round(scale * 100)}%`

### `app/catalogue.tsx` (2)

- L20: `Mathematics`
- L79: `Resume${a.remaining_seconds ? " · " + fmtClock(Math.round(a.remaining_seconds)) + " left" : ""}`

### `app/choice/index.tsx` (10)

- L64: `se barabar aur mile-jule aayenge, JEE Main ke paper ki tarah.`
- L112: `JEE MAIN · CHAPTER-WISE SAWAAL`
- L116: `JEE Main ke chapter-wise sawaalon mein se chapters aur sawaal khud chuno. Result, analysis aur solutions har paper ki tarah milte hain.`
- L117: `JEE Main ke chapter-wise sawaal, aapke chune chapters ke hisaab se. Result, analysis aur solutions har paper ki tarah milte hain.`
- L119: `+${open.marks.correct} / −${Math.abs(open.marks.wrong)}`
- L120: `+${open.marks.correct} / −${Math.abs(open.marks.wrong)}`
- L126 · body: `Student Choice ke sawaal JEE Main ke chapter-wise sawaal hi hain. Abhi koi chapter khula nahi mila. Thodi der mein dobara dekho, ya chapter-wise tests kholo.`
- L136 · body: `Physics, Chemistry aur Maths ke chapters tick karo. Har chune chapter ka poora test milega: ek-ek karke do.`
- L141 · body: `Bas sawaalon ki ginti batao. Physics, Chemistry aur Maths mile-jule aayenge, JEE Main ki tarah.`
- L149: `Bas ginti batao; Physics, Chemistry aur Maths ke sawaal mile-jule aayenge, JEE Main ki tarah.`

### `app/choice/questions.tsx` (1)

- L118: `, chhoda hua 0. Paper Physics, Chemistry, Maths ke order mein banega; result, analysis aur solutions har paper ki tarah milenge.`

### `app/choice/shuffle.tsx` (3)

- L29 · Mathematics: `Maths`
- L42 · accessibilityLabel: `${Math.abs(by)} sawaal ${by < 0 ? "kam" : "zyada"}`
- L193: `, chhoda hua 0. Sawaal aapke chune chapters se random aayenge; paper Physics, Chemistry, Maths ke order mein banega. Result, analysis aur solutions har paper ki tarah milenge.`

### `app/high-chance/[subject].tsx` (2)

- L63 · eyebrow: `JEE Main · High chance`
- L75 · label: `JEE Main par wapas`

### `app/high-chance/chapterwise-make.tsx` (2)

- L66 · need(): `Mathematics`
- L66 · getHcQuestions(): `Mathematics`

### `app/high-chance/chapterwise.tsx` (2)

- L46 · eyebrow: `JEE Main · High chance`
- L53 · label: `JEE Main par wapas`

### `app/high-chance/mine.tsx` (3)

- L76 · eyebrow: `JEE Main · High chance`
- L94 · body: `JEE Main par High chance ya Chapter-wise se pehla mock banao.`
- L95 · label: `JEE Main par wapas`

### `app/matched/[id].tsx` (3)

- L42: `JEE Main ${year}`
- L42: `JEE Main`
- L54: `Hamare woh sawaal jo JEE Main mein match hue, ek paper mein. ⏎ Timer, result, analysis aur solutions: har paper ki tarah.`

### `app/matched/index.tsx` (3)

- L37 · width: `${Math.max(4, Math.round(s.matched / s.asked * 100))}%`
- L68 · eyebrow: `JEE Main`
- L83 · body: `JEE Main ke har shift ke baad yahan woh questions dikhenge jo hamare questions se match hue: unka question, aur uske saamne hamara.`

### `app/misfire/mock/new.tsx` (3)

- L33 · Mathematics: `Maths`
- L166: `Apni galtiyon ka JEE Main mock`
- L254 · width: `${step?.step === "keys" ? 20 + (80 * step.done) / Math.max(1, step.total) : 12}%`

### `app/offline/index.tsx` (1)

- L86: `Apni galtiyon se JEE Main jaisa mock, bina internet. Jo sahi karoge, internet aate hi “Samajh gaya” ho jayenge.`

### `app/performance.tsx` (1)

- L9 · math_update: `Maths update → layout`

### `app/pyq.tsx` (1)

- L65 · eyebrow: `JEE MAIN`

### `app/rapid/challenge.tsx` (1)

- L25 · useCached(): `rf.catalog.JEE.portrait`

### `app/rapid/cup/index.tsx` (1)

- L40 · useCached(): `rf.catalog.JEE.portrait`

### `app/rapid/cup/night.tsx` (1)

- L121 · title: `Tonight’s cups (${Math.max(n.cups_total // 0, n.cups.length)})`

### `app/rapid/daily.tsx` (4)

- L74 · exam: `JEE`
- L81 · exam: `JEE`
- L103 · exam: `JEE`
- L131: `PCM CARDS · ALL OF INDIA`

### `app/rapid/duel.tsx` (2)

- L80 · exam: `JEE`
- L311: `BITSAT · `

### `app/rapid/session.tsx` (4)

- L46: `BITSAT`
- L106: `This practice is archived. Return to JEE Main Rapid Fire.`
- L150 · exam: `JEE`
- L268: `BITSAT`

### `app/rapid/watch/[did].tsx` (1)

- L27 · width: `${Math.min(1, p.answered / total) * 100}%`

### `app/score200/[track].tsx` (2)

- L76: `SCORE 200 · JEE MAIN`
- L110: `Every mock: Physics, Chemistry and Mathematics, 20 MCQs + 5 numericals each, 3 hours, marked by JEE Main's rules. Your answers stay saved when you leave.`

### `app/score200/index.tsx` (2)

- L39 · eyebrow: `JEE Main · target mocks`
- L44: `Two tracks. 24 fixed mocks each, taken in order. Every mock is a full JEE Main paper: 75 questions, 3 hours.`

### `src/analysis/QsByQs.tsx` (1)

- L61 · label: `Aur ${Math.min(PAGE, rows.length - shown)} sawaal dikhao (${rows.length - shown} baaki)`

### `src/analysis/Shine.tsx` (1)

- L51 · rotate: `${Math.round(Math.atan2(rh, rw) * 180 / Math.PI)}deg`

### `src/analysis/TimeSection.tsx` (3)

- L25: `${name}: ${mmss(o[k])} (${Math.round((100 * o[k]) / total)}%)`
- L53 · label: `${Math.round(b.from / 60)}–${Math.round(b.to / 60)}m`
- L54 · note: `Har ${Math.round(an.paper.block / 60)} min mein kitne jawab diye, kitne sahi aur kitne galat.`

### `src/analysis/format.ts` (1)

- L12: `${Math.floor(Math.round(s) / 60)}m ${String(Math.round(s) % 60).padStart(2, "0")}s`

### `src/authPin.ts` (1)

- L25: `${Math.ceil(seconds / 60)} min`

### `src/choice/api.ts` (3)

- L11: `Mathematics`
- L13 · Mathematics: `Maths`
- L111: `` ${Math.floor(minutes / 60)} hr${minutes % 60 ? ` ${minutes % 60} min` : ""} ``

### `src/components/OfflineMath.tsx` (1)

- L49: `Maths could not display. Tap to retry.`

### `src/components/Ring.tsx` (1)

- L17 · accessibilityLabel: `${Math.ceil(left / 1000)} seconds left`

### `src/components/SeriesBanner.tsx` (1)

- L34: `Independent practice, not affiliated with NTA. The 80-factor PYQ analysis is the series’ stated design approach, not an AI prediction of the official paper. “AI Astra” and “100% AI” describe the creator’s AI-led design, not an audit of every explanation. “World best” is an ambition, not a verified ranking. “Score 200+ with AI” is a practice goal, not a guarantee.`

### `src/components/auth/QuizDoor.tsx` (2)

- L38 · accessibilityLabel: `Quiz. Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts. No pen, only brain. Bina sign-in ke khelo.`
- L61: `Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts.`

### `src/components/player/PlayerParts.tsx` (1)

- L16: `Maths`

### `src/components/series/HomeSeriesCard.tsx` (1)

- L18 · status: `All India JEE`

### `src/components/series/JourneyCard.tsx` (2)

- L90 · width: `${Math.min(100, (streak.best_streak / total) * 100)}%`
- L92 · left: `${Math.min(100, (c.days / total) * 100)}%`

### `src/contacts/copy.ts` (1)

- L20: `JEELIVE.AI par JEE ki free taiyari: PYQs, mocks aur Rapid Fire. Aao saath mein khelte hain! ⏎ https://jeelive.ai`

### `src/dream/DreamCheer.tsx` (3)

- L118 · width: `${Math.min(100, clock.value * 100)}%`
- L222 · rotate: `${tilt + Math.sin(flutter.value * Math.PI * 2) * 0.8}deg`
- L290: `· 2026 cutoff par estimate, guarantee nahi.`

### `src/dream/DreamMeter.tsx` (2)

- L30: `${why}. 10 mock mein pahunchne ke liye har mock +${Math.ceil(gap / 10)} chahiye.`
- L99: `Marks normal paper ke hisaab se, 2026 cutoff par estimate. Guarantee nahi.`

### `src/dream/DreamShare.tsx` (1)

- L18: `2026 cutoff par estimate, guarantee nahi.`

### `src/dream/need.ts` (1)

- L36 · note: `BITSAT 2026 cutoff`

### `src/dream/store.ts` (3)

- L22 · jee: `JEE Main`
- L22 · bitsat: `BITSAT`
- L22 · comedk: `COMEDK`

### `src/highchance/JeeMainPage.tsx` (1)

- L113: `Kitne sawaal? Physics, Chemistry aur Maths se barabar aayenge.`

### `src/highchance/cw/parts.tsx` (1)

- L13 · width: `${Math.max(percent > 0 ? 2 : 0, percent)}%`

### `src/highchance/parts.tsx` (1)

- L22 · accessibilityLabel: `${Math.abs(by)} sawaal ${by < 0 ? "kam" : "zyada"}`

### `src/matched/MatchedCard.tsx` (5)

- L21: `JEE Mains questions matched with ours`
- L39: `JEE MAIN`
- L61: `JEE Main ke har shift ke baad yahan woh questions aayenge jo hamare questions se match hue.`
- L118: `JEE MAIN`
- L125 · width: `${Math.max(4, Math.round(matched / asked * 100))}%`

### `src/matched/MatchedWith.tsx` (1)

- L32 · label: `JEE MAIN ${yearOf(day)} MEIN AAYA`

### `src/matched/MockCard.tsx` (2)

- L25: `JEE Main ke matched sawaal`
- L61 · body: `JEE Main ke kai shifts ke matched sawaal milakar mock banenge: har mock mein zyada se zyada 75 sawaal, har subject se 25.`

### `src/matched/Pair.tsx` (1)

- L24 · label: `JEE MAIN ${year}`

### `src/matched/api.ts` (1)

- L81 · Mathematics: `Maths`

### `src/matched/parts.tsx` (1)

- L50: ` · ${Math.round(score)}%`

### `src/misfire/AllTab.tsx` (1)

- L52: `Subject, chapter aur ginti chuno · JEE Main jaisa`

### `src/misfire/ChapterReport.tsx` (1)

- L56 · width: `${Math.max(4, (100 * c.lost) / most)}%`

### `src/misfire/api.ts` (10)

- L78 · label: `JEE Chapter-wise`
- L78 · empty: `JEE ka koi chapter-wise test do. Uski galtiyan yahan aayengi.`
- L79 · label: `JEE PYQ`
- L79 · empty: `JEE Main ka koi PYQ paper do. Uski galtiyan yahan aayengi.`
- L80 · label: `BITSAT Mocks`
- L80 · empty: `BITSAT ka koi mock do. Uski galtiyan yahan aayengi.`
- L81 · label: `BITSAT Chapter-wise`
- L81 · empty: `BITSAT ka koi chapter-wise test do. Uski galtiyan yahan aayengi.`
- L82 · label: `COMEDK Mocks`
- L82 · empty: `COMEDK ka koi mock do. Uski galtiyan yahan aayengi.`

### `src/misfire/mock/MocksTab.tsx` (2)

- L24: `${unixDate(Math.round((m.started_at // m.made_at) / 1000))} · ${state}`
- L55: `Galtiyon se JEE Main mock`

### `src/misfire/mock/Player.tsx` (2)

- L147 · width: `${(counts.answered / Math.max(1, questions.length)) * 100}%`
- L164 · label: `Text size ${Math.round(scale * 100)}%`

### `src/misfire/mock/Result.tsx` (2)

- L33: `${Math.round(s / 60)} min`
- L100 · width: `${(100 * s.correct) / Math.max(1, s.count)}%`

### `src/misfire/mock/build.ts` (5)

- L24: `` const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }; /** `n` spread over the buckets by their sizes (largest remainder), none above its size. */ function share(n: number, sizes: number[]): number[] ``
- L27: `const all = sizes.reduce((a, b) => a + b, 0); if (!all) return sizes.map(() => 0); const exact = sizes.map((s) => (n * s) / all), out = exact.map((x, i) => Math.min(sizes[i], Math.floor(x))); let left = Math.min(n, all) - out.reduce((a, b) => a + b, 0); const order = exact.map((x, i) => [x - Math.floor(x), i] as const).sort((a, b) => b[0] - a[0]).map(([, i]) => i); while (left > 0)`
- L38: `const first = await getPage("open", subject, chapter, 1, signal); const pages = Math.max(1, first.pages // 1); const more = shuffle(Array.from(`
- L40: `: pages - 1 }, (_, i) => i + 2)).slice(0, Math.max(0, Math.ceil((3 * need) / PAGE) - 1)); const rest = await Promise.all(more.map((p) => getPage("open", subject, chapter, p, signal).then((d) => d.items // []).catch(() => [] as MisfireItem[]))); return [...(first.items // []), ...rest.flat()].map(applied) .filter((it) => it.status === "open" && it.subject === subject && (it.outcome === "incorrect" // it.outcome === "skipped") && !!it.attempt_id && !!it.question_id); } /** The released result of one paper: from the phone when it is kept there, else from the website. Null: not open. */ async function resultOf(attempt: string, signal: AbortSignal): Promise`
- L129: `if (have() >= b.need) break; if (taken.has(it.question_id) // !results.get(it.attempt_id)) continue; const r = results.get(it.attempt_id); const q = questionOf(it, (r.questions // []).find((x: any) => String(x?.id) === it.question_id), r.rules); taken.add(it.question_id); if (q) kept.push(q); } } // Physics, Chemistry, Maths, as a JEE Main paper; inside a subject the order is random. Numbered 1 to N. const questions = SUBJECTS.flatMap((s) => shuffle(kept.filter((q) => q.subject === s))).map((q, i) => (`

### `src/misfire/web/WebMocksTab.tsx` (1)

- L58: `Galtiyon se JEE Main mock`

### `src/mission/ImpactPanel.tsx` (1)

- L80 · width: `${Math.max(6, Math.min(100, (helped / goal) * 100))}%`

### `src/mission/MarksFirst.tsx` (1)

- L65 · width: `${g.count ? Math.min(100, (g.correct / g.count) * 100) : 0}%`

### `src/mission/MissionCard.tsx` (1)

- L30: `Maine ise AI ke saath, apne kharche par, bahut mehnat se banaya hai. Taaki har JEE student`

### `src/mission/copy.ts` (1)

- L29: `JEELIVE.AI: 100% free JEE Main, BITSAT & COMEDK prep. Abhishek Pushp ne ise AI ke saath, apne kharche par banaya hai.`

### `src/mission/stats.ts` (1)

- L41: `${Math.floor(n / 1000)}k+`

### `src/offline/PlainRound.tsx` (1)

- L144: `${isBitsat(card.subject) ? "BITSAT" : "JEE"} · ${card.subject} · ${card.chapter}`

### `src/offline/bank.ts` (2)

- L21: `JEE`
- L21: `kept.bank.JEE.v1`

### `src/offline/rounds.ts` (1)

- L73 · exam: `JEE`

### `src/rank/Bitsat.tsx` (9)

- L56 · setProblem(): `BITSAT score −130 se 390 ke beech poore ank mein daalo.`
- L61 · title: `Your BITSAT score`
- L65 · accessibilityLabel: `BITSAT score out of 390`
- L67: `BITSAT 2026: 130 sawaal, +3 / −1. Cutoff BITS ki official 2022–2026 list se.`
- L70 · text: `${score} / 390 · BITSAT 2026`
- L97 · badge: `BITSAT 2026`
- L110: `Har BITS program ka 2026 cutoff clear!`
- L125: `Is score par is filter mein koi program 2026 cutoff ke paas nahi. Campus ya degree badal kar dekho.`
- L163 · teaser: `2022 se 2026 tak, 5 saal ke cutoff`

### `src/rank/CollegeBranches.tsx` (2)

- L32: `Cutoff ${r.cutoff} · 2026`
- L54: `branches · marks = normal paper par 2026 final closing`

### `src/rank/CollegeSheet.tsx` (2)

- L58: `Is raaste par 2026 mein koi seat nahi thi.`
- L66: `JoSAA`

### `src/rank/Comedk.tsx` (9)

- L104: `COMEDK 2026 · GM`
- L107 · title: `Your COMEDK score`
- L113 · accessibilityLabel: `COMEDK marks out of 180`
- L119 · accessibilityLabel: `COMEDK rank`
- L122: `COMEDK UGET 2026: 180 sawaal, +1 / 0 (negative marking nahi). Sirf GM (All India) seats.`
- L139: `Data: COMEDK 2026 Round 1–4 cut-off ranks, 2025 final cut-off, 2026 seat matrix & fee (comedk.org). Marks se rank: 3 public analyses (2024–2026).`
- L152 · badge: `COMEDK 2026`
- L189: `Is filter mein 2026 ki koi GM seat aapki rank tak nahi gayi. Branch ya shehar badal kar dekho.`
- L217 · sub: `${item.round} · 2026`

### `src/rank/ComedkSheet.tsx` (3)

- L37 · label: `COMEDK · GM`
- L48: `Kisi bhi course par tap karo, uska har round upar dikhega. Hara khaana = aapki poori rank range andar, peela = range ka sirf kuch hissa. — = us round mein GM seat par allotment nahi hua. Aakhri column COMEDK 2025 ki final closing rank hai.`
- L53: `Official page kholo (COMEDK)`

### `src/rank/Compare.tsx` (2)

- L35 · label: `Adv · WBJEE`
- L133: `Ye seat 2026 ke data mein nahi mili. Isko dobara save karo.`

### `src/rank/CompareColleges.tsx` (8)

- L31 · sub: `COMEDK · ${c.city}`
- L32 · sub: `${c.programs} programs · BITSAT`
- L102: `JEE Main · COMEDK · BITSAT, koi bhi college`
- L114: `JEE marks aapke liye:`
- L124 · label: `JEE Main`
- L124 · label: `COMEDK`
- L124 · label: `BITSAT`
- L189: `Ye college 2026 ke data mein nahi mila.`

### `src/rank/Cutoff.tsx` (6)

- L40 · jee: `Category, gender aur home state se seat ka raasta badalta hai, isliye cutoff bhi. Home state se NIT ki Home-state seat aur JAC Delhi ki Delhi seat khulti hai.`
- L41 · comedk: `Sirf GM (All India) seats. COMEDK mein category se cutoff nahi badalta.`
- L42 · bitsat: `BITS round-wise cutoff publish nahi karta, isliye 2022 se 2026 tak ke final cutoff score dikhenge. Category se cutoff nahi badalta.`
- L96 · label: `JEE Main`
- L96 · label: `BITSAT`
- L96 · label: `COMEDK`

### `src/rank/CutoffList.tsx` (3)

- L57: `Hara box = 2026 ka cutoff aap clear karte ho. Peela = kinare par, pakka nahi.`
- L90: `Is score par yahan 2026 mein koi option eligible nahi tha.${data.near.length ? " Neeche dekho, kitna door ho." : ""}`
- L90: `Aapki category, gender aur home state ke liye yahan 2026 ki koi seat nahi thi.`

### `src/rank/Diamond.tsx` (1)

- L35: `${(100 + r * Math.cos(a)).toFixed(1)},${(100 + r * Math.sin(a)).toFixed(1)}`

### `src/rank/PdfButton.tsx` (1)

- L13: `📄 Meri college list, JEELIVE.AI (2026 ke official data par). Apni list free mein banao: ${link}`

### `src/rank/PercentileChart.tsx` (1)

- L56: `Is percentile par 2026 mein koi seat nahi mili.`

### `src/rank/ProfileBar.tsx` (8)

- L27: `JEE Main: ${jee}`
- L27: `COMEDK: ${comedk}`
- L27: `BITSAT: ${p.bitsat.score}`
- L92 · label: `JEE Main`
- L92 · label: `BITSAT`
- L92 · label: `COMEDK`
- L119: `COMEDK mein sabki ek hi merit list hai, isliye category nahi lagti. Dono bhare ho to Rank chalegi.`
- L124: `BITSAT mein sirf score chalta hai: percentile, rank aur category nahi lagte.`

### `src/rank/RankPredictor.tsx` (7)

- L41: `JEE Main 2026`
- L42: `${q.marks} / 180 marks · COMEDK 2026`
- L110 · label: `JEE Main`
- L110 · label: `COMEDK`
- L130: `COMEDK UGET 2026: 180 sawaal, +1 / 0. Sabki ek hi merit list, isliye category aur paper type nahi lagte.`
- L157 · badge: `JEE MAIN 2026`
- L211 · badge: `COMEDK 2026`

### `src/rank/ResultCard.tsx` (2)

- L17 · badge: `JEE MAIN 2026`
- L37: `Category aur PwD rank estimate hain; NTA inki table nahi deta.`

### `src/rank/SeatList.tsx` (3)

- L15: `NIT`
- L39 · sub: `${seat.rank_type} · 2026`
- L72: `Is filter mein 2026 ki koi seat aapki rank tak nahi gayi. Branch ya segment badal kar dekho.`

### `src/rank/ShortlistSheet.tsx` (1)

- L65: `${list.length} COLLEGES · 2026 CUTOFF`

### `src/rank/TargetMarks.tsx` (11)

- L77 · label: `JEE Main`
- L77 · label: `BITSAT`
- L77 · label: `COMEDK`
- L131: `Home state se NIT ki Home-state seat aur JAC Delhi ki Delhi seat khulti hai.`
- L137: `Aapke category / state / gender ke liye is college mein 2026 ki koi seat nahi thi.`
- L140: `College chuno, phir har branch ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`
- L200: `Sirf GM (All India) seats. COMEDK mein category se cutoff nahi badalta.`
- L204: `College chuno, phir har course ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`
- L210 · label: `COMEDK · GM`
- L258 · title: `BITSAT target`
- L271: `2026 cutoff`

### `src/rank/XLists.tsx` (5)

- L61: `Aapki details ke liye yahan 2026 ki koi seat nahi thi.`
- L93: `Marks = JEE (Advanced) 2026 ki official report se, us list ki closing rank par.`
- L93: `Marks = 3 public analyses ka beech wala andaaza (WBJEEB marks-rank publish nahi karta).`
- L98: `Aapki details ke liye is college mein 2026 ki koi seat nahi thi.`
- L105: `College chuno, phir har branch ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`

### `src/rank/XParts.tsx` (2)

- L58 · label: `JEE Main CRL (optional)`
- L59 · placeholder: `JEE Main seats ke liye`

### `src/rank/XTools.tsx` (2)

- L91: `JEE (Advanced) 2026 report: har list ke aakhri rank ke marks.`
- L142: `Is filter mein 2026 ki koi seat aapki rank tak nahi gayi. Branch ya filter badal kar dekho.`

### `src/rank/profile.ts` (6)

- L34 · bad: `JEE Main marks −75 se 300 ke beech poore ank mein daalo.`
- L36 · bad: `JEE Main rank 1 se 20,00,000 ke beech poore ank mein daalo.`
- L39 · bad: `COMEDK marks 0 se 180 ke beech poore ank mein daalo.`
- L40 · label: `COMEDK rank`
- L40 · bad: `COMEDK rank 1 se 2,00,000 ke beech poore ank mein daalo.`
- L43 · bad: `BITSAT score −130 se 390 ke beech poore ank mein daalo.`

### `src/rank/share.ts` (11)

- L9: `2026 ke data par estimate, guarantee nahi.`
- L28: `🎯 Mera JEELIVE.AI Rank Card · JEE Main 2026`
- L36 · pack(): `JEELIVE-BITSAT-Card.png`
- L36: `🎯 Mera JEELIVE.AI Rank Card · BITSAT 2026`
- L37: `2026 cutoff se ${r.cleared_all} / ${r.total_all} BITS programs clear`
- L48 · pack(): `JEELIVE-COMEDK-Card.png`
- L48: `🎯 Mera JEELIVE.AI Rank Card · COMEDK 2026`
- L53: `🎯 Mera JEELIVE.AI Rank World · COMEDK 2026`
- L56: `🎯 Mera JEELIVE.AI Rank World · JEE Main 2026`
- L69: `${list.length} colleges, 2026 cutoff ke saath`
- L74: `🎯 Mera JEELIVE.AI Rank World · ${name} 2026`

### `src/rank/shortlist.ts` (4)

- L46 · line: `BITSAT 2026 cutoff ${b.cutoff} / 390`
- L63 · line: `COMEDK 2026 closing ${fmt(r.final.close)} · ${r.final.label} · GM`
- L66 · line: `BITSAT 2026 cutoff ${r.cutoff} / 390`
- L75 · line: `COMEDK 2026 closing ${fmt(c.close)} · ${c.round} · GM`

### `src/rank/tones.ts` (4)

- L13 · label: `NIT`
- L37 · label: `JEE`
- L38 · label: `BITSAT`
- L39 · label: `COMEDK`

### `src/rank/xApi.ts` (3)

- L9 · label: `JEE Adv`
- L9 · label: `WBJEE`
- L86: `JEE Main rank`

### `src/rapid/AllIndiaCard.tsx` (3)

- L25 · line: `Today’s ${DAILY_CARDS} PCM cards are ready`
- L28 · line: `` ${total} PCM cards · ${d.seconds} s each · ${d.players ? `${grouped(d.players)} played` : "be the first!"} ``
- L45: `Physics · Chemistry · Maths · same ${d?.total // DAILY_CARDS} for all India`

### `src/rapid/ArenaBar.tsx` (1)

- L32 · rotate: `${Math.max(0, lift.value - 1) * -18}deg`

### `src/rapid/BattleVictory.tsx` (1)

- L36 · d: `M${c} ${c} L${c + Math.cos(a - 0.1) * c} ${c + Math.sin(a - 0.1) * c} L${c + Math.cos(a + 0.1) * c} ${c + Math.sin(a + 0.1) * c} Z`

### `src/rapid/ChampionsWall.tsx` (1)

- L45 · d: `M${c} ${c} L${c + Math.cos(a - 0.11) * c} ${c + Math.sin(a - 0.11) * c} L${c + Math.cos(a + 0.11) * c} ${c + Math.sin(a + 0.11) * c} Z`

### `src/rapid/CheerBanner.tsx` (1)

- L54 · skewX: `${Math.sin(wave.value * Math.PI * 2) * 9}deg`

### `src/rapid/CheerSquad.tsx` (4)

- L51 · rotate: `${Math.sin(k * Math.PI) * 3 * dir * (n % 2 ? 1 : -1)}deg`
- L86 · rotate: `${Math.sin((clock.value + phase) * Math.PI * 2) * 26}deg`
- L87: `cone${Math.round(phase * 100)}`
- L136 · rotate: `${tilt + Math.sin(wave.value * Math.PI * 2) * 0.8}deg`

### `src/rapid/DailyParts.tsx` (1)

- L79: `new PCM cards at midnight. Same cards for everyone, one try.`

### `src/rapid/DailyScenes.tsx` (2)

- L93 · d: `M${c} ${c} L${c + Math.cos(a - 0.09) * c} ${c + Math.sin(a - 0.09) * c} L${c + Math.cos(a + 0.09) * c} ${c + Math.sin(a + 0.09) * c} Z`
- L121: `${70 + Math.cos(a) * r} ${70 + Math.sin(a) * r}`

### `src/rapid/DailyShare.tsx` (2)

- L37: `PCM cards for every JEE student. Beat me!`
- L55: `` Same ${result.total} PCM cards for every JEE student. Can you beat me?${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai ``

### `src/rapid/HeadToHead.tsx` (1)

- L25 · useCached(): `rf.catalog.JEE.portrait`

### `src/rapid/Leagues.tsx` (1)

- L19: `${h}h ${Math.floor((s % 3600) / 60)}m`

### `src/rapid/LobbyTab.tsx` (4)

- L96 · useCached(): `rf.catalog.JEE.portrait`
- L98: `u.${uid}.revision.JEE`
- L110 · exam: `JEE`
- L110 · exam: `JEE`

### `src/rapid/MatchParts.tsx` (1)

- L36 · width: `${Math.min(1, (p?.answered // 0) / total) * 100}%`

### `src/rapid/ScopeSheet.tsx` (7)

- L17: `PCM`
- L63 · label: `${SHORT[s.name].toUpperCase()} · ${s.chapters.length} CHAPTERS${isBitsat(s.name) ? " · BITSAT 2026" : ""}`
- L66: `PCM`
- L91 · accessibilityLabel: `Select all chapters of ${tab === ALL_PCM ? "Physics, Chemistry and Maths" : SHORT[tab]}`
- L96: `${tab === ALL_PCM ? "PCM" : SHORT[tab]} · ${chaptersText(shown.reduce((n, s) => n + s.chapters.length, 0))}`
- L99 · accessibilityLabel: `Clear ${tab === ALL_PCM ? "Physics, Chemistry and Maths" : SHORT[tab]}`
- L131: `PCM`

### `src/rapid/TrophyTab.tsx` (3)

- L38: `u.${uid}.rfboard.JEE`
- L116: `u.${uid}.rfduels.JEE`
- L117: `u.${uid}.rfhist.JEE`

### `src/rapid/WeakSheet.tsx` (2)

- L56 · exam: `JEE`
- L130 · sub: `${Math.min(n, topics.data!.cards)} cards · ${CARD_SECONDS} s each`

### `src/rapid/WeakSprint.tsx` (3)

- L18: `u.${uid}.rfweaktopics.JEE`
- L23 · exam: `JEE`
- L38: `${topics.length} subtopic${topics.length > 1 ? "s" : ""} · ${Math.min(n, q.data!.cards)} cards · ${CARD_SECONDS} s`

### `src/rapid/daily.ts` (3)

- L16: `u.${uid}.rfdaily.JEE`
- L17: `u.${uid}.rfdailyboard.JEE`
- L23: `u.${uid}.rfdailymisses.JEE.${day}`

### `src/rapid/parts.tsx` (1)

- L88 · width: `${Math.max(0, Math.min(1, value)) * 100}%`

### `src/rapid/scope.ts` (5)

- L8: `Mathematics`
- L17 · Mathematics: `Maths`
- L41: `PCM Mixed`
- L44: `${chapters.length} chapters · ${names.join("+") === "Physics+Chemistry+Maths" ? "PCM" : names.join(" + ")}`
- L139: `${Math.ceil((n * CARD_SECONDS) / 60)} min`

### `src/rapid/social.ts` (5)

- L23: `Maths`
- L24: `${Math.floor(s / 60)}:${String(Math.max(0, s % 60)).padStart(2, "0")}`
- L25: `${n}${["th", "st", "nd", "rd"][n % 10 > 3 // Math.floor(n / 10) === 1 ? 0 : n % 10]}`
- L161: `${Math.round(min / 60)} h ago`
- L161: `${Math.round(min / 1440)} d ago`

### `src/score200/BitsatCard.tsx` (3)

- L146: `BITSAT`
- L151 · accessibilityLabel: `` ${name}. Beyond JEE. Full syllabus test series, PYQs and chapter-wise${tests ? `, ${tests} tests` : ""}. ``
- L155: `— Beyond JEE`

### `src/score200/BitsatHub.tsx` (2)

- L77: `BITSAT`
- L96: `Beyond JEE`

### `src/score200/TrackCard.tsx` (1)

- L32: `· JEE MAIN`

### `src/score200/tracks.ts` (1)

- L31 · note: `For students who want the questions that score: easier-to-crack question types and the concepts JEE repeats again and again. Every mock is precisely designed to get you at least 40 correct.`

### `src/shareApp.ts` (1)

- L9: `📚 JEELIVE.AI: 100% free JEE Main, BITSAT & COMEDK prep`

### `src/shift/RankCard.tsx` (7)

- L49: `${Math.max(0.1, Math.ceil((rank / n) * 1000) / 10)}%`
- L89: `🎯 Mera JEELIVE.AI Rank Card · JEE Main ${where} (${info.label})`
- L92: `Expected JEE Main: ${fmtPct(r.percentile)} percentile · rank ${fmtRange(r.crl)}`
- L104: `JEE MAIN · SHIFT ${info.n}`
- L118 · label: `EXPECTED JEE MAIN · 2026 DATA`
- L129: `Part paper: is par sirf is mock ka rank. Expected JEE Main rank poore paper par aata hai.`
- L130: `Expected rank 2026 ke data par, normal paper aur Meri details ki category se. Guarantee nahi.`

### `src/solution/state.ts` (1)

- L51: `Har sawaal ke solution ke liye ${Math.floor(s.per_question_seconds / 60)} minute; is paper mein solution ka kul samay ${Math.floor(total / 60)} minute.`

### `src/stories/Viewer.tsx` (1)

- L188 · rotateY: `${Math.max(-1, Math.min(1, p)) * 90}deg`

### `src/stories/parts.ts` (11)

- L65: `JEE Main ${years[0]}`
- L75 · eyebrow: `JEE MAIN · ASLI PAPERS`
- L101: `BITSAT Mock`
- L101: `${start.count} sawal, asli BITSAT jaisa.`
- L112 · eyebrow: `BITSAT · FULL MOCKS`
- L112: `Asli BITSAT jaisa paper, asli time ke saath.`
- L112: `Pehla mock shuru karo. Asli BITSAT jaisa paper.`
- L115: `BITSAT Mock`
- L148: `Mathematics`
- L148: `Maths`
- L170 · eyebrow: `JEE MAIN · CHAPTER-WISE`

### `src/stories/rankSlide.ts` (5)

- L14 · jee: `JEE Main`
- L14 · bitsat: `BITSAT`
- L14 · comedk: `COMEDK`
- L14 · adv: `JEE Advanced`
- L14 · wb: `WBJEE`

### `src/testpass/data.ts` (2)

- L34: `All India JEE Mains Test Series`
- L48 · series: `All India JEE Mains Test Series`

## On this server: 148 texts

- `backend/card_bank.py` L36: `JEE Main`
- `backend/ceo_api.py` L34: `` Mobile numbers: GET /api/ceo/signups (one row per student whose session went through this app server since 30 Nov 2026; not OTP verified). Others are on the jeelive.ai website backend only. Join on `uid`. ``
- `backend/ceo_api.py` L66: `from and to are IST dates like 2026-11-28.`
- `backend/ceo_api.py` L319: `since is an IST date like 2026-11-30 or an ISO time.`
- `backend/ceo_rf_v2.py` L55: `from and to are IST dates like 2026-12-10.`
- `backend/choice.py` L163: `JEE Main`
- `backend/choice.py` L304: `JEE Main`
- `backend/cups.py` L477: `PCM Mixed`
- `backend/daily.py` L174: `JEE Aspirant`
- `backend/exam_groups.py` L16: `This exam is archived in this app. Return to JEE Main.`
- `backend/health_panel.py` L131: `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"> ⏎ <meta name="robots" content="noindex"><title>App Health — JEELIVE.AI</title><style> ⏎ :root{color-scheme:dark}*{box`
- `backend/preview_shots.py` L29: `BITSAT ke andar (1)`
- `backend/preview_shots.py` L29: `BITSAT ke andar (2)`
- `backend/preview_shots.py` L29: `BITSAT ke andar (3)`
- `backend/push_panel.py` L94: `No student with this number has opened the app since 30 Nov 2026. Sign in on that phone once, then try again.`
- `backend/question_tags.py` L77: `JEE MAIN {year} MEIN AAYA`
- `backend/rank_bitsat.py` L23: `BITSAT mein category reservation nahi hai, sabke liye ek hi cutoff.`
- `backend/rank_bitsat.py` L24: `Cutoff har saal 10-20 marks upar-neeche hota hai (2024 se 2025 mein lagbhag 20 gira, 2026 mein phir chadha).`
- `backend/rank_bitsat.py` L25: `Same score par seats kam padein to PCM marks se tie todi jaati hai.`
- `backend/rank_comedk.py` L35: `Fee = 2026 ki saalana total fee (tuition + other), COMEDK seat matrix se.`
- `backend/rank_comedk.py` L36: `COMEDK 2026 Round `
- `backend/rank_comedk.py` L36: `COMEDK 2026 Round {i} cut-off`
- `backend/rank_comedk.py` L37: `COMEDK 2025 cut-off, all rounds`
- `backend/rank_comedk.py` L38: `COMEDK 2026 seat matrix & fee`
- `backend/rank_comedk.py` L219: `COMEDK marks-rank table publish nahi karta, isliye ye andaaza hai. Rank card aa gaya ho to Rank daalo.`
- `backend/rank_comedk.py` L267: `COMEDK rank`
- `backend/rank_comedk.py` L280: ` marks · COMEDK 2026`
- `backend/rank_comedk.py` L280: `{marks} / {MAX_MARKS} marks · COMEDK 2026`
- `backend/rank_comedk.py` L282: `COMEDK mein sabki ek hi merit list hai, isliye category aur paper type se rank nahi badalta.`
- `backend/rank_comedk.py` L283: `COMEDK marks-rank table publish nahi karta; ye 3 public analyses ki range hai.`
- `backend/rank_cutoff.py` L116: `JEE Main marks −75 se 300 ke beech daalo.`
- `backend/rank_cutoff.py` L128: `JEE Main 2026 · NIT, IIIT, GFTI aur Delhi (JAC)`
- `backend/rank_cutoff.py` L147: `JoSAA rounds (R1–R5) seat ke apne rank type par band hote hain; CSAB 1 aur CSAB 2 hamesha CRL par.`
- `backend/rank_cutoff.py` L194: `COMEDK rank`
- `backend/rank_cutoff.py` L199: `COMEDK 2026 closing `
- `backend/rank_cutoff.py` L199: `COMEDK 2026 closing {ck.fmt(s.close)} · {ck.ROUNDS[s.rnd]} · GM`
- `backend/rank_cutoff.py` L204: `COMEDK mein percentile nahi chalta. Marks ya rank daalo.`
- `backend/rank_cutoff.py` L206: `COMEDK marks 0 se 180 ke beech daalo.`
- `backend/rank_cutoff.py` L208: `COMEDK rank 1 se 2,00,000 ke beech daalo.`
- `backend/rank_cutoff.py` L213: `COMEDK · GM · `
- `backend/rank_cutoff.py` L213: `COMEDK · GM · {c['city'] or 'Karnataka'}`
- `backend/rank_cutoff.py` L218: `COMEDK 2026 · GM (All India) seats`
- `backend/rank_cutoff.py` L229: `COMEDK rank`
- `backend/rank_cutoff.py` L230: `COMEDK marks-rank table publish nahi karta, isliye marks se rank ek andaaza hai.`
- `backend/rank_cutoff.py` L249: `BITSAT 2026 cutoff `
- `backend/rank_cutoff.py` L249: `BITSAT 2026 cutoff {r['cutoff']} / {rb.MAX}`
- `backend/rank_cutoff.py` L254: `BITSAT mein sirf score chalta hai (390 mein se).`
- `backend/rank_cutoff.py` L259: `BITSAT · `
- `backend/rank_cutoff.py` L259: `BITSAT · {body.key} campus`
- `backend/rank_cutoff.py` L264: `BITSAT · Pilani, Goa aur Hyderabad`
- `backend/rank_cutoff.py` L274: ` · BITSAT mein percentile aur rank publish nahi hote, seedha cutoff score se milaya`
- `backend/rank_cutoff.py` L274: `Score {body.marks} / {rb.MAX} · BITSAT mein percentile aur rank publish nahi hote, seedha cutoff score se milaya`
- `backend/rank_cutoff.py` L285: `Mathematics & Computing`
- `backend/rank_cutoff.py` L308: `JEE Main`
- `backend/rank_pdf.py` L38: `Sirf NIT`
- `backend/rank_pdf.py` L43: `2026 ke official data par estimate, guarantee nahi. Asli cutoff har saal badalta hai.`
- `backend/rank_pdf.py` L247: `College world · JEE Main 2026`
- `backend/rank_pdf.py` L250: `Is filter mein 2026 ki koi seat aapki rank tak nahi gayi.`
- `backend/rank_pdf.py` L253: `* Seats = JoSAA 2026 seat matrix: us branch ki saari seats (sab quota aur category). JAC Delhi: R1–R4 hi hote hain; Upgrade / Spot round ki rank JAC ne publish nahi ki.`
- `backend/rank_pdf.py` L254: `Closing: JoSAA rounds mein seat ke apne rank type par (CRL / category rank / PwD rank), CSAB rounds hamesha CRL par.`
- `backend/rank_pdf.py` L255: `Data: NTA JEE Main 2026, JoSAA 2026 Round 1–5, CSAB Special 2026 Round 1–2, JAC Delhi 2026 Round 1–4. Trend: JoSAA 2025 final round.`
- `backend/rank_pdf.py` L259: `College world · JEE Main 2026`
- `backend/rank_pdf.py` L293: `College world · COMEDK UGET 2026`
- `backend/rank_pdf.py` L296: `Is filter mein 2026 ki koi GM seat aapki rank tak nahi gayi.`
- `backend/rank_pdf.py` L299: `Fee = COMEDK 2026 seat matrix ki saalana fee (GM). — = us round mein allotment nahi.`
- `backend/rank_pdf.py` L300: `Data: COMEDK 2026 Round 1–4 cut-off ranks, 2025 final cut-off, 2026 seat matrix & fee. Marks se rank: 3 public analyses (2024–2026).`
- `backend/rank_pdf.py` L304: `College world · COMEDK 2026`
- `backend/rank_pdf.py` L325: `2026 cutoff se <b>`
- `backend/rank_pdf.py` L325: `2026 cutoff se <b>{r['cleared_all']}</b> of {r['total_all']} BITS programs clear`
- `backend/rank_pdf.py` L329: `College world · BITSAT 2026`
- `backend/rank_pdf.py` L329: `Har BITS program ki official 2022–2026 final cutoff (score / 390) aur aapka chance.`
- `backend/rank_pdf.py` L330: ` · BITSAT 2026`
- `backend/rank_pdf.py` L330: `Aapka score = aapka score minus 2026 cutoff`
- `backend/rank_pdf.py` L330: `{r['score']} / {r['max']} · BITSAT 2026`
- `backend/rank_pdf.py` L331: `Is score par koi program 2026 cutoff ke paas nahi.`
- `backend/rank_pdf.py` L338: `College world · BITSAT 2026`
- `backend/rank_pdf.py` L348: `Har branch ke liye: 2026 ki closing rank tak pahunchne ke liye lagbhag kitne marks (Tough / Normal / Easy paper).`
- `backend/rank_pdf.py` L353: `Aapke category / state / gender ke liye is college mein 2026 ki koi seat nahi thi.`
- `backend/rank_pdf.py` L375: `Closing: JoSAA rounds mein seat ke apne rank type par, CSAB rounds CRL par. —* = JAC ne Upgrade / Spot round ki rank publish nahi ki.`
- `backend/rank_pdf.py` L392: `Har course ke liye: 2026 ki GM closing rank tak pahunchne ke liye lagbhag kitne marks (out of 180).`
- `backend/rank_pdf.py` L409: `Target 2026`
- `backend/rank_pdf.py` L410: `Har BITS program ka target score (out of 390): official 2026 final cutoff, aur safe target = cutoff + 10.`
- `backend/rank_pdf.py` L410: `Target marks · BITSAT 2026`
- `backend/rank_pdf.py` L414: `Target marks · BITSAT 2026`
- `backend/rank_pdf.py` L424: `JEE Main`
- `backend/rank_pdf.py` L441: `Ye seat 2026 ke data mein nahi mili.`
- `backend/rank_pdf.py` L481: `Ye seat 2026 ke data mein nahi mili. App mein isko dobara save karo.`
- `backend/rank_pdf.py` L493: `Closing rank: chhota number = mushkil seat. BITSAT mein ulta: zyada cutoff score = mushkil.`
- `backend/rank_pdf.py` L494: `JEE seats = JoSAA 2026 seat matrix (us branch ki saari quota-category seats). COMEDK seats = sirf GM. CRL = CSAB round, CRL par band.`
- `backend/rank_pdf.py` L536: ` 2026 · `
- `backend/rank_pdf.py` L536: `Cut off · {EXAM[data['exam']]} 2026 · {e(data['title'])}`
- `backend/rank_pdf.py` L537: ` — har round ka 2026 `
- `backend/rank_pdf.py` L537: `{e(data['sub'])} — har round ka 2026 {unit}`
- `backend/rank_pdf.py` L549: `Is score par yahan 2026 mein koi option eligible nahi tha.`
- `backend/rank_predictor.py` L33: `Mathematics & Computing`
- `backend/rank_predictor.py` L45: `2026 ke data par estimate. Asli cutoff har saal badalta hai.`
- `backend/rank_predictor.py` L555: `NTA JEE Main 2026 result (20 Apr 2026)`
- `backend/rank_predictor.py` L556: `CSAB Special 2026 Round 1-2`
- `backend/rank_predictor.py` L556: `JoSAA 2026 Round 1-5`
- `backend/rank_predictor.py` L557: `JAC Delhi 2026 Round 1-4`
- `backend/rank_predictor.py` L558: `JoSAA 2025 final round (archive)`
- `backend/rank_predictor.py` L559: `BITS admissions: BITSAT cut-offs`
- `backend/rank_predictor.py` L572: `Tough / Normal / Easy = aapki shift ka paper kaisa tha; NTA 2026 ke shift-wise percentile data se.`
- `backend/rank_predictor.py` L573: `Category aur PwD rank estimate hain; NTA inki table nahi deta.`
- `backend/rank_predictor.py` L574: `Ye 2026 ke data par andaaza hai, guarantee nahi.`
- `backend/rank_predictor.py` L581: `COMEDK marks 0 se 180 ke beech daalo.`
- `backend/rank_seats.py` L84: `JEE Advanced`
- `backend/rank_seats.py` L91: `Sirf IIT (aur IISc) seats, JoSAA 2026 Round 1-5. Category seat ki closing rank us category ki rank list mein hai.`
- `backend/rank_seats.py` L92: `Marks se rank: JEE (Advanced) 2026 ki official report (har 100vi rank ke marks). Category-PwD list report mein nahi, wo rank card se daalo.`
- `backend/rank_seats.py` L186: `WBJEE seats GMR (General Merit Rank) par bharti hain, category seats bhi GMR par. JEE(Main) seats JEE Main CRL par.`
- `backend/rank_seats.py` L188: `WBJEEB marks-rank table publish nahi karta; marks se GMR 3 public analyses ki range hai. Rank card aa gaya ho to GMR daalo.`
- `backend/rank_seats.py` L227: `JEE Main CRL`
- `backend/rank_seats.py` L230: `JEE Main CRL`
- `backend/rank_seats.py` L236: `JEE Main CRL`
- `backend/rank_seats.py` L247: `JEE Main seat · All India`
- `backend/rank_seats.py` L397: `JEE Main `
- `backend/rank_seats.py` L397: `JEE Main {fmt(f.jee_rank)}`
- `backend/rank_tools.py` L19: `JoSAA college-wise fee publish nahi karta; JEE colleges ki fee college ki website par dekho.`
- `backend/rank_tools.py` L33: `Rank NTA JEE Main 2026 ke 15.38 lakh candidates ke percentile data se; same percentile par rank ki chhoti si range banti hai.`
- `backend/rank_tools.py` L34: `Category aur PwD rank estimate hain; NTA inki table nahi deta.`
- `backend/rank_tools.py` L115: `Target = 2026 mein us round ki closing rank tak pahunchne ke liye lagbhag kitne marks (paper type ke hisaab se).`
- `backend/rank_tools.py` L146: `Target = 2026 mein us round ki GM closing rank tak pahunchne ke liye lagbhag kitne marks (3 public analyses ki range).`
- `backend/rank_tools.py` L147: `COMEDK marks-rank table publish nahi karta; 5-10 marks extra ka target rakho.`
- `backend/rank_tools.py` L154: `BITSAT mein cutoff hi target hai: 2026 final cutoff, sab categories ke liye ek.`
- `backend/rank_tools.py` L207: `JoSAA seats (sab quota)`
- `backend/rank_tools.py` L216: `COMEDK rank`
- `backend/rank_tools.py` L233: `Closing rank: chhota number = mushkil seat. BITSAT mein ulta: zyada cutoff score = mushkil.`
- `backend/rank_tools.py` L234: `JEE seats = JoSAA 2026 seat matrix (us branch ki saari quota-category seats). COMEDK seats = sirf GM.`
- `backend/rank_tools.py` L262: `JoSAA seats (sab quota)`
- `backend/rank_tools.py` L268: `COMEDK rank`
- `backend/rank_tools.py` L290: `Marks = normal paper par 2026 ki final closing tak pahunchne ke liye lagbhag kitne marks. JEE: aapki category, state aur gender ka sabse aasaan seat raasta.`
- `backend/scope.py` L43: `PCM Mixed`
- `backend/score200.py` L348: `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"> ⏎ <meta name="robots" content="noindex"><title>Score 200 — JEELIVE.AI</title><style> ⏎ :root{color-scheme:dark}*{box-`
- `backend/shift_papers.py` L46: `2027 JAN ATTEMPT`
- `backend/shift_papers.py` L46: `JEE MAIN`
- `backend/shift_papers.py` L46: `JEE Main · 2027 Jan Attempt`
- `backend/shift_papers.py` L48: `2027 APR ATTEMPT`
- `backend/shift_papers.py` L48: `JEE MAIN`
- `backend/shift_papers.py` L48: `JEE Main · 2027 Apr Attempt`
- `backend/shift_papers.py` L78: `NTA OFFICIAL`
- `backend/shift_papers.py` L477: `NTA official`
- `backend/social.py` L28: `Maths Ace`
- `backend/stories.py` L30: `JEE PYQs`
- `backend/stories.py` L32: `COMEDK Mocks`
- `backend/stories.py` L32: `JEE Advanced Mock`
- `backend/stories.py` L97: `Pick a date from 2026 to 2030.`
- `backend/stories.py` L166: `Pick days from 2026 to 2030.`
- `backend/stories.py` L530: `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"> ⏎ <meta name="robots" content="noindex"><title>Home stories — JEELIVE.AI</title><style> ⏎ :root{color-scheme:dark}*{b`

## Code values fixed to JEE: 97

- `app/(tabs)/index.tsx` L38: `jee-main`
- `app/(tabs)/index.tsx` L77: `jee-main`
- `app/(tabs)/index.tsx` L78: `jee-main`
- `app/(tabs)/index.tsx` L181: `jee-main`
- `app/(tabs)/index.tsx` L182: `jee-main`
- `app/(tabs)/index.tsx` L186: `jee-main`
- `app/(tabs)/rank.tsx` L44: `jee`
- `app/(tabs)/rank.tsx` L61: `jee`
- `app/(tabs)/rank.tsx` L62: `jee`
- `app/(tabs)/rank.tsx` L184: `jee`
- `app/(tabs)/rank.tsx` L227: `jee`
- `app/(tabs)/rank.tsx` L227: `JEE Main`
- `app/(tabs)/rank.tsx` L236: `jee`
- `app/matched/[id].tsx` L42: `JEE Main`
- `app/matched/index.tsx` L68: `JEE Main`
- `app/pyq.tsx` L65: `JEE MAIN`
- `app/rapid/daily.tsx` L74: `JEE`
- `app/rapid/daily.tsx` L81: `JEE`
- `app/rapid/daily.tsx` L103: `JEE`
- `app/rapid/duel.tsx` L80: `JEE`
- `app/rapid/session.tsx` L150: `JEE`
- `src/api/examCatalog.ts` L15: `jee-main`
- `src/choice/api.ts` L68: `jee-main`
- `src/choice/api.ts` L126: `jee-main`
- `src/components/ExamHub.tsx` L19: `jee-main`
- `src/dream/DreamPanel.tsx` L18: `jee`
- `src/dream/HomeDream.tsx` L17: `jee`
- `src/dream/need.ts` L23: `jee`
- `src/dream/store.ts` L18: `jee`
- `src/dream/store.ts` L22: `JEE Main`
- `src/dream/store.ts` L284: `jee`
- `src/dream/store.ts` L284: `jee`
- `src/highchance/JeeMainPage.tsx` L26: `jee-main`
- `src/highchance/api.ts` L81: `jee-main`
- `src/highchance/cw/api.ts` L9: `jee-main`
- `src/matched/MatchedCard.tsx` L39: `JEE MAIN`
- `src/matched/MatchedCard.tsx` L118: `JEE MAIN`
- `src/misfire/api.ts` L77: `jee-main`
- `src/misfire/api.ts` L78: `jee-main`
- `src/misfire/api.ts` L78: `jee-main`
- `src/misfire/api.ts` L79: `jee-main`
- `src/misfire/api.ts` L79: `jee-main`
- `src/navigation.ts` L6: `jee-main`
- `src/navigation.ts` L6: `JEE Main`
- `src/navigation.ts` L6: `jee`
- `src/offline/bank.ts` L21: `JEE`
- `src/offline/rounds.ts` L73: `JEE`
- `src/rank/CompareColleges.tsx` L30: `jee`
- `src/rank/CompareColleges.tsx` L47: `jee`
- `src/rank/CompareColleges.tsx` L124: `jee`
- `src/rank/CompareColleges.tsx` L124: `JEE Main`
- `src/rank/Cutoff.tsx` L27: `jee`
- `src/rank/Cutoff.tsx` L96: `jee`
- `src/rank/Cutoff.tsx` L96: `JEE Main`
- `src/rank/ProfileBar.tsx` L32: `jee`
- `src/rank/ProfileBar.tsx` L32: `jee`
- `src/rank/ProfileBar.tsx` L32: `jee`
- `src/rank/ProfileBar.tsx` L70: `jee`
- `src/rank/ProfileBar.tsx` L92: `jee`
- `src/rank/ProfileBar.tsx` L92: `JEE Main`
- `src/rank/ProfileBar.tsx` L95: `jee`
- `src/rank/ProfileBar.tsx` L96: `jee`
- `src/rank/ProfileBar.tsx` L97: `jee`
- `src/rank/RankPredictor.tsx` L28: `jee`
- `src/rank/RankPredictor.tsx` L41: `JEE Main 2026`
- `src/rank/RankPredictor.tsx` L110: `jee`
- `src/rank/RankPredictor.tsx` L110: `JEE Main`
- `src/rank/RankPredictor.tsx` L157: `JEE MAIN 2026`
- `src/rank/ResultCard.tsx` L17: `JEE MAIN 2026`
- `src/rank/SeatList.tsx` L31: `jee`
- `src/rank/TargetMarks.tsx` L27: `jee`
- `src/rank/TargetMarks.tsx` L77: `jee`
- `src/rank/TargetMarks.tsx` L77: `JEE Main`
- `src/rank/shortlist.ts` L41: `jee`
- `src/rank/shortlist.ts` L52: `jee`
- `src/rank/shortlist.ts` L58: `jee`
- `src/rank/tones.ts` L37: `JEE`
- `src/rank/xApi.ts` L9: `JEE Adv`
- `src/rapid/LobbyTab.tsx` L110: `JEE`
- `src/rapid/LobbyTab.tsx` L110: `JEE`
- `src/rapid/ScopeSheet.tsx` L17: `PCM`
- `src/rapid/ScopeSheet.tsx` L21: `jee-main`
- `src/rapid/ScopeSheet.tsx` L66: `PCM`
- `src/rapid/ScopeSheet.tsx` L131: `PCM`
- `src/rapid/WeakSheet.tsx` L56: `JEE`
- `src/rapid/WeakSprint.tsx` L23: `JEE`
- `src/shift/RankCard.tsx` L77: `jee`
- `src/stories/config.ts` L134: `jee-advanced`
- `src/stories/config.ts` L134: `JEE Advanced`
- `src/stories/parts.ts` L151: `jee-main`
- `src/stories/rankSlide.ts` L12: `jee`
- `src/stories/rankSlide.ts` L12: `jee`
- `src/stories/rankSlide.ts` L12: `jee`
- `src/stories/rankSlide.ts` L12: `jee`
- `src/stories/rankSlide.ts` L12: `jee`
- `src/stories/rankSlide.ts` L14: `JEE Main`
- `src/stories/rankSlide.ts` L14: `JEE Advanced`
