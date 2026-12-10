## D.1 The six datasets

Counted from JEELIVE's live data when this book was built (the feed's first version will carry exactly these).

| dataset | about | items | retired |
| --- | --- | --- | --- |
| rf_cards | Rapid Fire question cards (JEE and NEET): subject, chapter, prompt, options, answer, explanation, diagram | 23743 | 498 |
| rf_chapters | Rapid Fire chapter lists per exam | 2 | 0 |
| rf_daily | All India Rapid daily sets (the cards of each exam and day) | 16 | 0 |
| rf_rules | Rapid Fire tables: store, gem store, avatars, quests, badges, diamond milestones, rush tiers, cups, leagues, duels, rooms, gangs, squads, bot names | 17 | 0 |
| rank_tables | Rank data files: JEE Main marks/percentile/rank, colleges, programs, seats and closing ranks; BITSAT; COMEDK; WBJEE; JEE Advanced | 9 | 0 |
| assets | Every icon, avatar, frame, gem, crown, badge, picture, sound and font of Rank and Rapid Fire | 173 | 0 |

## D.2 `rf_cards`: the question cards

Live cards by exam and subject:

| exam | subject | cards |
| --- | --- | --- |
| JEE | Chemistry | 4,492 |
| JEE | English | 1,416 |
| JEE | Logical Reasoning | 912 |
| JEE | Mathematics | 4,046 |
| JEE | Physics | 5,292 |
| NEET | Biology | 2,880 |
| NEET | Chemistry | 2,095 |
| NEET | Physics | 2,610 |

Every field a card can carry, and on how many cards it is filled:

| field | cards |
| --- | --- |
| `answer` | 24,241 |
| `chapter` | 24,241 |
| `exam` | 24,241 |
| `explain` | 24,241 |
| `formula` | 24,241 |
| `id` | 24,241 |
| `options` | 24,241 |
| `prompt` | 24,241 |
| `retired` | 24,241 |
| `review_status` | 24,241 |
| `subject` | 24,241 |
| `syllabus` | 24,241 |
| `topic` | 24,241 |
| `diagram` | 23,743 |
| `provenance` | 23,743 |
| `source_card_id` | 23,743 |
| `source_file` | 23,743 |

Diagrams drawn by the app from a card's numbers (`diagram`), by kind:

| kind | cards |
| --- | --- |
| `ydse` | 10 |
| `heart` | 6 |
| `nephron` | 6 |
| `flower` | 6 |
| `ellipse` | 3 |
| `charged_ring` | 1 |

## D.3 `rf_daily`: All India Rapid

16 days kept. Fields: `card_ids`, `day`, `exam`, `ts`.
The newest day of each exam is in `examples/rf_daily_sample.json`.

## D.4 `rf_chapters`: the chapter lists

- `chapters`: Chemistry 23; English 19; Logical Reasoning 12; Mathematics 26; Physics 30
- `neet_chapters`: Biology 32

## D.5 `rf_rules`: every Rapid Fire table in full

Each table exactly as JEELIVE's code holds it (`partner_feed.rules()`); the package carries each as JSON, and lists also as CSV.

### `store`

