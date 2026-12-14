# App side ka note: Student Choice "Chapter Weightage" (zyada) — 29 Nov 2026

Owner ne app project ka message yahan diya aur kaha: "pdh lo smjh lo memory me save kr lo aur apne hisab se bna do."
Yeh "Random sawaal" (mode `shuffle`) ke upar lagta hai; uska poora handoff: memory/APP_STUDENT_CHOICE_SHUFFLE_HANDOFF_2026-11-29.md

## App ka message (jaisa mila, shabd-ba-shabd)

Chapter Weightage ke liye website se **do chhoti cheezein** chahiye, aur dono "Random sawaal" (mode `shuffle`) ke upar hi lagti hain, isliye pehle woh banna zaroori hai.

**1. Paper banane wale door (door C) mein ek naya optional field**

Student ne jin tick kiye chapters ko "zyada" mark kiya, unki ids:

```json
{ "mode": "shuffle",
  "counts":   { "Physics": 10, "Chemistry": 10, "Mathematics": 0 },
  "chapters": { "Physics": ["id1", "id2", "id3"], "Chemistry": ["id4", "id5"] },
  "more":     { "Physics": ["id2"] } }
```

- `more` na ho to bilkul aaj wala "poora random" chalega.
- `more` ki id us subject ke `chapters` mein honi chahiye; jo na ho, website use chhod de.
- "Pehle naye sawaal" wala rule waise hi chalega.
- Jawab (`set_id`) mein kuch naya nahi chahiye.

**2. Switch (door A) mein ek naya shabd**

Jaise `"shuffle_more": true`. Iske bina app "zyada" ka nishaan nahi dikhayega, warna student mark karega aur kuch hoga nahi.

**Aapke faisle (website inhi par banayegi)**

- **"Zyada" matlab kitna?** Mera sujhav: us subject ke aadhe sawaal (upar round) "zyada" wale chapters se, baaki doosre tick kiye chapters se. Doosra tareeka "har sawaal ka chance double" hai, par usme chhote weak chapter se phir bhi kam sawaal aate hain.
- **"Zyada" chapters mein utne sawaal na hon to?** Sujhav: jitne hain utne aayein, baaki doosre chapters poora karein; paper kabhi mana na ho.
- **Sab chapters "zyada" hon, ya koi nahi?** Sujhav: seedha poora random.

**Website se nahi chahiye**

Weak chapter student khud mark karega, isliye website se "kaunsa chapter weak hai" wala koi naya data nahi chahiye. Mark phone par hi rahega, jaise tick rehte hain.

App ki taraf chhota kaam hai: tick kiye chapter par "zyada" ka nishaan aur wahi ek field bhejna.
