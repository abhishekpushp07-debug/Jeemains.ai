# 6. Witcircle aur Wit Card connect day

**Kahan:** Super Admin › **Witcircle feed** (`/super-admin/witcircle`). Is page par Witcircle card hai aur uske neeche Wit Card card.

## Witcircle
1. Witcircle team se key lo (ya lambi random key banao aur unhe alag se do; chat ya code mein kabhi nahi).
2. Deploy settings mein `WITCIRCLE_FEED_KEY` lagao aur redeploy karo.
3. Card par **On karo**. Health "Pehle pull ka intezaar" dikhega, phir "Theek".
4. Rank / Dream / Mission / Rapid Fire ke relay aur "changed" pings bhi isi page par On hote hain.

## Wit Card
1. Wit Card team se alag key lo. Yeh Witcircle ki key se alag honi chahiye, warna card par "Wit Card ki key Witcircle se alag honi chahiye" aata hai.
2. Deploy settings mein `WITCARD_FEED_KEY` lagao, redeploy karo, phir Wit Card card par **On karo**.
3. Wit Card sirf data padhta hai. Rank / Dream / Mission / Rapid Fire use Witcircle ke server se milte hain.
4. Unhe `WITCARD_HANDOVER.md` aur example files do. Testing ke liye `WITCARD_SANDBOX_KEY` alag se do.

## Key badalna
- Nayi key `..._NEXT` mein lagao aur redeploy karo. Dono key chalti hain; jab partner nayi par aa jaaye, card par purani **Retire karo**.