| id | slot | title | body | price | icon | consumable | color | colors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| streak_freeze | powerup | Streak Freeze | Protects your streak for one missed day. | 120 | snowflake | True |  |  |
| frame_gold | frame | Gold Frame | Shining gold ring around your avatar. | 250 | circle-outline |  | gold |  |
| frame_neon | frame | Neon Pulse | Cyan neon ring that pulses in duels. | 400 | circle-double |  | cyan |  |
| frame_fire | frame | Inferno Frame | Blazing orange fire ring. | 650 | fire-circle |  | fire |  |
| frame_diamond | frame | Diamond Crown | The rarest frame in the arena. | 1200 | diamond-stone |  | diamond |  |
| entry_spark | entry | Neon Spark | Free for every student. Burst in with neon sparks. | 0 | star-four-points |  |  |  |
| entry_rocket | entry | Rocket Launch | Blast into the duel on a rocket trail. | 300 | rocket-launch |  |  |  |
| entry_lightning | entry | Thunder Strike | Arrive with a lightning storm. | 500 | lightning-bolt |  |  |  |
| entry_supercar | entry | Supercar Drift | Drift in with speed lines and smoke. | 800 | car-sports |  |  |  |
| entry_crown | entry | Royal Parade | A golden crown descends with sparkles. | 1500 | crown |  |  |  |
| entry_tornado | entry | Cyclone Spin | Spin in on a roaring tornado. | 600 | weather-tornado |  |  |  |
| entry_meteor | entry | Meteor Crash | Smash down like a burning meteor. | 900 | meteor |  |  |  |
| entry_dragon | entry | Dragon Inferno | Ride in on dragon fire and embers. | 1800 | fire |  |  |  |
| entry_phoenix | entry | Phoenix Rise | Rise from flames on golden wings. | 2000 | bird |  |  |  |
| entry_galaxy | entry | Galaxy Warp | Warp in through a swirling galaxy. | 2500 | orbit |  |  |  |
| entry_blackhole | entry | Black Hole | Emerge from a black hole. Legendary. | 3000 | atom-variant |  |  |  |
| theme_inferno | theme | Inferno Arena | Red-orange battle arena. | 350 | fire |  |  | ["#3B0A0A", "#070B18"] |
| theme_ocean | theme | Deep Ocean | Calm teal depths. | 350 | waves |  |  | ["#032B3A", "#070B18"] |
| theme_gold | theme | Royal Gold | Champion’s gold arena. | 900 | trophy |  |  | ["#3A2A05", "#070B18"] |

### `gem_store`

| id | slot | title | body | price | gems | icon |
| --- | --- | --- | --- | --- | --- | --- |
| frame_ruby | frame | Ruby Blaze | A burning ruby ring around your avatar. | 0 | {"red": 6} | diamond-stone |
| frame_sapphire | frame | Sapphire Halo | A royal-blue halo that pulses in matches. | 0 | {"blue": 4} | diamond-stone |
| frame_emerald | frame | Emerald Aura | Deep green glow for long streaks. | 0 | {"emerald": 2} | diamond-stone |
| frame_kohinoor | frame | Kohinoor Crown | The rarest ring in the arena. | 0 | {"emerald": 3, "gold": 1} | crown |
| entry_ruby | entry | Ruby Storm | Arrive inside a storm of red diamonds. | 0 | {"red": 10} | diamond-stone |
| entry_sapphire | entry | Sapphire Comet | Streak in like a blue comet. | 0 | {"blue": 6} | diamond-stone |
| entry_emerald | entry | Emerald Surge | Rise on a wave of green light. | 0 | {"emerald": 3} | diamond-stone |
| entry_kohinoor | entry | Kohinoor Nova | A white-gold nova. Only for 20-streak legends. | 0 | {"kohinoor": 1} | diamond-stone |

### `free_entry`

```json
"entry_spark"
```

### `avatars`

| id | slot | title | rarity | price | gems |
| --- | --- | --- | --- | --- | --- |
| av_topper | avatar | Neon Topper | common | 0 |  |
| av_scholar | avatar | Cyber Scholar | common | 0 |  |
| av_robo | avatar | Robo Buddy | common | 0 |  |
| av_panda | avatar | Kung-Fu Panda | common | 0 |  |
| av_photon | avatar | Photon Girl | rare | 300 |  |
| av_atom | avatar | Atom Knight | rare | 300 |  |
| av_ninja | avatar | Quantum Ninja | rare | 400 |  |
| av_rocket | avatar | Rocket Ranger | rare | 400 |  |
| av_thunder | avatar | Thunder Prince | epic | 700 |  |
| av_crystal | avatar | Crystal Mage | epic | 700 |  |
| av_samurai | avatar | Code Samurai | epic | 800 |  |
| av_ice | avatar | Ice Titan | epic | 800 |  |
| av_phoenix | avatar | Phoenix Warrior | legendary | 1500 |  |
| av_dragon | avatar | Dragon Master | legendary | 1500 |  |
| av_galaxy | avatar | Galaxy Queen | legendary | 2000 |  |
| av_einstein | avatar | Professor Nova | legendary | 2000 |  |
| av_ruby | avatar | Ruby Striker | diamond | 0 | {"red": 8, "blue": 2} |
| av_emperor | avatar | Diamond Emperor | diamond | 0 | {"emerald": 2, "gold": 1} |

### `quests`

| id | title | goal | stat | coins |
| --- | --- | --- | --- | --- |
| q_sprint | Finish 1 Solo Sprint | 1 | sprints | 30 |
| q_correct | Get 25 cards correct | 25 | correct | 40 |
| q_duel | Win 1 duel | 1 | wins | 50 |

