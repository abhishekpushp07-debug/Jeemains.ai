# P. Every share text and share card (10 Dec 2026)

Every place the app opens the share sheet or WhatsApp, with the words a student sends (the texts within 25 lines of the call, read by the compiler). Server-made share pictures and link previews are listed after.

## `app/(tabs)/rank.tsx`

Calls: L246 `cardRef={jeeCard} onShare={() => shareCard(jeeCard, shareJee(res.result, res.items, link))} />`

- L227 · label: `BITSAT`
- L227 · label: `COMEDK`
- L227 · label: `JEE Main`
- L237 · label: `My marks`
- L237 · label: `Percentile chart`
- L249 · label: `Top 50 ki PDF`
- L255: `2026 ke data par estimate. Asli cutoff har saal badalta hai.`
- L256: `Data: NTA JEE Main 2026, JoSAA 2026 Round 1–5, CSAB Special 2026 Round 1–2, JAC Delhi 2026 Round 1–4. Trend: JoSAA 2025 final round.`
- L263 · accessibilityLabel: `All India series`
- L264: `All India series`
- L266 · accessibilityLabel: `My results`
- L267: `My results`
- L271 · allLabel: `All branches`
- L271 · title: `Branch`

## `app/performance.tsx`

Calls: L28 `<Button testID="loading-performance-share" label="Share timing report" kind="secondary" onPress={async () => {`

- L9 · disk_read: `Encrypted cache read`
- L9 · image_encode: `Native image preparation`
- L9 · image_network: `Image server + download`
- L9 · image_paint: `Open → displayed image`
- L9 · math_update: `Maths update → layout`
- L15 · eyebrow: `THIS DEVICE ONLY`
- L15 · title: `Loading performance`
- L17: `Open a paper or released solutions, move between questions, then return here. These are actual timings from this app session, not estimated speed scores.`
- L18: `Only counts and timings are kept in memory. No phone number, question text, answer, URL or login information is collected. Nothing is uploaded automatically.`
- L21: `Median`
- L21: `ms`
- L21: `ms · p95`
- L22: `recent samples`
- L24: `No image measurements yet. Open a question or solution first.`
- L25: `Memory hits:`
- L25: `· Encrypted cache hits:`
- L25: `· Image opens:`
- L26: `Cold and cached loads are included. Prefetched downloads are included in network timings. Paint timing ends at the image display callback; it is not an FPS measurement. Web preview cannot measure Android decoding.`
- L27 · label: `Refresh timings`
- L28 · app: `JEELIVE loading`
- L28 · label: `Share timing report`
- L28 · setMessage(): `The report could not be shared. Please try again.`
- L29 · label: `Reset timings only`
- L29 · setMessage(): `Timings reset. Saved answers and cached images are unchanged.`

## `app/rapid/challenge.tsx`

Calls: L20 `/** Play Friends: share a match link on WhatsApp (anyone can join and becomes your friend), or pick one gang o`, L44 `return <InnerScreen testID="challenge-screen" title="Play Friends" sub="A WhatsApp link, one gang, or up to 4 `, L52 `<View style={styles.wa}><Icon name="whatsapp" size={26} color={arena.text} /></View>`, L58 `<RaisedButton testID="challenge-share-link" glyph="whatsapp" height={54} label="SHARE MATCH LINK" busy={busy =`

- L25 · useCached(): `rf.catalog.JEE.portrait`
- L42: `${picked.length} friend${picked.length > 1 ? "s" : ""}`
- L42: `your gang`
- L44 · sub: `A WhatsApp link, one gang, or up to 4 friends`
- L44 · title: `Play Friends`
- L47: `CHALLENGE ${picked.length} FRIENDS`
- L47: `CHALLENGE GANG`
- L47: `SEND CHALLENGE`
- L48: `${scopeSubjects(picks)} · ${count} cards · tap to change`
- L48: `Tap to pick subjects`
- L54: `Share a match link`
- L55: `Anyone with the link takes a seat, in the app or a browser. Whoever joins becomes your friend.`
- L58 · label: `SHARE MATCH LINK`
- L59: `Up to 4 players join you`
- L59: `Up to 4 players · ${invites} invited too`
- L62 · title: `Your gangs`
- L65 · accessibilityLabel: `${g.name}, ${g.members} members`
- L70: `${g.members} members · ${g.online} online`
- L70: `Add members first`
- L76 · title: `` Friends${picked.length ? ` (${picked.length}/${MAX_FRIENDS})` : ""} ``
- L78 · sub: `Level ${f.level} · ${seenText(f)}`
- L80: `No friends yet? Share a match link above. Everyone who joins from it becomes your friend.`
- L81 · label: `Find friends`

## `app/rapid/cup/[cid].tsx`

