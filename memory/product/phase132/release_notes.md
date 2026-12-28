# Release notes: NEET State quota (rank track P125–P132)

**Seedha baat:** Deploy dabao. Neeche likha hai ki students ko kya dikhega.

## Kya live hai
- **12 states + Other** ka State quota (85 %) card, plus naya **"Meri chances"** screen. Usme MCC AIQ aur apne state ki colleges ek hi list me Safe / Possible / Reach ke saath dikhti hain.
- **Har number ki pehchaan saaf hai:**
  - **Official** = sarkari PDF se, har row PDF se dobara match ki gayi (0 galti).
  - **Andaza** = aapki research file se. Har jagah "Andaza · official nahi" chip, tier aur site ka naam, dashed box. Official value milte hi andaza hat jaata hai.
- **Band rule (ek hi, har jagah):**
  - Official: Safe = aapka rank closing se 10 % behtar; Possible = ±10 %; Reach = 10–30 % peeche.
  - Andaza: low/high range se, "andaza" label ke saath.
- **Rank type kabhi mix nahi hota:** AIR se AIR, Kerala me KEAM rank, Tamil Nadu me TN merit rank ("Apna Tamil Nadu merit rank daalo").
- **College pages:** state list ki har college (439) ka page hai. 414 naye "names-only" pages hain: sirf official naam aur rows, koi logo/photo nahi.
- **Marks → AIR table:** official Kerala list ke points (643 marks tak). Upar ke marks andaza hain, label ke saath.
- **Share card:** sirf band jaisa "AIR 20k–25k". Exact rank, naam ya phone kabhi nahi.

## State-wise: kya official hai, kya andaza
| State | Kya dikhta hai |
|---|---|
| Maharashtra | Official: CAP 1–3 + stray rounds (BDS special stray bhi) |
| Bihar | Official: Round 1, 1+2, 3 (revised), stray |
| Kerala | Official: Phase 1–3 + KEAM rank lookup |
| West Bengal | Official: Round 1–3 |
| Tamil Nadu | Official: Round 1–3 + stray (GQ / 7.5 % / MQ alag). GQ Round 1 file nahi hai; kuch GQ R3 cells andaza |
| Madhya Pradesh | Official: Round 1 (revised), Round 2, Mop-up (do-row groups dono value ke saath) |
| Punjab | Official: Round 1–3 + stray |
| Delhi | Official: MCC DU / IP University / CW quota, Round 1 → special stray |
| Rajasthan | Official: stray, Round 5 (BDS), special stray. Round 1–3 abhi andaza |
| Uttar Pradesh | **Andaza** (official file abhi nahi mili) |
| Gujarat | **Andaza** |
| Karnataka | **Andaza** (4 cells me sirf ek value: "≈ value · andaza (ek hi value mili)") |

## Abhi kya missing hai
Poori list `gap_list.md` me hai. Short me:
- UP, Gujarat, Karnataka ki official closing/allotment PDFs.
- Rajasthan Round 1–3.
- Tamil Nadu GQ Round 1.
- Kisi bhi state ka official seat matrix (totals compare ke liye).

## Check kiya gaya
- `rankcheck132.py`: 16,820 official cells, 0 mismatch. 740 andaza cells, 0 farak.
- Full test suite green.
- `bundlecheck118` ALL EQUAL.
- MCC / JEE answers byte-equal.
- Speed Score same-hour A/B (`evidence.md`).