### `bot_names`

Aarav S., Aarav K., Aarav M., Aarav R., Aarav P., Aarav A., Aarav V., Aarav D., Aarav G., Aarav N., Vivaan S., Vivaan K., Vivaan M., Vivaan R., Vivaan P., Vivaan A., Vivaan V., Vivaan D., Vivaan G., Vivaan N., Aditya S., Aditya K., Aditya M., Aditya R., Aditya P., Aditya A., Aditya V., Aditya D., Aditya G., Aditya N., Arjun S., Arjun K., Arjun M., Arjun R., Arjun P., Arjun A., Arjun V., Arjun D., Arjun G., Arjun N., Sai S., Sai K., Sai M., Sai R., Sai P., Sai A., Sai V., Sai D., Sai G., Sai N., Reyansh S., Reyansh K., Reyansh M., Reyansh R., Reyansh P., Reyansh A., Reyansh V., Reyansh D., Reyansh G., Reyansh N., Krishna S., Krishna K., Krishna M., Krishna R., Krishna P., Krishna A., Krishna V., Krishna D., Krishna G., Krishna N., Ishaan S., Ishaan K., Ishaan M., Ishaan R., Ishaan P., Ishaan A., Ishaan V., Ishaan D., Ishaan G., Ishaan N., Shaurya S., Shaurya K., Shaurya M., Shaurya R., Shaurya P., Shaurya A., Shaurya V., Shaurya D., Shaurya G., Shaurya N., Atharv S., Atharv K., Atharv M., Atharv R., Atharv P., Atharv A., Atharv V., Atharv D., Atharv G., Atharv N., Kabir S., Kabir K., Kabir M., Kabir R., Kabir P., Kabir A., Kabir V., Kabir D., Kabir G., Kabir N., Rudra S., Rudra K., Rudra M., Rudra R., Rudra P., Rudra A., Rudra V., Rudra D., Rudra G., Rudra N., Ayaan S., Ayaan K., Ayaan M., Ayaan R., Ayaan P., Ayaan A., Ayaan V., Ayaan D., Ayaan G., Ayaan N., Dhruv S., Dhruv K., Dhruv M., Dhruv R., Dhruv P., Dhruv A., Dhruv V., Dhruv D., Dhruv G., Dhruv N., Kian S., Kian K., Kian M., Kian R., Kian P., Kian A., Kian V., Kian D., Kian G., Kian N., Advik S., Advik K., Advik M., Advik R., Advik P., Advik A., Advik V., Advik D., Advik G., Advik N., Arnav S., Arnav K., Arnav M., Arnav R., Arnav P., Arnav A., Arnav V., Arnav D., Arnav G., Arnav N., Vihaan S., Vihaan K., Vihaan M., Vihaan R., Vihaan P., Vihaan A., Vihaan V., Vihaan D., Vihaan G., Vihaan N., Yash S., Yash K., Yash M., Yash R., Yash P., Yash A., Yash V., Yash D., Yash G., Yash N., Rohan S., Rohan K., Rohan M., Rohan R., Rohan P., Rohan A., Rohan V., Rohan D., Rohan G., Rohan N., Ananya S., Ananya K., Ananya M., Ananya R., Ananya P., Ananya A., Ananya V., Ananya D., Ananya G., Ananya N., Diya S., Diya K., Diya M., Diya R., Diya P., Diya A., Diya V., Diya D., Diya G., Diya N., Aadhya S., Aadhya K., Aadhya M., Aadhya R., Aadhya P., Aadhya A., Aadhya V., Aadhya D., Aadhya G., Aadhya N., Saanvi S., Saanvi K., Saanvi M., Saanvi R., Saanvi P., Saanvi A., Saanvi V., Saanvi D., Saanvi G., Saanvi N., Myra S., Myra K., Myra M., Myra R., Myra P., Myra A., Myra V., Myra D., Myra G., Myra N., Ira S., Ira K., Ira M., Ira R., Ira P., Ira A., Ira V., Ira D., Ira G., Ira N., Anika S., Anika K., Anika M., Anika R., Anika P., Anika A., Anika V., Anika D., Anika G., Anika N., Navya S., Navya K., Navya M., Navya R., Navya P., Navya A., Navya V., Navya D., Navya G., Navya N., Pari S., Pari K., Pari M., Pari R., Pari P., Pari A., Pari V., Pari D., Pari G., Pari N., Riya S., Riya K., Riya M., Riya R., Riya P., Riya A., Riya V., Riya D., Riya G., Riya N., Kiara S., Kiara K., Kiara M., Kiara R., Kiara P., Kiara A., Kiara V., Kiara D., Kiara G., Kiara N., Sara S., Sara K., Sara M., Sara R., Sara P., Sara A., Sara V., Sara D., Sara G., Sara N., Aanya S., Aanya K., Aanya M., Aanya R., Aanya P., Aanya A., Aanya V., Aanya D., Aanya G., Aanya N., Meera S., Meera K., Meera M., Meera R., Meera P., Meera A., Meera V., Meera D., Meera G., Meera N., Tara S., Tara K., Tara M., Tara R., Tara P., Tara A., Tara V., Tara D., Tara G., Tara N., Nisha S., Nisha K., Nisha M., Nisha R., Nisha P., Nisha A., Nisha V., Nisha D., Nisha G., Nisha N., Kavya S., Kavya K., Kavya M., Kavya R., Kavya P., Kavya A., Kavya V., Kavya D., Kavya G., Kavya N., Siya S., Siya K., Siya M., Siya R., Siya P., Siya A., Siya V., Siya D., Siya G., Siya N., Avni S., Avni K., Avni M., Avni R., Avni P., Avni A., Avni V., Avni D., Avni G., Avni N., Ishita S., Ishita K., Ishita M., Ishita R., Ishita P., Ishita A., Ishita V., Ishita D., Ishita G., Ishita N., Rahul S., Rahul K., Rahul M., Rahul R., Rahul P., Rahul A., Rahul V., Rahul D., Rahul G., Rahul N., Karan S., Karan K., Karan M., Karan R., Karan P., Karan A., Karan V., Karan D., Karan G., Karan N., Nikhil S., Nikhil K., Nikhil M., Nikhil R., Nikhil P., Nikhil A., Nikhil V., Nikhil D., Nikhil G., Nikhil N., Varun S., Varun K., Varun M., Varun R., Varun P., Varun A., Varun V., Varun D., Varun G., Varun N., Aman S., Aman K., Aman M., Aman R., Aman P., Aman A., Aman V., Aman D., Aman G., Aman N., Harsh S., Harsh K., Harsh M., Harsh R., Harsh P., Harsh A., Harsh V., Harsh D., Harsh G., Harsh N., Dev S., Dev K., Dev M., Dev R., Dev P., Dev A., Dev V., Dev D., Dev G., Dev N., Parth S., Parth K., Parth M., Parth R., Parth P., Parth A., Parth V., Parth D., Parth G., Parth N., Om S., Om K., Om M., Om R., Om P., Om A., Om V., Om D., Om G., Om N., Laksh S., Laksh K., Laksh M., Laksh R., Laksh P., Laksh A., Laksh V., Laksh D., Laksh G., Laksh N., Neha S., Neha K., Neha M., Neha R., Neha P., Neha A., Neha V., Neha D., Neha G., Neha N., Pooja S., Pooja K., Pooja M., Pooja R., Pooja P., Pooja A., Pooja V., Pooja D., Pooja G., Pooja N., Sneha S., Sneha K., Sneha M., Sneha R., Sneha P., Sneha A., Sneha V., Sneha D., Sneha G., Sneha N., Shreya S., Shreya K., Shreya M., Shreya R., Shreya P., Shreya A., Shreya V., Shreya D., Shreya G., Shreya N., Tanvi S., Tanvi K., Tanvi M., Tanvi R., Tanvi P., Tanvi A., Tanvi V., Tanvi D., Tanvi G., Tanvi N., Isha S., Isha K., Isha M., Isha R., Isha P., Isha A., Isha V., Isha D., Isha G., Isha N., Mahi S., Mahi K., Mahi M., Mahi R., Mahi P., Mahi A., Mahi V., Mahi D., Mahi G., Mahi N., Zoya S., Zoya K., Zoya M., Zoya R., Zoya P., Zoya A., Zoya V., Zoya D., Zoya G., Zoya N., Aisha S., Aisha K., Aisha M., Aisha R., Aisha P., Aisha A., Aisha V., Aisha D., Aisha G., Aisha N., Fatima S., Fatima K., Fatima M., Fatima R., Fatima P., Fatima A., Fatima V., Fatima D., Fatima G., Fatima N., Imran S., Imran K., Imran M., Imran R., Imran P., Imran A., Imran V., Imran D., Imran G., Imran N., Zaid S., Zaid K., Zaid M., Zaid R., Zaid P., Zaid A., Zaid V., Zaid D., Zaid G., Zaid N., Arham S., Arham K., Arham M., Arham R., Arham P., Arham A., Arham V., Arham D., Arham G., Arham N., Rehan S., Rehan K., Rehan M., Rehan R., Rehan P., Rehan A., Rehan V., Rehan D., Rehan G., Rehan N., Faiz S., Faiz K., Faiz M., Faiz R., Faiz P., Faiz A., Faiz V., Faiz D., Faiz G., Faiz N., Simran S., Simran K., Simran M., Simran R., Simran P., Simran A., Simran V., Simran D., Simran G., Simran N., Harleen S., Harleen K., Harleen M., Harleen R., Harleen P., Harleen A., Harleen V., Harleen D., Harleen G., Harleen N., Jaspreet S., Jaspreet K., Jaspreet M., Jaspreet R., Jaspreet P., Jaspreet A., Jaspreet V., Jaspreet D., Jaspreet G., Jaspreet N., Gurleen S., Gurleen K., Gurleen M., Gurleen R., Gurleen P., Gurleen A., Gurleen V., Gurleen D., Gurleen G., Gurleen N., Manav S., Manav K., Manav M., Manav R., Manav P., Manav A., Manav V., Manav D., Manav G., Manav N., Tejas S., Tejas K., Tejas M., Tejas R., Tejas P., Tejas A., Tejas V., Tejas D., Tejas G., Tejas N., Pranav S., Pranav K., Pranav M., Pranav R., Pranav P., Pranav A., Pranav V., Pranav D., Pranav G., Pranav N., Shiv S., Shiv K., Shiv M., Shiv R., Shiv P., Shiv A., Shiv V., Shiv D., Shiv G., Shiv N., Aryan S., Aryan K., Aryan M., Aryan R., Aryan P., Aryan A., Aryan V., Aryan D., Aryan G., Aryan N., Ritvik S., Ritvik K., Ritvik M., Ritvik R., Ritvik P., Ritvik A., Ritvik V., Ritvik D., Ritvik G., Ritvik N., Lavanya S., Lavanya K., Lavanya M., Lavanya R., Lavanya P., Lavanya A., Lavanya V., Lavanya D., Lavanya G., Lavanya N., Pallavi S., Pallavi K., Pallavi M., Pallavi R., Pallavi P., Pallavi A., Pallavi V., Pallavi D., Pallavi G., Pallavi N., Trisha S., Trisha K., Trisha M., Trisha R., Trisha P., Trisha A., Trisha V., Trisha D., Trisha G., Trisha N., Ritika S., Ritika K., Ritika M., Ritika R., Ritika P., Ritika A., Ritika V., Ritika D., Ritika G., Ritika N., Bhavya S., Bhavya K., Bhavya M., Bhavya R., Bhavya P., Bhavya A., Bhavya V., Bhavya D., Bhavya G., Bhavya N., Ganesh S., Ganesh K., Ganesh M., Ganesh R., Ganesh P., Ganesh A., Ganesh V., Ganesh D., Ganesh G., Ganesh N., Murali S., Murali K., Murali M., Murali R., Murali P., Murali A., Murali V., Murali D., Murali G., Murali N., Karthik S., Karthik K., Karthik M., Karthik R., Karthik P., Karthik A., Karthik V., Karthik D., Karthik G., Karthik N., Vignesh S., Vignesh K., Vignesh M., Vignesh R., Vignesh P., Vignesh A., Vignesh V., Vignesh D., Vignesh G., Vignesh N., Lakshmi S., Lakshmi K., Lakshmi M., Lakshmi R., Lakshmi P., Lakshmi A., Lakshmi V., Lakshmi D., Lakshmi G., Lakshmi N., Divya S., Divya K., Divya M., Divya R., Divya P., Divya A., Divya V., Divya D., Divya G., Divya N., Keerthi S., Keerthi K., Keerthi M., Keerthi R., Keerthi P., Keerthi A., Keerthi V., Keerthi D., Keerthi G., Keerthi N., Abhinav S., Abhinav K., Abhinav M., Abhinav R., Abhinav P., Abhinav A., Abhinav V., Abhinav D., Abhinav G., Abhinav N., Siddharth S., Siddharth K., Siddharth M., Siddharth R., Siddharth P., Siddharth A., Siddharth V., Siddharth D., Siddharth G., Siddharth N., Anirudh S., Anirudh K., Anirudh M., Anirudh R., Anirudh P., Anirudh A., Anirudh V., Anirudh D., Anirudh G., Anirudh N. (900)

