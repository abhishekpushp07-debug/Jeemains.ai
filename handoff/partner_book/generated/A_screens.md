Every file of the three features' screens: 135 files, 2406 texts. Each text is copied by the TypeScript compiler from the code itself (`ts_strings.js`), so it is word for word, with its line. `${…}` is a value filled in on screen (a name, a number); ⏎ is a line break. A label after the line number says where the text goes (for example `accessibilityLabel`: read aloud by a screen reader, not printed). The quoted notes under each file name are the file's own notes, as JEELIVE's developers wrote them.

## The texts that name JEELIVE (the new app puts its own name here)

41 texts. Everything else on these screens stays word for word.

- `app/(tabs)/rank.tsx` L210: `JEELIVE.AI · Rank`
- `app/rapid/cup/[cid].tsx` L140: `🏆 Watch my Rapid Fire Knockout Cup live on JEELIVE.AI!\n${cup.size} players · ${cup.label}\nWatch code: ${cup.code}\nApp → Rapid Fire → Knockout Cup → Watch with a code.`
- `app/rapid/cup/[cid].tsx` L141: `🏆 Join my Rapid Fire Knockout Cup on JEELIVE.AI!\n${cup.size} players · ${cup.label} · ${cup.cards} cards a match\nOpen the app → Rapid Fire → Knockout Cup and press Join before the timer runs out.`
- `app/rapid/gang/[gid].tsx` L100: `Join ${g.name} on JEELIVE.AI Rapid Fire and battle other gangs with us!\n${RF_BASE}/g/${g.id}/${g.invite_code}`
- `src/arenaMode.ts` L29: `Rapid Fire · JEELIVE.AI`
- `src/rank/MetalCard.tsx` L30: `JEELIVE.AI`
- `src/rank/PdfButton.tsx` L13: `📄 Meri college list, JEELIVE.AI (2026 ke official data par). Apni list free mein banao: ${link}`
- `src/rank/pdf.ts` L12: `JEELIVE-Rank-Card.png`
- `src/rank/pdf.ts` L31: `JEELIVE-Rank.pdf`
- `src/rank/share.ts` L28: `JEELIVE-Rank-Card.png`
- `src/rank/share.ts` L28: `🎯 Mera JEELIVE.AI Rank Card · JEE Main 2026`
- `src/rank/share.ts` L36: `JEELIVE-BITSAT-Card.png`
- `src/rank/share.ts` L36: `🎯 Mera JEELIVE.AI Rank Card · BITSAT 2026`
- `src/rank/share.ts` L48: `JEELIVE-COMEDK-Card.png`
- `src/rank/share.ts` L48: `🎯 Mera JEELIVE.AI Rank Card · COMEDK 2026`
- `src/rank/share.ts` L53: `JEELIVE-Rank-World.png`
- `src/rank/share.ts` L53: `🎯 Mera JEELIVE.AI Rank World · COMEDK 2026`
- `src/rank/share.ts` L56: `JEELIVE-Rank-World.png`
- `src/rank/share.ts` L56: `🎯 Mera JEELIVE.AI Rank World · JEE Main 2026`
- `src/rank/share.ts` L69: `JEELIVE-Shortlist.png`
- `src/rank/share.ts` L69: `⭐ Meri college shortlist (JEELIVE.AI)`
- `src/rank/share.ts` L74: `JEELIVE-Rank-World.png`
- `src/rank/share.ts` L74: `🎯 Mera JEELIVE.AI Rank World · ${name} 2026`
- `src/rapid/CrownShare.tsx` L26: `JEELIVE.AI · RAPID FIRE`
- `src/rapid/CrownShare.tsx` L51: `👑 I'm a ${s.crown.won}× Knockout Cup champion on JEELIVE.AI Rapid Fire!\nLatest title: ${s.label}. Think you’re faster? Beat me!`
- `src/rapid/CrownShare.tsx` L52: `👑 I just won my ${s.no === 1 ? "first" : ordinal(s.no)} ${s.night ? "Cup Night" : "Knockout Cup"} on JEELIVE.AI Rapid Fire!\n${s.size} players · ${s.label}. Think you’re faster? Beat me!`
- `src/rapid/CrownShare.tsx` L53: ``${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai``
- `src/rapid/CrownShare.tsx` L56: `JEELIVE-Crown.png`
- `src/rapid/DailyShare.tsx` L27: `JEELIVE.AI · ALL INDIA RAPID FIRE`
- `src/rapid/DailyShare.tsx` L53: ``🔥 ${result.rank ? `I'm #${grouped(result.rank)} in India` : "I finished"} in today's JEELIVE.AI All India Rapid Fire!\n``
- `src/rapid/DailyShare.tsx` L55: ``Same ${result.total} PCM cards for every JEE student. Can you beat me?${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai``
- `src/rapid/DailyShare.tsx` L58: `JEELIVE-All-India.png`
- `src/rapid/GetTheApp.tsx` L23: `JEELIVE.AI app abhi sirf Android par hai.`
- `src/rapid/GetTheApp.tsx` L46: `The full Rapid Fire lives in the JEELIVE.AI app. Free.`
- `src/rapid/GetTheApp.tsx` L66: `YOU PLAYED ON JEELIVE.AI`
- `src/rapid/GetTheApp.tsx` L71: `BACK TO JEELIVE.AI`
- `src/rapid/social.ts` L31: `⚔️ Rapid Fire match on JEELIVE.AI! ${label} · ${room.cards || 30} cards · 20 s each.\nTap to take a seat (app or browser). Join and we become friends:\n${roomLink(room.id)}`
- `src/rapid/social.ts` L32: `${room.revenge ? "🔥 Badla time! Rematch me" : "⚔️ Join my Rapid Fire match"} on JEELIVE.AI! ${label} · ${room.cards || 30} cards · 20 s each.\nTake your seat before the timer runs out: ${roomLink(room.id)}`
- `src/rapid/social.ts` L40: `Add me on JEELIVE.AI Rapid Fire and let’s see who is faster!\nMy Friend Code: ${prettyCode(code)}\nIn the app: Rapid Fire → Gang → Enter a friend’s code.`
- `src/stories/slides.ts` L50: `JEELIVE`
- `src/stories/slides.ts` L71: `JEELIVE SE`

## The Rapid Fire tab and its routes

### `app/(tabs)/rank.tsx`

288 lines · 21 texts on screen

> JEELIVE.AI Rank: one text-only screen on pure black. The tool tiles are coloured metal cards; everything below stays quiet black. All cut-off data stays on our server.

- L48: `Rank ${fmt(b.rank)}`
- L48: `${b.marks} marks`
- L48: `${b.percentile} percentile`
- L49: `Female`
- L49: `PwD`
- L125: `tabPress`
- L210: `JEELIVE.AI · Rank`
- L211: `Rank & college world`
- L212: `JoSAA · CSAB · JAC Delhi · BITSAT · COMEDK · JEE Advanced · WBJEE, 2026 cutoffs`
- L227 · label: `JEE Main`
- L227 · label: `BITSAT`
- L227 · label: `COMEDK`
- L237 · label: `My marks`
- L237 · label: `Percentile chart`
- L249 · label: `Top 50 ki PDF`
- L255: `2026 ke data par estimate. Asli cutoff har saal badalta hai.`
- L256: `Data: NTA JEE Main 2026, JoSAA 2026 Round 1–5, CSAB Special 2026 Round 1–2, JAC Delhi 2026 Round 1–4. Trend: JoSAA 2025 final round.`
- L263 · accessibilityLabel: `All India series`
- L266 · accessibilityLabel: `My results`
- L271 · title: `Branch`
- L271 · allLabel: `All branches`

### `app/(tabs)/rapid.tsx`

76 lines · 1 texts on screen

> The Crimson Arena: Rapid Fire's own world with its own bottom bar. The app's bar hides while this tab is open.

> Every time a student comes into Rapid Fire (from Home or any other part of the app, not back from a match), today's
> All India round is offered first until it is played. ENTER opens the cards; EXIT stays on the Rapid Fire home.

- L50 · prefetch(): `u.${uid}.rfboard.JEE`

### `app/rapid/challenge.tsx`

98 lines · 23 texts on screen

- L25 · useCached(): `rf.catalog.JEE.portrait`
- L42: `your gang`
- L42: `${picked.length} friend${picked.length > 1 ? "s" : ""}`
- L44 · title: `Play Friends`
- L44 · sub: `A WhatsApp link, one gang, or up to 4 friends`
- L47: `CHALLENGE GANG`
- L47: `CHALLENGE ${picked.length} FRIENDS`
- L47: `SEND CHALLENGE`
- L48: `${scopeSubjects(picks)} · ${count} cards · tap to change`
- L48: `Tap to pick subjects`
- L54: `Share a match link`
- L55: `Anyone with the link takes a seat, in the app or a browser. Whoever joins becomes your friend.`
- L58 · label: `SHARE MATCH LINK`
- L59: `Up to 4 players · ${invites} invited too`
- L59: `Up to 4 players join you`
- L62 · title: `Your gangs`
- L65 · accessibilityLabel: `${g.name}, ${g.members} members`
- L70: `Add members first`
- L70: `${g.members} members · ${g.online} online`
- L76 · title: ``Friends${picked.length ? ` (${picked.length}/${MAX_FRIENDS})` : ""}``
- L78 · sub: `Level ${f.level} · ${seenText(f)}`
- L80: `No friends yet? Share a match link above. Everyone who joins from it becomes your friend.`
- L81 · label: `Find friends`

### `app/rapid/cup/[cid].tsx`

275 lines · 71 texts on screen

- L23: `Final`
- L23: `Semi-finals`
- L23: `Quarter-finals`
- L23: `Round of 16`
- L23: `Round of ${n * 2}`
- L32: `You`
- L32: `BYE`
- L32: `TBD`
- L40: `LIVE`
- L40: `Starts in ${m.starts_in}s`
- L40: `Starting…`
- L41 · accessibilityLabel: `Watch this match live`
- L41: `Watch`
- L42: `YOUR MATCH`
- L73: `CHAMPION`
- L77: `Who will it be?`
- L140 · sendWhatsApp(): `🏆 Watch my Rapid Fire Knockout Cup live on JEELIVE.AI!\n${cup.size} players · ${cup.label}\nWatch code: ${cup.code}\nApp → Rapid Fire → Knockout Cup → Watch with a code.`
- L141 · sendWhatsApp(): `🏆 Join my Rapid Fire Knockout Cup on JEELIVE.AI!\n${cup.size} players · ${cup.label} · ${cup.cards} cards a match\nOpen the app → Rapid Fire → Knockout Cup and press Join before the timer runs out.`
- L147 · label: `Back`
- L150: `Not enough players`
- L150: `Cup closed`
- L151: `Nobody joined in time. Try an Open Cup: rivals are always ready.`
- L151: `The host closed this cup.`
- L152 · label: `New cup`
- L159: `YOU WON THE CUP!`
- L160: `+${cup.prize} coins for you`
- L160: `Knocked out this time. Next cup is yours!`
- L160: `What a cup! Thanks for watching.`
- L162: `+ DIAMONDS`
- L167: `SEATS`
- L168 · width: `${(cup.players.length / cup.size) * 100}%`
- L170: `Starts when all seats fill or the timer ends. Practice rivals take the empty seats.`
- L170: `Starts when the host presses START, all seats fill, or the timer ends. Empty seats become byes.`
- L174: `Round`
- L174: `· LIVE`
- L175: `Your match is ready!`
- L175: `You’re through. Next round soon…`
- L175: `You’re out. Keep watching!`
- L175: `Follow every match live`
- L180 · label: `PLAY YOUR MATCH`
- L180 · sub: `${cup.cards} cards · winner goes through`
- L186: `Open`
- L189 · title: `Bracket`
- L189 · action: `Swipe ›`
- L195: `WATCH CODE`
- L197: `watching with the code`
- L197: ` · you’re watching`
- L199 · accessibilityLabel: `Copy watch code`
- L200 · accessibilityLabel: `Share the watch code on WhatsApp`
- L203 · title: `Invited (${cup.invited_players.length})`
- L204 · sub: `Level ${p.level}`
- L205: `IN ✓`
- L205: `Invited`
- L206 · label: `Remind on WhatsApp`
- L215 · label: `Close`
- L217: `Cup Night #${cup.night_no}`
- L217: `${cup.size}-Player Cup`
- L217: `Knockout Cup`
- L218: `Friends`
- L224 · label: `JOIN THE CUP`
- L224 · sub: `${cup.players.length}/${cup.size} in`
- L225 · label: `START`
- L225: `${cup.players.length} players · empty seats become byes`
- L225: `Waiting for 1 friend to join`
- L226: `Cancel cup`
- L226: `Leave`
- L229 · label: `NEW CUP`
- L229 · sub: `Win every round. Lift the cup.`
- L232: `Cancel this cup?`
- L233: `Everyone you invited loses their seat. You can open a new cup any time.`
- L234 · label: `Keep the cup`

### `app/rapid/cup/index.tsx`

180 lines · 56 texts on screen

- L23 · 4: `Semis → Final`
- L23 · 8: `Quarters → Semis → Final`
- L23 · 16: `Round of 16 → Final`
- L40 · useCached(): `rf.catalog.JEE.portrait`
- L63 · title: `Knockout Cup`
- L63 · sub: `Win every round. Lift the cup.`
- L66: `FIND A CUP`
- L66: `CREATE CUP`
- L66 · sub: `${size} players · ${label}`
- L70: `KNOCKOUT CUP`
- L71: `cards a match · every round starts together · lose once and you’re out`
- L73: `Win 30 coins`
- L73: `+40 per real rival`
- L74: `Diamonds for`
- L74: `the top two`
- L75: `Cup Champion`
- L75: `trophy`
- L79 · accessibilityLabel: `Your cup is on. Open it`
- L80: `Your cup is on!`
- L80: `Tap to open the bracket`
- L88: `invited you`
- L89: `in ·`
- L91 · label: `Join`
- L95 · title: `1 · Who plays?`
- L96: `Open · anyone`
- L96: `Friends · invite`
- L97: `Players from all over join in 40 s. Practice rivals take the empty seats.`
- L97: `Only friends or one gang you pick. You start it when ready; empty seats become byes.`
- L99 · title: `2 · How many players?`
- L103 · accessibilityLabel: `${n} players`
- L105: `PLAYERS`
- L112 · title: `3 · Battleground`
- L113: `${scopeSubjects(picks)} · ${cards} cards · tap to change`
- L113: `Tap to pick subjects`
- L114: `Pick more chapters: a cup match needs ${CUP_CARDS} cards.`
- L114: `Pick your subjects first: tap the ribbon above.`
- L117: `Gang`
- L117: ``Invite friends${picked.length ? ` (${picked.length}/${size - 1})` : ""}``
- L120 · accessibilityLabel: `${g.name}, ${g.members} members`
- L123: `members · whole gang invited`
- L127 · sub: `Level ${f.level} · ${seenText(f)}`
- L128: `Add friends with their Friend Code first, or play an Open Cup.`
- L131 · title: `Watch with a code`
- L133: `Got a cup’s 6-letter watch code? Follow its bracket and every live match. Up to 100 people can watch.`
- L135 · accessibilityLabel: `Cup watch code`
- L135 · placeholder: `CODE`
- L137 · label: `Watch`
- L144 · title: `Your cups`
- L145 · accessibilityLabel: `${c.label} cup`
- L146: `WON`
- L146: `OUT`
- L146: `LIVE`
- L148: `-player cup ·`
- L149: ``Champion: ${c.won ? "You" : c.champion || "—"}${c.prize ? ` · +${c.prize} coins` : ""}``
- L149: `Filling seats…`
- L149: `Rounds in play`

### `app/rapid/cup/night.tsx`

154 lines · 53 texts on screen

- L20: `Doors open`
- L20: `Take your seat any time in the hour before the start.`
- L21: `The draw`
- L21: `On the dot, everybody is drawn into cups of up to 16. Practice rivals fill empty seats.`
- L22: `Lift the crown`
- L22: `Win every round, 15 cards each, and the crown sits next to your name.`
- L30: `Your cup`
- L30: `Cup ${c.no}`
- L30: `players`
- L31: `You won it!`
- L31: `${c.champion.name} won it`
- L32: `${c.round || "Live"} now`
- L32: `Starting`
- L32: `real`
- L34: `Open`
- L34: `Watch`
- L78 · soon: `DOORS OPEN IN`
- L78 · doors: `STARTS IN`
- L78 · drawing: `DRAWING THE CUPS`
- L78 · mine: `LIVE NOW`
- L78 · over: `NEXT CUP NIGHT IN`
- L80 · label: `JOIN CUP NIGHT`
- L80 · sub: `${n.label} · ${n.cards} cards a match · free`
- L81 · label: `Leave Cup Night`
- L82 · label: `GO TO MY CUP`
- L82 · sub: `Your match is waiting`
- L84: `DOORS OPEN AT ${n.doors_label.toUpperCase()}`
- L84: `DRAWING THE CUPS…`
- L84: `NEXT ONE AT ${n.time_label.toUpperCase()}`
- L86 · title: `Cup Night`
- L86: `Every day · ${n.time_label} IST`
- L86: `Every day · 8 pm`
- L96: `Get ready…`
- L96: `The Colosseum is roaring`
- L97: `· up to`
- L97: `per cup · starts`
- L97: `sharp`
- L101: `You’re in! Stay close.`
- L102: `At`
- L102: `your cup is drawn and your first match starts by itself.`
- L105: `You were still in another cup`
- L106: `your other cup was still on, so tonight’s draw went ahead without you. Watch tonight’s cups below, and take a seat again tomorrow.`
- L110 · title: `Who’s in (${n.count})`
- L116: ``${n.count} student${n.count === 1 ? "" : "s"} tonight${n.friends.length ? ` · ${n.friends.length} of your friends` : ""}``
- L116: `Nobody yet. Take the first seat and bring your friends!`
- L116: `Nobody took a seat tonight.`
- L121 · title: `Tonight’s cups (${Math.max(n.cups_total || 0, n.cups.length)})`
- L125 · title: `How Cup Night works`
- L129: `${title} · ${n.doors_label}`
- L129: `${title} · ${n.time_label}`
- L133: `Free to play. Every match is`
- L133: `Rapid Fire cards on`
- L133: `. Leaving a match counts as a loss.`

### `app/rapid/daily-styles.tsx`

43 lines · 5 texts on screen

> The five scenes of the All India Rapid card one below the other, with today's real numbers on each. Only the card in the
> middle of the screen moves and plays its sound (light on older phones). A tap picks the style; it never starts today's one-try round.

- L29 · title: `All India card`
- L29 · sub: `5 styles · tap one to use it`
- L32: `Style`
- L36: `IN USE ✓`
- L36: `USE THIS STYLE`

### `app/rapid/daily.tsx`

201 lines · 24 texts on screen

> All India Rapid: the server deals one card at a time and keeps the clock (the phone never holds the answer key).

- L74 · exam: `JEE`
- L84: ` Your answer is safe — tap Retry.`
- L114 · accessibilityLabel: `Leave All India Rapid`
- L118: `ALL INDIA RAPID`
- L118: ` · ${card.subject} · ${card.chapter}`
- L119: `Round complete`
- L119: `Card ${card.i + 1} of ${total} · ${correct} right`
- L119: `Getting today’s cards…`
- L131: `SAME`
- L131: `PCM CARDS · ALL OF INDIA`
- L133: `20 seconds a card. Pen down. Go!`
- L149 · accessibilityLabel: `${o}${isAns ? ", correct answer" : reveal && picked ? ", your choice, incorrect" : ""}`
- L158: `✓ Correct`
- L158: `⏱ Timed out`
- L158: `↷ Skipped`
- L158: `✗ Incorrect`
- L160: `Checking…`
- L164 · label: `Skip`
- L166: `One try a day · the clock is the server’s · next card comes by itself`
- L171: `Leave the All India round?`
- L172: `The clock keeps running on this card. Finish now to put your score on the board — the cards left count as skipped.`
- L173 · label: `Finish & see my rank`
- L174 · label: `Leave for now`
- L175 · label: `Keep playing`

### `app/rapid/duel.tsx`

351 lines · 41 texts on screen

- L80 · exam: `JEE`
- L103: `${RF_BASE.replace(/^http/, "ws")}/duels/${d.id}/ws`
- L176: ` Tap again to retry.`
- L210: `Physics`
- L220 · label: `Back to the Arena`
- L221: `Setting up your match…`
- L225: `Finding a rival…`
- L227: `A practice rival steps in if nobody is free.`
- L228 · label: `Cancel`
- L234: `Calling your rival…`
- L235 · label: `Start now`
- L242: `Nobody joined this time`
- L243: `A rival is always ready in Quick Match.`
- L244 · label: `Quick Match`
- L250: `Get ready…`
- L252: `Same`
- L252: `cards for everyone ·`
- L252: `s each · +1 per correct`
- L261: `left. Finish your cards to take the win!`
- L269: `RIGHT +1`
- L269: `WRONG`
- L269: `TIME UP`
- L269: `SKIPPED`
- L292 · label: `Skip this card`
- L299: `You’re done!`
- L300: `Waiting for the others to finish…`
- L300: `Waiting for ${shownName(opp)} to finish…`
- L309: `Leave match`
- L309: `Close`
- L311: `KNOCKOUT CUP · `
- L311: `GANG WAR · `
- L311: `BITSAT · `
- L312: `Card ${idx + 1} / ${total}`
- L312: `Match review`
- L312: `Match result`
- L312: `Gang vs Gang`
- L312: `${players.length}-player match`
- L312: `1 v 1 match`
- L322: `Leave the match?`
- L323: `Unanswered cards score 0, you finish last, and this match’s diamonds are lost. The others keep playing.`
- L324 · label: `Keep playing`

### `app/rapid/gang/[gid].tsx`

154 lines · 55 texts on screen

- L39: `Gang War`
- L40: `Your gang against another gang, up to 5 a side, on`
- L40: `. Rivals don’t need to be your friends.`
- L41 · placeholder: `Rival gang name or code (G…)`
- L46: `members ·`
- L46: `W`
- L46: `L`
- L46: `T`
- L48 · label: `Battle`
- L50: `Pick your subjects first: tap Subjects on the Rapid Fire lobby.`
- L51: `No gang found. Ask the rival leader for their gang code.`
- L82: `${name} joined the gang.`
- L82: `Already a member.`
- L85: `Gang`
- L85: `${g.members.length}/${g.max} members · ${g.online} online`
- L86 · label: `CHALLENGE GANG`
- L86: `Add a member first`
- L86: `Up to 5 players per match`
- L91: `Coaching batch · `
- L91: `online now`
- L93: `WINS`
- L93: `LOSSES`
- L93: `TIES`
- L95: `Gang code`
- L95: `· rivals use it to find you`
- L98 · label: `GANG WAR`
- L98 · sub: `vs another gang`
- L99 · label: `Invite link`
- L99: `anyone can join`
- L99: `for friends of members`
- L100 · sendWhatsApp(): `Join ${g.name} on JEELIVE.AI Rapid Fire and battle other gangs with us!\n${RF_BASE}/g/${g.id}/${g.invite_code}`
- L103 · label: `Add friends`
- L104: `Manage`
- L104: `Leave / Report`
- L108 · title: `Members (${g.members.length})`
- L109 · sub: `${m.leader ? "Leader · " : ""}Level ${m.level} · ${m.you ? "You" : seenText(m)}`
- L110 · label: `Remove`
- L113 · title: `Last gang matches`
- L116: `${m.battle.won ? "WON" : m.battle.us === m.battle.them ? "TIE" : "LOST"} ${m.battle.us}–${m.battle.them} vs ${m.battle.rival}`
- L116: ``${m.winner === "Tie" ? "Tie" : `${m.winner} won`} · ${m.players} players``
- L117: `Mixed`
- L119 · label: `View`
- L121: `No gang match yet. Challenge the gang and start the rivalry!`
- L126: `Add your friends`
- L128 · sub: `Level ${f.level} · ${seenText(f)}`
- L129 · label: `Add`
- L130: `All your friends are already here. Add more friends from the Gang tab.`
- L135 · label: `Change name or emblem`
- L136 · label: `Leave gang`
- L137: `Reported ✓`
- L137: `Report this gang`
- L138 · reason: `Reported from the gang screen`
- L139 · label: `Close gang for everyone`
- L140: `If you leave, the longest-standing member becomes the leader.`
- L140: `You can be added again by a friend in this gang.`

### `app/rapid/gang/new.tsx`

76 lines · 18 texts on screen

> Start a gang (name, emblem, friends), or change the name and emblem of one you lead (`gid` given).

- L36: `Edit gang`
- L36: `New gang`
- L36: `Name and emblem`
- L36: `Name it, pick an emblem, bring your friends`
- L38: `SAVE`
- L38: `CREATE GANG`
- L41: `Your gang`
- L43 · accessibilityLabel: `Gang name`
- L43 · placeholder: `Gang name (up to 20 letters)`
- L45: `Gang · friends`
- L45: `Batch · class`
- L46: `Up to 200 classmates. Anyone with the batch link can join.`
- L46: `A circle of friends. The link works for friends of a member.`
- L49 · title: `Emblem`
- L51 · accessibilityLabel: `${id} emblem`
- L57 · title: ``Add friends${picked.length ? ` (${picked.length})` : ""}``
- L60 · sub: `Level ${f.level} · ${seenText(f)}`
- L63: `No friends yet. You can create the gang now and add friends later.`

### `app/rapid/player/[pid].tsx`

175 lines · 44 texts on screen

- L55: `${p.name} is now in ${name}.`
- L55: `${p.name} is already in ${name}.`
- L59: `Your profile`
- L59: `Player`
- L67: `· Level`
- L73 · label: `Avatar & frame`
- L74 · label: `Entry effect`
- L76 · label: `Send my Friend Code`
- L76 · sub: `${prettyCode(p.friend_code)} · ${p.friend_count} friend${p.friend_count === 1 ? "" : "s"} so far`
- L77 · label: `Unblock`
- L79: `Friends ✓`
- L80 · label: `Enter code`
- L81 · label: `Challenge`
- L83 · label: `Add to gang`
- L83: `Friends are made with a Friend Code. Ask`
- L83: `for theirs, enter it, and you can challenge each other.`
- L91 · label: `MATCHES`
- L92 · label: `WINS`
- L93 · label: `WIN %`
- L94 · label: `BEST WIN RUN`
- L95 · label: `ACCURACY`
- L99 · title: `Diamond Vault`
- L102: `Longest Phoenix streak:`
- L105 · label: `Watch entry · ${effectOf(p.entry).label}`
- L107 · title: `Trophies (${p.trophies.length})`
- L111: `No trophies yet.`
- L113 · title: `Last matches`
- L115: `WON`
- L115: `TIE`
- L115: `LOST`
- L117: `${m.players} players`
- L117: `vs ${m.opp_name}`
- L117: ` – ${m.opp_score}`
- L118: `Mixed`
- L121: `No matches yet.`
- L123 · label: `Remove or block`
- L125 · label: `Account & sign out`
- L129: `Add to which gang?`
- L133: `You have no gang yet.`
- L134 · label: `Start a new gang`
- L139 · label: `Remove friend`
- L140 · label: `Block`
- L141: `A blocked player cannot add you, find you, put you in a gang or challenge you.`
- L151: `Knockout Cup`

### `app/rapid/room/[cid].tsx`

216 lines · 70 texts on screen

- L19: `Sent`
- L19: `Seen`
- L19: `Joined ✓`
- L19: `Declined`
- L19: `Left`
- L22: `Challenge declined`
- L22: `Nobody took a seat this time.`
- L23: `Time’s up`
- L23: `Nobody joined within 3 minutes.`
- L24: `Challenge closed`
- L24: `This Match Room is no longer open.`
- L25: `Match already started`
- L25: `This match began before you took a seat. Ask for a new link, or play a Quick Match.`
- L79: `Badla lo! 🔥`
- L79: `1 v 1 Challenge`
- L79: `Link Match`
- L79: `Match Room`
- L80: `${shortSubject(room.subject)} · ${room.chapter || "Mixed chapters"}`
- L89: `Cancel challenge`
- L89: `Leave room`
- L92: ` · ${room.cards} cards`
- L97 · label: `Back to the Arena`
- L98: `Starting the match…`
- L103 · label: `Quick Match`
- L103 · sub: `A rival is always ready`
- L104 · label: `Send again`
- L112: `BADLA LO!`
- L112: `${room.host.name} wants revenge!`
- L113: `You lost the last one. Win this and take it back.`
- L113: `They lost the last match to you. Defend your win!`
- L119: `invited you`
- L120: `Take a seat and you two become friends.`
- L124: `WAITING FOR YOUR FRIEND`
- L124: `${room.joined} / ${seats} JOINED`
- L126: `The match starts the moment they accept.`
- L126: `Starts on START, when all 5 seats fill, or when the timer ends.`
- L132: `Anyone with the link can join`
- L133: `They take an open seat and become your friend.`
- L137: `Copied`
- L137: `Copy link`
- L138 · label: `Share on WhatsApp`
- L145: `You`
- L146: `HOST`
- L146: `READY`
- L150: `Open`
- L153: `Players (${invited.filter((p: any) => p.status === "joined").length + 1})`
- L153: `Invited (${invited.length})`
- L154: `Seats fill up as friends tap your link.`
- L154: `Be the first to take a seat!`
- L155: `Level ${p.level}`
- L161 · label: `Not now`
- L162 · label: `Decline`
- L163: `JOIN MATCH`
- L163: `ACCEPT`
- L165 · label: `START`
- L165: `${room.joined} players ready`
- L165: `Waiting for 1 friend to join`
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

### `app/rapid/session.tsx`

366 lines · 59 texts on screen

- L42: `No cards answered`
- L42: `What a run!`
- L42: `Sprint complete`
- L44: `Internet chala gaya, par aapke answers phone par rakhe hain. Line aate hi apne aap bhej diye jayenge; coins aur XP tab judenge.`
- L46: `BITSAT`
- L46: `Weak chapter revision`
- L46: `Weak Topic Sprint`
- L46: `Solo Sprint`
- L48: `SESSION SCORE`
- L50: `Answered accuracy`
- L50: `answered)`
- L53 · label: `Correct`
- L54 · label: `Incorrect`
- L57 · label: `Skipped`
- L58 · label: `Timed out`
- L62: `Worth revising (from this session)`
- L64: `Based on just these cards — not a diagnosis of your ability.`
- L67: `Hide review`
- L67: `Review ${missed.length} missed card${missed.length > 1 ? "s" : ""}`
- L77: `⏱ Timed out`
- L77: `↷ Skipped`
- L77: `✗ You chose: ${c.options[m.choice]}`
- L78 · text: `✓ Correct: ${c.options[c.answer]}`
- L83 · label: `Repeat missed as a fresh session`
- L84 · label: `Start another session`
- L85 · label: `Done`
- L106: `This practice is archived. Return to JEE Main Rapid Fire.`
- L150 · exam: `JEE`
- L150: `Physics`
- L187: ` Your answers are kept — tap Retry.`
- L264 · rotate: `${x.value / 25}deg`
- L273 · accessibilityLabel: `Exit session`
- L277: `Weak Topic · ${done ? (done.label?.split(" · ")[1] || "your weak subtopics") : card.topic || card.chapter}`
- L277: `${examLabel} · ${card.subject} · ${done ? (done.chapter || "Mixed chapters") : card.chapter}`
- L277: `Rapid Fire`
- L280: `${i + 1} / ${cards.length}`
- L280: `Card ${i + 1} of ${cards.length}`
- L283: `Session complete`
- L283: `Loading cards…`
- L289 · width: `${(100 * i) / cards.length}%`
- L298: `No weak subtopics yet`
- L298: `No missed cards waiting`
- L298: `No reviewed cards here yet`
- L298: `Play a few sprints or matches first. The subtopics you keep missing will build your Weak Topic Sprint.`
- L298: `These cards may already be cleared or retired. Return to the arena for your latest revision list.`
- L298: `Only short formula and concept cards appear in Rapid Fire. Try mixed mode or another chapter.`
- L298 · label: `Back to arena`
- L318 · accessibilityLabel: `${o}${show && isAns ? ", correct answer" : show && picked ? ", your choice, incorrect" : ""}`
- L329: `✓ Correct`
- L329: `✗ Incorrect`
- L337 · label: `Skip`
- L338: `Finish`
- L338: `Next`
- L340: `Tap an option to lock it · swipe right for next · swipe left to skip`
- L345: `Leave this session?`
- L346: `Finish now to save your answers. Unanswered cards are recorded as skipped, not incorrect.`
- L347 · label: `Finish & see summary`
- L348 · label: `Leave without saving`
- L349 · label: `Keep going`

### `app/rapid/squads.tsx`

109 lines · 26 texts on screen

- L20 · 2: `${gemColors.gold}33`
- L20 · 3: `${gemColors.blue}33`
- L20 · 4: `${gemColors.kohinoor}26`
- L24: `Dancing for you ✓`
- L24: `Bought with diamonds`
- L24: `Opened by ${s.wins} cup win${s.wins === 1 ? "" : "s"}`
- L25: `Win ${s.need} more cup${s.need === 1 ? "" : "s"} to open${s.gems ? ", or buy it now" : ""}`
- L35: `LEVEL`
- L42 · label: `Preview`
- L44: `IN USE ✓`
- L45 · label: `USE`
- L69 · title: `Cheer Squads`
- L69 · sub: `More cup wins, a more glamorous squad`
- L72: `YOU HAVE WON`
- L72: `CUP`
- L72: `S`
- L74: `Cup champions and runners-up win diamonds. Cup Night pays the most.`
- L80: `Champion`
- L83: `· UNLOCK EARLY`
- L85: `Skip the`
- L85: `cup win`
- L85: `still needed. They dance for every crown you win from today.`
- L86: `· You have`
- L88: `Uses diamonds won in Knockout Cups and Phoenix streaks. No real money is charged. Cup wins still open every squad for free.`
- L90 · label: `UNLOCK WITH DIAMONDS`
- L91 · label: `Not now`

### `app/rapid/vault.tsx`

52 lines · 7 texts on screen

> Diamond Vault: every diamond won with a Phoenix streak, and the longest streak so far.

- L17 · title: `Diamond Vault`
- L17 · sub: `Won with Phoenix streaks`
- L24: `DIAMONDS`
- L25: `Longest Phoenix streak:`
- L34: `Diamond`
- L35: `correct in a row`
- L41: `Answer in a row inside one match to light the Phoenix. A wrong card, a skip or a time-out restarts the streak, and the same diamond can be won again. Leaving a match loses its diamonds.`

### `app/rapid/watch/[did].tsx`

154 lines · 25 texts on screen

- L27 · width: `${Math.min(1, p.answered / total) * 100}%`
- L36: `Practice rival`
- L36: `Level ${p.level}`
- L40: `Left the match`
- L40: `Finished`
- L40: `${p.answered}/${total} cards`
- L76 · label: `Back`
- L81: `${d.teams[d.winner_team].name} win the war!`
- L81: `The gangs are level`
- L81: `It’s a tie!`
- L81: `${winner?.name || "Winner"} wins!`
- L81: `Starts in ${startsIn}s`
- L81: `LIVE NOW`
- L82: `cards`
- L92: `best`
- L92: `of`
- L92: `count`
- L97: `VS`
- L113: `You are watching. Questions stay hidden so nobody can help from outside.`
- L119 · label: `Stop watching`
- L121: `Cup match`
- L121: `Gang War`
- L121: `Live match`
- L122: `Spectator mode`
- L127 · label: `Back to the bracket`

## Rapid Fire's parts (src/rapid)

### `src/rapid/AllIndiaCard.tsx`

83 lines · 18 texts on screen

> The All India Rapid trophy (original artwork: a golden globe with India lit up, held by two flames).

> The All India Rapid card: one big square on the lobby. The whole card is the button (straight to the questions).
> Five living scenes in one fire world; the story on it (players today, your rank, today's #1, the countdown) is the same in each.

- L25 · title: `All India Rapid`
- L25 · line: `Today’s ${DAILY_CARDS} PCM cards are ready`
- L25 · cta: `PLAY NOW`
- L26: `Done for today`
- L26 · line: `${you.correct}/${total} · ${grouped(d.players)} played today`
- L26 · cta: `SEE ALL INDIA BOARD`
- L27 · title: `Your round is on`
- L27 · line: `Card ${(you.i || 0) + 1} of ${total} · the clock is running`
- L27 · cta: `CONTINUE`
- L28 · title: `Play for #1 in India`
- L28 · line: ``${total} PCM cards · ${d.seconds} s each · ${d.players ? `${grouped(d.players)} played` : "be the first!"}``
- L44: `Today’s #1: ${d.top[0].you ? "You" : d.top[0].name} · ${d.top[0].correct}/${d.total}`
- L45: `Yesterday’s champion: ${d.yesterday[0].you ? "You" : d.yesterday[0].name} · ${d.yesterday[0].correct}/${d.total}`
- L45: `Physics · Chemistry · Maths · same ${d?.total || DAILY_CARDS} for all India`
- L47 · accessibilityLabel: `All India Rapid. ${c.title}. ${c.line}. ${c.cta}`
- L53: `LIVE · ${grouped(d.players)}`
- L53: `LIVE`
- L58: `ALL INDIA RAPID FIRE · TODAY`

### `src/rapid/ArenaBar.tsx`

72 lines · 7 texts on screen

> The arena's own bottom bar: Home, Trophy, Arena (raised Phoenix Diamond), Gang, Store.

- L21 · label: `Home`
- L21 · label: `Trophy`
- L21 · label: `Arena`
- L22 · label: `Gang`
- L22 · label: `Store`
- L32 · rotate: `${Math.max(0, lift.value - 1) * -18}deg`
- L58 · label: `Sign in`

### `src/rapid/ArenaWait.tsx`

55 lines · 5 texts on screen

> The server answers "arena_busy" when it is packed: matches already being played go first, new ones wait a few seconds.

> Waits out a packed arena and tries again by itself (same request id, so a retry can never open two matches).
> `hold(e)` returns true when the error was a packed arena and the wait has started.

- L43: `The arena is packed!`
- L44: `Getting you a seat in`
- L44: `s…`
- L45: `Thousands of students are playing right now. Your match starts by itself, no need to tap.`
- L46 · label: `Back to the Arena`

### `src/rapid/Art.tsx`

120 lines · 10 texts on screen

> Original arena artwork, bundled with the app (made once with tools/make_arena_art.py). Each picture carries its own glow.

> Gentle life for artwork: a slow float, or a breathing pulse. Still when Reduce Motion is on.

- L24 · red: `Red`
- L24 · blue: `Blue`
- L24 · emerald: `Emerald`
- L24 · gold: `Gold`
- L24 · kohinoor: `Kohinoor`
- L62 · rotate: `${-2 + 4 * t.value}deg`
- L64 · rotate: `${t.value * 10}deg`
- L106 · rotate: `${58 * (1 - open.value) + (beat.value - 0.5) * 7}deg`
- L107 · rotate: `${-58 * (1 - open.value) - (beat.value - 0.5) * 7}deg`
- L116: `${testID}-gem`

### `src/rapid/BadlaStrip.tsx`

56 lines · 7 texts on screen

> "Badla pending": friends who beat you in your latest 1 v 1s. One tap picks the battleground and sends the revenge
> challenge. A friend leaves the strip when you win one back, or after 5 losses in a row. Hidden when you owe nobody.

- L26 · title: `Badla pending (${items.length})`
- L29 · accessibilityLabel: `Badla pending against ${f.name}. You lost ${f.streak} in a row. Take your revenge`
- L31: `BADLA PENDING`
- L34: `Lost`
- L34: `in a row`
- L37: `SENDING…`
- L37: `BADLA LO`

### `src/rapid/BattleVictory.tsx`

85 lines · 4 texts on screen

> Battleground Victory (top 100 in India): the riders charge in across the burning ridge, the lead rider holding the

> golden cup high, the student's own battleground raging behind. Drawn on a 360 × 240 stage, scaled to the width.

- L36 · d: `M${c} ${c} L${c + Math.cos(a - 0.1) * c} ${c + Math.sin(a - 0.1) * c} L${c + Math.cos(a + 0.1) * c} ${c + Math.sin(a + 0.1) * c} Z`
- L52 · accessibilityLabel: `Battleground victory. Top 100 in India, rank ${rank}`
- L62 · fill: `url(#bvGlow)`
- L71: `TOP 100 · ALL INDIA`

### `src/rapid/CardClock.tsx`

33 lines · 0 texts on screen

> The countdown ring of one card. It keeps its own seconds, so a tick redraws only the ring and never the whole card
> (a full redraw every second made taps and swipes stutter on slower phones). Mount it with `key` = the card, so a new
> card starts a fresh ring. `startedAt` is the screen's own clock for the card (read at every tick, never copied).
> `onExpire` is called when the time is up; return `false` to be asked again 100 ms later (a retry that must wait).

### `src/rapid/CardCount.tsx`

43 lines · 6 texts on screen

> Rule R2: 30, 50 or 100 cards a round, one shared choice (lobby + battleground sheet).
> With `available`, a pill the picks cannot fill is dimmed and a note says what will really be dealt.

- L15 · accessibilityLabel: `Cards in a round`
- L16: `CARDS`
- L21 · accessibilityLabel: `${n} cards, about ${roundLength(n)}${short ? ", this pick needs more cards" : ""}`
- L24: `need more`
- L29: `${available} cards in this pick · this round will be ${fit}`
- L29: `${available} cards in this pick · add a chapter to play`

### `src/rapid/ChallengeBanner.tsx`

65 lines · 7 texts on screen

> Incoming challenge with Accept / Decline and the time left. `floating` pins it under the status bar (Home and inner arena screens).

- L49: `${c.gang.name} · ${c.from.name}’s gang challenge`
- L49: `${c.from.name} challenged you`
- L50: ` · ${c.chapter}`
- L50: ` · ${c.joined}/${c.seats} joined`
- L50: `left`
- L54 · label: `Decline`
- L55 · label: `ACCEPT`

### `src/rapid/ChampionsWall.tsx`

118 lines · 13 texts on screen

> One champion on the wall: their crown over their face, the cup they won, and the Cheer button.

> Champions Wall in the lobby: the last Cup Night's champions, from the moment they are crowned until the next night's
> doors open. The one with the most crowns gets the golden spotlight. Cheer one and their cheer squad dances in their trophy cabinet.

- L24: `You!`
- L25: `Cup`
- L26 · label: `CHEER`
- L41 · rotate: `${t.value * 360}deg`
- L45 · d: `M${c} ${c} L${c + Math.cos(a - 0.11) * c} ${c + Math.sin(a - 0.11) * c} L${c + Math.cos(a + 0.11) * c} ${c + Math.sin(a + 0.11) * c} Z`
- L63: `★ TOP CHAMPION ★`
- L65: `crown`
- L65: `· Cup`
- L68 · label: `CHEER THE TOP CHAMPION`
- L89: `CHAMPIONS WALL · CUP NIGHT`
- L90: `Tonight’s champions`
- L90: `Last night’s champions`
- L98: `Tap Cheer and their cheer squad dances in the trophy cabinet. Next Cup Night at`

### `src/rapid/CheerBanner.tsx`

148 lines · 17 texts on screen

> The stadium banner the cheer squad carries: satin cloth with a glossy top, metallic trim, sporty corner stripes,

> CONGRATULATIONS! in leaning metallic foil, a light glint that crosses it, glitter that keeps catching the light,

> a gold fringe that sways and a halo that pulses on every count. Colours per squad level live in theme `cheer`.

> A gold pole with a spear tip; the holder grips it at the bottom.

- L14: `CONGRATULATIONS!`
- L17: `M12 0 C12.8 7 17 11.2 24 12 C17 12.8 12.8 17 12 24 C11.2 17 7 12.8 0 12 C7 11.2 11.2 7 12 0 Z`
- L28: `M${CUT + i} ${i} H${w - CUT - i} L${w - i} ${CUT + i} V${h - CUT - i} L${w - CUT - i} ${h - i} H${CUT + i} L${i} ${h - CUT - i} V${CUT + i} Z`
- L44 · rotate: `${s * 120}deg`
- L54 · skewX: `${Math.sin(wave.value * Math.PI * 2) * 9}deg`
- L55 · transformOrigin: `top center`
- L68 · d: `M8 0 L14 13 L8 22 L2 13 Z`
- L68 · d: `M8 3 L11 13 L8 18 Z`
- L89 · fill: `url(#halo${L})`
- L102 · clipPath: `url(#clip${L})`
- L103 · fill: `url(#cloth${L})`
- L104 · fill: `url(#satin${L})`
- L106 · fill: `url(#gloss${L})`
- L110 · stroke: `url(#trim${L})`
- L119 · gradientUnits: `userSpaceOnUse`
- L120 · transform: `skewX(-12)`
- L123 · fill: `url(#foil${L})`

### `src/rapid/CheerSquad.tsx`

188 lines · 15 texts on screen

> A dancer running the routine: the pose of each count, a hop, a squash on landing, a sway, and (lead only) full turns.

- L51 · rotate: `${Math.sin(k * Math.PI) * 3 * dir * (n % 2 ? 1 : -1)}deg`
- L86 · rotate: `${Math.sin((clock.value + phase) * Math.PI * 2) * 26}deg`
- L87: `cone${Math.round(phase * 100)}`
- L88 · transformOrigin: `top center`
- L91 · d: `M${BEAM_W / 2 - 10} 0 L${BEAM_W / 2 + 10} 0 L${BEAM_W} ${height} L0 ${height} Z`
- L136 · rotate: `${tilt + Math.sin(wave.value * Math.PI * 2) * 0.8}deg`
- L146: `LEVEL`
- L146: `Rookie Squad`
- L165: `The`
- L165: `is dancing for`
- L165: `${crown.won} cups won and counting.`
- L165: `A Knockout Cup champion.`
- L167 · label: `CHEER AGAIN`
- L167 · sub: `Louder this time!`
- L168 · label: `Continue`

### `src/rapid/CrownArt.tsx`

38 lines · 3 texts on screen

> A jewelled royal crown, gold or silver, drawn so it stays sharp at any size.

- L18 · d: `M30 132 L14 50 L66 96 L82 40 L110 88 L138 40 L154 96 L206 50 L190 132 Z`
- L19 · d: `M40 124 L30 70 L68 104 L84 60 L110 100 L136 60 L152 104 L190 70 L182 124 Z`
- L22 · d: `M110 34 L110 86`

### `src/rapid/CrownCelebration.tsx`

122 lines · 22 texts on screen

> Golden rays that slowly turn behind the crown.

> Every Knockout Cup a player wins: the crown drops from the sky onto a turning sunburst, confetti rains, and the
> player sees their crown count grow. Gold rays when real players were beaten, silver when the cup was against
> practice rivals. Scrolls on short phones so the buttons are always reachable.

- L20 · viewBox: `${-r} ${-r} ${size} ${size}`
- L21 · gradientUnits: `userSpaceOnUse`
- L22 · transform: `rotate(${i * 22.5})`
- L31 · kicker: `FIRST CROWN`
- L31 · title: `You are a Cup Champion!`
- L32: `You beat real players. Your gold crown now shines next to your name everywhere.`
- L32: `Your silver crown now sits next to your name. Win a cup against real players to turn it gold.`
- L33 · kicker: `CROWN #${no}`
- L33 · title: `Champion again!`
- L34: `Cup number ${no} is yours, won against real players. Your crown count just went up.`
- L34: `Cup number ${no} is yours. Your gold crown shows every title you win.`
- L34: `Cup number ${no} is yours. Win one against real players to turn your crown gold.`
- L70 · rotate: `${interpolate(drop.value, [0, 1], [-28, 0])}deg`
- L72 · rotate: `${reduced ? 0 : spin.value}deg`
- L90: `GOLD CROWN`
- L90: `SILVER CROWN`
- L90: `CUP`
- L90: `S`
- L94 · label: `SEE MY CROWN`
- L94 · sub: `On your profile`
- L95 · label: `Share on WhatsApp`
- L96 · label: `Continue`

### `src/rapid/CrownShare.tsx`

83 lines · 21 texts on screen

> Share the crown: a preview of the card, then its photo with the message (Android build: straight into WhatsApp;
> iPhone: the share sheet; see src/shareCard.ts). The web preview sends the message.

- L26: `JEELIVE.AI · RAPID FIRE`
- L28: `CUP CHAMPION`
- L32: `${s.crown.won} CUP${s.crown.won === 1 ? "" : "S"} WON`
- L32: `FIRST CROWN`
- L32: `CROWN #${s.no}`
- L32: `GOLD`
- L32: `SILVER`
- L34: `Latest title · ${s.label}`
- L34: `${s.night ? "Cup Night" : "Knockout Cup"} · ${s.size} players · ${s.label}`
- L36: `Think you’re faster? Beat me!`
- L37: `FRIEND CODE`
- L51: `👑 I'm a ${s.crown.won}× Knockout Cup champion on JEELIVE.AI Rapid Fire!\nLatest title: ${s.label}. Think you’re faster? Beat me!`
- L52: `👑 I just won my ${s.no === 1 ? "first" : ordinal(s.no)} ${s.night ? "Cup Night" : "Knockout Cup"} on JEELIVE.AI Rapid Fire!\n${s.size} players · ${s.label}. Think you’re faster? Beat me!`
- L53: ``${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai``
- L56 · filename: `JEELIVE-Crown.png`
- L57 · setNote(): `Sharing could not open. Try again, or send the message only.`
- L64 · label: `SEND ON WHATSAPP`
- L64: `Sends the message`
- L64: `Your crown card + message`
- L66 · label: `Message only`
- L67 · label: `Back`

### `src/rapid/CupNight.tsx`

101 lines · 21 texts on screen

> The Colosseum stands, packed and roaring: the backdrop of Cup Night.

> The server's clock, ticking every second (the phone's clock may be off).

- L45: `DAILY · ${n.time_label.toUpperCase()}`
- L45: `Doors open in ${countdown(l)} · ${n.doors_label}`
- L45: `SEE`
- L46: `DOORS ARE OPEN`
- L46: `Starts in ${countdown(l)} · ${n.count} in`
- L46: `JOIN`
- L47: `YOU’RE IN ✓`
- L47: `OPEN`
- L48: `${n.time_label.toUpperCase()} · THE DRAW`
- L48: `Drawing tonight’s cups…`
- L49: `YOUR CUP IS ON`
- L49: `Your match is waiting. Go!`
- L49: `PLAY`
- L50: `LIVE NOW`
- L50: `${n.cups.length} cup${n.cups.length === 1 ? "" : "s"} · ${n.count} students`
- L50: `WATCH`
- L51: `CHAMPIONS CROWNED`
- L51: `DAILY CUP`
- L51: `Next one in ${countdown(l)}`
- L78 · accessibilityLabel: `Cup Night. ${kicker}. ${line}`
- L85: `Cup Night`

### `src/rapid/CupShowcase.tsx`

113 lines · 35 texts on screen

> Cup Champion showcase on a profile: every Knockout Cup won (wins against real players counted apart), cups played,
> and the last five titles. Your own profile gets a button to go and win (or defend) the crown.

- L31: `players ·`
- L31: `Open`
- L31: `Friends`
- L34: `BEAT ${rivals} REAL`
- L34: `PRACTICE`
- L48 · title: `Trophy Cabinet`
- L54: `KNOCKOUT CUPS`
- L60: `${cups.real} won against real players`
- L60: `Won against practice rivals so far`
- L62: `No crown yet`
- L63: `Win a Knockout Cup and the crown sits next to your name everywhere.`
- L63: `${name} has not won a cup yet.`
- L68 · label: `CUPS WON`
- L69 · label: `VS REAL PLAYERS`
- L70 · label: `CUPS PLAYED`
- L71 · label: `WIN %`
- L74: `LATEST TITLES`
- L80: `CHEER SQUAD`
- L80: ` · LEVEL ${squad.level}`
- L81: `Rookie Squad`
- L82: `More cup wins open a more glamorous squad.`
- L82: `Win your first cup and they dance for you.`
- L84 · label: `Squads`
- L86 · label: `Cheer squad`
- L86: `Watch them dance for your crown`
- L86: `Cheer for ${name}`
- L87 · label: `Share my crown`
- L87 · sub: `Your crown card on WhatsApp`
- L88: `DEFEND YOUR CROWN`
- L88: `PLAY A KNOCKOUT CUP`
- L88 · sub: `4 · 8 · 16 players`
- L90: `beat real players`
- L91: `practice cups`
- L94: `Challenge`
- L94: `in a Friends Cup and see who takes the crown.`

### `src/rapid/DailyMisses.tsx`

98 lines · 21 texts on screen

> The Misfires tab of the All India Rapid result: the cards of this round that were not answered right, each with the

> answer given, the right answer and the explanation. The server is asked only when the tab is first opened, and it

> sends only cards the student was shown: cards never reached stay sealed (all of India plays the same cards today).

- L16: `Wrong`
- L16: `Timed out`
- L16: `Skipped`
- L19: `${n} card${n === 1 ? "" : "s"}`
- L25: `CARD`
- L31 · text: `You chose: ${c.options[c.choice]}`
- L32 · text: `Correct: ${c.options[c.answer]}`
- L52: `No misfires. Flawless!`
- L53: `Every card right today.`
- L62: `Misfires`
- L64: `Could not get your cards`
- L64: `Getting your cards…`
- L65: `${wrong} wrong`
- L65: `${timed} timed out`
- L65: `${skipped} skipped`
- L65: `Nothing to show here`
- L73 · accessibilityLabel: `${s.name ? short(s.name) : "All subjects"}, ${cards(s.n)}`
- L74: `All`
- L81: `you did not reach`
- L81: `not shown. All of India plays the same cards today, so their answers stay sealed.`
- L82: `Wrong and timed-out cards are also kept in Revision cards in the lobby. Get one right there to clear it.`

### `src/rapid/DailyParts.tsx`

102 lines · 20 texts on screen

> Today's All India board: rank, player, cards right and the time taken (the tie-break).

- L29: `All India board · today`
- L33: `Level`
- L36: `Nobody on today’s board yet.`
- L37: `Most cards right wins; on a tie, the faster total time. Practice, not exam ranks.`
- L58: `Result`
- L58: `Misfires · ${result.total - result.correct}`
- L69: `ALL INDIA RAPID FIRE ·`
- L70: `Round complete`
- L71: `of`
- L71: `player`
- L71: `today`
- L73: `cards right`
- L74: `total time`
- L76 · label: `SHARE MY RANK`
- L76 · sub: `Champion card for WhatsApp`
- L77: `Top 10 in India!`
- L77: `Top 100 in India!`
- L77: `All India round done`
- L79: `new PCM cards at midnight. Same cards for everyone, one try.`
- L82 · label: `BACK TO RAPID FIRE`

### `src/rapid/DailyPopup.tsx`

34 lines · 7 texts on screen

> Opening Rapid Fire: today's All India round first. ENTER goes straight to the cards, EXIT stays on the Rapid Fire home.

- L17 · accessibilityLabel: `Close`
- L18: `TODAY’S BIG MATCH`
- L19: `Finish what you started!`
- L19: `All India Rapid is live!`
- L22 · label: `EXIT`
- L23: `CONTINUE`
- L23: `ENTER`

### `src/rapid/DailyScenes.tsx`

250 lines · 14 texts on screen

> The five All India card scenes share one world (the student's pick): a dark ridge against blazing red smoke, the

> student's own battleground (riders in the smoke) on the horizon, black silhouettes in front and embers rising. Every scene is drawn on a 360 × 360 stage, then scaled to the card.

> Motion is CSS animation (UI thread on phones, plain CSS on the web); with Reduce Motion each scene rests in its best pose.

- L46 · fill: `url(#aiFlare)`
- L76 · d: `M110 15 C80 1 34 5 0 15 C34 25 80 29 110 15 Z`
- L76 · fill: `url(#aiFlame)`
- L77 · d: `M110 15 C92 9 70 10 58 15 C70 20 92 21 110 15 Z`
- L93 · d: `M${c} ${c} L${c + Math.cos(a - 0.09) * c} ${c + Math.sin(a - 0.09) * c} L${c + Math.cos(a + 0.09) * c} ${c + Math.sin(a + 0.09) * c} Z`
- L102 · fill: `url(#aiCupGlow)`
- L121: `${70 + Math.cos(a) * r} ${70 + Math.sin(a) * r}`
- L137 · d: `M${BURST} Z`
- L137 · fill: `url(#aiBurst)`
- L140: `VS`
- L178 · fill: `url(#aiTarget)`
- L187 · d: `M2 2 L20 8 L2 14 L9 8 Z`
- L189 · d: `M70 3 L${ARROW} 8 L70 13 Z`
- L199 · fill: `url(#aiTrail)`

### `src/rapid/DailyShare.tsx`

86 lines · 20 texts on screen

> Champion Share Card: today's All India rank and score in the fire world (the student's battleground under the cup).

> Share today's All India result: a preview of the card, then its photo with the message (Android build: straight into
> WhatsApp; iPhone: the share sheet; see src/shareCard.ts). The web preview sends the message.

- L27: `JEELIVE.AI · ALL INDIA RAPID FIRE`
- L29: `ROUND DONE`
- L30: `of`
- L30: `player`
- L32: `cards right`
- L33: `total time`
- L37: `Same`
- L37: `PCM cards for every JEE student. Beat me!`
- L38: `FRIEND CODE`
- L50: `Me`
- L53: ``🔥 ${result.rank ? `I'm #${grouped(result.rank)} in India` : "I finished"} in today's JEELIVE.AI All India Rapid Fire!\n``
- L54: `${result.correct}/${result.total} cards right in ${secs(result.ms)} · ${grouped(result.players)} player${result.players === 1 ? "" : "s"} today.\n`
- L55: ``Same ${result.total} PCM cards for every JEE student. Can you beat me?${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai``
- L58 · filename: `JEELIVE-All-India.png`
- L59 · setNote(): `Sharing could not open. Try again, or send the message only.`
- L66 · label: `SEND ON WHATSAPP`
- L66: `Sends the message`
- L66: `Your rank card + message`
- L68 · label: `Message only`
- L69 · label: `Back`

### `src/rapid/Diagram.tsx`

11 lines · 1 texts on screen

- L10: `This diagram cannot be displayed. Please exit and choose another round.`

### `src/rapid/FriendCodeBox.tsx`

78 lines · 13 texts on screen

> Friends are made only with a Friend Code: yours to share, and a box for a friend's. One add makes both of you friends.

- L47: `YOUR FRIEND CODE`
- L49: `Could not load. Tap to retry.`
- L51: `Friend Code copied`
- L51: `Copy your Friend Code`
- L53 · accessibilityLabel: `Share your Friend Code on WhatsApp`
- L58 · accessibilityLabel: `Enter a friend’s Friend Code`
- L58 · placeholder: `Enter a friend’s code`
- L60 · label: `Clear code`
- L63 · sub: `Level ${found.level} · ${seenText(found)}`
- L64: `That’s you`
- L65: `Friends ✓`
- L66 · label: `Add`
- L67: `Share your Friend Code or enter a friend’s, and you both become friends at once. Players who join your match link become friends too.`

### `src/rapid/FriendFeed.tsx`

56 lines · 12 texts on screen

> Friend activity: the wins, win runs, rare diamonds, level-ups and trophies of the players you added, from the last 7 days.

- L18: `won a Gang Battle for ${d.team}, ${d.mine}–${d.theirs} against ${d.vs}`
- L18: `beat ${d.vs} ${d.mine}–${d.theirs}`
- L18: `won a ${d.players}-player match with ${d.mine} correct`
- L19: `won ${d.n} matches in a row`
- L20: `won ${/^[AEIOU]/.test(gem) ? "an" : "a"} ${gem} diamond`
- L21: `reached Level ${d.level}`
- L22: `earned the ${d.title} trophy`
- L35 · title: `Friend activity`
- L35: `Show less`
- L35: `See all (${items.length})`
- L39 · accessibilityLabel: `${e.from.name} ${story(e)}. Open profile`
- L48: `Quiet for now. Your friends’ wins, streaks and diamonds show up here.`

### `src/rapid/GangTab.tsx`

115 lines · 21 texts on screen

> Gang tab. A Rapid Fire guest (src/guestMode.ts) sees what signing in brings; a student their gangs and friends.

- L44: `Gang & Friends`
- L52: `${n.from.name} added you to ${n.gang.name}`
- L52: `${n.from.name} joined your match link. You are friends now!`
- L52: `${n.from.name} added you with your Friend Code. You are friends now!`
- L56 · label: `Leave`
- L57 · label: `View gang`
- L59 · label: `OK`
- L60 · label: `Challenge`
- L66 · accessibilityLabel: `New gang`
- L69 · accessibilityLabel: `Challenge several friends`
- L72 · accessibilityLabel: `Send your Friend Code on WhatsApp`
- L73: `Invite`
- L79 · title: ``My gangs${myGangs.length ? ` (${myGangs.length})` : ""}``
- L82 · accessibilityLabel: `Open ${g.name}`
- L86: `member`
- L86: `online`
- L91: `No gang yet. Start one and challenge everybody in one tap!`
- L94 · title: ``Friends${mine.length ? ` (${mine.length})` : ""}``
- L96 · sub: `Level ${f.level} · ${seenText(f)}`
- L97 · accessibilityLabel: `Challenge ${f.name}`
- L99: `No friends yet. Send your Friend Code on WhatsApp, or enter a friend’s code above.`

### `src/rapid/GetTheApp.tsx`

87 lines · 16 texts on screen

> The browser copy of Rapid Fire (src/arenaMode.ts) began for one person: a friend who opened a match link without

> the app (owner, 28 Nov 2026: "Rapid Fire is just an app thing… browser version bas friends without app ko link ke

> liye hai"). At the very end of the result, one big card takes that friend to the app, in their own phone's store

> ("app download krne ka just at the end with result bda card me… ekdum app jaisa"). Never shown in the app itself.

> The store addresses come from the app's server (GET /api/app/switches "stores"), so the iPhone one can be added

> the day the iPhone app is in the App Store, without building this copy again.

> Since 6 Dec 2026 jeelive.ai sends iPhone, iPad and laptop students here to play (website's v8 list; owner's choice):

> - Android, and iPhone/iPad once the App Store link is set: the store card above, as before;

> - iPhone/iPad without it, and desktop/laptop: no download button, the website's own words instead; desktop/laptop

> also get "Back to jeelive.ai" (iPhone/iPad will get the App Store instead).

- L21: `All India battle every day, with its leaderboard`
- L21: `Gangs, Cups and Match Rooms with friends`
- L21: `Coins, diamonds and your daily streak`
- L23: `JEELIVE.AI app abhi sirf Android par hai.`
- L23: `Rapid Fire aur baaki sab yahin website par chalta hai.`
- L44: `YOU PLAYED IN THE BROWSER`
- L45: `PLAY IN THE APP`
- L46: `The full Rapid Fire lives in the JEELIVE.AI app. Free.`
- L53 · label: `GOOGLE PLAY`
- L53 · sub: `Get the app · Android phones`
- L54 · label: `APP STORE`
- L54 · sub: `Get the app · iPhone and iPad`
- L55: `The app link is on its way. Till then, play right here.`
- L66: `YOU PLAYED ON JEELIVE.AI`
- L67: `KEEP PLAYING HERE`
- L71 · label: `BACK TO JEELIVE.AI`

### `src/rapid/Glitter.tsx`

76 lines · 15 texts on screen

> The glittering border of every Rapid Fire card: a ring of colours running round the edge, with little stars that

> sparkle here and there. CSS animations run on the UI thread (and as plain CSS on the web), so many cards stay smooth.

- L19: `M12 0 C12.8 7 17 11.2 24 12 C17 12.8 12.8 17 12 24 C11.2 17 7 12.8 0 12 C7 11.2 11.2 7 12 0 Z`
- L25: `marginTop`
- L25: `marginBottom`
- L25: `marginLeft`
- L25: `marginRight`
- L25: `marginHorizontal`
- L25: `marginVertical`
- L25: `flexGrow`
- L25: `flexShrink`
- L25: `flexBasis`
- L26: `alignSelf`
- L26: `minWidth`
- L26: `maxWidth`
- L26: `zIndex`
- L26: `aspectRatio`

### `src/rapid/GuestDoor.tsx`

46 lines · 8 texts on screen

> A guest (src/guestMode.ts) plays all of Rapid Fire except what needs an account: friends, gangs and a name of its

> own. Signing in or up is offered, never forced, and is a fresh start: the guest's games stay with its Guest number.

> In place of friends and gangs, for a guest: what signing in brings, and the way there.

- L20: `Gang & Friends`
- L25: `Friends, gangs aur apna naam sign in karke milte hain. Rapid Fire ke saare games aap abhi bhi khel sakte ho.`
- L26 · label: `SIGN IN`
- L27 · label: `Create account`
- L36: `Sign up to put your own name on the leaderboard`
- L37: `Abhi aap`
- L37: `ho. Sign up karne par aapka apna naya account shuru hota hai.`
- L38 · label: `SIGN UP`

### `src/rapid/HeadToHead.tsx`

112 lines · 22 texts on screen

> "Badla lo": you lost a 1 v 1 and want it back. First choose the battleground again (the lost match's subjects and
> chapters are ready to keep or change), then the challenge goes to the same opponent. Render `sheet` next to the button.

- L16: `WON`
- L16: `TIE`
- L16: `LOST`
- L25 · useCached(): `rf.catalog.JEE.portrait`
- L41 · title: `Badla lo! 🔥`
- L41 · hint: ``Pick the battleground${ask?.name ? `, then ${ask.name} gets your challenge` : ""}``
- L41 · action: `SEND BADLA`
- L53 · label: `BADLA LO`
- L53 · sub: `Rematch ${name} · choose the battleground`
- L57: `Recent form`
- L63 · accessibilityLabel: `${verdict(m)} ${m.you} to ${m.them}. Open match review`
- L67: `Mixed`
- L70 · label: `Badla lo`
- L73: `1 v 1 matches only · newest first · last 30`
- L84: `HEAD TO HEAD`
- L85: `You`
- L86: `${h2h.played} match${h2h.played === 1 ? "" : "es"} played, 1 v 1 only`
- L86: `No 1 v 1 match yet`
- L87: `See every match ›`
- L91 · accessibilityLabel: `Head to head with ${name}. See every match`
- L92 · sub: `${name} won the last one. Take it back!`
- L96: `You vs`

### `src/rapid/Leagues.tsx`

113 lines · 31 texts on screen

> One ranked row: medal, face, name, and the number that ranks it.

- L19: `${d}d ${h}h`
- L19: `${h}h ${Math.floor((s % 3600) / 60)}m`
- L24 · accessibilityLabel: `Rank ${row.rank}, ${row.name}${crownText(row.crown)}, ${value}`
- L55: `FRIENDS LEAGUE ·`
- L56: `Race your friends`
- L57: `Resets in`
- L57: `· top 3 win`
- L57: `coins`
- L61: `LAST WEEK’S PODIUM`
- L64: `You`
- L65: `XP`
- L67 · label: `COLLECT ${d.last.prize} COINS`
- L67 · sub: `You finished ${d.last.rank === 1 ? "1st" : d.last.rank === 2 ? "2nd" : "3rd"}!`
- L68: `Prize collected ✓`
- L69: `coins added!`
- L72: `This week`
- L72: `All time`
- L74: `Your league is just you for now. Add friends with their Friend Code and race them every week.`
- L75 · label: `Add friends`
- L76 · value: `${r.xp} XP`
- L76 · sub: `Level ${r.level} · ${r.wins} win${r.wins === 1 ? "" : "s"}`
- L77: `Weekly XP from every sprint and match. Practice only, not exam ranks.`
- L93: `GANG WAR · TOP`
- L94: `Gang War legends`
- L95: `You: #${d.you.rank} · ${d.you.score} points in ${d.you.matches} war${d.you.matches === 1 ? "" : "s"}`
- L95: `Fight a Gang War to get on this board`
- L98 · value: `${r.score} pts`
- L98 · sub: `${r.matches} war${r.matches === 1 ? "" : "s"} · ${r.wins} won`
- L99: `No Gang War yet. Open your gang and press GANG WAR to battle another gang!`
- L100 · label: `Open my gangs`
- L101: `Points = correct answers scored for your gang in Gang vs Gang battles.`

### `src/rapid/LiveStrip.tsx`

48 lines · 9 texts on screen

> "Live now": matches your friends and gang mates are playing this minute. One tap to watch. Hidden when nobody is playing.

- L23 · title: `Live now (${items.length})`
- L27 · accessibilityLabel: `Watch ${m.teams ? m.teams.join(" vs ") : m.players.map((p) => p.name).join(" vs ")}`
- L28: `LIVE`
- L28: `STARTING`
- L28: `· CUP`
- L31: `${m.players.length}P`
- L31: `${a?.score ?? 0}–${b?.score ?? 0}`
- L34: `${a?.name} vs ${b?.name}`
- L35: `· Watch`

### `src/rapid/LobbyTab.tsx`

270 lines · 50 texts on screen

> Arena tab: a game lobby with a stage, three mode tiles, your gang and friends, and one big PLAY button.

- L45: `${label}, ${badge}`
- L53 · accessibilityLabel: `${label}. ${sub}`
- L96 · useCached(): `rf.catalog.JEE.portrait`
- L98: `u.${uid}.revision.JEE`
- L110 · exam: `JEE`
- L132: `RAPID FIRE`
- L133: `Pen down Fight`
- L135 · label: `Quests`
- L140 · label: `Revision cards`
- L143 · label: `Quick Play`
- L148 · label: `Play Friends`
- L148: `Sign in karke`
- L148: `${online} online`
- L148: `Gang or friends`
- L149 · label: `PHY CHEM MATHS`
- L149 · sub: `Revision`
- L150 · label: `Solo Sprint`
- L150 · sub: `${chosen} cards · ${CARD_SECONDS} s`
- L156 · accessibilityLabel: `Card style ${dailyStyleName(look)}. Change style`
- L159: `· Change style ›`
- L166 · accessibilityLabel: `Knockout Cup. 4, 8 or 16 players${cupLive ? ". Your cup is on" : ""}`
- L171: `YOUR CUP IS ON`
- L171: `NEW`
- L171: `NEW · KNOCKOUT CUP`
- L172: `Knockout Cup`
- L173: `4 · 8 · 16 players`
- L173: `4 · 8 · 16 players · live bracket`
- L175: `OPEN`
- L175: `PLAY`
- L184 · title: `Your gang & friends`
- L184 · action: `See all`
- L186 · accessibilityLabel: `Add a friend or start a gang`
- L188: `Add`
- L190 · accessibilityLabel: `${g.name} gang, ${g.online} online`
- L193: `online`
- L195 · accessibilityLabel: `${f.name}, ${seenText(f)}`
- L198: `Lv`
- L200: `No friends yet. Tap + and bring your gang in!`
- L204 · accessibilityLabel: `Diamond Vault`
- L206: `DIAMOND VAULT`
- L210: `Practice, not exam marks. Coins and diamonds are earned only by playing.`
- L216: `START SOLO SPRINT`
- L216: `PLAY PRACTICE RIVAL`
- L216: `Pick your subjects or chapters first`
- L222: `members ·`
- L223 · label: `CHALLENGE GANG`
- L224 · label: `Open gang`
- L228: `Level`
- L229 · label: `CHALLENGE`
- L230 · label: `View profile`

### `src/rapid/MatchParts.tsx`

142 lines · 10 texts on screen

> Live scores above the card. 1 v 1: both sides with progress. 3 to 5 players: everyone in live rank order, you in gold, with your place.

- L16: `You`
- L16: `Rival`
- L25: `Practice rival`
- L36 · width: `${Math.min(1, (p?.answered || 0) / total) * 100}%`
- L38: `cards`
- L66: `VS`
- L70: `You lead by ${lead}. Keep it up!`
- L70: `Behind by ${-lead}. Push harder!`
- L70: `Neck and neck!`
- L111 · accessibilityLabel: `${p.name}, open profile`

### `src/rapid/MatchResult.tsx`

147 lines · 41 texts on screen

> End of a match. 1 v 1: VICTORY with the Phoenix or GOOD FIGHT, score against score. 3 to 5 players: podium and full ranking. Then diamonds, rewards and what to do next.

- L24 · timed_out: `Timed out`
- L24 · skipped: `Skipped`
- L66: `VICTORY`
- L66: `IT’S A TIE`
- L66: `GOOD FIGHT`
- L67: `You go through to the next round!`
- L67: `Knocked out of the cup. Watch the rest live!`
- L68: `The gangs are level`
- L68: `Your gang wins the war!`
- L68: `Your gang lost this war`
- L69: `of`
- L69: `correct`
- L71: `You`
- L79: `Equal score. The faster player takes it.`
- L80: `left the match.`
- L90: ` · left`
- L97: `Match rewards`
- L97: `A well-earned victory`
- L97: `What a close match!`
- L97: `Every round makes you sharper`
- L99: `Players`
- L99: `Your rival`
- L101 · sub: `Practice rival`
- L102 · sub: `Level ${p.level ?? 1} · ${p.wins ?? 0} win${p.wins === 1 ? "" : "s"} · View profile`
- L103: `Friends ✓`
- L105: `Hide the cards you missed`
- L105: `Review ${missed.length} missed cards`
- L107: `No missed cards. Flawless!`
- L107: `Hide missed cards`
- L107: `Review ${missed.length} missed card${missed.length === 1 ? "" : "s"}`
- L110: `Card`
- L114: `Not reached`
- L114: `You chose: ${c.options[a.choice ?? 0]}`
- L114: `Missed`
- L115 · text: `Correct: ${c.options[c.answer]}`
- L118: `Practice match. It never changes exam marks, ranks or your series streak.`
- L126 · label: `Done`
- L127: `BACK TO CUP`
- L127: `BADLA LO`
- L127: `REMATCH`
- L127: `PLAY AGAIN`

### `src/rapid/NightReminder.tsx`

61 lines · 6 texts on screen

> 7:55 pm: "your Cup Night seat is ready", with the countdown. Shows where the challenge banner shows, when there is no challenge.

- L43: `CUP NIGHT ·`
- L44: `Your seat is ready!`
- L45: `Starts in`
- L45: `. Your first match starts by itself.`
- L49 · label: `Later`
- L50 · label: `OPEN`

### `src/rapid/RapidText.tsx`

62 lines · 3 texts on screen

- L45: `body{margin:0;background:transparent;color:${color};font:${WEIGHT[w] ?? 400} ${size}px -apple-system,Roboto,sans-serif;line-height:1.55;overflow-wrap:anywhere}#content{white-space:pre-wrap}sup,sub{font-size:.72em;line-height:0;position:relative;vertical-align:baseline}sup{top:-.45em}sub{top:.22em}.keep{white-space:nowrap}.both{display:inline-flex;flex-direction:column;vertical-align:middle;line-height:1}.both>sup,.both>sub{position:static;line-height:1.05}.katex-display{overflow-x:auto;overflow-y:hidden}.katex{font-size:1.05em}`
- L52: `\\${GREEK[base]}`
- L55: `\\${ACCENT[m]}{${out}}`

### `src/rapid/RushTrack.tsx`

68 lines · 6 texts on screen

> Diamond Rush: every diamond won today moves the track, and each milestone opens a chest. Starts again at midnight (IST).

- L25: `Opened ✓`
- L26: `OPEN`
- L46: `Diamond Rush`
- L47: `diamond`
- L47: `won today · resets at midnight`
- L53 · accessibilityLabel: `Open the ${s.chest} chest`

### `src/rapid/ScientificDiagram.tsx`

37 lines · 16 texts on screen

- L13 · d: `M65 16V53M65 64V106M65 117V158`
- L18: `d`
- L18: `S₁`
- L18: `S₂`
- L18: `P`
- L18: `O`
- L19: `D`
- L19: `screen`
- L26: `a`
- L26: `b`
- L26: `x`
- L26: `y`
- L26: `a &gt; b`
- L31: `R`
- L31: `Q`
- L35: `· not to scale`

### `src/rapid/ScopeSheet.tsx`

193 lines · 36 texts on screen

> Battleground picker. Nothing is ever ticked for the student: the picker opens on the PCM tab with every chapter unticked.
> Tabs: PCM, then each subject. Under them "Select all" and "Clear" for the tab in view, then that tab's chapters:
> for Physics, Chemistry and Maths the Class 11 chapters first, then the Class 12 ones, each under a small heading.
> Any number of chapters may be ticked, across subjects; a ticked chapter is unticked with one tap, also after Select all.

- L14: `Logical Reasoning`
- L17: `PCM`
- L19: `${n} chapter${n === 1 ? "" : "s"}`
- L33: `Cards coming soon`
- L33: `${SHORT[subject]} · ${count} cards`
- L33: `${count} cards`
- L45: `Choose your battleground`
- L63 · label: `${SHORT[s.name].toUpperCase()} · ${s.chapters.length} CHAPTERS${isBitsat(s.name) ? " · BITSAT 2026" : ""}`
- L69 · label: ``${level ? `CLASS ${level}` : "MORE"} · ${where} · ${part.length} CHAPTERS``
- L91 · accessibilityLabel: `Select all chapters of ${tab === ALL_PCM ? "Physics, Chemistry and Maths" : SHORT[tab]}`
- L95: `All selected`
- L95: `Select all`
- L96: `${tab === ALL_PCM ? "PCM" : SHORT[tab]} · ${chaptersText(shown.reduce((n, s) => n + s.chapters.length, 0))}`
- L99 · accessibilityLabel: `Clear ${tab === ALL_PCM ? "Physics, Chemistry and Maths" : SHORT[tab]}`
- L102: `Clear`
- L109 · accessibilityLabel: `Close picker`
- L115: `Any subjects, any chapters`
- L117 · accessibilityLabel: `Close`
- L121 · placeholder: `Search chapters…`
- L122 · accessibilityLabel: `Clear search`
- L139: `No chapter matches “${q}”.`
- L139: `No chapters here yet.`
- L139: `Loading chapters…`
- L145 · accessibilityLabel: `Clear ${SHORT[s.name]}`
- L147: `${SHORT[s.name]} · ${allTicked(draft, s) ? "all" : n}`
- L151: `Nothing picked yet`
- L153: `cards. Add a chapter for a full`
- L153: `-card round.`
- L155 · label: `SAVE`
- L155: `Nothing picked`
- L156 · label: `PLAY`
- L156: `Tick chapters first`
- L156: `Quick Match · ${size} cards`
- L158: `PICK CHAPTERS`
- L159: `${action ? scopeLabel(out) + " · " : ""}${chaptersText(ticked.size)} · ${cards} cards`
- L159: `Tick chapters, or tap Select all`

### `src/rapid/SoundSettings.tsx`

45 lines · 8 texts on screen

> The gear on the arena's top strip: Rapid Fire settings (card sounds and game sounds on or off, kept on this phone).

- L11 · accessibilityLabel: `${title}. ${value ? "On" : "Off"}`
- L26 · accessibilityLabel: `Rapid Fire settings${quiet ? ". Sounds off" : ""}`
- L30: `Rapid Fire settings`
- L31 · title: `Card sounds`
- L31 · sub: `Roar, rocket launch, war horn, gallop and arrow on the All India card`
- L32 · title: `Game sounds`
- L32 · sub: `Right and wrong, the clock ticking, wins and coins`
- L33: `The phone’s silent switch always wins. Saved on this phone.`

### `src/rapid/StoreParts.tsx`

55 lines · 10 texts on screen

> Store prices: most things cost coins. Diamond specials cost streak diamonds from the Vault instead.

> "Need 3 more Ruby + 1 more Sapphire": shown under a diamond price the player cannot pay yet.

- L16: ``${gemsOf(it).map(([c, n]) => `${n} ${GEM_LABEL[c]}`).join(" + ")} diamonds``
- L16: `${it?.price ?? 0} coins`
- L17: `${w?.diamonds?.[c] || 0} ${GEM_LABEL[c]}`
- L17: `${w?.coins ?? "—"}`
- L25 · accessibilityLabel: ``Need ${short.map(([c, n]) => `${n} more ${GEM_LABEL[c]}`).join(" and ")}``
- L26: `NEED`
- L27: `more`
- L35 · accessibilityLabel: `Buy for ${costText(it)}`
- L43: `YOUR DIAMONDS`
- L45: `Diamond specials wait in Avatars, Entry Effects and Frames.`

### `src/rapid/StoreTab.tsx`

137 lines · 32 texts on screen

> Store tab: avatars, entry effects, frames, arenas and power-ups, bought with coins earned in play.

- L24: `Avatars`
- L24: `Entry Effects`
- L24: `Frames`
- L24: `Arenas`
- L24: `Power-ups`
- L25: `2 coins for every correct card`
- L25: `+50 coins for winning a match with 5 or more correct`
- L25: `+30 coins for a flawless run of 10 or more cards`
- L25: `Daily quests pay 30 to 50 coins each`
- L25: `Coins are only earned by playing. No real money.`
- L51: `Your coins ·`
- L51: `streak freeze`
- L53 · label: `Earn`
- L56 · accessibilityLabel: `Cheer Squads. Unlock a squad early with diamonds`
- L60: `CHEER SQUADS`
- L61: `Unlock early with diamonds`
- L62: `Cup wins open every level. Diamonds open them today.`
- L80: `Selected ✓`
- L80: `Use · Free`
- L80: `Use`
- L87: `Watch ${it.title} entry`
- L94: `Equipped ✓`
- L94: `Equip`
- L101: `Make it yours?`
- L103: `· You have`
- L104: `Uses diamonds won with Phoenix streaks. No real money is charged.`
- L104: `Uses coins earned in the game. No real money is charged.`
- L106: `Buy with diamonds`
- L106: `Buy · ${purchase?.price || 0} coins`
- L108 · label: `Keep browsing`
- L111: `How do I earn coins?`
- L113 · label: `Got it`

### `src/rapid/StreakGem.tsx`

86 lines · 9 texts on screen

> Phoenix streak: correct answers in a row inside one match. 3 / 5 / 10 / 15 / 20 each light a diamond.

> Sits beside the score: unlit with a count (2/3) until a milestone, then burning in that diamond's colour.

- L25 · accessibilityLabel: `Phoenix streak ${streak}`
- L27: `${streak}/${GEM_AT[next]}`
- L27: `${streak} MAX`
- L35 · accessibilityLabel: `On a streak of ${streak}`
- L59: `DIAMOND!`
- L60: `correct in a row`
- L71: `DIAMONDS WON`
- L74: `No diamonds this time. 3 correct in a row lights the Red diamond.`
- L75: `Longest Phoenix streak:`

### `src/rapid/TopStrip.tsx`

57 lines · 3 texts on screen

> Top of every arena tab: you (opens your profile), your diamonds (opens the Vault) and your coins (opens the Store).
>  Narrower than 360 the gaps and pill padding are a little tighter and the name may set itself a little smaller, so a
>  name like "Abhishek" still reads (it was cut to "Ab…" at 340).

- L26 · accessibilityLabel: `Your profile`
- L37 · accessibilityLabel: `${diamonds} diamonds. Open Diamond Vault`
- L40 · accessibilityLabel: `${p?.coins ?? 0} coins. Open Store`

### `src/rapid/TrophyTab.tsx`

181 lines · 49 texts on screen

> Trophy tab: Ranks (leaderboard), Rewards (streak, quests, Diamond Vault, trophies) and My matches (history).

- L31: `All India`
- L31: `Friends`
- L31: `Gang War`
- L38: `u.${uid}.rfboard.JEE`
- L48: `Your rank #${d.you.rank}`
- L48: `Your race starts here`
- L49: `XP · Level`
- L53 · accessibilityLabel: `Rank ${row.rank}, ${row.name}${crownText(row.crown)}`
- L58: `Level`
- L58: `win`
- L60: `XP`
- L63: `Nobody on the board yet. Play a sprint and take the first spot!`
- L64: `Ranked by Rapid Fire practice XP. Not exam ranks.`
- L82: `day streak`
- L83: `Best`
- L83: `streak freeze`
- L84: `Done for today. See you tomorrow!`
- L84: `Play one match today to keep it burning.`
- L88 · title: `Daily quests`
- L94: `coins`
- L96 · label: `Claim`
- L97: `Claimed ✓`
- L97: `Going`
- L100 · title: `Diamond Vault`
- L100 · action: `Open`
- L102: `Longest Phoenix streak:`
- L104 · title: `Trophies`
- L116: `u.${uid}.rfduels.JEE`
- L117: `u.${uid}.rfhist.JEE`
- L123: `Matches`
- L123: `Solo sprints`
- L129: `WON`
- L129: `TIE`
- L129: `LOST`
- L131: `${m.scores.length} players`
- L131: `vs ${others[0]?.name || "Rival"}`
- L131: ` – ${others[0]?.score ?? 0}`
- L132: `Cup · `
- L132: `Gang War · `
- L132: `Mixed`
- L139: `Weak cards`
- L139: `Weak Topic Sprint`
- L139: `Solo Sprint`
- L144: `No matches yet. Hit PLAY in the Arena!`
- L144: `No sprints yet. Try a Solo Sprint.`
- L154: `Trophy Room`
- L155: `Ranks`
- L155: `Rewards`
- L155: `My matches`

### `src/rapid/WeakSheet.tsx`

155 lines · 24 texts on screen

> The Weak cards sheet, in two clear parts.

> Chapters: every chapter with cards still missed, under its subject; subject tabs jump straight to one subject; REPLAY deals that chapter's misses.

> Topic Sprint: the subtopics the student keeps missing, under their subject, and one START button for a sprint dealt only from them.

- L22: `${n} ${one}${n === 1 ? "" : one.endsWith("s") ? "es" : "s"}`
- L56 · exam: `JEE`
- L61 · accessibilityLabel: `Close revision cards`
- L66: `Revision cards`
- L68: `Finding your missed cards…`
- L68: `${plural(cards, "card")} to recover · ${plural(rows.length, "chapter")}`
- L68: `Nothing to recover right now`
- L71 · accessibilityLabel: `Close`
- L75: `Chapters · ${rows.length}`
- L75: `Chapters`
- L75: `Topic Sprint · ${list.length}`
- L75: `Topic Sprint`
- L82 · accessibilityLabel: `${s.name ? short(s.name) : "All subjects"}, ${plural(s.cards, "card")}`
- L83: `All`
- L98 · accessibilityLabel: `Replay ${c.chapter}, ${plural(c.remaining, "missed card")}`
- L102: `to recover ·`
- L104: `REPLAY`
- L108: `No missed cards waiting. Finish a sprint or a match: the cards you miss come here.`
- L109: `Wrong + timed-out cards only. Get one right to clear it.`
- L124: `No weak subtopics yet. Play a few sprints or matches: the ones you miss show up here.`
- L129: `Only the subtopics you keep missing ·`
- L129: `seconds a card`
- L130 · label: `START SPRINT`
- L130 · sub: `${Math.min(n, topics.data!.cards)} cards · ${CARD_SECONDS} s each`

### `src/rapid/WeakSprint.tsx`

54 lines · 12 texts on screen

> Weak Topic Sprint: a 20-second sprint dealt only from the subtopics this student keeps missing.

> Starts the sprint with the student's chosen card count. Shared by the lobby strip and the Weak cards sheet.

- L18: `u.${uid}.rfweaktopics.JEE`
- L23 · exam: `JEE`
- L25: ` +${t.length - 2} more`
- L31: `Weak Topic Sprint. ${topics.length} subtopics you often miss. Start`
- L31: `Weak Topic Sprint. Builds itself as you play`
- L35: `ONLY YOUR MISSES`
- L36: `Weak Topic Sprint`
- L38: `${topics.length} subtopic${topics.length > 1 ? "s" : ""} · ${Math.min(n, q.data!.cards)} cards · ${CARD_SECONDS} s`
- L38: `Builds itself from the cards you miss`
- L38: `Finding your weak subtopics…`
- L42: `START`
- L42: `SOON`

### `src/rapid/arena.tsx`

209 lines · 12 texts on screen

> Blood Red Arena building blocks. Shining blood red is the stage, teal is anything you press, gold is for wins and rewards.

> Shining blood-red stage: a hot glow at the top, big faint marks, darker edges and a slow band of light. `dim` quietens it all behind a question.

- L24 · d: `M-34 -18 L-18 -40 L18 -40 L34 -18 L0 42 Z M-34 -18 L34 -18 M-18 -40 L-8 -18 L0 42 L8 -18 L18 -40`
- L25 · d: `M10 -46 L-26 6 L-4 6 L-14 46 L26 -8 L4 -8 Z`
- L54: `arenaEdge`
- L64 · fill: `url(#${id}Glow)`
- L107: `${label}, ${sub}`
- L125: `Back`
- L128: `Close`
- L146: `${testID}-back`
- L147: `${testID}-title`
- L175: `${testID}-label`
- L176: `${testID}-sub`
- L180 · accessibilityLabel: `${label}. Change subject or chapter`

### `src/rapid/daily.ts`

64 lines · 10 texts on screen

> All India Rapid: the same 45 PCM cards (15 each, 20 s a card) for every JEE student each day, one try, one All India board.

> Seconds left in today's round (midnight IST), ticking every second from the server's answer.

- L16: `u.${uid}.rfdaily.JEE`
- L17: `u.${uid}.rfdailyboard.JEE`
- L23: `u.${uid}.rfdailymisses.JEE.${day}`
- L25: `${(ms / 1000).toFixed(1)} s`
- L46 · line: `A rocket blasts out of the fire and into the stars`
- L47 · line: `The golden cup blazing over your battleground`
- L48 · line: `Two lions leap and crash in a white-hot burst`
- L49 · line: `Three riders race along the burning ridge`
- L50 · line: `One arrow across the fire, dead centre: +10`
- L54: `rf.dailyStyle.v2`

### `src/rapid/juice.tsx`

123 lines · 3 texts on screen

> The playful layer of the arena: squashy presses, twinkles, confetti and counting numbers.

> Everything here is transform/opacity only and goes still when Reduce Motion is on; confetti, counting and pop-ins

> also rest on a phone that cannot move anything smoothly (useLowMotion).

> Squashy press: flattens under the thumb, then springs back with a wobble.

- L33: `M12 0 C12.8 7 17 11.2 24 12 C17 12.8 12.8 17 12 24 C11.2 17 7 12.8 0 12 C7 11.2 11.2 7 12 0 Z`
- L40 · rotate: `${t.value * 45}deg`
- L57 · rotate: `${t.value * (500 + i * 40)}deg`

### `src/rapid/notation.ts`

157 lines · 9 texts on screen

> Rapid Fire notation engine.
>
> Card text is typed on one line: x^2, v_max, e^{iπ}, ∫₀^(π/2), (∂G/∂T)_P, log_a x. This file turns those typed marks
> into real superscripts and subscripts without changing the maths. Pure functions (no React), so the phone, the
> browser arena and the whole-bank test (tests/notation_bank_tests.cjs) all read a card the same way.

> Typed text -> ordinary text and indices. A ^ or _ that is not an index (a blank ___, a lone ^) stays as typed.

- L17 · pairs(): `0123456789+−=()nix`
- L18 · pairs(): `0123456789+−=()aehijklmnoprstuvx`
- L20 · pairs(): `0123456789+−=()nixabcdegkmoprstuvyzT`
- L21 · pairs(): `0123456789+−=()aehijklmnoprstuvxβγ`
- L22: `([${Object.keys(UP).join("")}]+|[${Object.keys(DOWN).join("")}]+)`
- L26: `_{${sign === "₋" ? "−" : "+"}${v}}`
- L154: `<span class="keep">${html(p.body, text)}</span>`
- L155: `<span class="both"><sup>${html(p.sup, text)}</sup><sub>${html(p.sub, text)}</sub></span>`
- L156: `<${p.kind}>${html(p.body, text)}</${p.kind}>`

### `src/rapid/parts.tsx`

124 lines · 9 texts on screen

> A player's portrait with the green online dot. Tapping it opens their profile when `onPress` is given.

- L20 · accessibilityLabel: `${p.name || "Player"}, open profile`
- L26 · accessibilityLabel: `${GEM_LABEL[tier]} Phoenix wings`
- L27: `${testID}-${tier}`
- L34 · accessibilityLabel: `${p.name || "Player"}${crownText(p.crown)}`
- L37: `Player`
- L37: `${testID}-crown`
- L46: ``, Cup Champion${c.won > 1 ? ` ×${c.won}` : ""}``
- L55 · accessibilityLabel: ``Cup Champion, ${c.won} cup${c.won === 1 ? "" : "s"} won${c.real ? `, ${c.real} against real players` : ", practice cups"}``
- L88 · width: `${Math.max(0, Math.min(1, value)) * 100}%`

### `src/rapid/scope.ts`

140 lines · 16 texts on screen

> What a round is played on: picks, each a whole subject (chapter null) or one chapter. Mirrors backend/scope.py.

> One tidy list: no repeats, a whole subject swallows its own chapters, always in the same order.

- L8: `Physics`
- L8: `Chemistry`
- L8: `Mathematics`
- L8: `English`
- L8: `Logical Reasoning`
- L17 · Mathematics: `Maths`
- L17 · "Logical Reasoning": `Reasoning`
- L20: `${p.subject}:${p.chapter || "*"}`
- L40: `Pick a subject`
- L41: `PCM Mixed`
- L41: `Mixed ${whole.join(" + ")}`
- L44: `${chapters.length} chapters · ${names.join("+") === "Physics+Chemistry+Maths" ? "PCM" : names.join(" + ")}`
- L46: `${chapters[0]} +${chapters.length - 1} more`
- L47: `Mixed ${whole[0]} +${picks.length - 1} more`
- L129: `rf.cardCount.v1`
- L139: `${Math.ceil((n * CARD_SECONDS) / 60)} min`

### `src/rapid/social.ts`

172 lines · 16 texts on screen

> Rapid Fire social data shared by the arena screens: the inbox (presence, challenge banner, notices), friends and gangs.

> Keeps the player online and the challenge banner fresh while the app is open. Rests during a test, looks rarely
>  during a live match (invitations can't be opened mid-match), and slows down when the server says it is packed.

- L23: `Maths`
- L24: `${Math.floor(s / 60)}:${String(Math.max(0, s % 60)).padStart(2, "0")}`
- L25: `${n}${["th", "st", "nd", "rd"][n % 10 > 3 || Math.floor(n / 10) === 1 ? 0 : n % 10]}`
- L26: `${RF_BASE}/c/${cid}`
- L31: `⚔️ Rapid Fire match on JEELIVE.AI! ${label} · ${room.cards || 30} cards · 20 s each.\nTap to take a seat (app or browser). Join and we become friends:\n${roomLink(room.id)}`
- L32: `${room.revenge ? "🔥 Badla time! Rematch me" : "⚔️ Join my Rapid Fire match"} on JEELIVE.AI! ${label} · ${room.cards || 30} cards · 20 s each.\nTake your seat before the timer runs out: ${roomLink(room.id)}`
- L36: `${code.slice(0, 4)} ${code.slice(4)}`
- L40 · sendWhatsApp(): `Add me on JEELIVE.AI Rapid Fire and let’s see who is faster!\nMy Friend Code: ${prettyCode(code)}\nIn the app: Rapid Fire → Gang → Enter a friend’s code.`
- L156: `${h}h ${String(m).padStart(2, "0")}m`
- L156: `${m}:${String(t % 60).padStart(2, "0")}`
- L161: `${min} min ago`
- L161: `${Math.round(min / 60)} h ago`
- L161: `${Math.round(min / 1440)} d ago`
- L164: `Online`
- L164: `Active ${ago(p.seen_ts)}`
- L164: `Offline`

### `src/rapid/squadArt.ts`

25 lines · 1 texts on screen

> Cheer squad sprites: four poses per dancer. Level 1 ships inside the app; levels 2-4 download from the server the

> first time they are needed (then stay in the image cache), so they never add to the app size.

> `grip`: where each holder pose holds the banner pole (share of the sprite width / height), measured from the art.

- L18 · uri: `${RF_BASE}/art/squad${level}_${who}${i}.webp`

### `src/rapid/ui.tsx`

67 lines · 1 texts on screen

- L52 · accessibilityLabel: `Close`

## Rank's parts (src/rank)

### `src/rank/Bitsat.tsx`

181 lines · 47 texts on screen

> BITSAT on the Rank tab: score in, BITSAT Rank Card out, then every BITS program with its 2026 cutoff and 5-year trend.

- L24: `Pilani`
- L24: `Goa`
- L24: `Hyderabad`
- L25 · label: `All degrees`
- L25 · label: `B.E.`
- L25 · label: `M.Sc.`
- L25 · label: `B.Pharm`
- L56 · setProblem(): `BITSAT score −130 se 390 ke beech poore ank mein daalo.`
- L61 · title: `Your BITSAT score`
- L63: `Score (out of 390)`
- L65 · placeholder: `e.g. 280`
- L65 · accessibilityLabel: `BITSAT score out of 390`
- L67: `BITSAT 2026: 130 sawaal, +3 / −1. Cutoff BITS ki official 2022–2026 list se.`
- L69 · label: `Show`
- L70 · text: `${score} / 390 · BITSAT 2026`
- L75 · title: `BITS programs`
- L76: `clear`
- L78: `All campus`
- L84 · label: `Programs list ki PDF`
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
- L131 · title: `BAS THODA SA DOOR`
- L131 · sub: `Thode aur marks, aur ye programs bhi aapke`
- L135 · title: `BAAKI PROGRAMS`
- L138: `Baaki programs (`
- L149 · a11y: `${item.college}, ${item.program}`
- L156 · label: `CUTOFF`
- L157 · label: `2025 SE`
- L157 · value: `Naya`
- L157 · sub: `naya program`
- L158: `≈ Same`
- L158: `▲ ${d} tough`
- L158: `▼ ${-d} aasaan`
- L158 · sub: `2025: ${item.last}`
- L160 · label: `AAPKA`
- L160 · value: `+${item.gap} chahiye`
- L160 · sub: `score ${score}`
- L161 · value: `${score - item.cutoff} upar`
- L163 · teaser: `2022 se 2026 tak, 5 saal ke cutoff`

### `src/rank/CollegeBranches.tsx`

94 lines · 15 texts on screen

> A college's full branch list inside College compare ("Saari branches dekho"): every branch with its 2026 final closing

> and the marks it needs (normal paper; JEE for the student's category, gender, PwD and state), and a + button that adds

> it to the branch compare (the same list as "Add to Compare" on the College predictor cards).

- L15: `₹${(fee / 100000).toFixed(2)} L`
- L15: `₹${fmt(fee)}`
- L23: `Closing ${fmt(r.final.close)} ${r.rank_type} · ${r.final.label}`
- L23: `${r.seats} seats`
- L28: `Closing ${fmt(r.final.close)} · ${r.final.label}`
- L28: `${r.seats} GM seats`
- L32: `Cutoff ${r.cutoff} · 2026`
- L32: `2025: ${r.history[r.history.length - 2]}`
- L54: `branches · marks = normal paper par 2026 final closing`
- L54: ` (aapke profile ke liye)`
- L56: `Aapke profile par is college mein koi seat nahi khulti.`
- L69: `${r.name} compare se hatao`
- L69: `${r.name} compare mein jodo`
- L76: `branch compare mein · side by side dekho`
- L78: `Kisi bhi branch ka + dabao, wo Branches compare mein jud jayegi.`

### `src/rank/CollegeCard.tsx`

181 lines · 20 texts on screen

> One college in the College predictor lists (JEE, COMEDK, BITSAT) as its own card that reads like a button: the chance

> colour down the left edge, medal + name, type and chance tags, the course, three stat boxes, and a footer saying what is

> inside next to a bright "Cutoff dekho ›" button in the tool's colour. The whole card opens the details. Under it, two

> clear buttons: "Add to Compare" (sky blue, the College compare colour) and "Dream college" (blood red).

> Cards already opened say "Dekha". Until the student has opened any college once, the first card's button breathes and a

> hint above the list says to tap.

- L37 · accessibilityLabel: `${a11y}. Cutoff dekho`
- L60: `${testID}-viewed`
- L61: `Dekha · ${teaser}`
- L70: `${a11y} compare list se hatao`
- L70: `${a11y} compare mein jodo`
- L73: `In Compare`
- L73: `Compare`
- L73: `Add to Compare`
- L76: `${title} dream se hatao`
- L76: `${title} ko dream college banao`
- L80: `Dream ✓`
- L80: `Dream`
- L80: `Dream college`
- L84: `Compare mein juda. College compare tile mein 2–3 ko side by side dekho.`
- L105: `Band karo`
- L105: `Cutoff dekho`
- L119: `${viewed} ${what} dekhe, shabaash!`
- L119: `Kisi bhi ${what} card par tap karo`
- L120: `Aur dekho. Sahi choice wahi jo poora data dekh kar ho.`
- L120: `Har round ka cutoff, seats aur 2025 se trend: sab andar hai.`

### `src/rank/CollegeSearch.tsx`

52 lines · 5 texts on screen

> Search-and-pick sheet for a college (Target marks, College compare): a filter box over a short list, no extra package.

> `header` sits above the box (e.g. an exam switch); `picked` rows show "Juda" and tapping them again takes them off.

- L13: `College ka naam ya shehar likho`
- L13: `Koi college nahi mila. Naam thoda chhota likh kar dekho.`
- L20: `${o.title} ${o.sub} ${o.find ?? ""}`
- L31 · accessibilityLabel: `${o.title}, ${o.sub}${on ? ", juda hua" : ""}`
- L38: `Juda`

### `src/rank/CollegeSheet.tsx`

81 lines · 17 texts on screen

> College detail, opened over the Rank tab: the tapped branch's closing rank in every round (R1 to the last CSAB / JAC round)

> as a ladder, then top branches x every round, seat-path switches and the official link.

- L30: `College`
- L40: `Aapki`
- L46: `Female-only`
- L46: `Gender-neutral`
- L48: `Open`
- L48: `Category`
- L55 · title: ``${chosen.branch}${chosen.degree ? ` (${chosen.degree})` : ""}``
- L58: `Is raaste par 2026 mein koi seat nahi thi.`
- L61: `Kisi bhi branch par tap karo, uska har round upar dikhega. Hara khaana = aapki poori rank range andar, peela = range ka sirf kuch hissa.`
- L61: `CSAB rounds mein CRL dekhi jaati hai.`
- L61: `Upgrade aur Spot round ki rank JAC ne publish nahi ki.`
- L61: ` Aakhri column (${data.y25_label}) pichhle saal ki final closing rank hai.`
- L63: `Show all branches (`
- L66: `Official page kholo (`
- L66: `JoSAA`
- L66: `JAC Delhi`
- L69: `CSAB Special ka official page`

### `src/rank/Comedk.tsx`

235 lines · 48 texts on screen

> COMEDK on the Rank tab: marks or rank in, COMEDK Rank Card out, then GM (All India) college-courses with every round's

> closing rank, the 2025 trend, fee and seats. All data comes from our server (/api/rank/comedk).

- L27 · label: `All`
- L27 · label: `Bengaluru`
- L27 · label: `Other cities`
- L32: `Marks ya rank mein se koi ek daalo.`
- L35: `Rank 1 se 2,00,000 ke beech poore ank mein daalo.`
- L38: `Marks 0 se 180 ke beech poore ank mein daalo.`
- L104: `Rank ${fmt(query.rank)}`
- L104: `${query.marks} / 180 marks`
- L104: `COMEDK 2026 · GM`
- L107 · title: `Your COMEDK score`
- L110: `Marks (out of 180)`
- L112 · placeholder: `e.g. 110`
- L113 · accessibilityLabel: `COMEDK marks out of 180`
- L116: `Rank (rank card se)`
- L118 · placeholder: `e.g. 4500`
- L119 · accessibilityLabel: `COMEDK rank`
- L122: `COMEDK UGET 2026: 180 sawaal, +1 / 0 (negative marking nahi). Sirf GM (All India) seats.`
- L122: ` Dono bhare hain, to Rank se dikhayenge.`
- L127 · label: `Show`
- L135 · label: `Top 50 ki PDF`
- L139: `Data: COMEDK 2026 Round 1–4 cut-off ranks, 2025 final cut-off, 2026 seat matrix & fee (comedk.org). Marks se rank: 3 public analyses (2024–2026).`
- L141 · title: `Branch`
- L141 · allLabel: `All branches`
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
- L192 · row(): `comedk-seat-${(page - 1) * 25 + i}`
- L197: `Page`
- L202 · title: `BAS THODA SA DOOR`
- L202 · sub: `Thode aur marks, aur ye seats bhi aapki`
- L209: `₹${(fee / 100000).toFixed(2)} L`
- L209: `₹${fmt(fee)}`
- L213 · a11y: `${item.college}, ${item.course}`
- L215 · line: ``${item.city ? `${item.city} · ` : ""}GM (All India)``
- L217 · label: `CLOSING`
- L217 · sub: `${item.round} · 2026`
- L218 · trendStat(): `${testID}-trend`
- L219 · label: `FEE / SAAL`
- L219: `${item.seats} GM seats`
- L219: `seats —`
- L222 · teaser: `Har round ka cutoff · fee · seats`

### `src/rank/ComedkSheet.tsx`

64 lines · 8 texts on screen

> COMEDK college detail over the Rank tab: the tapped course's closing rank in every round (R1 to R4) and 2025's final,

> then every GM course of the college x rounds, fee and the official link.

- L14: `₹${fmt(fee)} / saal`
- L14: `${seats} GM seats`
- L31: `College`
- L37 · label: `COMEDK · GM`
- L41: `Aapki`
- L48: `Kisi bhi course par tap karo, uska har round upar dikhega. Hara khaana = aapki poori rank range andar, peela = range ka sirf kuch hissa. — = us round mein GM seat par allotment nahi hua. Aakhri column COMEDK 2025 ki final closing rank hai.`
- L50: `Show all courses (`
- L53: `Official page kholo (COMEDK)`

### `src/rank/Compare.tsx`

177 lines · 27 texts on screen

> College compare (Rank tab tile), two ways:

> Colleges: search any college (JEE Main, COMEDK, BITS campus), add it, and read 2–3 colleges side by side (marks for

> the easiest branch, Computer Science and the toughest branch, branches, seats, fee). Each college opens its full branch

> list ("Saari branches dekho"), and any branch there can be added to the branch compare.

> Branches: 2–3 college-branches (added from a College predictor card or a college's branch list) side by side: round-wise

> closing, final and last year's cutoff, seats, fee and the chance. Everything stays text, so it costs nothing in app size.

- L35 · label: `Colleges · ${colleges.length}`
- L35 · label: `Branches · ${saved.length}`
- L35 · label: `Adv · WBJEE`
- L70 · setHint(): `Ek baar mein 3 branches tak. Pehle kisi ek ka tick hatao.`
- L74 · title: `Branches compare`
- L75: `Abhi koi branch nahi judi. College world ke kisi bhi card par “Add to Compare” dabao, ya Colleges mein kisi college ki “Saari branches dekho” se jodo. Phir yahan 2–3 branches side by side dekho.`
- L76 · label: `College world kholo`
- L79: `Ya college dhoondo, uski branches jodo`
- L84 · title: `Saved branches`
- L84: `chune`
- L89 · accessibilityLabel: `${s.title}, ${s.sub}`
- L101 · label: `${s.title}, ${s.sub} compare se hatao`
- L106: `Compare ke liye kam se kam 2 branches chuno.`
- L112: `Compare + saved list ki PDF`
- L112: `Saved list ki PDF`
- L129 · title: `Side by side`
- L133: `Ye seat 2026 ke data mein nahi mili. Isko dobara save karo.`
- L139 · row(): `Final cutoff`
- L142: `sabse aasaan`
- L144: `Round / saal-wise`
- L144: `Round-wise closing`
- L149: `CRL`
- L152 · row(): `Pichhla saal`
- L156 · row(): `Seats`
- L160 · row(): `Fee / saal`
- L160: `website par *`
- L161 · row(): `Aapka chance`

### `src/rank/CompareColleges.tsx`

228 lines · 42 texts on screen

> College vs college in College compare: a search sheet (JEE Main / COMEDK / BITSAT) adds whole colleges; tick 2–3 to read

> them side by side (entry marks, Computer Science, toughest branch, branches, seats, fee). Each college opens its full

> branch list ("Saari branches dekho"), where any branch can join the branch compare.

- L30 · sub: `${KIND[c.type]?.label ?? c.type} · ${c.city}, ${c.state}`
- L31 · sub: `COMEDK · ${c.city}`
- L31 · opt(): `${c.name} ${c.code}`
- L32 · sub: `${c.programs} programs · BITSAT`
- L37: `PwD`
- L37: `Female`
- L38: `Home state ${p.state}`
- L38: `Home state nahi chuna`
- L76 · setHint(): `Ek baar mein 3 colleges tak. Pehle kisi ek ka tick hatao.`
- L96 · title: `Colleges compare`
- L96: `chune`
- L97 · accessibilityLabel: `College dhoondo aur compare mein jodo`
- L101: `College dhoondo aur jodo`
- L102: `JEE Main · COMEDK · BITSAT, koi bhi college`
- L107: `2–3 college jodo aur side by side dekho: entry ke liye kitne marks, Computer Science kitne par, seats aur fee. Har college ke andar uski saari branches bhi.`
- L112: `Side by side ke liye kam se kam 2 college chuno.`
- L114: `JEE marks aapke liye:`
- L114: `. Badalna ho to College world form mein badlo.`
- L120 · title: `College jodo`
- L124 · label: `JEE Main`
- L124 · label: `COMEDK`
- L124 · label: `BITSAT`
- L140 · accessibilityLabel: `${c.title}, ${c.sub}`
- L152 · label: `${c.title} compare se hatao`
- L155: `${c.title} ki branches band karo`
- L155: `${c.title} ki saari branches dekho`
- L158: `Branches band karo`
- L158: `Saari branches dekho`
- L183: `Cutoff ${s.close}`
- L183: `Closing ${fmt(s.close)} ${s.rank_label}`
- L185 · title: `College vs college`
- L189: `Ye college 2026 ke data mein nahi mila.`
- L194 · row(): `Entry: sabse kam marks`
- L196: `sabse aasaan entry`
- L197: `Aapke profile par koi seat nahi`
- L198 · row(): `Computer Science`
- L199 · row(): `Sabse mushkil branch`
- L200 · row(): `Branches`
- L204 · row(): `Seats`
- L208 · row(): `Fee / saal`
- L208: `${lakh(c.fee[0])} – ${lakh(c.fee[1])}`
- L209: `website par *`

### `src/rank/Cutoff.tsx`

133 lines · 35 texts on screen

> Cut off (Rank tab tile): pick ONE thing, a college or a branch, and read every round's 2026 cut-off.

> College -> all its branches. Branch -> its 100 most wanted college-branches. JEE Main, BITSAT and COMEDK.

> A score is optional: with it only the rows the student can reach stay, tagged Safe, Likely or Borderline.

> The server does all the working out (POST /api/rank/cutoff), so the app and the website always agree.

- L22: `GEN`
- L22: `EWS`
- L22: `OBC-NCL`
- L22: `SC`
- L22: `ST`
- L30 · tab: `College se`
- L30 · pick: `College chuno`
- L30 · hint: `College ka naam ya shehar likho`
- L30 · none: `Koi college nahi mila. Naam thoda chhota likh kar dekho.`
- L31 · tab: `Branch se`
- L31 · pick: `Branch chuno`
- L31 · hint: `Branch likho, jaise CSE ya Mechanical`
- L31 · none: `Koi branch nahi mili. Naam thoda chhota likh kar dekho.`
- L35 · tab: `Campus se`
- L35 · pick: `Campus chuno`
- L35 · hint: `Pilani, Goa ya Hyderabad`
- L35 · none: `Koi campus nahi mila.`
- L36 · tab: `Program se`
- L36 · pick: `Program chuno`
- L36 · hint: `Program likho, jaise Computer Science`
- L36 · none: `Koi program nahi mila. Naam thoda chhota likh kar dekho.`
- L40 · jee: `Category, gender aur home state se seat ka raasta badalta hai, isliye cutoff bhi. Home state se NIT ki Home-state seat aur JAC Delhi ki Delhi seat khulti hai.`
- L41 · comedk: `Sirf GM (All India) seats. COMEDK mein category se cutoff nahi badalta.`
- L42 · bitsat: `BITS round-wise cutoff publish nahi karta, isliye 2022 se 2026 tak ke final cutoff score dikhenge. Category se cutoff nahi badalta.`
- L96 · label: `JEE Main`
- L96 · label: `BITSAT`
- L96 · label: `COMEDK`
- L99 · title: `Kiska cut off dekhna hai?`
- L107 · label: `Female`
- L108 · label: `PwD`
- L109: `Home state`
- L119: `${w.college.pick}: uski har branch ka har round ka cut off dikhega.`
- L119: `${w.branch.pick}: us branch ke top 100 college, har round ke cut off ke saath dikhenge.`
- L120: ` Phir apna score daal kar sirf wahi dekh sakte ho jahan aap eligible ho.`
- L122 · allLabel: `No home state`

### `src/rank/CutoffList.tsx`

180 lines · 37 texts on screen

> The answer of the Cut off tool: the heading, the optional score box ("sirf eligible dikhao"), then one card per row with

> every round's cut-off in small boxes (green = the student's rank is inside that round, amber = on the edge), 25 at a time,

> and the nearest misses under a filtered list.

- L22 · marks: `Marks`
- L22 · percentile: `Percentile`
- L22 · rank: `Rank`
- L33: ``${data.eligible} / ${data.total} ${what} eligible${data.rows.length < (data.eligible ?? 0) ? ` · top ${data.rows.length} dikh rahe` : ""}``
- L34: `Top ${data.limit} of ${data.total} ${what} · sabse zyada demand wale pehle`
- L35: `${data.total} ${what} · ${data.metric === "score" ? "5 saal ke cutoff score" : "har round ki closing rank"}`
- L38: `Pehle apna score daalo.`
- L50: `AAPKA SCORE`
- L54 · label: `${TAG[c].label} ${you.counts[c]}`
- L57: `Hara box = 2026 ka cutoff aap clear karte ho. Peela = kinare par, pakka nahi.`
- L57: `Hara box = us round mein aap andar. Peela = kinare par, pakka nahi.`
- L61: `Score badlo`
- L62: `Sab cutoffs dikhao`
- L65: `Sirf wahi dekhna hai jahan aap eligible ho?`
- L66: `Apna score daalo (optional). Sirf Safe, Likely aur Borderline options bachenge.`
- L75: `Aapki shift ka paper kaisa tha?`
- L81 · label: `Eligible dikhao`
- L86: `Eligible list ki PDF`
- L86: `Cut off list ki PDF`
- L90: `Is score par yahan 2026 mein koi option eligible nahi tha.${data.near.length ? " Neeche dekho, kitna door ho." : ""}`
- L90: `Aapki category, gender aur home state ke liye yahan 2026 ki koi seat nahi thi.`
- L94: `Aur dikhao (`
- L94: `baaki)`
- L97 · title: `BAS THODA SA DOOR`
- L97 · sub: `Thoda aur, aur ye bhi aapke`
- L113: `≈ ${r.need.marks}+ marks (${LEVEL[r.need.level].label} paper)`
- L113: `≈ ${r.need.marks}+ marks / 180`
- L114: `${r.final.label} cutoff: ${r.final.close} / 390`
- L115: `Closing ${r.final.label}: ${fmt(r.final.close)} ${r.rank_type}`
- L115: `${r.seats} seats`
- L115: `₹${fmt(r.fee)} / saal`
- L124: `${r.place} · ${r.path}`
- L140 · accessibilityLabel: `${by === "college" ? r.branch : r.college} ${saved ? "Compare se hatao" : "Compare mein daalo"}`
- L142: `Compare mein`
- L142: `Compare`
- L151 · accessibilityLabel: `${c.label}: ${c.close ? fmt(c.close) : "nahi"}${c.state === "in" ? ", aap andar" : c.state === "edge" ? ", kinare par" : ""}`
- L152: ` · CRL`

### `src/rank/Diamond.tsx`

67 lines · 5 texts on screen

> A brilliant-cut diamond in side view (crown, girdle, pavilion) drawn as faceted SVG: silver-white facets with a few

> catching the card's own colour, and optional sparkles at the tips. DiamondLine is the same stone seen from above,

> drawn in hairlines only, for the quiet watermark on the Rank Card. No image, so it costs nothing in app size.

> viewBox 0 0 100 80: table y=8 (x 30–70), girdle y=30 (x 2–98), culet (50, 78). t = facet takes the card's tint.

- L17: `M${x} ${y - r}Q${x} ${y} ${x + r} ${y}Q${x} ${y} ${x} ${y + r}Q${x} ${y} ${x - r} ${y}Q${x} ${y} ${x} ${y - r}Z`
- L35: `${(100 + r * Math.cos(a)).toFixed(1)},${(100 + r * Math.sin(a)).toFixed(1)}`
- L40: `M${at(46, 22.5 + 45 * k)}L${at(96, 22.5 + 45 * k)}`
- L41: `M${at(72, 45 * k)}L${at(96, 45 * k - 14)}M${at(72, 45 * k)}L${at(96, 45 * k + 14)}`
- L63 · d: `M2 30H98M30 8L18 30L50 78L34 30L43.3 8M70 8L82 30L50 78L66 30L56.7 8M34 30L50 8L66 30`

### `src/rank/InputCard.tsx`

108 lines · 29 texts on screen

> The input part of the Rank tab: marks / percentile, paper level and the optional chips. Shrinks to one line after Show.

> Form -> request body, or a short message saying what to fix.

- L12 · category: `GEN`
- L14: `EWS`
- L14: `OBC-NCL`
- L14: `SC`
- L14: `ST`
- L19: `Marks, percentile ya rank mein se koi ek daalo.`
- L23: `Marks −75 se 300 ke beech poore ank mein daalo.`
- L28: `Percentile 0 se 100 ke beech daalo.`
- L33: `Rank 1 se 20,00,000 ke beech poore ank mein daalo.`
- L40: `All branches`
- L40: `${b.length} branches`
- L58 · title: `Your score`
- L61: `Marks (out of 300)`
- L63 · placeholder: `e.g. 180`
- L63 · accessibilityLabel: `Marks out of 300`
- L66: `Percentile`
- L68 · placeholder: `e.g. 97.4`
- L72: `Rank (CRL), scorecard se`
- L74 · placeholder: `e.g. 12000`
- L74 · accessibilityLabel: `All India Rank, CRL`
- L77: `Ek se zyada bhare hain: sabse pakka number chalega. Pehle Rank, phir Percentile, phir Marks.`
- L77: `Koi ek kaafi hai: marks, percentile ya rank.`
- L80: `Paper`
- L87 · label: `Female`
- L88 · label: `PwD`
- L89: `Home state`
- L93 · label: `Show`
- L94 · allLabel: `No home state`
- L96 · title: `Branch`

### `src/rank/JewelFace.tsx`

44 lines · 0 texts on screen

> The face of each Rank tool tile: the tool's own colour from corner to corner (maroon, indigo, teal, blood red, gold or

> violet) with a faceted diamond in its corner. There is no black in it; the page behind stays black. ToolGrid lays the

> gloss, the glass glint and the running edge over it.

> The chosen tile's diamond is brighter and carries two sparkles.

### `src/rank/Medal.tsx`

54 lines · 0 texts on screen

> List positions as coins: 1-3 are gold, silver and bronze medals with a soft glow, 4 onwards a navy coin with a gold rim.

> One SVG circle pair + a text number, so it costs nothing in app size.

> The top three rows get a soft wash in their medal's colour that fades to the right.

### `src/rank/MetalCard.tsx`

157 lines · 5 texts on screen

> The Rank Card, after a quiet black metal membership card: soft graphite fading to black, one faint diagonal sheen,

> a hairline diamond across its right side, a small diamond mark by the name, sparkle-silver serif with a twinkling glint

> and blood-red hairlines. Gradients, SVG and text only, so it costs nothing in app size.

- L30: `JEELIVE.AI`
- L46 · d: `M${c} 0Q${c} ${c} ${size} ${c}Q${c} ${c} ${c} ${size}Q${c} ${c} 0 ${c}Q${c} ${c} ${c} 0Z`
- L118 · label: `WhatsApp`
- L118 · accessibilityLabel: `Card WhatsApp par bhejo`
- L119 · label: `Shortlist ${saved ?? 0}`

### `src/rank/PdfButton.tsx`

63 lines · 11 texts on screen

> PDF for any Rank list: a green "WhatsApp" (the file goes straight to a friend) and a "PDF" (save / print / any app),

> a spinner while the server draws it, then a one-line result.

> `card` = the Rank card above the list: where the phone allows, its photo goes to WhatsApp together with the PDF.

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

### `src/rank/PercentileChart.tsx`

75 lines · 11 texts on screen

> Percentile chart: 99.9 to 80 percentile, one line open at a time with its 20 most wanted seats.

- L12: `GEN`
- L12: `EWS`
- L12: `OBC-NCL`
- L12: `SC`
- L12: `ST`
- L34 · title: `Percentile chart`
- L40: `PERCENTILE`
- L41: `~ RANK`
- L42: `~ MARKS*`
- L56: `Is percentile par 2026 mein koi seat nahi mili.`
- L61: `*Normal paper mein lagbhag marks. Seats: General list se shuru, bina home state, gender-neutral.`

### `src/rank/ProfileBar.tsx`

147 lines · 36 texts on screen

> "Meri details" at the top of the Rank tab: marks, percentile, rank and category, typed once (all optional).

> Closed it is one baby pink bar ("Add details" + Click, or the saved line + Edit) with a row of lights running round it;

> open it is a small form per exam. Save fills every Rank tool with these values.

- L19: `GEN`
- L19: `EWS`
- L19: `OBC-NCL`
- L19: `SC`
- L19: `ST`
- L24: `${j.marks} marks`
- L24: `${j.pct} percentile`
- L24: `rank ${fmt(Number(j.rank))}`
- L25: `Female`
- L25: `PwD`
- L26: `${p.comedk.marks} marks`
- L26: `rank ${fmt(Number(p.comedk.rank))}`
- L27: `JEE Main: ${jee}`
- L27: `COMEDK: ${comedk}`
- L27: `BITSAT: ${p.bitsat.score}`
- L49: `Meri details: ${profileLine(profile)}. Edit karo`
- L49: `Add details`
- L54: `Meri details`
- L56: `Marks, percentile, rank aur category. Har tool mein pehle se bhare milenge.`
- L58: `Save ho gaya. Har tool mein bhar diya; kisi bhi tool mein alag se badal sakte ho.`
- L62: `Edit`
- L62: `Click`
- L89 · label: `Meri details band karo`
- L90: `Ek baar bharo, sab optional hai. Save karte hi ye har tool mein pehle se bhara milega; kisi bhi tool mein alag se badal sakte ho.`
- L92 · label: `JEE Main`
- L92 · label: `BITSAT`
- L92 · label: `COMEDK`
- L100: `Ek se zyada bhare hain: sabse pakka number chalega. Pehle Rank, phir Percentile, phir Marks.`
- L100: `Jo pata hai wahi bharo, koi ek kaafi hai.`
- L103: `Paper`
- L112: `Home state`
- L119: `COMEDK mein sabki ek hi merit list hai, isliye category nahi lagti. Dono bhare ho to Rank chalegi.`
- L124: `BITSAT mein sirf score chalta hai: percentile, rank aur category nahi lagte.`
- L127 · label: `Save karo`
- L129: `Meri details hatao`
- L131 · allLabel: `No home state`

### `src/rank/RankPredictor.tsx`

252 lines · 40 texts on screen

> Rank predictor (Rank tab, first tile): pick JEE Main or COMEDK, type marks (JEE: category, PwD, paper type) and get the

> expected rank and percentile only. JEE shows all three paper types side by side; COMEDK shows what each analysis says.

> Right under the card: "Is score se colleges dekho" (carries the same score into the College predictor) and WhatsApp.

- L25: `GEN`
- L25: `EWS`
- L25: `OBC-NCL`
- L25: `SC`
- L25: `ST`
- L34: `Marks daalo.`
- L36: `Marks ${min === 0 ? "0" : "−75"} se ${MAX[f.exam]} ke beech poore ank mein daalo.`
- L41: `${q.marks} / 300 marks`
- L41: `${LEVEL[q.level].label} paper`
- L41: `PwD`
- L41: `JEE Main 2026`
- L42: `${q.marks} / 180 marks · COMEDK 2026`
- L110 · label: `JEE Main`
- L110 · label: `COMEDK`
- L112 · title: `Your marks`
- L114: `Marks (out of`
- L117: `e.g. 180`
- L117: `e.g. 110`
- L118 · accessibilityLabel: `Marks out of ${MAX[form.exam]}`
- L122: `Paper`
- L125: `Paper type = aapki shift ka paper kaisa tha (pata na ho to Normal rakho).`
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
- L219: `EXPECTED RANK`
- L222 · label: `PERCENTILE  ${fmtPct(data.percentile)}`
- L225 · title: `3 analyses kya kehte hain`
- L230: `Beech wala andaaza (№`
- L230: `) card par hai; range = sabse achha se sabse kharab andaaza.`

### `src/rank/ResultCard.tsx`

42 lines · 7 texts on screen

> The JEE Main Rank Card: expected rank (CRL) in silver serif, percentile on the blue rule, honest notes and share under it.

- L14: `${result.percentile[0].toFixed(2)} – ${result.percentile[1].toFixed(2)}`
- L17 · badge: `JEE MAIN 2026`
- L19: `YOUR SCORE`
- L25: `EXPECTED RANK · CRL`
- L28 · label: `PERCENTILE  ${pct}`
- L36: `Sirf marks se ye range estimate ka beech ka hissa hai, guarantee nahi.`
- L37: `Category aur PwD rank estimate hain; NTA inki table nahi deta.`

### `src/rank/Rounds.tsx`

154 lines · 22 texts on screen

> Round-wise closing ranks of one college-course: a ladder (R1 to the last round, then last year's final) and the

> branches x rounds grid of the college sheet. Shared by JEE (JoSAA / CSAB / JAC) and COMEDK.

> Every round's closing rank as a blood-red bar; the silver line and soft band are the student's rank (best to worst estimate).

- L26: `ROUND-WISE CLOSING RANK`
- L36: `silver = aapki rank`
- L37: `laal patti = closing rank`
- L46: `${name}: aapki rank ${rounds[sure]} se andar aati hai.`
- L47: `${name}: ${rounds[maybe]} se borderline, aapki range ke andar par pakka nahi.`
- L48: `${name}: aapki rank kisi round ki closing rank tak nahi pahunchi.`
- L57: `2025 mein is seat ka data nahi`
- L57: `JAC ne ye rank publish nahi ki`
- L57: `is round mein allotment nahi`
- L58 · in: `, aapki rank andar`
- L58 · maybe: `, borderline`
- L58 · out: `, aapki rank bahar`
- L60: `aapki rank andar`
- L61: `borderline · aapki range ke andar`
- L62: `aapki rank bahar`
- L63 · accessibilityLabel: ``${label}: ${has ? `closing ${fmt(cell.close!)}` : empty}${state ? said[state] : ""}``
- L69 · width: `${fill * 100}%`
- L71 · left: `${mark! * 100}%`
- L71 · width: `${band * 100}%`
- L72 · left: `${mark * 100}%`
- L76: `open`
- L92: `BRANCH`

### `src/rank/SeatList.tsx`

98 lines · 27 texts on screen

> The JEE college list: a filter panel (college-type segments, branch, PDF), a tap hint, then every college-branch as its

> own card with "Cutoff dekho ›" (25 per page), the pager and the near misses as cards too.

> The 2025 → 2026 stat box of a card (final round, same seat path; a higher closing rank this year = easier): ▼ Aasaan (closing went up), ▲ Tough, ≈ Same; "Naya" when 2025 had no such seat.

- L15: `NIT`
- L15: `IIIT`
- L15: `GFTI`
- L15: `DELHI`
- L19 · label: `2025 SE`
- L19 · value: `Naya`
- L19 · sub: `2025 mein nahi tha`
- L21: `≈ Same`
- L21: `▼ Aasaan`
- L21: `▲ Tough`
- L21 · sub: `${fmt(y25)} → ${fmt(y26)}`
- L32 · a11y: `${seat.college}, ${seat.branch}`
- L37 · sub: ``${seat.branch}${seat.degree ? ` (${seat.degree})` : ""}``
- L39 · label: `CLOSING`
- L39 · sub: `${seat.rank_type} · 2026`
- L40 · label: `ROUND`
- L40 · sub: `jahan seat mili`
- L41 · trendStat(): `${testID}-trend`
- L44 · teaser: `Har round ka cutoff + sab branches`
- L57 · title: `Top college-branch`
- L58: `Top`
- L62 · label: `${k ? k.label : "All"} ${data.reach?.[s] ?? data.counts[s] ?? 0}`
- L72: `Is filter mein 2026 ki koi seat aapki rank tak nahi gayi. Branch ya segment badal kar dekho.`
- L75 · card(): `rank-seat-${(page - 1) * 25 + i}`
- L80: `Page`
- L85 · title: `BAS THODA SA DOOR`
- L85 · sub: `Thode aur marks, aur ye seats bhi aapki`

### `src/rank/ShortlistSheet.tsx`

98 lines · 10 texts on screen

> "Meri shortlist": every college-branch added to Compare (JEE, COMEDK, BITS) in one sheet, with remove, PDF and WhatsApp share.

> WhatsApp sends a Shortlist card photo (drawn off screen, in the Rank card's black metal) with a short caption.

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

### `src/rank/TargetMarks.tsx`

298 lines · 58 texts on screen

> Target marks (Rank tab tile): pick a college and see, branch by branch, how many marks 2026's closing rank needed —

> JEE Main per paper type and round, COMEDK as the range of the 3 analyses, BITSAT straight from the official cutoff.

> Loads once per screen and caches through re-renders.

- L24: `GEN`
- L24: `EWS`
- L24: `OBC-NCL`
- L24: `SC`
- L24: `ST`
- L77 · label: `JEE Main`
- L77 · label: `BITSAT`
- L77 · label: `COMEDK`
- L87: `College chuno`
- L119 · sub: `${KIND[c.type].label} · ${c.city}, ${c.state}`
- L121 · title: `Aapki details`
- L126 · label: `Female`
- L127 · label: `PwD`
- L128: `Home state`
- L131: `Home state se NIT ki Home-state seat aur JAC Delhi ki Delhi seat khulti hai.`
- L135: `branches · tap karo, har round ka target`
- L136 · label: `Is college ki PDF`
- L137: `Aapke category / state / gender ke liye is college mein 2026 ki koi seat nahi thi.`
- L140: `College chuno, phir har branch ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`
- L141 · allLabel: `No home state`
- L151 · accessibilityLabel: `${r.branch}: Normal paper ${f.marks.normal} marks`
- L155: `Closing`
- L155: ` · ${r.seats} seats`
- L159: `marks · Normal`
- L162: `Tough paper`
- L162: `+ · Easy paper`
- L162: `percentile`
- L177 · head(): `Round`
- L186: `Marks = us round ki closing tak pahunchne ke liye.`
- L186: ` CSAB rounds CRL par band hote hain.`
- L187: `* JAC ne Upgrade / Spot round ki rank publish nahi ki.`
- L196: `Karnataka`
- L198 · title: `College`
- L200: `Sirf GM (All India) seats. COMEDK mein category se cutoff nahi badalta.`
- L204: `College chuno, phir har course ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`
- L210 · label: `COMEDK · GM`
- L211: `courses · tap karo, har round ka target`
- L221 · accessibilityLabel: `${r.course}: lagbhag ${f.mid} marks`
- L224: `· GM`
- L229: `marks / 180`
- L232: `3 analyses ki range:`
- L232: `marks`
- L235: `ROUND`
- L236: `CLOSING`
- L237: `MARKS`
- L242: `${c.mid} (${c.marks[0]}–${c.marks[1]})`
- L242: `allotment nahi`
- L252 · title: `Campus`
- L254: `Pilani`
- L254: `Goa`
- L254: `Hyderabad`
- L254: `All campuses`
- L258 · title: `BITSAT target`
- L258: `score /`
- L259 · label: `Target list ki PDF`
- L266: `${y}: ${r.history[k] ?? "—"}`
- L267: `Safe target`
- L271: `2026 cutoff`

### `src/rank/ToolGrid.tsx`

85 lines · 17 texts on screen

> The Rank tab's six tools as Home-style tiles, two per row, on the black page.

> Every tile is its tool's own colour (maroon, indigo, teal, blood red, gold, violet) with a diamond in the corner, a soft

> gloss, a glass glint that crosses from corner to corner and three matching colours running round its edge.

> The chosen tile glows in its form's bright colour, and that colour and white run round its thicker edge: the same colour

> the form below wears.

- L21 · title: `RANK WORLD`
- L21 · value: `marks se rank`
- L22 · title: `CUT OFF`
- L22 · value: `college / branch`
- L22 · badge: `NEW`
- L23 · title: `TARGET MARKS`
- L23 · value: `college ke liye`
- L24 · title: `COLLEGE WORLD`
- L24 · value: `colleges + cutoffs`
- L25 · title: `COLLEGE COMPARE`
- L25 · value: `side by side`
- L26 · title: `DREAM COLLEGE`
- L26 · value: `kitne marks door`
- L36: `${colleges} college`
- L36: `${saved} branch`
- L37: `${dreams} dream chune`
- L47 · accessibilityLabel: `${t.title}. ${value}`

### `src/rank/XLists.tsx`

160 lines · 36 texts on screen

> JEE Advanced and WBJEE in Cut off, Target marks and College compare.

> Cut off: one college's every branch, or one branch's 100 most wanted college-branches, round by round (a score adds the chance).

> Target marks: one college, every branch: the marks its 2026 closing rank needed, round by round.

> College compare: 2-3 colleges side by side for the student's seat path (toughest, Computer Science, easiest branch).

- L24 · sub: `${c.kind} · ${c.city} · ${c.programs} branches`
- L46 · sub: `Top 100 college-branch`
- L49 · title: `Kiska cut off dekhna hai?`
- L50 · label: `College se`
- L50 · label: `Branch se`
- L51: `College chuno`
- L51: `Branch chuno`
- L54: `Score optional hai: daaloge to har row par Safe / Likely / Borderline aur aapke rounds dikhenge.`
- L56 · label: `Cut off dikhao`
- L59: `rows`
- L61: `Aapki details ke liye yahan 2026 ki koi seat nahi thi.`
- L63: ``${r.branch}${r.degree ? ` (${r.degree})` : ""}``
- L63: `${r.branch} · ${r.kind} · ${r.place}`
- L68: `College chuno: uski har branch ka har round ka cut off dikhega.`
- L68: `Branch chuno: us branch ke top 100 college, har round ke cut off ke saath.`
- L70: `College ka naam ya shehar likho`
- L70: `Branch likho, jaise Computer`
- L90 · title: `Aapki details`
- L93: `Marks = JEE (Advanced) 2026 ki official report se, us list ki closing rank par.`
- L93: `Marks = 3 public analyses ka beech wala andaaza (WBJEEB marks-rank publish nahi karta).`
- L97: `branches · tap karo, har round ka target`
- L98: `Aapki details ke liye is college mein 2026 ki koi seat nahi thi.`
- L105: `College chuno, phir har branch ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`
- L130: ` · ${s.need}+ marks`
- L133 · title: `${m.name} colleges`
- L137 · label: `Compare se hatao`
- L139: `Ek aur college jodo`
- L139: `College jodo`
- L140: `Compare ke liye kam se kam 2 college chuno.`
- L143 · title: `Side by side`
- L145: `Sabse tough branch`
- L145: `Computer Science`
- L145: `Sabse aasaan branch`
- L145: `Branches`
- L148: `College nahi mila`
- L150: ` (CS ${c.cs_count})`

### `src/rank/XParts.tsx`

146 lines · 20 texts on screen

> Shared pieces of the JEE Advanced / WBJEE tools: the details form (category, PwD, gender or West Bengal domicile,

> TFW, score boxes), round-by-round closing cells and one college-branch row. Text only, in the dark Rank look.

> The exam's colleges, branches and rules (loaded once per app run).

- L34 · label: `PwD`
- L35 · label: `Female`
- L36 · label: `West Bengal domicile`
- L37 · label: `TFW eligible`
- L49: `e.g. 180`
- L49: `e.g. 120`
- L51 · placeholder: `e.g. 4500`
- L54 · label: `${cat} rank (optional)`
- L55 · placeholder: `rank card se`
- L56 · label: ``${p.category === "GEN" ? "CRL-PwD" : `${cat}-PwD`} rank (optional)``
- L58 · label: `JEE Main CRL (optional)`
- L59 · placeholder: `JEE Main seats ke liye`
- L61: `Dono bhare hain, to rank se dikhayenge.`
- L73: `+ marks`
- L94: `Final`
- L94: ` · ${trend}: ${fmt(row.y25)}`
- L99 · accessibilityLabel: `${title}, ${sub}`
- L108: `rank se`
- L108: `marks / ${max}`
- L117: `Is score se koi rank list nahi bani.`

### `src/rank/XTools.tsx`

196 lines · 36 texts on screen

> JEE Advanced and WBJEE in the Rank predictor and the College predictor.

> Rank predictor: marks -> every rank list the student is on (JEE Advanced: official 2026 report tables; WBJEE: 3 public analyses).

> College predictor: details + score -> the college-branches in reach (Safe / Likely / Borderline), "bas thoda sa door" ones,

> and any college's every branch, round by round. The server does all the working out (/api/rank/x/...).

- L33 · badge: `${m.name.toUpperCase()} ${m.year}`
- L34: `YOUR SCORE`
- L38: `${r.from_marks ? "EXPECTED" : "YOUR"} ${r.main.label.toUpperCase()}`
- L38: `RANK LIST`
- L39: `List mein nahi`
- L44 · label: `${r.in_reach} OF ${r.total} COLLEGE-BRANCH IN REACH`
- L63: `Marks daalo.`
- L68 · title: `Your marks`
- L72 · label: `Predict rank`
- L73: `${q.marks} marks · ${m.name}`
- L77 · label: `Is score se colleges dekho`
- L80 · title: `3 analyses kya kehte hain`
- L86 · title: `Rank list mein aane ke liye`
- L89: `+ marks`
- L91: `JEE (Advanced) 2026 report: har list ke aakhri rank ke marks.`
- L125 · title: `Your ${m.name} score`
- L130 · label: `Show`
- L135: `In reach = Safe + Likely + Borderline (Borderline pakki nahi).`
- L136 · title: `Top college-branch`
- L136: `Top`
- L138: `All`
- L142: `Is filter mein 2026 ki koi seat aapki rank tak nahi gayi. Branch ya filter badal kar dekho.`
- L143 · row(): `xc-seat-${(page - 1) * 25 + i}`
- L147: `Page`
- L151 · title: `BAS THODA SA DOOR`
- L151 · sub: `Thode aur marks, aur ye seats bhi aapki`
- L156: `Data:`
- L157 · title: `Branch`
- L157 · allLabel: `All branches`
- L164 · accessibilityLabel: `${it.college}, ${it.branch}. Har round ka cutoff`
- L174: `· closing`
- L174: ` · ${trend}: ${fmt(it.y25)}`
- L176: `Har round ka cutoff ›`
- L184: `College`
- L187: `branches`
- L189 · title: ``${r.branch}${r.degree ? ` (${r.degree})` : ""}``

### `src/rank/accent.tsx`

54 lines · 0 texts on screen

> Each Rank tool's form colour: Rank predictor maroon, Cut off teal, Target marks lime, College predictor

> blood red, College compare sky blue. The chosen tile glows in it and the form below wears it (running edge, glossy header band,

> chosen chips, fields and the main button), so the student sees at once which form belongs to the tile they tapped.

> ink = the colour (fills), on = text on it, text = the colour for words, icons and tile glow on black.
>  edge = the colours that run round the form; gloss / glint = the shine on its header band.
>  bar = the score bar after Show in its own look (College predictor: shining purple), with the Edit button in `ink`.

> The tool's colour, but only inside its form panel.

### `src/rank/api.ts`

208 lines · 6 texts on screen

> Rank tab data: everything comes from our server (/api/rank), nothing is bundled in the app.

> Indian grouping: 107693 -> 1,07,693.

- L51: `GET`
- L51: `POST`
- L58: `Rank abhi load nahi hua. Retry dabao.`
- L62: `Network kamzor hai. Retry dabao.`
- L119: `${r[0].toFixed(2)} – ${r[1].toFixed(2)}`
- L207: `${fmt(r[0])} – ${fmt(r[1])}`

### `src/rank/colleges.ts`

38 lines · 0 texts on screen

> Whole colleges added to College compare (college vs college), kept on the phone like the saved branches. Newest first.

> key = JEE institute number, COMEDK code or BITS campus (what the server's college compare needs).

### `src/rank/compareKit.tsx`

38 lines · 0 texts on screen

> Shared look of the College compare tables (branch vs branch, college vs college). Every column fits on the phone

> (no sideways scroll): a full-width label line, then one row of 2–3 equal cells, so each row grows to its tallest cell

> and the columns always stay level. `best` = the column to highlight (the easiest choice).

### `src/rank/controls.tsx`

225 lines · 5 texts on screen

> Small text-only building blocks of the dark Rank tab: section panel, switch, colour tag, toggle chip, remove button and a list picker.

> Section title in the Rank Card's voice: a blood-red hairline, then widely tracked silver caps.

- L31: `${testID}-head`
- L120: `Edit`
- L123 · accessibilityLabel: `${text}. Edit karke doosra number dekho`
- L129: `Doosra number dekhna hai?`
- L182 · accessibilityLabel: `Done`

### `src/rank/pdf.ts`

93 lines · 5 texts on screen

> White A4 PDFs of the Rank lists. The server draws them (so the app does not grow); the phone saves the file and

> either opens the share sheet (Drive, Files, Print...) or goes straight into WhatsApp with the file attached.

- L11: `PDF nahi bani. Network check karke dobara try karo.`
- L12: `JEELIVE-Rank-Card.png`
- L25: `Network kamzor hai. Dobara try karo.`
- L31: `JEELIVE-Rank.pdf`
- L53: `Is phone par PDF share nahi ho paayi. Dobara try karo.`

### `src/rank/profile.ts`

160 lines · 23 texts on screen

> "Meri details" (top of the Rank tab): the student's score and category, typed once. Saving it writes those values into

> every Rank tool's saved form as that tool's starting values. After that each tool is edited on its own: the edit stays

> in that tool and the profile is not touched, until the student saves the profile again.

> Typed text -> the number, null when the box is empty, or the line saying what to fix.

- L20 · category: `GEN`
- L34 · label: `Marks / 300`
- L34 · hint: `e.g. 180`
- L34 · bad: `JEE Main marks −75 se 300 ke beech poore ank mein daalo.`
- L35 · label: `Percentile`
- L35 · hint: `e.g. 97.4`
- L35 · bad: `Percentile 0 se 100 ke beech daalo.`
- L36 · label: `Rank (CRL)`
- L36 · hint: `e.g. 12000`
- L36 · bad: `JEE Main rank 1 se 20,00,000 ke beech poore ank mein daalo.`
- L39 · label: `Marks / 180`
- L39 · hint: `e.g. 110`
- L39 · bad: `COMEDK marks 0 se 180 ke beech poore ank mein daalo.`
- L40 · label: `COMEDK rank`
- L40 · hint: `e.g. 4500`
- L40 · bad: `COMEDK rank 1 se 2,00,000 ke beech poore ank mein daalo.`
- L43 · label: `Score / 390`
- L43 · hint: `e.g. 280`
- L43 · bad: `BITSAT score −130 se 390 ke beech poore ank mein daalo.`
- L64: `EWS`
- L64: `OBC-NCL`
- L64: `SC`
- L64: `ST`

### `src/rank/profileSync.ts`

64 lines · 0 texts on screen

> "Meri details" for one account, the same on the phone and on jeelive.ai (owner, 28 Nov 2026: "Haan, dono jagah ek",

> and kept by the WEBSITE with the student's account: "website se kyu call nahi kr skte?"). The website's door, asked in

> memory/APP_REPLY_V5.md (part 3); the app reaches it through its usual relay with the student's own session:

> GET /api/profile/rank-details                       -> { "rank_details": <profile> | null, "at": <ms, 0 = never> }

> PUT /api/profile/rank-details  { "rank_details": <profile> | null, "at": <ms> }  -> the same answer

> <profile> = { at, jee: { marks, pct, rank, level, category, female, pwd, state }, comedk: { marks, rank }, bitsat: { score } }

> (the browser's rank.profile.v1 shape). null + at = emptied at that time ("Meri details hatao").

> The newer side wins, by `at`, except the student's own change on this phone: it always goes up (stamped just after

> the account's copy, so a phone whose clock is behind does not lose it), also when it was made without a line (it

> waits, marked, for the next look). Signed out, or before the door exists (404), everything stays on the phone exactly

> as before; a missing door is asked for again after 6 hours. Another account's details on this phone never go to an

> account, and a profile typed before signing in goes to the account only when the account has none yet.

> On opening the Rank tab (at most every 5 minutes) and right after the student's own save or removal (`own`).
>  Never throws.

### `src/rank/share.ts`

77 lines · 32 texts on screen

> What goes out when a Rank card is shared: the card's photo (see src/shareCard.ts) with a short caption and the student's

> own link. `fallback` is the full text, used where a photo cannot be made (an older app build, a browser without sharing).

- L9: `2026 ke data par estimate, guarantee nahi.`
- L10: `Apna rank aur college free mein dekho 👉 ${link}`
- L12: `${r.percentile[0].toFixed(2)} – ${r.percentile[1].toFixed(2)}`
- L20: `Expected percentile: ${pctText(r)}`
- L28 · pack(): `JEELIVE-Rank-Card.png`
- L28: `🎯 Mera JEELIVE.AI Rank Card · JEE Main 2026`
- L28: `Expected rank (CRL): ${fmtRange(r.crl)}`
- L36 · pack(): `JEELIVE-BITSAT-Card.png`
- L36: `🎯 Mera JEELIVE.AI Rank Card · BITSAT 2026`
- L36: `Score: ${r.score} / ${r.max}`
- L37: `2026 cutoff se ${r.cleared_all} / ${r.total_all} BITS programs clear`
- L42: `${r.in_reach} / ${r.total} GM college-course pahunch mein`
- L48 · pack(): `JEELIVE-COMEDK-Card.png`
- L48: `🎯 Mera JEELIVE.AI Rank Card · COMEDK 2026`
- L49: `${r.from_marks ? "Expected rank" : "Rank"} (GM): ${fmtRange(r.rank)}`
- L53 · pack(): `JEELIVE-Rank-World.png`
- L53: `🎯 Mera JEELIVE.AI Rank World · COMEDK 2026`
- L54: `Expected rank: ${fmtRange(d.rank)}`
- L54: `Percentile: lagbhag ${fmtPct(d.percentile)}`
- L56: `🎯 Mera JEELIVE.AI Rank World · JEE Main 2026`
- L56: `Rank (CRL): ${fmtRange(r.crl)}`
- L57: `Percentile: ${fmtPct(r.percentile)}`
- L58: `${r.cat_rank.label}: ${fmtRange(r.cat_rank.range)}`
- L59: `${r.pwd_rank.label}: ${fmtRange(r.pwd_rank.range)}`
- L60: `Paper type ke hisaab se:`
- L61: `${LEVEL[l.level].label}: ${fmtPct(l.percentile)} percentile · rank ${fmtRange(l.crl)}`
- L69 · pack(): `JEELIVE-Shortlist.png`
- L69: `⭐ Meri college shortlist (JEELIVE.AI)`
- L69: `${list.length} colleges, 2026 cutoff ke saath`
- L74: `🎯 Mera JEELIVE.AI Rank World · ${name} 2026`
- L75: `${r.main.label}: ${fmtRange(r.main.range)}`
- L75: `${l.label}: ${fmtRange(l.range)}`

### `src/rank/shortlist.ts`

77 lines · 8 texts on screen

> Saved college-branches (JEE, COMEDK, BITS programs) for College compare and the shortlist, kept on the phone so they open

> instantly and offline. Added from a College predictor card ("Add to Compare") or from a college's branch list in Compare.

> `jee` = how the server finds a JEE seat added from a college's branch list (a predictor card carries the full `seat`).

- L41 · sub: ``${s.branch}${s.degree ? ` (${s.degree})` : ""}``
- L42 · line: `Closing ${fmt(s.close)} ${s.rank_type} · ${s.round} · ${s.path}`
- L46 · line: `BITSAT 2026 cutoff ${b.cutoff} / 390`
- L58 · sub: ``${r.branch}${r.degree ? ` (${r.degree})` : ""}``
- L59 · line: `Closing ${fmt(r.final.close)} ${r.rank_type} · ${r.final.label} · ${r.path}`
- L63 · line: `COMEDK 2026 closing ${fmt(r.final.close)} · ${r.final.label} · GM`
- L66 · line: `BITSAT 2026 cutoff ${r.cutoff} / 390`
- L75 · line: `COMEDK 2026 closing ${fmt(c.close)} · ${c.round} · GM`

### `src/rank/tones.ts`

41 lines · 23 texts on screen

> Colour coding for the Rank tab: chance tags, college types, paper level and the three section strips.

- L7 · label: `Safe`
- L8 · label: `Likely`
- L9 · label: `Borderline`
- L13 · label: `NIT`
- L14 · label: `IIIT`
- L15 · label: `GFTI`
- L16 · label: `Delhi`
- L20 · label: `Tough`
- L21 · label: `Normal`
- L22 · label: `Easy`
- L25 · GEN: `General`
- L25 · EWS: `EWS`
- L25: `OBC-NCL`
- L25 · SC: `SC`
- L25 · ST: `ST`
- L28 · ios: `Georgia`
- L28 · default: `Georgia, 'Times New Roman', serif`
- L31 · label: `Pilani`
- L32 · label: `Goa`
- L33 · label: `Hyderabad`
- L37 · label: `JEE`
- L38 · label: `BITSAT`
- L39 · label: `COMEDK`

### `src/rank/xApi.ts`

100 lines · 9 texts on screen

> JEE Advanced and WBJEE on the Rank tab: every number comes from our server (/api/rank/x/{adv|wb}/...), nothing is bundled.

> One saved set of details per exam (category, PwD, gender / West Bengal domicile, TFW, score) is shared by all five tools,

> so a student types it once and every tool answers for the same student.

- L9 · label: `JEE Adv`
- L9 · label: `WBJEE`
- L50 · category: `GEN`
- L86: `Category rank`
- L86: `PwD rank`
- L86: `JEE Main rank`
- L87: `${label}: 1 se upar poora ank daalo.`
- L90: `Marks ${m.score.marks_min} se ${m.max_marks} ke beech poore ank mein daalo.`
- L97: `Marks ya rank mein se koi ek daalo.`

## The browser arena's switches

### `src/arenaGate.tsx`

22 lines · 0 texts on screen

> In the browser arena (Rapid Fire only) a screen outside Rapid Fire is never even mounted, so it draws and reads

> nothing, while the guard in app/_layout.tsx sends the student to the lobby (testing agent, iteration 193: a typed

> /api/arena/(tabs) or /api/arena/live used to mount Home or Live for a moment and read the website). The same holds for

> a Rapid Fire guest anywhere (src/guestMode.ts). For everyone else every screen is mounted exactly as before.

### `src/arenaMode.ts`

53 lines · 2 texts on screen

> The browser arena: the web build served by our server under /api/arena, Rapid Fire only.

- L29: `Rapid Fire · JEELIVE.AI`
- L32: `html{background:${arena.bg} radial-gradient(ellipse at 50% 0,${arena.bgTop},${arena.bg} 55%,${arena.bgDeep});min-height:100%} ⏎ body{max-width:${COLUMN}px;width:100%;margin:0 auto!important;transform:translateZ(0);box-shadow:0 0 80px ${arena.vignette}}`

## Stories (app/stories, src/stories, and the shine its cards use)

### `app/stories/[id].tsx`

54 lines · 0 texts on screen

> One of Home's stories, full screen (src/stories). Closing goes back to where it was opened; a story's button opens

> its feature in the viewer's place, so Back from there returns to Home. The row and the 12-hour edition are read once,

> so a change the owner saves meanwhile never reorders the stories under the student's thumb, and a story being watched

> at 12 o'clock does not change half-way (the new edition shows the next time the viewer opens). A link to a story that

> is not in the row (an old or mistyped one) goes to Home.

### `src/analysis/Shine.tsx`

141 lines · 2 texts on screen

> The shine of the Analysis screen's section pills and report card, of My Tests' tabs, of the All India cards and of the

> Rank tab's tool tiles and forms: a running coloured edge, a soft gloss on the upper half and a glass glint that crosses

> on the diagonal. A face given two `tones` also keeps changing them over; a face with its own `backdrop` is never

> recoloured. Same engine as Rapid Fire's glitter ring: CSS animations on the UI thread (plain CSS on the web), moving

> and fading only, so the screen stays light.

> Under Reduce Motion, or while the screen is covered or hidden, everything rests and the edge is a still coloured slope.

> On a phone that cannot keep up it calms by itself (./smooth.ts): only the glint crosses, or nothing moves.

> Wraps a face in the running coloured edge and gives it the gloss and the glint.
> `tones` = the face's own colours, corner to corner (they change places as time passes); a face that already has its own
> picture passes it as `backdrop` and is left exactly as it is. `edge` = the colours that run round it (the five by
> default; a face with `ring` 0 has no edge); `gloss` and `glint` are each drawn only when given; `face` = how the face
> lays out what is inside it; `band` = how wide the glint is; `corner` = the glint goes
> from one corner to the opposite one (for a big card); `fill` = stretch to the height of the row it sits in; `delay`
> staggers neighbours; `rest` holds everything still; `dots` = a dotted edge: the rim is painted in this colour and the
> running colours show only through a row of round holes in it, like a string of lights.

- L29: `M12 0 C12.8 7 17 11.2 24 12 C17 12.8 12.8 17 12 24 C11.2 17 7 12.8 0 12 C7 11.2 11.2 7 12 0 Z`
- L51 · rotate: `${Math.round(Math.atan2(rh, rw) * 180 / Math.PI)}deg`

### `src/stories/Glow.tsx`

51 lines · 0 texts on screen

> The two big soft lights that drift very slowly over a story's world (Stories 2.0, plan/plan.md "jewel-box"). Drawn,

> never a picture; they only move and never change size, so the page stays light. Still under Reduce Motion, on a phone

> that cannot keep up, while the viewer is not in front (useStill), or on a story that is not the one in front (rest).

### `src/stories/JewelCard.tsx`

116 lines · 0 texts on screen

> A live story's slide as a jewel tile (Stories 2.0, plan/plan.md "jewel-box"): the Rank tab's tile family made big. The

> story's two colours from corner to corner (a Rank slide: that tool's own jewel, with the diamond in its corner), gloss

> on the upper half, a glint that crosses corner to corner, and a thin edge of the story's colours that keeps running.

> A title that starts with a number shows that number big, counting up from 0. The card rises 12 points as it comes.

> Reduce Motion or a phone that cannot keep up: everything still (Shine and useLowMotion decide, as on the Rank tab).

> The rise runs only on the story in front: measured on a turned side of the cube (a neighbour drawn ahead), the web

> kept that squeezed width on the card, so the card is drawn afresh (no rise) there and rises once it is in front.

> "30 asli papers" → 30 and "asli papers"; a title without a leading number has no big number.

### `src/stories/Ring.tsx`

78 lines · 1 texts on screen

> The moving ring of a story not opened today (plan SR1, Instagram look): Instagram's five ring colours blended into one

> smooth gradient, no gaps, turning in one continuous circle; a glossy sheen on the face and a light ray that crosses

> from the upper corner to the lower one now and then. All rings share one clock (two shared values on the UI thread:

> no re-renders); it stops while Home is not in front, while the app is in the background, and never starts when the

> phone asks for reduced motion (the ring then stands still, same colours).

- L41 · rotate: `${clock.spin.get() * 360}deg`

### `src/stories/SlideCard.tsx`

27 lines · 0 texts on screen

> The body of one slide, between the story's name and its two buttons: a live story's jewel tile

> (src/stories/JewelCard.tsx) or a coming-soon story's picture, gold pill and exam date (src/stories/SoonCard.tsx).

> Drawn (the picture aside), so a slide is ready the moment its numbers are. Its room: below the bars and the name

> (72 + the top inset) and above the two buttons (136 + the bottom inset, the viewer's foot, and 8 to spare).

> front: this story is the one in front (its neighbours are drawn on the cube's turned sides).

### `src/stories/SoonCard.tsx`

86 lines · 10 texts on screen

> A coming-soon story's slide (Stories 2.0, plan/plan.md pocket 5): on top (about 45% of the page) the exam's picture,

> with rounded corners, melting into the page's colour below; until the picture has arrived (it is kept on the phone

> after the first time) a drawn scene in the story's colours stands in its place, never an empty box. Below it

> "IT'S COMING SOON" in a shining gold pill with soft sparkles ("IT'S TODAY" on the day, none once it is over), the

> exam's name in big letters, and its date: the days

> to go as the biggest number, "today", "over", or "not announced yet". The words are all the app's own; the picture

> has none.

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

### `src/stories/StoriesRail.tsx`

65 lines · 2 texts on screen

> Home's Stories row (plan/plan_contacts_stories.md, B1; Stories 2.0 plan/plan.md §1): the nine stories in the owner's

> order, each a round ring that opens its story full screen. Moving 5-colour ring = not opened in this 12-hour edition

> (all nine, "Jaldi aa raha" ones too, with their badge), grey = opened. At 12 o'clock the rings light up again in

> place. Its height never changes, so Home never jumps; the built-in row is drawn until our server's order arrives.

- L41 · accessibilityLabel: `${story.name} story${soon ? ", jaldi aa raha" : ""}${seen ? "" : ", nayi"}`
- L45: `JALDI`

### `src/stories/StoryPage.tsx`

114 lines · 0 texts on screen

### `src/stories/Viewer.tsx`

208 lines · 5 texts on screen

> The full-screen stories, Instagram's way: tap right = next, tap left = back, hold = pause, swipe sideways = the next

> story with a cube turn, swipe down = close, swipe up = the slide's button. Every move runs on the UI thread; only the

> story in front and its two neighbours are drawn.

- L135: `${story.name}: ${slide?.title ?? ""}`
- L136 · label: `Agli slide`
- L136 · label: `Pichhli slide`
- L147 · accessibilityLabel: `Story band karo`
- L188 · rotateY: `${Math.max(-1, Math.min(1, p)) * 90}deg`

### `src/stories/config.ts`

136 lines · 7 texts on screen

> Home's Stories row (plan/plan_contacts_stories.md). Our server (GET /api/app/stories, backend/stories.py) orders,

> names and switches the nine stories; the app knows what each one opens. Until the server has answered once, the

> built-in row is drawn, so Home never jumps; after that the last answer is kept on the phone.

> The row in the owner's order, without the hidden ones.

- L64 · label: `Rapid Fire kholo`
- L65 · label: `Papers dekho`
- L66 · label: `Mocks kholo`
- L67 · label: `Bloodline kholo`
- L68 · label: `Wing Fire kholo`
- L69 · label: `Chapters kholo`
- L77: `stories ${r.status}`

### `src/stories/edition.ts`

90 lines · 0 texts on screen

> Stories 2.0, pocket 1 (plan/plan.md §1): one 12-hour edition for every student, starting at 00:00 and 12:00 India

> time. Our server says which edition it is and what time it is, in the same answer that brings the row

> (GET /api/app/stories). The phone keeps the difference from its own clock, so a phone with a wrong clock, or one that

> is offline, still shows the right edition. Once the server's time is known the edition never goes back. While the

> row is on screen a timer turns the edition over at 12 o'clock, so the rings light up again in place.

> Our server's answer: its time (ms) and edition, and when this phone sent the request and got the answer.

### `src/stories/examDate.ts`

28 lines · 13 texts on screen

> Stories 2.0, pocket 5 (plan/plan.md): an exam's date on its coming-soon story, by India's calendar and our server's

> clock (src/stories/edition.ts), so a phone with a wrong clock still counts right. Four states: not announced yet

> (no date: the owner has not written one), so many days to go, the exam is today, the exam is over.

- L5: `Jan`
- L5: `Feb`
- L5: `Mar`
- L5: `Apr`
- L5: `May`
- L5: `Jun`
- L5: `Jul`
- L5: `Aug`
- L5: `Sep`
- L5: `Oct`
- L5: `Nov`
- L5: `Dec`
- L19 · date: `${d} ${MONTHS[mo - 1]} ${y}`

### `src/stories/parts.ts`

221 lines · 117 texts on screen

> Each live story's content (Stories 2.0, plan/plan.md §2): its hero, the half-done thing if any, and its spotlight

> pool, from the same reads (and the same keys) as the screens they open, so what Home already warmed shows at once and

> a tap lands on a screen that is already filled. A pool holds only what this student has data for, so a spotlight is

> never empty; with nothing done yet the words are a first step instead.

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
- L43 · label: `Dost`
- L43 · label: `Online`
- L51: `${p.exam_date} · Shift ${p.shift}`
- L65 · eyebrow: `SABSE NAYE PAPERS`
- L65: `JEE Main ${years[0]}`
- L65: `Naye papers`
- L65 · sub: `${p.count} sawal · ${p.minutes} min`
- L66 · eyebrow: `SAAL-WISE`
- L66 · title: `${years.length} saal ke papers`
- L66 · subtitle: `Har saal ki har shift, asli paper.`
- L69 · eyebrow: `AAJ KA PAPER`
- L69 · subtitle: `${p.count} sawal · ${p.minutes} min · ${p.maximum} marks`
- L71 · eyebrow: `KITNE KIYE`
- L71: `${done} papers kiye`
- L71: `Abhi 0 papers kiye`
- L71: `Baaki papers bhi pakdo.`
- L71: `Pehla paper aaj shuru karo.`
- L72 · label: `Kiye`
- L72 · label: `Baaki`
- L72 · label: `Papers`
- L75 · eyebrow: `JEE MAIN · ASLI PAPERS`
- L75 · title: `${d.total} asli papers`
- L76: `Pehla paper shuru karo. Har shift ka asli paper.`
- L76: `${years[years.length - 1]} se ${years[0]} tak, har shift ka paper.`
- L76: `Har shift ka asli paper.`
- L77 · label: `Saal`
- L79 · eyebrow: `ADHOORA PAPER`
- L79 · subtitle: `Jahan chhoda tha, wahin se shuru.`
- L79 · label: `Wapas shuru karo`
- L87: `−${-v}`
- L101 · eyebrow: `AGLA MOCK`
- L101: `BITSAT Mock`
- L101: `${start.count} sawal, asli BITSAT jaisa.`
- L101 · label: `Shuru karo`
- L102: `${done} mocks kiye`
- L102: `Abhi 0 mocks kiye`
- L102: `${left} baaki. Agla aaj hi do.`
- L102: `Pehla full mock aaj do.`
- L103 · label: `Mocks`
- L106 · eyebrow: `FULL MOCK KA PATTERN`
- L106: `${shape.count} sawal · ${mins} min`
- L106: `${shape.count} sawal`
- L107: `Har sahi par ${signed(r.correct)}, har galat par ${signed(r.wrong)}.`
- L108 · label: `Sawal`
- L108 · label: `Minute`
- L108 · label: `Marks`
- L112 · eyebrow: `BITSAT · FULL MOCKS`
- L112 · title: `${total} full mocks`
- L112: `Asli BITSAT jaisa paper, asli time ke saath.`
- L112: `Pehla mock shuru karo. Asli BITSAT jaisa paper.`
- L115 · eyebrow: `ADHOORA MOCK`
- L115 · subtitle: ``${resume.count ? `${resume.count} sawal · ` : ""}jahan chhoda tha wahin se``
- L115 · label: `Jaari rakho`
- L128 · subtitle: `${t.promise}. Mocks jaldi khulenge.`
- L132 · title: `Mock ${next.n}`
- L132 · subtitle: `${story.name} ka agla paper tayaar hai.`
- L133 · eyebrow: `BEST VS TARGET`
- L133: `${bestN} / ${best.max}`
- L133: `Target ${t.target}`
- L134: `Pehla mock do, phir yahan best score dikhega.`
- L134: `Target ${t.target} paar. Ab aur upar.`
- L134: `Target ${t.target} se ${t.target - bestN} marks door.`
- L135 · label: `Best`
- L135 · label: `Target`
- L136 · eyebrow: `WEIGHTAGE PRECISED MOCK`
- L136 · title: `Apna naya paper`
- L136 · subtitle: `Sabse zyada aane wale chapters par, sirf tumhare liye.`
- L136 · label: `Paper banwao`
- L139: `${t.promise}. Pehla mock aaj do.`
- L140 · label: `Mocks kiye`
- L140 · value: `${done}/${MOCKS}`
- L148: `Physics`
- L148: `Chemistry`
- L148: `Mathematics`
- L148: `Maths`
- L161 · label: `Physics chapters`
- L163 · eyebrow: `CHAPTER-WISE`
- L163 · subtitle: `${counts[s] || d.items.length} chapters, har chapter ka apna test.`
- L164 · label: `${short} chapters`
- L166 · eyebrow: `PHYSICS · KITNE BAAKI`
- L166 · title: `${left.length} chapters baaki`
- L166: `Ek-ek karke sab pakdo.`
- L166: `Pehla chapter test aaj do.`
- L170 · eyebrow: `JEE MAIN · CHAPTER-WISE`
- L170 · title: `${sum || d.items.length} chapter tests`
- L170 · subtitle: `Ek chapter, ek test. Kamzor chapter pakdo.`
- L173 · eyebrow: `ADHOORA CHAPTER TEST`
- L173: `Chapter test`
- L197: `${name} Mock`
- L197: `${start.count} sawal, asli ${name} jaisa.`
- L208 · eyebrow: `${name.toUpperCase()} · FULL MOCKS`
- L208: `Asli ${name} jaisa paper, asli time ke saath.`
- L208: `Pehla mock shuru karo. Asli ${name} jaisa paper.`

### `src/stories/rankSlide.ts`

61 lines · 24 texts on screen

> Stories 2.0, pocket 3 (plan/plan.md §4): each story's Rank slide and Rank button, one tool per 12-hour edition, from

> the tools the Rank tab really has for the story's exam. The tool comes from the edition and the story's place in the

> row: two stories side by side of the same exam never show the same tool, and no story shows the same tool in two

> editions running (when its exam has more than one).

> A coming-soon story's two Rank tools this edition: the edition's one and the next in its exam's list.

- L14 · jee: `JEE Main`
- L14 · bitsat: `BITSAT`
- L14 · comedk: `COMEDK`
- L14 · adv: `JEE Advanced`
- L14 · wb: `WBJEE`
- L28 · label: `Rank predict karo`
- L28 · title: `Marks se rank jaano`
- L28: `${e} ke marks daalo, expected rank turant.`
- L29 · label: `Cut off dekho`
- L29 · title: `Kis college ka kitna cut off?`
- L29: `${e} ke har round ka cut off, college ya branch se.`
- L30 · label: `Target marks dekho`
- L30 · title: `Dream seat ke liye kitne marks?`
- L30: `College chuno, dekho ${e} mein kitne marks chahiye.`
- L31 · label: `Colleges dekho`
- L31 · title: `Apne score se colleges dekho`
- L31: `${e} score se Safe, Likely aur Borderline seats.`
- L32 · label: `Colleges compare karo`
- L32 · title: `Do colleges, side by side`
- L32: `Branch, cut off aur seats ek saath milao.`
- L33 · label: `Dream college chuno`
- L33 · title: `Dream college kitna door?`
- L33: `Dream college chuno, dekho kitne marks door hai.`
- L58 · eyebrow: `RANK · ${c.name}`

### `src/stories/seen.ts`

46 lines · 0 texts on screen

> Which stories this phone has opened, for each 12-hour edition (src/stories/edition.ts): every ring, "Jaldi aa raha"

> ones too, lights up again in a new edition. The mark also holds the story's state, so a story the owner turns from

> "Jaldi aa raha" to live is new at once; a new name alone changes nothing. Nothing personal: kept on the phone only.

### `src/stories/slides.ts`

98 lines · 9 texts on screen

> What a story shows (Stories 2.0, plan/plan.md §2–3): up to four slides — its hero; "tumhara agla kadam" when

> something is left half-done (always before the rest); one spotlight from the story's own pool, a different one each

> 12-hour edition; and the edition's Rank slide. Every slide has two buttons: on top the slide's own feature, below

> the edition's Rank tool; the Rank slide turns them round.

> The slides in order, both buttons on each. The owner's card for this edition, if any, is the spotlight.

- L39: `${state.days} din baaki`
- L39: `Aaj exam hai`
- L40: `Exam ho gaya`
- L40: `Tareekh abhi announce nahi hui`
- L42 · title: `${exam} · ${said}`
- L44: `${BACKEND}/api/app/stories/art/${story.id}?v=${encodeURIComponent(sha)}`
- L50 · eyebrow: `JEELIVE`
- L50 · subtitle: `Ek tap mein seedha wahin.`
- L71 · eyebrow: `JEELIVE SE`

### `src/stories/taps.ts`

21 lines · 0 texts on screen

> Counts one story open or button tap on our server (backend/stories.py POST /api/app/stories/tap): only the story,
>  the button and an owner card's id; no student, no name. Nothing is sent when the student has turned analytics off
>  (Settings > Privacy keeps "jl_optout"; read here each time, as taps are few, so it is right from the first tap).
