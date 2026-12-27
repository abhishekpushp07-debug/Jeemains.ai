# Owner upload → official state-quota file (ingest path, P125)

Agar owner kisi state ki official PDF khud download karke upload kare (jaise KEA ya Gujarat, jo pod se nahi khulte):

1. **Upload karo:** file ko chat me attach karo, aur saath me woh **official page ka URL** likho jahan se file li (jaise `https://cetonline.karnataka.gov.in/...`). Bina official URL ke file "unverified" rahegi.
2. **Root agent ko de:** root file ka path + URL batata hai. Agent chalata hai:
   `cd /app/backend && nice -n 10 prlimit --as=3000000000 python3 /app/memory/product/phase125/ingest_upload.py <file> <official_url>`
3. **Script kya karti hai:**
   - SHA-256 + bytes + pages nikalti hai.
   - File ke **andar ke text** se 2025 cycle confirm karti hai (2024/2026 reject).
   - Doc type, round, rank type aur language classify karti hai.
   - Original ko bina badle private Object Storage `research-cache/state-quota-2025/<STATE>/` me rakhti hai.
   - `register.json` me ek row (`via: owner_upload`, source URL ke saath) jodti hai, aur `register.md` dobara banati hai.
4. **Domain check:** source URL official domain ka hona chahiye (`intake.py OFFICIAL`). Aggregator site (Shiksha, Collegedunia, …) ki file kabhi source nahi banti.
5. **Privacy:** naam ya roll number kisi derivative me nahi jaata. Candidate-wise list sirf aggregate (closing rank) ke liye use hoti hai.
6. **Aage:** parse, phir 20/20 spot-check, phir state flag ON. Yeh agle Rank phase (P126+) me hota hai.