### `badges`

```json
{
 "first_sprint": {
  "title": "First Sprint",
  "body": "Finished your first Rapid Fire session"
 },
 "first_win": {
  "title": "First Blood",
  "body": "Won your first duel"
 },
 "streak_3": {
  "title": "On Fire",
  "body": "3-day Rapid Fire streak"
 },
 "streak_7": {
  "title": "Unstoppable",
  "body": "7-day Rapid Fire streak"
 },
 "streak_30": {
  "title": "Legend",
  "body": "30-day Rapid Fire streak"
 },
 "sharpshooter": {
  "title": "Sharpshooter",
  "body": "90%+ accuracy in a 30-card run"
 },
 "perfect": {
  "title": "Flawless",
  "body": "Every card correct in a session of 10+"
 },
 "duelist_10": {
  "title": "Duelist",
  "body": "Played 10 duels"
 },
 "champion_10": {
  "title": "Champion",
  "body": "Won 10 duels"
 },
 "cup_champion": {
  "title": "Cup Champion",
  "body": "Won a knockout cup"
 }
}
```

### `diamond_milestones`

| correct_in_a_row | diamond |
| --- | --- |
| 3 | red |
| 5 | blue |
| 10 | emerald |
| 15 | gold |
| 20 | kohinoor |

### `rush_tiers`