Calls: L140 `` const share = () => sendWhatsApp(`🏆 Watch my Rapid Fire Knockout Cup live on JEELIVE.AI!\n${cup.size} players  ``, L141 `` const remind = () => sendWhatsApp(`🏆 Join my Rapid Fire Knockout Cup on JEELIVE.AI!\n${cup.size} players · ${c ``, L200 `<RaisedButton testID="cup-code-share" height={44} accessibilityLabel="Share the watch code on WhatsApp" style=`, L206 `<RaisedButton testID="cup-remind" glyph="whatsapp" tone="wine" label="Remind on WhatsApp" onPress={remind} />`

- L140 · sendWhatsApp(): `🏆 Watch my Rapid Fire Knockout Cup live on JEELIVE.AI!\n${cup.size} players · ${cup.label}\nWatch code: ${cup.code}\nApp → Rapid Fire → Knockout Cup → Watch with a code.`
- L141 · sendWhatsApp(): `🏆 Join my Rapid Fire Knockout Cup on JEELIVE.AI!\n${cup.size} players · ${cup.label} · ${cup.cards} cards a match\nOpen the app → Rapid Fire → Knockout Cup and press Join before the timer runs out.`
- L147 · label: `Back`
- L150: `Cup closed`
- L150: `Not enough players`
- L151: `Nobody joined in time. Try an Open Cup: rivals are always ready.`
- L151: `The host closed this cup.`
- L152 · label: `New cup`
- L157: `CHAMPION`
- L159: `YOU WON THE CUP!`
- L160: `+${cup.prize} coins for you`
- L160: `Knocked out this time. Next cup is yours!`
- L160: `What a cup! Thanks for watching.`
- L162: `+ DIAMONDS`
- L175: `Follow every match live`
- L175: `Your match is ready!`
- L175: `You’re out. Keep watching!`
- L175: `You’re through. Next round soon…`
- L180 · label: `PLAY YOUR MATCH`
- L180 · sub: `${cup.cards} cards · winner goes through`
- L185: `You`
- L186: `Open`
- L189 · action: `Swipe ›`
- L189 · title: `Bracket`
- L195: `WATCH CODE`
- L197: ` · you’re watching`
- L197: `watching with the code`
- L199 · accessibilityLabel: `Copy watch code`
- L200 · accessibilityLabel: `Share the watch code on WhatsApp`
- L203 · title: `Invited (${cup.invited_players.length})`
- L204 · sub: `Level ${p.level}`
- L205: `IN ✓`
- L205: `Invited`
- L206 · label: `Remind on WhatsApp`
- L215 · label: `Close`
- L217: `${cup.size}-Player Cup`
- L217: `Cup Night #${cup.night_no}`
- L217: `Knockout Cup`
- L218: `Friends`
- L218: `Open`
- L224 · label: `JOIN THE CUP`
- L224 · sub: `${cup.players.length}/${cup.size} in`
- L225: `${cup.players.length} players · empty seats become byes`
- L225: `Waiting for 1 friend to join`
- L225 · label: `START`
- L226: `Cancel cup`
- L226: `Leave`
- L229 · label: `NEW CUP`
- L229 · sub: `Win every round. Lift the cup.`

## `app/rapid/gang/[gid].tsx`

Calls: L99 `<RaisedButton testID="gang-invite-link" tone="wine" glyph="whatsapp" label="Invite link" sub={g.kind === "batc`, L100 `` onPress={() => sendWhatsApp(`Join ${g.name} on JEELIVE.AI Rapid Fire and battle other gangs with us!\n${RF_BAS ``

- L82: `${name} joined the gang.`
- L82: `Already a member.`
- L85: `${g.members.length}/${g.max} members · ${g.online} online`
- L85: `Gang`
- L86: `Add a member first`
- L86: `Up to 5 players per match`
- L86 · label: `CHALLENGE GANG`
- L91: `Coaching batch · `
- L91: `online now`
- L93: `LOSSES`
- L93: `TIES`
- L93: `WINS`
- L95: `Gang code`
- L95: `· rivals use it to find you`
- L98 · label: `GANG WAR`
- L98 · sub: `vs another gang`
- L99: `anyone can join`
- L99: `for friends of members`
- L99 · label: `Invite link`
- L100 · sendWhatsApp(): `Join ${g.name} on JEELIVE.AI Rapid Fire and battle other gangs with us!\n${RF_BASE}/g/${g.id}/${g.invite_code}`
- L103 · label: `Add friends`
- L104: `Leave / Report`
- L104: `Manage`
- L108 · title: `Members (${g.members.length})`
- L109 · sub: `${m.leader ? "Leader · " : ""}Level ${m.level} · ${m.you ? "You" : seenText(m)}`
- L110 · label: `Remove`
- L113 · title: `Last gang matches`
- L116: `${m.battle.won ? "WON" : m.battle.us === m.battle.them ? "TIE" : "LOST"} ${m.battle.us}–${m.battle.them} vs ${m.battle.rival}`
- L116: `` ${m.winner === "Tie" ? "Tie" : `${m.winner} won`} · ${m.players} players ``
- L117: `Mixed`
- L119 · label: `View`
- L121: `No gang match yet. Challenge the gang and start the rivalry!`

## `app/rapid/player/[pid].tsx`

Calls: L76 `{guest ? null : <RaisedButton testID="player-share-code" tone="wine" glyph="whatsapp" height={58} label="Send `

- L55: `${p.name} is already in ${name}.`
- L55: `${p.name} is now in ${name}.`
- L59: `Player`
- L59: `Your profile`
- L67: `· Level`
- L73 · label: `Avatar & frame`
- L74 · label: `Entry effect`
- L76 · label: `Send my Friend Code`
- L76 · sub: `${prettyCode(p.friend_code)} · ${p.friend_count} friend${p.friend_count === 1 ? "" : "s"} so far`
- L77 · label: `Unblock`
- L79: `Friends ✓`
- L80 · label: `Enter code`
- L81 · label: `Challenge`
- L83: `Friends are made with a Friend Code. Ask`
- L83: `for theirs, enter it, and you can challenge each other.`
- L83 · label: `Add to gang`
- L91 · label: `MATCHES`
- L92 · label: `WINS`
- L93 · label: `WIN %`
- L94 · label: `BEST WIN RUN`
- L95 · label: `ACCURACY`
- L99 · title: `Diamond Vault`

## `app/rapid/room/[cid].tsx`

Calls: L130 `<View style={styles.wa}><Icon name="whatsapp" size={24} color={arena.text} /></View>`, L138 `<RaisedButton testID="room-share-link" glyph="whatsapp" height={48} label="Share on WhatsApp" onPress={remind}`, L170 `{link && room.is_host ? null : <RaisedButton testID="room-remind" glyph="whatsapp" label={link ? "Invite" : "R`

- L105 · label: `Back to the Arena`
- L112: `${room.host.name} wants revenge!`
- L112: `BADLA LO!`
- L113: `They lost the last match to you. Defend your win!`
- L113: `You lost the last one. Win this and take it back.`
- L119: `invited you`
- L120: `Take a seat and you two become friends.`
- L124: `${room.joined} / ${seats} JOINED`
- L124: `WAITING FOR YOUR FRIEND`
- L126: `Starts on START, when all 5 seats fill, or when the timer ends.`
- L126: `The match starts the moment they accept.`
- L132: `Anyone with the link can join`
- L133: `They take an open seat and become your friend.`
- L137: `Copied`
- L137: `Copy link`
- L138 · label: `Share on WhatsApp`
- L145: `You`
- L146: `HOST`
- L146: `READY`
- L150: `Open`
- L153: `Invited (${invited.length})`
- L153: `Players (${invited.filter((p: any) => p.status === "joined").length + 1})`
- L154: `Be the first to take a seat!`
- L154: `Seats fill up as friends tap your link.`
- L155: `Level ${p.level}`
- L155: `You`
- L161 · label: `Not now`
- L162 · label: `Decline`
- L163: `ACCEPT`
- L163: `JOIN MATCH`
- L165: `${room.joined} players ready`
- L165: `Waiting for 1 friend to join`
- L165 · label: `START`
- L166: `You’re in! Waiting for`
- L166: `to start…`
- L167: `You and`
- L167: `are now friends ✓`
- L169: `Cancel`
- L169: `Leave`
- L170: `Invite`
- L170: `Remind`
- L183: `opened the link`
- L183: `took a seat`
- L184 · accessibilityLabel: `${n} ${label}`
- L191: `All your match links: ${s.all_opened} opened · ${s.all_joined} played`
- L191: `Opens count once per phone. Link-preview robots are never counted.`

## `app/series-share.tsx`

Calls: L86 `const [busy, setBusy] = useState<"" / "whatsapp" / "more">("");`, L90 `const send = async (toWhatsApp: boolean) => {`, L92 `setBusy(toWhatsApp ? "whatsapp" : "more"); setNote("");`, L94 `const out = await shareCard(card, { caption: made.caption(message, link), filename, toWhatsApp, size: { width:`, L96 `setNote(!toWhatsApp && out.note && Platform.OS !== "web" ? "Message copy ho gaya. Photo ke caption mein paste `, L121 `? <Pill testID="aits-share-send" size="lg" icon="share-variant" label="Share karo" busy={busy === "whatsapp"} `, L123 `<Pill testID="aits-share-whatsapp" size="lg" icon="whatsapp" label="WhatsApp par bhejo" bg={colors.custom_what`, L129 `: Platform.OS === "ios" ? "Share sheet mein WhatsApp aur Instagram dono hain; photo aur message saath jaate ha`, L130 `: "WhatsApp mein photo aur message saath jaate hain. Instagram mein photo jaati hai; message copy ho jaata hai`

- L62 · filename: `JEELIVE-AITS-Rank.png`
- L62 · title: `Rank share karo`
- L64: `Card tab banta hai jab leaderboard par aapka Rank aa jaata hai. Thodi der baad dobara dekho.`
- L64: `Is Rank ka card abhi nahi ban sakta.`
- L64: `Leaderboard par wapas`
- L72 · filename: `JEELIVE-AITS-Streak.png`
- L72 · title: `Streak share karo`
- L73: `Streak load nahi ho paayi. Internet dekh kar dobara try karo.`
- L75: `Card tab banta hai jab aap kam se kam ek live din ka paper de dete ho.`
- L75: `Series par wapas`
- L75: `Streak ka card abhi nahi ban sakta.`
- L96: `Message copy ho gaya. Photo ke caption mein paste kar do.`
- L97 · setNote(): `Share nahi khul paaya. Ek baar phir try karo.`
- L103 · eyebrow: `All India Series`
- L115: `Aapka message`
- L116 · placeholder: `Apne doston ke liye kuch likho`
- L117 · accessibilityLabel: `Card par aapka message`
- L118: `Card par likha jaata hai aur photo ke saath message mein bhi jaata hai ·`
- L121 · label: `Share karo`
- L123 · label: `WhatsApp par bhejo`
- L124 · label: `Instagram ya aur apps`
- L128: `Browser mein sirf message jaata hai. Card ki photo phone ke app se jaati hai.`
- L129: `Share sheet mein WhatsApp aur Instagram dono hain; photo aur message saath jaate hain.`
- L130: `WhatsApp mein photo aur message saath jaate hain. Instagram mein photo jaati hai; message copy ho jaata hai, caption mein paste kar do.`

## `src/analysis/report.ts`

Calls: L40 `await Sharing.shareAsync(file.uri, { mimeType: "application/pdf", UTI: "com.adobe.pdf", dialogTitle: name });`, L44 `/** The scorecard photo (Score, Rank, Percentile; never the phone number) for WhatsApp. */`, L57 `return "Scorecard download ho gaya. Ab WhatsApp par bhej sakte ho.";`, L60 `if (await sendFileToWhatsApp({ url: file.uri, type: "image/png", filename: name, message: text })) return "";`, L61 `if (Platform.OS === "ios") { await Share.share({ url: file.uri, message: text }); return ""; }`, L63 `await Sharing.shareAsync(file.uri, { mimeType: "image/png", dialogTitle: "Scorecard share karo" });`

- L15: `JEELIVE_${title}_${day}`
- L37: `Report download ho gayi.`
- L39: `Is phone par PDF save nahi ho paayi. Dobara try karo.`
- L48: `Mera Score ${o.score}/${o.maximum} · JEELIVE.AI`
- L57: `Scorecard download ho gaya. Ab WhatsApp par bhej sakte ho.`
- L62: `Is phone par scorecard share nahi ho paaya. Dobara try karo.`
- L63 · dialogTitle: `Scorecard share karo`

## `src/components/home/ShareCard.tsx`

Calls: L19 `export function ShareCard() {`, L72 `<Pill testID="home-share-whatsapp" icon="whatsapp" label={narrow ? "Share" : "Share on WhatsApp"} bg={colors.o`, L73 `style={styles.cta} onPress={shareAppWhatsApp} accessibilityLabel="Share JEELIVE.AI with friends on WhatsApp" /`

- L13 · line: `revise in 20-second cards`
- L13 · title: `Rapid Fire`
- L14 · line: `know your rank & colleges`
- L14 · title: `Rank`
- L15 · line: `aim with the marks you need`
- L15 · title: `Dream college`
- L16 · line: `raise your chances daily`
- L16 · title: `Mocks + AITS`
- L21: `shareGlow`
- L38: `100% FREE`
- L38: `100% FREE · FOREVER`
- L42: `PYQ DNA`
- L47: `Share it with your friends.`
- L49: `, so every question carries real PYQ DNA. A seriously good product, and completely free.`
- L49: `4,000+ PYQs`
- L49: `Built by AI after deeply analysing`
- L67: `Same concept, only the numbers change.`
- L67: `That is the AI&apos;s target.`
- L67: `marks of questions in every shift should feel familiar.`
- L72: `Share`
- L72: `Share on WhatsApp`
- L73 · accessibilityLabel: `Share JEELIVE.AI with friends on WhatsApp`
- L74 · accessibilityLabel: `Share JEELIVE.AI in another app`
- L78: `Every share helps one more aspirant prepare for free. The 200+ goal is a practice target, not a guarantee.`

## `src/contacts/FindFriendsCard.tsx`

Calls: L187 `<Pill testID="contacts-invite" label="Dost ko bulao" kind="outline" icon="share-variant" onPress={() => { void`

- L165: `Contacts abhi band hain. Jo dost mile the, wo yahan dikhte rahenge.`
- L167: `Naye contacts dekhne ke liye phone ki ijaazat chahiye.`
- L168: `Ijaazat do`
- L168: `Settings kholo`
- L171: `Abhi koi contact JEELIVE par nahi mila. Dost ko bulao!`
- L176: `${narrow ? "" : "Rapid Fire: "}${f.name} · Level ${f.level}${f.online ? " · Online" : ""}`
- L179 · label: `Challenge`
- L180 · label: `Add friend`
- L183: `Kam dikhao`
- L183: `Sab dost dikhao`
- L184: `Kam dikhao`
- L184: `Sab ${n(friends.length)} dikhao`
- L187 · label: `Dost ko bulao`
- L188 · accessibilityLabel: `Contacts band karo`
- L189: `Contacts band karo`
- L192 · title: `Contacts band karein?`
- L193: `Bhejna ruk jaayega aur aapke bheje number aur naam JEELIVE se mita diye jaayenge. Jo dost ban chuke hain, wo dost hi rahenge.`
- L194 · label: `Haan, band karo`
- L195 · label: `Rehne do`

## `src/dream/DreamCheer.tsx`

Calls: L297 `<RaisedButton testID="dream-cheer-share" glyph="whatsapp" height={56} streak label="SHARE" sub="Dost ko dikhao`

- L283 · label: `TARGET`
- L284: `SCORE`
- L284: `TUMHARA SCORE`
- L285 · label: `UPAR`
- L288: `aur dream unlock:`
- L290: `· 2026 cutoff par estimate, guarantee nahi.`
- L297 · label: `SHARE`
- L297 · sub: `Dost ko dikhao`
- L298 · label: `Continue`
- L298 · sub: `Agla dream!`

## `src/dream/DreamMeter.tsx`

Calls: L156 `` {done ? <Pill testID={`${testID}-share`} size="sm" icon="whatsapp" label="Dost ko dikhao" accessibilityLabel={ ``, L157 `bg={colors.custom_whatsapp} ink={WHITE} busy={sharer.busy} onPress={sharer.share} style={styles.share} /> : nu`

- L136: `TARGET`
- L138: `✓ Pahunch mein`
- L139: `+${-gap} upar`
- L139: `Bilkul target par`
- L142: `MARKS DOOR`
- L144 · accessibilityLabel: `${d.college} dream se hatao`
- L153: ` (${d.range[0]}–${d.range[1]})`
- L153: `Target`
- L156 · accessibilityLabel: `${d.college} dream card WhatsApp par bhejo`
- L156 · label: `Dost ko dikhao`

## `src/dream/DreamShare.tsx`

Calls: L73 `try { setNote((await shareCard(ref, dreamShare(d, mock, link))).note); }`

- L51: `TARGET CROSS · +${over} MARKS UPAR`
- L51: `TARGET CROSS · BILKUL TARGET PAR`
- L53 · label: `Mock score`
- L53 · value: `${mock.score} / ${FULL[d.exam]}`
- L54 · label: `Target`
- L74 · setNote(): `Share nahi ho paya. Ek baar phir try karo.`

## `src/mission/ShareButton.tsx`

Calls: L13 `` /** Shares the card with `caption`. `onShared` runs once the student is back from WhatsApp (or the other app), ``, L18 `const share = async (toWhatsApp: boolean) => {`, L24 `try { out = await shareMission(card, toWhatsApp, caption); }`, L25 `catch { await sendWhatsApp(caption); out = { shared: true, away: true, note: "" }; } // the picture could not `, L27 `if (onShared && out.away) { setNote("WhatsApp par bhej kar wapas aao, Analysis yahin khul jaayega."); await tr`, L40 `{busy ? <ActivityIndicator color={colors.onBrandPrimary} /> : <Glyph name="whatsapp" size={narrow ? 26 : 30} c`

- L27 · setNote(): `WhatsApp par bhej kar wapas aao, Analysis yahin khul jaayega.`
- L30 · setNote(): `Share nahi khula. Dobara try karo.`
- L39 · accessibilityLabel: `${title}, aur free education ko support karo`
- L43: `aur free education ko support karo`

## `src/mission/ShareGate.tsx`

Calls: L45 `opening.current = setTimeout(() => { opening.current = null; analysis(); }, 900); // back from WhatsApp: a sho`, L48 `const go = async (where: "top" / "bottom", toWhatsApp: boolean) => {`, L51 `await share(toWhatsApp);`

- L61: `Shukriya! Analysis khul raha hai…`
- L63 · title: `Share karke Analysis dekho`
- L69 · accessibilityLabel: `Abhi nahi, Analysis dikhao`

## `src/mission/share.ts`

Calls: L8 `export const shareMission = (card: CardRef, toWhatsApp: boolean, caption: string) =>`, L9 `shareCard(card, { caption, toWhatsApp, filename: "JEELIVE-Mission.png", size: { width: 1080, height: 1350 } })`, L11 `` /** Watches the trip to WhatsApp: start it before sharing. `back()` resolves once the student has left the app ``

- L9 · filename: `JEELIVE-Mission.png`

## `src/rank/Bitsat.tsx`

Calls: L113 `<CardActions prefix="bitsat" onShare={() => shareCard(cardRef, shareBitsat(data, link))} saved={saved} onShort`

- L97 · badge: `BITSAT 2026`
- L99: `BEST PROGRAM`
- L100: `${r.best.college} · ${r.best.program}`
- L100: `Abhi koi program clear nahi`
- L105: `YOUR SCORE`
- L106: `${r.score} / ${r.max}`
- L108 · label: `CLEARS ${r.cleared_all} OF ${r.total_all} BITS PROGRAMS`
- L110: `Agla target: ${r.target.college} · ${r.target.program}, +${r.target.gap} marks aur (cutoff ${r.target.cutoff}).`
- L110: `Har BITS program ka 2026 cutoff clear!`
- L125: `Is score par is filter mein koi program 2026 cutoff ke paas nahi. Campus ya degree badal kar dekho.`
- L131 · sub: `Thode aur marks, aur ye programs bhi aapke`
- L131 · title: `BAS THODA SA DOOR`
- L135 · title: `BAAKI PROGRAMS`
- L138: `Baaki programs (`

## `src/rank/Comedk.tsx`

Calls: L165 `<CardActions prefix="comedk" onShare={() => shareCard(cardRef, shareComedk(data, link))} saved={saved} onShort`

- L141 · allLabel: `All branches`
- L141 · title: `Branch`
- L152 · badge: `COMEDK 2026`
- L154: `YOUR SCORE`
- L160: `EXPECTED RANK · GM`
- L160: `YOUR RANK · GM`
- L163 · label: `${r.in_reach} OF ${r.total} GM SEATS IN REACH`
- L166: `In reach = Safe + Likely + Borderline seats (Borderline pakki nahi).`
- L178 · title: `Top college-course`
- L179: `Top`
- L181 · label: `${a.label} ${data.reach[a.key] ?? 0}`
- L189: `Is filter mein 2026 ki koi GM seat aapki rank tak nahi gayi. Branch ya shehar badal kar dekho.`

## `src/rank/MetalCard.tsx`

Calls: L115 `try { await onShare(); } catch { /* the share sheet closed or WhatsApp refused: nothing to undo */ } finally {`, L118 `` <Pill testID={`${prefix}-share`} size="sm" icon="whatsapp" label="WhatsApp" accessibilityLabel="Card WhatsApp  ``

- L118 · accessibilityLabel: `Card WhatsApp par bhejo`
- L118 · label: `WhatsApp`
- L119 · label: `Shortlist ${saved ?? 0}`

## `src/rank/PdfButton.tsx`

Calls: L15 `whatsapp: () => "WhatsApp khul gaya, PDF attach hai: bas dost chuno aur bhejo",`, L16 `both: () => "WhatsApp khul gaya, card ki photo aur PDF dono attach hain: bas dost chuno aur bhejo",`, L17 `` sheet: name => `${name} taiyaar: list mein WhatsApp chuno aur bhejo`, ``, L18 `` download: name => `${name} download hui. WhatsApp khul gaya: PDF attach karke bhejo`, ``, L21 `` /** `card` = the Rank card above the list: where the phone allows, its photo goes to WhatsApp together with th ``, L38 `const r = await sendPdfWhatsApp(path, body, caption(link), card); setMsg(r.via === "cancelled" ? null : { ok: `, L39 `if (r.via !== "cancelled") track("report_pdf_downloaded", { report, via: "whatsapp" });`, L46 `` <Pill testID={`${testID}-whatsapp`} label="PDF WhatsApp" icon="whatsapp" busy={busy === "wa"} onPress={() => r ``, L47 `` style={styles.wa} accessibilityLabel={`${label} WhatsApp par dost ko bhejo`} /> ``, L52 `{msg?.text ?? "Safed A4 PDF: seedha WhatsApp par bhejo, print karo ya phone mein save karo."}`

- L13: `📄 Meri college list, JEELIVE.AI (2026 ke official data par). Apni list free mein banao: ${link}`
- L15: `WhatsApp khul gaya, PDF attach hai: bas dost chuno aur bhejo`
- L16: `WhatsApp khul gaya, card ki photo aur PDF dono attach hain: bas dost chuno aur bhejo`
- L17: `${name} taiyaar: list mein WhatsApp chuno aur bhejo`
- L18: `${name} download hui. WhatsApp khul gaya: PDF attach karke bhejo`
- L40 · text: `${await savePdf(path, body)} taiyaar`
- L41: `PDF nahi bani. Dobara try karo.`
- L46 · label: `PDF WhatsApp`
- L47 · accessibilityLabel: `${label} WhatsApp par dost ko bhejo`
- L49 · accessibilityLabel: `${label}. Print karo ya phone mein save karo`
- L52: `Safed A4 PDF: seedha WhatsApp par bhejo, print karo ya phone mein save karo.`

## `src/rank/RankPredictor.tsx`

Calls: L141 `/** Right under the card: the way to the colleges for this score, and the card on WhatsApp. */`, L174 `<UnderCard onColleges={onColleges} onShare={() => shareCard(card, shareEstimate(data, link))} />`, L224 `<UnderCard onColleges={onColleges} onShare={() => shareCard(card, shareEstimate(data, link))} />`

- L117: `e.g. 110`
- L117: `e.g. 180`
- L118 · accessibilityLabel: `Marks out of ${MAX[form.exam]}`
- L122: `Paper`
- L125: `Paper type = aapki shift ka paper kaisa tha (pata na ho to Normal rakho).`
- L128 · label: `PwD`
- L130: `COMEDK UGET 2026: 180 sawaal, +1 / 0. Sabki ek hi merit list, isliye category aur paper type nahi lagte.`
- L132 · label: `Predict rank`
- L144 · label: `Is score se colleges dekho`
- L157 · badge: `JEE MAIN 2026`
- L159: `YOUR SCORE`
- L165: `EXPECTED PERCENTILE`
- L168 · label: `RANK (CRL)  ${fmtRange(r.crl)}`
- L175 · title: `Paper type ke hisaab se`
- L179 · accessibilityLabel: `${LEVEL[l.level].label} paper: ${fmtPct(l.percentile)} percentile, rank ${fmtRange(l.crl)}`
- L183: `aapka paper`
- L188: `percentile`
- L192: `rank (CRL)`
- L200: `Same marks par shift ka paper tough tha to percentile zyada aata hai. Kisi bhi row par tap karo, card us paper ke hisaab se badal jayega.`
- L211 · badge: `COMEDK 2026`
- L213: `YOUR SCORE`
- L219: `EXPECTED RANK`
- L222 · label: `PERCENTILE  ${fmtPct(data.percentile)}`
- L225 · title: `3 analyses kya kehte hain`
- L230: `) card par hai; range = sabse achha se sabse kharab andaaza.`
- L230: `Beech wala andaaza (№`

## `src/rank/ShortlistSheet.tsx`

Calls: L28 `try { await shareCard(card, shareShortlist(list, link)); } catch { /* share sheet closed */ } finally { setBus`, L52 `{list.length ? <Pill testID="rank-shortlist-share" icon="whatsapp" label="Shortlist card WhatsApp par bhejo" b`, L61 `/** The photo that goes to WhatsApp: the saved colleges (first 8) on the Rank card's black metal. */`

- L30 · title: `Meri shortlist`
- L32: `Abhi kuch save nahi kiya. Kisi bhi college card par “Add to Compare” dabao, wo yahan aa jayega.`
- L38 · label: `${s.title}, ${s.sub}`
- L49 · label: `${s.title} shortlist se hatao`
- L52 · label: `Shortlist card WhatsApp par bhejo`
- L54 · label: `Shortlist ki PDF`
- L63 · badge: `MERI SHORTLIST`
- L65: `${list.length} COLLEGES · 2026 CUTOFF`
- L66: `Meri dream list`
- L77: `aur`

## `src/rank/XTools.tsx`

Calls: L79 `<CardButtons prefix="xr" onShare={() => shareCard(card, shareX(m.name, d, link))} />`

- L63: `Marks daalo.`
- L68 · title: `Your marks`
- L72 · label: `Predict rank`
- L73: `${q.marks} marks · ${m.name}`
- L77 · label: `Is score se colleges dekho`
- L80 · title: `3 analyses kya kehte hain`
- L86 · title: `Rank list mein aane ke liye`
- L89: `+ marks`
- L91: `JEE (Advanced) 2026 report: har list ke aakhri rank ke marks.`

## `src/rank/pdf.ts`

Calls: L54 `await Sharing.shareAsync(file.uri, { mimeType: "application/pdf", UTI: "com.adobe.pdf", dialogTitle: name });`, L65 `export type SentVia = "whatsapp" / "both" / "sheet" / "download" / "cancelled";`, L67 `` /** "WhatsApp" button: the PDF file itself goes to a friend, with the photo of `card` (the Rank card) where po ``, L71 `export async function sendPdfWhatsApp(path: string, body: unknown, caption: string, card?: CardRef): Promise<{`, L83 `await sendWhatsApp(caption);`, L88 `if (photo && await sendFileToWhatsApp({ urls: [photo, file.uri], filenames: [PHOTO, pdf.name], message: captio`, L89 `if (await sendFileToWhatsApp({ url: file.uri, type: "application/pdf", filename: pdf.name, message: caption })`, L90 `await shareSheet(file, pdf.name); // WhatsApp missing or refused: the share sheet still gets the file out`

- L31: `JEELIVE-Rank.pdf`
- L53: `Is phone par PDF share nahi ho paayi. Dobara try karo.`

## `src/rapid/CrownCelebration.tsx`

Calls: L95 `{share ? <RaisedButton testID="crown-celebration-share" glyph="whatsapp" height={52} label="Share on WhatsApp"`

- L70 · rotate: `${interpolate(drop.value, [0, 1], [-28, 0])}deg`
- L72 · rotate: `${reduced ? 0 : spin.value}deg`
- L90: `CUP`
- L90: `GOLD CROWN`
- L90: `S`
- L90: `SILVER CROWN`
- L94 · label: `SEE MY CROWN`
- L94 · sub: `On your profile`
- L95 · label: `Share on WhatsApp`
- L96 · label: `Continue`

## `src/rapid/CrownShare.tsx`

Calls: L19 `/** The crown card friends see on WhatsApp: 4:5, drawn in units of the card width so it looks the same on ever`, L56 `try { setNote((await shareCard(card, { caption, filename: "JEELIVE-Crown.png" })).note); }`, L64 `<RaisedButton testID="crown-share-send" glyph="whatsapp" height={58} streak label="SEND ON WHATSAPP" sub={Plat`, L66 `{Platform.OS === "web" ? null : <RaisedButton testID="crown-share-text" tone="wine" label="Message only" onPre`

- L26: `JEELIVE.AI · RAPID FIRE`
- L28: `CUP CHAMPION`
- L32: `${s.crown.won} CUP${s.crown.won === 1 ? "" : "S"} WON`
- L32: `CROWN #${s.no}`
- L32: `FIRST CROWN`
- L32: `GOLD`
- L32: `SILVER`
- L34: `${s.night ? "Cup Night" : "Knockout Cup"} · ${s.size} players · ${s.label}`
- L34: `Latest title · ${s.label}`
- L36: `Think you’re faster? Beat me!`
- L37: `FRIEND CODE`
- L51: `👑 I'm a ${s.crown.won}× Knockout Cup champion on JEELIVE.AI Rapid Fire!\nLatest title: ${s.label}. Think you’re faster? Beat me!`
- L52: `👑 I just won my ${s.no === 1 ? "first" : ordinal(s.no)} ${s.night ? "Cup Night" : "Knockout Cup"} on JEELIVE.AI Rapid Fire!\n${s.size} players · ${s.label}. Think you’re faster? Beat me!`
- L53: `` ${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai ``
- L56 · filename: `JEELIVE-Crown.png`
- L57 · setNote(): `Sharing could not open. Try again, or send the message only.`
- L64: `Sends the message`
- L64: `Your crown card + message`
- L64 · label: `SEND ON WHATSAPP`
- L66 · label: `Message only`
- L67 · label: `Back`

## `src/rapid/CupShowcase.tsx`

Calls: L87 `{champ && me && onShare ? <RaisedButton testID="player-cups-share" tone="wine" glyph="whatsapp" height={56} la`

- L62: `No crown yet`
- L63: `${name} has not won a cup yet.`
- L63: `Win a Knockout Cup and the crown sits next to your name everywhere.`
- L68 · label: `CUPS WON`
- L69 · label: `VS REAL PLAYERS`
- L70 · label: `CUPS PLAYED`
- L71 · label: `WIN %`
- L74: `LATEST TITLES`
- L80: ` · LEVEL ${squad.level}`
- L80: `CHEER SQUAD`
- L81: `Rookie Squad`
- L82: `More cup wins open a more glamorous squad.`
- L82: `Win your first cup and they dance for you.`
- L84 · label: `Squads`
- L86: `Cheer for ${name}`
- L86: `Watch them dance for your crown`
- L86 · label: `Cheer squad`
- L87 · label: `Share my crown`
- L87 · sub: `Your crown card on WhatsApp`
- L88: `DEFEND YOUR CROWN`
- L88: `PLAY A KNOCKOUT CUP`
- L88 · sub: `4 · 8 · 16 players`
- L90: `beat real players`
- L91: `practice cups`
- L94: `Challenge`
- L94: `in a Friends Cup and see who takes the crown.`

## `src/rapid/DailyParts.tsx`

Calls: L76 `<RaisedButton testID="rf-daily-share-open" glyph="whatsapp" height={58} streak label="SHARE MY RANK" sub="Cham`

- L58: `Misfires · ${result.total - result.correct}`
- L58: `Result`
- L69: `ALL INDIA RAPID FIRE ·`
- L70: `Round complete`
- L71: `of`
- L71: `player`
- L71: `today`
- L73: `cards right`
- L74: `total time`
- L76 · label: `SHARE MY RANK`
- L76 · sub: `Champion card for WhatsApp`
- L77: `All India round done`
- L77: `Top 10 in India!`
- L77: `Top 100 in India!`
- L79: `new PCM cards at midnight. Same cards for everyone, one try.`
- L82 · label: `BACK TO RAPID FIRE`

## `src/rapid/DailyShare.tsx`

Calls: L19 `/** The card friends see on WhatsApp: 4:5, drawn in units of the card width so it looks the same on every phon`, L58 `try { setNote((await shareCard(card, { caption, filename: "JEELIVE-All-India.png" })).note); }`, L66 `<RaisedButton testID="rf-daily-share-send" glyph="whatsapp" height={58} streak label="SEND ON WHATSAPP" sub={P`, L68 `{Platform.OS === "web" ? null : <RaisedButton testID="rf-daily-share-text" tone="wine" label="Message only" on`

- L27: `JEELIVE.AI · ALL INDIA RAPID FIRE`
- L29: `ROUND DONE`
- L30: `of`
- L30: `player`
- L32: `cards right`
- L33: `total time`
- L37: `PCM cards for every JEE student. Beat me!`
- L37: `Same`
- L38: `FRIEND CODE`
- L50: `Me`
- L53: `` 🔥 ${result.rank ? `I'm #${grouped(result.rank)} in India` : "I finished"} in today's JEELIVE.AI All India Rapid Fire!\n ``
- L54: `${result.correct}/${result.total} cards right in ${secs(result.ms)} · ${grouped(result.players)} player${result.players === 1 ? "" : "s"} today.\n`
- L55: `` Same ${result.total} PCM cards for every JEE student. Can you beat me?${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai ``
- L58 · filename: `JEELIVE-All-India.png`
- L59 · setNote(): `Sharing could not open. Try again, or send the message only.`
- L66: `Sends the message`
- L66: `Your rank card + message`
- L66 · label: `SEND ON WHATSAPP`
- L68 · label: `Message only`
- L69 · label: `Back`

## `src/rapid/FriendCodeBox.tsx`

Calls: L53 `<RaisedButton testID="rf-my-code-share" height={44} disabled={!my} accessibilityLabel="Share your Friend Code `

- L47: `YOUR FRIEND CODE`
- L49: `Could not load. Tap to retry.`
- L51: `Copy your Friend Code`
- L51: `Friend Code copied`
- L53 · accessibilityLabel: `Share your Friend Code on WhatsApp`
- L58 · accessibilityLabel: `Enter a friend’s Friend Code`
- L58 · placeholder: `Enter a friend’s code`
- L60 · label: `Clear code`
- L63 · sub: `Level ${found.level} · ${seenText(found)}`
- L64: `That’s you`
- L65: `Friends ✓`
- L66 · label: `Add`
- L67: `Share your Friend Code or enter a friend’s, and you both become friends at once. Players who join your match link become friends too.`

## `src/rapid/GangTab.tsx`

Calls: L72 `<Jelly testID="rf-share-code" accessibilityLabel="Send your Friend Code on WhatsApp" disabled={!myCode} onPres`, L99 `{friends.data && !mine.length ? <Note testID="rf-friends-empty">No friends yet. Send your Friend Code on Whats`

- L52: `${n.from.name} added you to ${n.gang.name}`
- L52: `${n.from.name} added you with your Friend Code. You are friends now!`
- L52: `${n.from.name} joined your match link. You are friends now!`
- L56 · label: `Leave`
- L57 · label: `View gang`
- L59 · label: `OK`
- L60 · label: `Challenge`
- L66 · accessibilityLabel: `New gang`
- L67: `New gang`
- L69 · accessibilityLabel: `Challenge several friends`
- L70: `Challenge`
- L72 · accessibilityLabel: `Send your Friend Code on WhatsApp`
- L73: `Invite`
- L79 · title: `` My gangs${myGangs.length ? ` (${myGangs.length})` : ""} ``
- L82 · accessibilityLabel: `Open ${g.name}`
- L86: `member`
- L86: `online`
- L89 · label: `Challenge`
- L91: `No gang yet. Start one and challenge everybody in one tap!`
- L94 · title: `` Friends${mine.length ? ` (${mine.length})` : ""} ``
- L96 · sub: `Level ${f.level} · ${seenText(f)}`
- L97 · accessibilityLabel: `Challenge ${f.name}`
- L98 · label: `Challenge`
- L99: `No friends yet. Send your Friend Code on WhatsApp, or enter a friend’s code above.`

## `src/rapid/social.ts`

Calls: L29 `/** WhatsApp message for a Match Room: a match link (anyone can take a seat and becomes your friend), a Badla,`, L30 `export const shareRoom = (room: { id: string; link?: boolean; revenge?: boolean; cards?: number }, label: stri`, L40 `` sendWhatsApp(`Add me on JEELIVE.AI Rapid Fire and let’s see who is faster!\nMy Friend Code: ${prettyCode(code) ``, L42 `export async function sendWhatsApp(text: string) {`, L44 `const web = "https://api.whatsapp.com/send?text=" + encodeURIComponent(text);`, L45 `if (Platform.OS === "web") { await Linking.openURL(web).catch(() => {}); return; } // a computer may have no W`, L46 `try { await Linking.openURL("whatsapp://send?text=" + encodeURIComponent(text)); }`, L49 `catch { Share.share({ message: text }).catch(() => {}); }`

- L23: `Maths`
- L24: `${Math.floor(s / 60)}:${String(Math.max(0, s % 60)).padStart(2, "0")}`
- L25: `${n}${["th", "st", "nd", "rd"][n % 10 > 3 // Math.floor(n / 10) === 1 ? 0 : n % 10]}`
- L26: `${RF_BASE}/c/${cid}`
- L31: `⚔️ Rapid Fire match on JEELIVE.AI! ${label} · ${room.cards // 30} cards · 20 s each.\nTap to take a seat (app or browser). Join and we become friends:\n${roomLink(room.id)}`
- L32: `${room.revenge ? "🔥 Badla time! Rematch me" : "⚔️ Join my Rapid Fire match"} on JEELIVE.AI! ${label} · ${room.cards // 30} cards · 20 s each.\nTake your seat before the timer runs out: ${roomLink(room.id)}`
- L36: `${code.slice(0, 4)} ${code.slice(4)}`
- L40 · sendWhatsApp(): `Add me on JEELIVE.AI Rapid Fire and let’s see who is faster!\nMy Friend Code: ${prettyCode(code)}\nIn the app: Rapid Fire → Gang → Enter a friend’s code.`

## `src/shareApp.ts`

Calls: L23 `export const shareAppWhatsApp = () => { track("share_sheet_opened", { target: "whatsapp", from: "app_invite" }`, L24 `export const shareAppAnywhere = () => { track("share_sheet_opened", { target: "share_sheet", from: "app_invite`

- L9: `📚 JEELIVE.AI: 100% free JEE Main, BITSAT & COMEDK prep`
- L11: `Built by AI after deeply analysing 4,000+ previous-year questions, so every question carries real PYQ DNA.`
- L13: `⚡ Rapid Fire: revise fast with 20-second cards`
- L14: `🎯 Rank: know your rank and the colleges you can get`
- L15: `🎓 Target: aim for your dream college with the marks you need`
- L16: `📝 Mock tests + All India Test Series: raise your chances every day`
- L18: `The AI's goal: in every shift, 200+ marks of questions should feel familiar. Same concept, only the numbers change.`
- L20: `100% free, forever. Join me 👉 ${APP_LINK}`

## `src/shareCard.ts`

Calls: L21 `export type CardShare = { caption: string; filename: string; fallback?: string; toWhatsApp?: boolean; size?: {`, L23 `const PASTE = "Message copy ho gaya. WhatsApp mein photo ke neeche paste kar do.";`, L40 `export async function shareCard(card: CardRef, o: CardShare): Promise<ShareOutcome> {`, L42 `track("share_sheet_opened", { target: o.toWhatsApp === false ? "share_sheet" : "whatsapp", from: o.filename.re`, L51 `if (o.toWhatsApp !== false) { await sendWhatsApp(text); return { shared: true, away: true, note: "" }; }`, L52 `try { await Share.share({ message: text }); return { shared: true, away: false, note: "" }; }`, L60 `if (!uri) { await sendWhatsApp(text); return { shared: true, away: true, note: "" }; }`, L61 `if (o.toWhatsApp !== false && await sendFileToWhatsApp({ url: uri, type: "image/png", filename: o.filename, me`, L63 `const r = await Share.share({ url: uri, message: o.caption });`, L67 `if (await Sharing.isAvailableAsync()) await Sharing.shareAsync(uri, { mimeType: "image/png", dialogTitle: "Ple`, L68 `else await sendWhatsApp(text);`

- L23: `Message copy ho gaya. WhatsApp mein photo ke neeche paste kar do.`
- L56 · note: `Message copy ho gaya. Kahin bhi paste karke bhej do.`
- L67 · dialogTitle: `Please share karo`

## `src/shift/RankCard.tsx`

Calls: L86 `const share = () => shareCard(ref, {`

- L82: `${info.count} / ${info.of}`
- L83: `${info.day} · Shift ${info.n}`
- L87 · filename: `JEELIVE-Shift-Rank-Card.png`
- L89: `🎯 Mera JEELIVE.AI Rank Card · JEE Main ${where} (${info.label})`
- L90: `All India Rank #${count(you.rank)} / ${count(n)} · Top ${topShare(you.rank, n)}`
- L90: `Score ${marks(ranked)} / ${maximum}`
- L91: `Score ${marks(ranked)} / ${maximum}`
- L92: `Expected JEE Main: ${fmtPct(r.percentile)} percentile · rank ${fmtRange(r.crl)}`
- L93: `Tum bhi yeh shift paper do 👉 ${link}`
- L100: `STUDENT`
- L104: `JEE MAIN · SHIFT ${info.n}`
- L105: ` · ${info.time.replace(/ /g, "\u00a0")}`
- L109: `ALL INDIA RANK · IS MOCK MEIN`
- L109: `SCORE · IS MOCK MEIN`
- L110: `${marks(ranked)} / ${maximum}`

## `src/theme.ts`

Calls: L258 `custom_whatsapp: "#1FA855",`


## `src/whatsappFile.ts`

Calls: L16 `export async function sendFileToWhatsApp(o: { url?: string; type?: string; filename?: string; urls?: string[];`, L19 `const apps: [string, ShareSingleOptions["social"]][] = [["com.whatsapp", share.Social.WHATSAPP as ShareSingleO`, L20 `["com.whatsapp.w4b", share.Social.WHATSAPPBUSINESS as ShareSingleOptions["social"]]];`


## This server's share pictures and link previews: 381 texts

- `backend/card_bank.py` L135: `Full-bank quick-recall suitability pass completed. Answer time is an editorial estimate, not a student timing guarantee.`
- `backend/partner_share.py` L133: `Student sharing is switched off.`
- `backend/partner_share.py` L138: `Wrong or missing sharing key.`
- `backend/partner_share.py` L140: `X-Request-Id is needed (a new one for every request).`
- `backend/partner_share.py` L142: `The timestamp is more than 2 minutes off.`
- `backend/partner_share.py` L146: `This X-Request-Id was used already.`
- `backend/partner_share.py` L166: `JEELIVE could not check right now. Please try again.`
- `backend/partner_share.py` L181: `JEELIVE could not check right now. Please try again.`
- `backend/partner_share.py` L218: `Bearer {s['outbound_key']}`
- `backend/rank_pdf.py` L38: `Sirf Delhi (JAC)`
- `backend/rank_pdf.py` L40: `Bengaluru ke bahar`
- `backend/rank_pdf.py` L40: `Sirf Bengaluru`
- `backend/rank_pdf.py` L43: `2026 ke official data par estimate, guarantee nahi. Asli cutoff har saal badalta hai.`
- `backend/rank_pdf.py` L71: `{rp.fmt(r[0])} – {rp.fmt(r[1])}`
- `backend/rank_pdf.py` L80: `^lagbhag /\s+aur$`
- `backend/rank_pdf.py` L87: `<font name="JLB" color="`
- `backend/rank_pdf.py` L87: `<font name="JLB" color="{ink}">{label}</font>`
- `backend/rank_pdf.py` L91: `<font color="#B8461B">`
- `backend/rank_pdf.py` L91: `<font color="#B8461B">{e(short_gap(text))}</font>`
- `backend/rank_pdf.py` L119: `jeelive.ai  ·  `
- `backend/rank_pdf.py` L119: `jeelive.ai  ·  {datetime.now(IST).strftime('%d %b %Y')}  ·  Page {page} / {total}`
- `backend/rank_pdf.py` L149: `JEELIVE.AI Rank`
- `backend/rank_pdf.py` L149: `JEELIVE.AI · `
- `backend/rank_pdf.py` L149: `JEELIVE.AI · {title}`
- `backend/rank_pdf.py` L153: `attachment; filename="`
- `backend/rank_pdf.py` L153: `attachment; filename="{name}"`
- `backend/rank_pdf.py` L172: `<font name="JLB" color="`
- `backend/rank_pdf.py` L172: `<font name="JLB" color="{TAGS[k][1]}">{TAGS[k][0]}</font> {d}`
- `backend/rank_pdf.py` L173: `aaram se mil sakti hai`
- `backend/rank_pdf.py` L173: `milne ke achhe chances`
- `backend/rank_pdf.py` L174: `   ·   {extra}`
- `backend/rank_pdf.py` L211: ` · CSAB = CRL`
- `backend/rank_pdf.py` L211: ` · JAC: sirf R1–R4`
- `backend/rank_pdf.py` L212: `""<b>{e(inst['short'])}</b> <font size="6" color="#5F6368">{KIND[inst['type']]}</font><br/>{e(pr['name'])}{(' (' + e(pr['degree']) + ')' if pr['degree'] else '')}<br/><font size="6.1" color="#5F6368">{e(rp.path_label(s))} · {e(unit)}</font>`
- `backend/rank_pdf.py` L212: `</b> <font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L212: `<br/><font size="6.1" color="#5F6368">`
- `backend/rank_pdf.py` L221: `College · Branch · Seat`
- `backend/rank_pdf.py` L240: `</b>   ·   Expected rank (CRL) <b>`
- `backend/rank_pdf.py` L240: `Expected percentile <b>`
- `backend/rank_pdf.py` L240: `Expected percentile <b>{pct_rng(res['percentile'])}</b>   ·   Expected rank (CRL) <b>{rng(res['crl'])}</b>`
- `backend/rank_pdf.py` L241: `   ·   {e(res['cat_rank']['label'])} <b>{rng(res['cat_rank']['range'])}</b>`
- `backend/rank_pdf.py` L242: `   ·   {e(res['pwd_rank']['label'])} <b>{rng(res['pwd_rank']['range'])}</b>`
- `backend/rank_pdf.py` L244: ` college-branch (Borderline `
- `backend/rank_pdf.py` L244: `) · aapki pahunch mein kul `
- `backend/rank_pdf.py` L244: `</b> · Branch: <b>`
- `backend/rank_pdf.py` L244: `List: <b>{SEGMENT[body.segment]}</b> · Branch: <b>{e(', '.join(body.branches) or 'All branches')}</b> · Top {len(entries)} college-branch (Borderline {count['borderline']}, Likely {count['likely']}, Safe {count['safe']}) · aapki pahunch mei`
- `backend/rank_pdf.py` L247: `College world · JEE Main 2026`
- `backend/rank_pdf.py` L247: `Har college-branch ki round-wise closing rank, 2025 ka final round, seats aur aapka chance.`
- `backend/rank_pdf.py` L248: `<font name="JLB" color="#A3122A">Laal number</font> = jis round ki closing se chance nikala`
- `backend/rank_pdf.py` L249: ` college-branch`
- `backend/rank_pdf.py` L249: `Top {len(entries)} college-branch`
- `backend/rank_pdf.py` L250: `Is filter mein 2026 ki koi seat aapki rank tak nahi gayi.`
- `backend/rank_pdf.py` L252: `Bas thoda sa door`
- `backend/rank_pdf.py` L253: `* Seats = JoSAA 2026 seat matrix: us branch ki saari seats (sab quota aur category). JAC Delhi: R1–R4 hi hote hain; Upgrade / Spot round ki rank JAC ne publish nahi ki.`
- `backend/rank_pdf.py` L254: `Closing: JoSAA rounds mein seat ke apne rank type par (CRL / category rank / PwD rank), CSAB rounds hamesha CRL par.`
- `backend/rank_pdf.py` L255: `Data: NTA JEE Main 2026, JoSAA 2026 Round 1–5, CSAB Special 2026 Round 1–2, JAC Delhi 2026 Round 1–4. Trend: JoSAA 2025 final round.`
- `backend/rank_pdf.py` L256: `Official: {rp.OFFICIAL['josaa']}  ·  {rp.OFFICIAL['jac']}`
- `backend/rank_pdf.py` L259: `College world · JEE Main 2026`
- `backend/rank_pdf.py` L271: `""<b>{e(c['short'])}</b> <font size="6" color="#5F6368">{e(c['city'])}</font><br/>{e(ck._D['courses'].get(s.cc, s.cc))}""`
- `backend/rank_pdf.py` L271: `</b> <font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L279: `College · Course`
- `backend/rank_pdf.py` L289: ` GM college-course pahunch mein`
- `backend/rank_pdf.py` L289: `Expected rank`
- `backend/rank_pdf.py` L289: `{('Expected rank' if res['from_marks'] else 'Rank')} (GM) <b>{rng(res['rank'])}</b>   ·   <b>{in_reach}</b> of {total} GM college-course pahunch mein`
- `backend/rank_pdf.py` L291: ` college-course (Borderline `
- `backend/rank_pdf.py` L291: `</b> · Branch: <b>`
- `backend/rank_pdf.py` L291: `List: <b>{AREA[body.area]}</b> · Branch: <b>{e(', '.join(body.branches) or 'All branches')}</b> · Top {len(chosen)} college-course (Borderline {count['borderline']}, Likely {count['likely']}, Safe {count['safe']})`
- `backend/rank_pdf.py` L293: `College world · COMEDK UGET 2026`
- `backend/rank_pdf.py` L293: `Sirf GM (General Merit, All India) seats: round-wise closing rank, 2025 final, GM seats, fee aur chance.`
- `backend/rank_pdf.py` L294: `<font name="JLB" color="#A3122A">Laal number</font> = final closing (sabse aakhri allotment)`
- `backend/rank_pdf.py` L295: ` college-course`
- `backend/rank_pdf.py` L295: `Top {len(chosen)} college-course`
- `backend/rank_pdf.py` L296: `Is filter mein 2026 ki koi GM seat aapki rank tak nahi gayi.`
- `backend/rank_pdf.py` L298: `Bas thoda sa door`
- `backend/rank_pdf.py` L299: `Fee = COMEDK 2026 seat matrix ki saalana fee (GM). — = us round mein allotment nahi.`
- `backend/rank_pdf.py` L300: `Data: COMEDK 2026 Round 1–4 cut-off ranks, 2025 final cut-off, 2026 seat matrix & fee. Marks se rank: 3 public analyses (2024–2026).`
- `backend/rank_pdf.py` L301: `Official: {ck.OFFICIAL}`
- `backend/rank_pdf.py` L304: `College world · COMEDK 2026`
- `backend/rank_pdf.py` L317: `Campus · Program`
- `backend/rank_pdf.py` L325: ` BITS programs clear`
- `backend/rank_pdf.py` L325: `2026 cutoff se <b>`
- `backend/rank_pdf.py` L325: `2026 cutoff se <b>{r['cleared_all']}</b> of {r['total_all']} BITS programs clear`
- `backend/rank_pdf.py` L326: `</b> (cutoff `
- `backend/rank_pdf.py` L326: `Abhi koi program clear nahi.`
- `backend/rank_pdf.py` L326: `Best: <b>{e(r['best']['college'])} · {e(r['best']['program'])}</b> (cutoff {r['best']['cutoff']})`
- `backend/rank_pdf.py` L327: ` marks aur (cutoff `
- `backend/rank_pdf.py` L327: `Agla target: `
- `backend/rank_pdf.py` L327: `Agla target: {e(r['target']['college'])} · {e(r['target']['program'])}, +{r['target']['gap']} marks aur (cutoff {r['target']['cutoff']})`
- `backend/rank_pdf.py` L328: `</b> · Degree: <b>`
- `backend/rank_pdf.py` L328: `List: <b>{('Sab campus' if body.campus == 'all' else body.campus)}</b> · Degree: <b>{('Sab' if body.degree == 'all' else body.degree)}</b>`
- `backend/rank_pdf.py` L329: `College world · BITSAT 2026`
- `backend/rank_pdf.py` L329: `Har BITS program ki official 2022–2026 final cutoff (score / 390) aur aapka chance.`
- `backend/rank_pdf.py` L330: ` · BITSAT 2026`
- `backend/rank_pdf.py` L330: `Aapka score = aapka score minus 2026 cutoff`
- `backend/rank_pdf.py` L330: `{r['score']} / {r['max']} · BITSAT 2026`
- `backend/rank_pdf.py` L331: `Aapki pahunch mein`
- `backend/rank_pdf.py` L331: `Is score par koi program 2026 cutoff ke paas nahi.`
- `backend/rank_pdf.py` L333: `Bas thoda sa door`
- `backend/rank_pdf.py` L335: `Baaki programs`
- `backend/rank_pdf.py` L336: `Data: {e(rb.SOURCE)}`
- `backend/rank_pdf.py` L338: `College world · BITSAT 2026`
- `backend/rank_pdf.py` L348: `Har branch ke liye: 2026 ki closing rank tak pahunchne ke liye lagbhag kitne marks (Tough / Normal / Easy paper).`
- `backend/rank_pdf.py` L348: `Target marks · `
- `backend/rank_pdf.py` L348: `Target marks · {c['short']}`
- `backend/rank_pdf.py` L350: `Home state nahi chuna`
- `backend/rank_pdf.py` L350: `Home state {body.state}`
- `backend/rank_pdf.py` L351: `Aapki details: <b>`
- `backend/rank_pdf.py` L351: `Aapki details: <b>{e(profile)}</b>`
- `backend/rank_pdf.py` L351: `{e(c['city'])}, {e(c['state'])} · {KIND[c['type']]} · {len(d['rows'])} branches`
- `backend/rank_pdf.py` L353: `Aapke category / state / gender ke liye is college mein 2026 ki koi seat nahi thi.`
- `backend/rank_pdf.py` L356: `""<b>{i}. {e(r['branch'])}{(' (' + e(r['degree']) + ')' if r['degree'] else '')}</b>   <font size="6.6" color="#5F6368">{e(r['path'])} · {e(r['rank_type'])}{(' · ' + str(r['seats']) + ' seats' if r['seats'] else '')}</font>""`
- `backend/rank_pdf.py` L356: `</b>   <font size="6.6" color="#5F6368">`
- `backend/rank_pdf.py` L358: `""Target ({e(f['label'])} closing {n(f['close'])}): <font name="JLB" color="#A3122A">Normal {f['marks']['normal']}+</font>  ·  Tough {f['marks']['tough']}+  ·  Easy {f['marks']['easy']}+  ·  {f['pct']:.2f} percentile""`
- `backend/rank_pdf.py` L358: `): <font name="JLB" color="#A3122A">Normal `
- `backend/rank_pdf.py` L358: `+</font>  ·  Tough `
- `backend/rank_pdf.py` L360: `  ·  2025 final closing `
- `backend/rank_pdf.py` L360: `  ·  2025 final closing {n(r['y25'])}`
- `backend/rank_pdf.py` L375: `Closing: JoSAA rounds mein seat ke apne rank type par, CSAB rounds CRL par. —* = JAC ne Upgrade / Spot round ki rank publish nahi ki.`
- `backend/rank_pdf.py` L376: `Official: {d['official']}`
- `backend/rank_pdf.py` L377: `Target marks · `
- `backend/rank_pdf.py` L377: `Target marks · {c['short']}`
- `backend/rank_pdf.py` L385: ` marks</font>`
- `backend/rank_pdf.py` L385: `""{e(x['close'] and n(x['close']))}<br/><font size="6" color="#5F6368">{x['mid']} marks</font>""`
- `backend/rank_pdf.py` L385: `<br/><font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L389: `""<font name="JLB" color="#A3122A">{f['mid']}+</font><br/><font size="6" color="#5F6368">{f['marks'][0]}–{f['marks'][1]}</font>""`
- `backend/rank_pdf.py` L389: `+</font><br/><font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L389: `<font name="JLB" color="#A3122A">`
- `backend/rank_pdf.py` L392: `Har course ke liye: 2026 ki GM closing rank tak pahunchne ke liye lagbhag kitne marks (out of 180).`
- `backend/rank_pdf.py` L392: `Target marks · `
- `backend/rank_pdf.py` L392: `Target marks · {c['short']}`
- `backend/rank_pdf.py` L393: ` · Sirf GM (All India) seats · `
- `backend/rank_pdf.py` L393: `{e(c['city'])} · Sirf GM (All India) seats · {len(d['rows'])} courses`
- `backend/rank_pdf.py` L395: `Har round: closing rank aur neeche us rank ke liye lagbhag marks (3 analyses ka beech ka andaaza).`
- `backend/rank_pdf.py` L396: `Official: {d['official']}`
- `backend/rank_pdf.py` L397: `Target marks · `
- `backend/rank_pdf.py` L397: `Target marks · {c['short']}`
- `backend/rank_pdf.py` L408: `""<font name="JLB" color="#A3122A">{r['cutoff']}+</font>""`
- `backend/rank_pdf.py` L408: `<font name="JLB" color="#A3122A">`
- `backend/rank_pdf.py` L409: `Campus · Program`
- `backend/rank_pdf.py` L410: `Har BITS program ka target score (out of 390): official 2026 final cutoff, aur safe target = cutoff + 10.`
- `backend/rank_pdf.py` L410: `Target marks · BITSAT 2026`
- `backend/rank_pdf.py` L411: ` programs · score / `
- `backend/rank_pdf.py` L411: `BITS {body.campus}`
- `backend/rank_pdf.py` L411: `{len(rows)} programs · score / {d['max']}`
- `backend/rank_pdf.py` L414: `Target marks · BITSAT 2026`
- `backend/rank_pdf.py` L428: `{e(x['label'])} <b>{n(x['close'])}</b>{(' CRL' if x.get('crl') and x['close'] else '')}`
- `backend/rank_pdf.py` L440: `""<font size="6.3" color="#5F6368">{EXAM[c['exam']]}</font><br/><b>{e(c.get('title') or '—')}</b>""`
- `backend/rank_pdf.py` L440: `<font size="6.3" color="#5F6368">`
- `backend/rank_pdf.py` L441: `Ye seat 2026 ke data mein nahi mili.`
- `backend/rank_pdf.py` L442: `Branch / course`
- `backend/rank_pdf.py` L444: `""<font name="JLB" size="9">{n(c['final']['close'])}</font>  <font size="6.2" color="#5F6368">{e(c['final']['label'])} · {e(c['rank_label'])}</font>""`
- `backend/rank_pdf.py` L444: `</font>  <font size="6.2" color="#5F6368">`
- `backend/rank_pdf.py` L444: `<font name="JLB" size="9">`
- `backend/rank_pdf.py` L446: `<br/><font name="JLB" color="#1E7B34" size="6.4">sabse aasaan</font>`
- `backend/rank_pdf.py` L449: `Round-wise closing`
- `backend/rank_pdf.py` L450: `""<font color="#5F6368">{e(c['rounds'][r]['label'])}</font>  <b>{n(c['rounds'][r]['close'])}</b>""`
- `backend/rank_pdf.py` L450: `<font color="#5F6368">`
- `backend/rank_pdf.py` L451: ` <font size="5.8" color="#5F6368">CRL</font>`
- `backend/rank_pdf.py` L453: `  <font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L453: `""{n(c['prev']['close'])}  <font size="6" color="#5F6368">{e(c['prev']['label'])}</font>""`
- `backend/rank_pdf.py` L454: `""<b>{c['seats']}</b>  <font size="6" color="#5F6368">{e(c.get('seats_label') or '')}</font>""`
- `backend/rank_pdf.py` L454: `</b>  <font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L455: `website par *`
- `backend/rank_pdf.py` L473: `Meri colleges · Compare + saved list`
- `backend/rank_pdf.py` L473: `Saved colleges ki puri details: round-wise closing, final, pichhla saal, seats, fee aur aapka chance.`
- `backend/rank_pdf.py` L474: `{EXAM[x]} {sum((1 for c in cols if c['exam'] == x))}`
- `backend/rank_pdf.py` L475: ` saved colleges`
- `backend/rank_pdf.py` L475: `Side by side: `
- `backend/rank_pdf.py` L475: `Side by side: {len(pick)} chune hue`
- `backend/rank_pdf.py` L475: `{len(cols)} saved colleges`
- `backend/rank_pdf.py` L481: `Ye seat 2026 ke data mein nahi mili. App mein isko dobara save karo.`
- `backend/rank_pdf.py` L483: `""<b>{e(c['title'])}</b> <font size="6" color="#5F6368">{e(c['place'])}</font><br/>{e(c['sub'])}<br/><font size="6.1" color="#5F6368">{e(c['path'])} · {e(c['rank_label'])}</font>""`
- `backend/rank_pdf.py` L483: `</b> <font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L483: `<br/><font size="6.1" color="#5F6368">`
- `backend/rank_pdf.py` L485: `""<b>{n(c['final']['close'])}</b> <font size="6" color="#5F6368">{e(c['final']['label'])}</font>""`
- `backend/rank_pdf.py` L485: `</b> <font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L486: `""<br/><font size="6" color="#5F6368">{e(c['prev']['label'])}: {n(c['prev']['close'])}</font>""`
- `backend/rank_pdf.py` L486: `<br/><font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L487: `<b>{c['seats']}</b> seats`
- `backend/rank_pdf.py` L489: `College · Branch · Seat`
- `backend/rank_pdf.py` L489: `Final · pichhla`
- `backend/rank_pdf.py` L489: `Round-wise closing`
- `backend/rank_pdf.py` L491: `Saved colleges (`
- `backend/rank_pdf.py` L491: `Saved colleges ({len(cols)})`
- `backend/rank_pdf.py` L493: `Closing rank: chhota number = mushkil seat. BITSAT mein ulta: zyada cutoff score = mushkil.`
- `backend/rank_pdf.py` L494: `JEE seats = JoSAA 2026 seat matrix (us branch ki saari quota-category seats). COMEDK seats = sirf GM. CRL = CSAB round, CRL par band.`
- `backend/rank_pdf.py` L495: `Aapka chance = jab save kiya tab ke score se.`
- `backend/rank_pdf.py` L496: `Meri colleges`
- `backend/rank_pdf.py` L513: `""<b>{e(r['branch'])}</b><br/><font size="6.1" color="#5F6368">{e(r['path'])}</font>""`
- `backend/rank_pdf.py` L513: `</b><br/><font size="6.1" color="#5F6368">`
- `backend/rank_pdf.py` L515: `""<b>{e(r['college'])}</b> <font size="6" color="#5F6368">{e(r.get('kind') or '')}</font><br/>{e(r['branch'])}<br/><font size="6.1" color="#5F6368">{e(r['place'])}</font>""`
- `backend/rank_pdf.py` L515: `</b> <font size="6" color="#5F6368">`
- `backend/rank_pdf.py` L515: `<br/><font size="6.1" color="#5F6368">`
- `backend/rank_pdf.py` L520: `''<br/><font size="6" color="{tcol}">{arrow} {e(r['trend']['label'])}</font>''`
- `backend/rank_pdf.py` L520: `<br/><font size="6" color="`
- `backend/rank_pdf.py` L528: `College · Branch`
- `backend/rank_pdf.py` L536: `Cut off · {EXAM[data['exam']]} 2026 · {e(data['title'])}`
- `backend/rank_pdf.py` L537: ` — har round ka 2026 `
- `backend/rank_pdf.py` L537: `, aur aapka chance`
- `backend/rank_pdf.py` L537: `{e(data['sub'])} — har round ka 2026 {unit}`
- `backend/rank_pdf.py` L540: `""<font name="JLB" color="#1E7B34">Safe {you['counts']['safe']}</font>   ·   <font name="JLB" color="#1F5FAD">Likely {you['counts']['likely']}</font>   ·   <font name="JLB" color="#B8461B">Borderline {you['counts']['borderline']}</font>""`
- `backend/rank_pdf.py` L540: `</font>   ·   <font name="JLB" color="#1F5FAD">Likely `
- `backend/rank_pdf.py` L540: `</font>   ·   <font name="JLB" color="#B8461B">Borderline `
- `backend/rank_pdf.py` L540: `<font name="JLB" color="#1E7B34">Safe `
- `backend/rank_pdf.py` L544: `{data['eligible']} / {data['total']} eligible`
- `backend/rank_pdf.py` L547: `Eligible college-branch`
- `backend/rank_pdf.py` L547: `Saare options`
- `backend/rank_pdf.py` L547: `Top 100 college-branch`
- `backend/rank_pdf.py` L548: `{heading} ({len(data['rows'])})`
- `backend/rank_pdf.py` L549: `Is score par yahan 2026 mein koi option eligible nahi tha.`
- `backend/rank_pdf.py` L551: `Bas thoda sa door`
- `backend/rank_pdf.py` L552: `Official: {data['official']}`
- `backend/rank_pdf.py` L554: `Cut off · {EXAM[data['exam']]}`
- `backend/rank_predictor.py` L20: `2025 R{_T25['round']}`
- `backend/rank_predictor.py` L27: `Andaman & Nicobar Islands`
- `backend/rank_predictor.py` L27: `Andhra Pradesh`
- `backend/rank_predictor.py` L27: `Arunachal Pradesh`
- `backend/rank_predictor.py` L28: `Dadra & Nagar Haveli and Daman & Diu`
- `backend/rank_predictor.py` L28: `Himachal Pradesh`
- `backend/rank_predictor.py` L28: `Jammu & Kashmir`
- `backend/rank_predictor.py` L29: `Madhya Pradesh`
- `backend/rank_predictor.py` L31: `Uttar Pradesh`
- `backend/rank_predictor.py` L33: `AI & Data Science`
- `backend/rank_predictor.py` L33: `Computer Science`
- `backend/rank_predictor.py` L33: `Electronics & Communication`
- `backend/rank_predictor.py` L33: `Information Technology`
- `backend/rank_predictor.py` L33: `Mathematics & Computing`
- `backend/rank_predictor.py` L34: `Metallurgy & Materials`
- `backend/rank_predictor.py` L34: `Production & Industrial`
- `backend/rank_predictor.py` L35: `Engineering Physics`
- `backend/rank_predictor.py` L35: `Robotics & Mechatronics`
- `backend/rank_predictor.py` L36: `Science & integrated courses`
- `backend/rank_predictor.py` L41: `Outside Delhi`
- `backend/rank_predictor.py` L45: `2026 ke data par estimate. Asli cutoff har saal badalta hai.`
- `backend/rank_predictor.py` L46: `JAC Delhi ki Upgradation aur Spot round ki closing rank JAC ne publish nahi ki, isliye wo khaane khaali hain.`
- `backend/rank_predictor.py` L47: `IIIT-Delhi Round 1 ki PDF ka format alag hai; uski Round 1 rank abhi shaamil nahi.`
- `backend/rank_predictor.py` L197: `unknown state`
- `backend/rank_predictor.py` L232: `Marks, percentile ya rank mein se koi ek daalo.`
- `backend/rank_predictor.py` L264: `{cat}-PwD rank`
- `backend/rank_predictor.py` L282: `Jammu & Kashmir`
- `backend/rank_predictor.py` L363: `Rank {fmt(f.rank)}`
- `backend/rank_predictor.py` L363: `{f.marks} marks`
- `backend/rank_predictor.py` L363: `{f.percentile:g} percentile`
- `backend/rank_predictor.py` L371: `{st.cat} rank`
- `backend/rank_predictor.py` L374: `{st.cat}-PwD rank`
- `backend/rank_predictor.py` L379: `, Easy paper hota to lagbhag `
- `backend/rank_predictor.py` L379: `Tough paper hota to rank lagbhag `
- `backend/rank_predictor.py` L379: `Tough paper hota to rank lagbhag {fmt(tough)}, Easy paper hota to lagbhag {fmt(easy)}.`
- `backend/rank_predictor.py` L383: `Aapke marks ke hisaab se paper `
- `backend/rank_predictor.py` L383: `Aapke marks ke hisaab se paper {paper.capitalize()} jaisa tha.`
- `backend/rank_predictor.py` L385: ` aapas mein mel nahi kha rahe, ek baar check kar lo.`
- `backend/rank_predictor.py` L385: `Marks aur {st.source} aapas mein mel nahi kha rahe, ek baar check kar lo.`
- `backend/rank_predictor.py` L387: `Rank aur percentile aapas mein mel nahi kha rahe, ek baar check kar lo.`
- `backend/rank_predictor.py` L389: `Delhi region cutoff ke liye 11th-12th Delhi ke school se hona zaroori hai.`
- `backend/rank_predictor.py` L400: ` aur upar chahiye`
- `backend/rank_predictor.py` L400: `rank lagbhag `
- `backend/rank_predictor.py` L400: `rank lagbhag {fmt(max(1, round(st.mid - crl_needed)))} aur upar chahiye`
- `backend/rank_predictor.py` L404: `lagbhag +{max(1, gap)} marks aur`
- `backend/rank_predictor.py` L405: ` percentile aur`
- `backend/rank_predictor.py` L405: `lagbhag +{max(0.01, p_need - st.pct):.2f} percentile aur`
- `backend/rank_predictor.py` L462: `Jammu & Kashmir`
- `backend/rank_predictor.py` L469: `Female-only seat sirf girls ke liye hai`
- `backend/rank_predictor.py` L471: ` ke students ke liye hai`
- `backend/rank_predictor.py` L471: `Home state quota sirf `
- `backend/rank_predictor.py` L471: `Home state quota sirf {inst['state']} ke students ke liye hai`
- `backend/rank_predictor.py` L473: ` hai, isliye Other state seat nahi milegi`
- `backend/rank_predictor.py` L473: `Aapka home state `
- `backend/rank_predictor.py` L473: `Aapka home state {inst['state']} hai, isliye Other state seat nahi milegi`
- `backend/rank_predictor.py` L475: `Delhi region seat sirf Delhi se 12th pass students ke liye hai`
- `backend/rank_predictor.py` L477: `Delhi ke students Delhi region seat lete hain, Outside Delhi nahi`
- `backend/rank_predictor.py` L479: ` ke students ke liye hai`
- `backend/rank_predictor.py` L479: `{QUOTA_LABEL[quota]} sirf {SPECIAL_STATE[quota]} ke students ke liye hai`
- `backend/rank_predictor.py` L485: `College nahi mila.`
- `backend/rank_predictor.py` L527: `Ye raasta aapke liye nahi: `
- `backend/rank_predictor.py` L527: `Ye raasta aapke liye nahi: {block}.`
- `backend/rank_predictor.py` L531: `Is raaste se aapki rank in branches ke kisi round mein andar nahi aayi.`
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
- `backend/rank_predictor.py` L591: `Rank predictor`
- `backend/rank_tools.py` L19: `JoSAA college-wise fee publish nahi karta; JEE colleges ki fee college ki website par dekho.`
- `backend/rank_tools.py` L33: `Rank NTA JEE Main 2026 ke 15.38 lakh candidates ke percentile data se; same percentile par rank ki chhoti si range banti hai.`
- `backend/rank_tools.py` L34: `Category aur PwD rank estimate hain; NTA inki table nahi deta.`
- `backend/rank_tools.py` L35: `Marks = is percentile ke liye us type ki shift mein lagbhag kitne marks lage.`
- `backend/rank_tools.py` L56: `{s.cat}-PwD rank`
- `backend/rank_tools.py` L71: `unknown state`
- `backend/rank_tools.py` L81: `College nahi mila.`
- `backend/rank_tools.py` L115: `Target = 2026 mein us round ki closing rank tak pahunchne ke liye lagbhag kitne marks (paper type ke hisaab se).`
- `backend/rank_tools.py` L116: `Sabse aasaan seat raasta liya gaya hai jo aapke category, state aur gender par khulta hai.`
- `backend/rank_tools.py` L117: `Cutoff har saal badalta hai; 10-15 marks extra ka target rakho.`
- `backend/rank_tools.py` L131: `College nahi mila.`
- `backend/rank_tools.py` L146: `Target = 2026 mein us round ki GM closing rank tak pahunchne ke liye lagbhag kitne marks (3 public analyses ki range).`
- `backend/rank_tools.py` L147: `COMEDK marks-rank table publish nahi karta; 5-10 marks extra ka target rakho.`
- `backend/rank_tools.py` L154: `BITSAT mein cutoff hi target hai: 2026 final cutoff, sab categories ke liye ek.`
- `backend/rank_tools.py` L155: `Safe = cutoff + 10, kyunki cutoff har saal 10-20 marks upar-neeche hota hai.`
- `backend/rank_tools.py` L163: `BITS {campus}`
- `backend/rank_tools.py` L200: `{inst['city']}, {inst['state']}`
- `backend/rank_tools.py` L201: ` ({p['degree']})`
- `backend/rank_tools.py` L207: `JoSAA seats (sab quota)`
- `backend/rank_tools.py` L216: `GM · All India`
- `backend/rank_tools.py` L225: `Sab categories, ek cutoff`
- `backend/rank_tools.py` L225: `score / {rank_bitsat.MAX}`
- `backend/rank_tools.py` L228: `BITS program-wise fee aur seats bits-pilani.ac.in par.`
- `backend/rank_tools.py` L233: `Closing rank: chhota number = mushkil seat. BITSAT mein ulta: zyada cutoff score = mushkil.`
- `backend/rank_tools.py` L234: `JEE seats = JoSAA 2026 seat matrix (us branch ki saari quota-category seats). COMEDK seats = sirf GM.`
- `backend/rank_tools.py` L247: `Computer Science`
- `backend/rank_tools.py` L259: ` ({r['degree']})`
- `backend/rank_tools.py` L261: `{c['city']}, {c['state']}`
- `backend/rank_tools.py` L262: `JoSAA seats (sab quota)`
- `backend/rank_tools.py` L276: `score / {rank_bitsat.MAX}`
- `backend/rank_tools.py` L279: `BITS program-wise fee aur seats bits-pilani.ac.in par.`
- `backend/rank_tools.py` L290: `Marks = normal paper par 2026 ki final closing tak pahunchne ke liye lagbhag kitne marks. JEE: aapki category, state aur gender ka sabse aasaan seat raasta.`
- `backend/rank_tools.py` L291: `Sabse aasaan branch = jisme sabse kam marks chahiye; sabse mushkil = sabse zyada.`
- `backend/rank_tools.py` L292: `Cutoff har saal badalta hai; 10-15 marks extra ka target rakho.`
- `backend/rooms.py` L39: `Logical Reasoning`
- `backend/rooms.py` L75: `Gang not found.`
- `backend/rooms.py` L79: `That gang has nobody to battle yet.`
- `backend/rooms.py` L155: `This challenge isn’t for you, or it no longer exists.`
- `backend/rooms.py` L176: `Only invited players can accept.`
- `backend/rooms.py` L189: `This challenge is no longer open.`
- `backend/rooms.py` L206: `Match not found.`
- `backend/rooms.py` L223: `Rematches are for friends. Add this player with their Friend Code first.`
- `backend/rooms.py` L232: `Gang not found.`
- `backend/rooms.py` L238: `You can’t challenge yourself.`
- `backend/rooms.py` L240: `You can’t challenge this player.`
- `backend/rooms.py` L243: `Add this player with their Friend Code first.`
- `backend/rooms.py` L246: `There’s nobody to challenge here yet.`
- `backend/rooms.py` L287: `Only the player who sent the challenge can start it.`
- `backend/rooms.py` L289: `Wait for at least one rival to join.`
- `backend/rooms.py` L291: `Wait for at least one friend to join.`
- `backend/rooms.py` L339: `<div class="code" data-testid="rf-link-code">`
- `backend/rooms.py` L339: `<div class="code" data-testid="rf-link-code">{html.escape(code)}</div>`
- `backend/rooms.py` L340: `">Play in your browser</a>`
- `backend/rooms.py` L340: `<a class="s" data-testid="rf-link-browser" href="`
- `backend/rooms.py` L340: `<a class="s" data-testid="rf-link-browser" href="{html.escape(web)}">Play in your browser</a>`
- `backend/rooms.py` L341: ` · JEELIVE.AI</title><meta property="og:site_name" content="JEELIVE.AI"><meta property="og:title" content="`
- `backend/rooms.py` L341: `"> ⏎ <style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 50% 0,#8C1227,#3D0610);color:#fff;font-family:system-ui,sans-serif} ⏎ main{max-width:380px;padding:32px 24px;`
- `backend/rooms.py` L341: `"><meta property="og:description" content="`
- `backend/rooms.py` L341: `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"> ⏎ <title>`
- `backend/rooms.py` L341: `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{t} · JEELIVE.AI</title><meta property="og:site_name" content="JEELIVE.AI"><meta property="og:title" cont`
- `backend/rooms.py` L341: `</p> ⏎ <a class="p" data-testid="rf-link-open" href="`
- `backend/rooms.py` L341: `<a class="s" data-testid="rf-link-download" href="https://jeelive.ai">Get the app</a> ⏎ `
- `backend/rooms.py` L341: `<p style="font-size:12px">`
- `backend/rooms.py` L357: `Gang not found.`
- `backend/rooms.py` L358: ` on Rapid Fire`
- `backend/rooms.py` L358: ` players are already in. Take your place and battle other gangs together.`
- `backend/rooms.py` L358: `Join {g['name']} on Rapid Fire`
- `backend/rooms.py` L358: `{len(g['members'])} players are already in. Take your place and battle other gangs together.`
- `backend/rooms.py` L359: `Join the gang`
- `backend/rooms.py` L359: `Rival gangs can battle you with this gang code.`
- `backend/rooms.py` L378: `Challenge not found.`
- `backend/rooms.py` L384: ` seconds each`
- `backend/rooms.py` L384: `{c.get('cards_n') or 30} cards · {CARD_SECONDS} seconds each`
- `backend/rooms.py` L388: ` wants you in a Rapid Fire match · `
- `backend/rooms.py` L388: `{name} wants you in a Rapid Fire match · {label_for(c)}`
- `backend/rooms.py` L389: ` seats open. Take a seat before the timer ends and you two become friends.`
- `backend/rooms.py` L389: `{size} · {seats} of {SEATS - 1} seats open. Take a seat before the timer ends and you two become friends.`
- `backend/rooms.py` L390: `No app? Play in your browser with the same JEELIVE.AI account.`
- `backend/rooms.py` L390: `Open in the app`
- `backend/rooms.py` L391: `This match has started`
- `backend/rooms.py` L391: `This match link has closed`
- `backend/rooms.py` L392: ` for a new link, or play a Quick Match in Rapid Fire.`
- `backend/rooms.py` L392: `Ask {name} for a new link, or play a Quick Match in Rapid Fire.`
- `backend/rooms.py` L392: `Open Rapid Fire`
- `backend/rooms.py` L393: ` challenged you · `
- `backend/rooms.py` L393: `This challenge has closed`
- `backend/rooms.py` L393: `{name} challenged you · {label_for(c)}`
- `backend/rooms.py` L394: `. Take your seat in the Match Room before the timer runs out.`
- `backend/rooms.py` L394: `Ask your friend to send a new one from Rapid Fire.`
- `backend/rooms.py` L394: `{size}. Take your seat in the Match Room before the timer runs out.`
- `backend/rooms.py` L395: `Already in the app? The invitation is waiting on your Rapid Fire screen.`
- `backend/rooms.py` L395: `Open the Match Room`
- `backend/shared_cache.py` L28: `jl:v1:{('own' if workspace.own() else 'live')}:{os.environ.get('DB_NAME', '')}:`
- `backend/shared_cache.py` L72: `No connection available`