| diamonds_today | chest | coins | extra |
| --- | --- | --- | --- |
| 1 | Bronze | 25 |  |
| 3 | Silver | 50 |  |
| 6 | Gold | 80 | freeze |
| 10 | Royal | 120 | blue |
| 15 | Phoenix | 200 | gold |

### `cups`

```json
{
 "cards": 15,
 "lobby_seconds": {
  "open": 40,
  "private": 300
 },
 "break_seconds": 10,
 "round_names": {
  "1": "Final",
  "2": "Semi-finals",
  "4": "Quarter-finals",
  "8": "Round of 16"
 },
 "max_spectators": 100,
 "night_seats": 16,
 "night_lead_seconds": 30,
 "night_guard_seconds": 900,
 "night_remind_seconds": 300,
 "night_picks": [
  {
   "subject": "Physics",
   "chapter": null
  },
  {
   "subject": "Chemistry",
   "chapter": null
  },
  {
   "subject": "Mathematics",
   "chapter": null
  }
 ],
 "doors_seconds": 3600,
 "gems_by_size": {
  "4": {
   "winner": {
    "red": 3
   },
   "runner_up": {
    "red": 1
   }
  },
  "8": {
   "winner": {
    "red": 3,
    "blue": 2
   },
   "runner_up": {
    "red": 2
   }
  },
  "16": {
   "winner": {
    "blue": 3,
    "emerald": 1
   },
   "runner_up": {
    "blue": 1,
    "red": 2
   }
  }
 }
}
```

### `leagues`

```json
{
 "friend_prizes": [
  150,
  100,
  50
 ],
 "board_size": 100
}
```

### `duels`

```json
{
 "cards": 30,
 "wait_seconds": 120,
 "max_players": 5,
 "max_watchers": 100
}
```

### `daily`

```json
{
 "subjects": [
  "Physics",
  "Chemistry",
  "Mathematics"
 ],
 "per_subject": 15,
 "grace_seconds": 2.5,
 "start_in_seconds": 3.0,
 "reveal_seconds": {
  "correct": 1.0,
  "incorrect": 2.4,
  "timed_out": 2.4,
  "skipped": 0.3
 }
}
```

### `rooms`

```json
{
 "room_seconds": 180,
 "seats": 5,
 "max_invites": 25
}
```

### `gangs`

```json
{
 "emblems": [
  "lion",
  "eagle",
  "thunder",
  "crown",
  "shield",
  "dragon",
  "wolf",
  "rocket"
 ],
 "batch_members": 200
}
```

### `squads`

| id | level | title | body | wins | gems |
| --- | --- | --- | --- | --- | --- |
| squad_rookie | 1 | Rookie Squad | Crimson, royal blue and white-gold. They dance for your first crown. | 1 |  |
| squad_gold | 2 | Golden Glam | Gold sequins, rhinestones and a sky full of fireworks. | 3 | {"red": 8, "blue": 2} |
| squad_royal | 3 | Royal Sapphire | Crystal-studded purple and silver, capes and tiaras. | 8 | {"blue": 6, "emerald": 2} |
| squad_legend | 4 | Kohinoor Legends | Diamond-studded white and rose-gold with crystal crowns. The whole stage sparkles. | 15 | {"emerald": 3, "gold": 2} |

### `social`

```json
{
 "online_seconds": 60,
 "badla_max": 5,
 "titles": {
  "Physics": "Physics Ace",
  "Chemistry": "Chemistry Ace",
  "Mathematics": "Maths Ace"
 },
 "max_friends": 500,
 "friend_code_alphabet": "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
}
```

## D.6 `rank_tables`: the Rank files

Each file exactly as JEELIVE uses it (`.json.gz` is gzip of JSON). The tables inside each, with their columns and rows:

### `rank_data/bitsat_cutoffs.json` (2,830 bytes)

| table | rows | columns |
| --- | --- | --- |
| `source` |  | (a value) |
| `max` |  | (a value) |
| `years` | 5 | (a list) |
| `programs` | 19 | (a map: key → value) |
| `campus` | 3 | (a map: key → value) |

### `rank_data/comedk_2026.json` (110,633 bytes)

| table | rows | columns |
| --- | --- | --- |
| `year` |  | (a value) |
| `rounds` | 4 | (a list) |
| `marks_rank` | 3 | label, url, points |
| `candidates` |  | (a value) |
| `colleges` | 151 | (a map: key → value) |
| `courses` | 76 | (a map: key → value) |
| `rows` | 1197 | (a list) |
| `seats` | 1064 | (a map: key → value) |
| `sources` | 6 | (a map: key → value) |

- `rank_data/fonts/FreeSans.ttf`: 841,088 bytes (a font for the Rank PDFs)
- `rank_data/fonts/FreeSansBold.ttf`: 270,264 bytes (a font for the Rank PDFs)
### `rank_data/jee_adv_2026.json.gz` (64,000 bytes)

| table | rows | columns |
| --- | --- | --- |
| `exam` |  | (a value) |
| `name` |  | (a value) |
| `year` |  | (a value) |
| `max_marks` |  | (a value) |
| `rounds` | 5 | (a list) |
| `trend_label` |  | (a value) |
| `institutes` | 24 | name, short, city, state, kind |
| `programs` | 320 | inst, name, degree, group |
| `seats` | 3202 | (a list) |
| `lists` | 6 | (a map: key → value) |
| `sources` | 3 | label, url |

### `rank_data/jee_main_2025_close.json.gz` (47,375 bytes)

| table | rows | columns |
| --- | --- | --- |
| `round` |  | (a value) |
| `seats` | 8425 | (a list) |

### `rank_data/jee_main_2026.json.gz` (285,386 bytes)

| table | rows | columns |
| --- | --- | --- |
| `meta` | 5 | (a map: key → value) |
| `marks` | 3 | (a map: key → value) |
| `institutes` | 115 | name, short, city, state, type, body |
| `programs` | 750 | inst, name, degree, group, demand |
| `seats` | 10733 | (a list) |

### `rank_data/jee_main_2026_seat_matrix.json` (7,760 bytes)

| table | rows | columns |
| --- | --- | --- |
| `source` |  | (a value) |
| `year` |  | (a value) |
| `seats` | 694 | (a map: key → value) |

### `rank_data/wbjee_2026.json.gz` (45,927 bytes)

| table | rows | columns |
| --- | --- | --- |
| `exam` |  | (a value) |
| `name` |  | (a value) |
| `year` |  | (a value) |
| `max_marks` |  | (a value) |
| `rounds` | 3 | (a list) |
| `trend_label` |  | (a value) |
| `institutes` | 87 | name, short, city, state, kind |
| `programs` | 535 | inst, name, degree, group |
| `seats` | 1876 | (a list) |
| `last_gmr` |  | (a value) |
| `curves` | 3 | label, url, points |
| `sources` | 5 | label, url |

