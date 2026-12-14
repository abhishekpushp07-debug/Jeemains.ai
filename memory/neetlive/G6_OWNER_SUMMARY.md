# G6 in plain words — for the owner (Dec 2026)

G6 is the All India NEET Test Series, end to end. It is built and proven, and it stays **hidden** until you take it Live.

What students get once it is Live:
- A series hub with every day, today's paper, and their own days (taken / missed), the streak and the series leaderboard.
- Each day's paper is a full NEET paper: 180 questions, 180 minutes, +4 / −1, out of 720.
- A paper counts as **live** only on its day: from the opening time to the last start time (20:59 IST by default). Whoever starts inside the window gets the full 180 minutes. After the last start, new starts are refused with a clear message. From the next day the paper is practice and does not change the ranks.
- After the paper: the result, the day analysis, the series analysis, the rank, the share picture and the test-pass page.
- The streak counts series days: a missed series day breaks it, a calendar gap between two series days does not.

## How you set the real dates
1. Sign in as owner → Master → NEET UG → All India NEET Test Series.
2. Tap **Dates aur time**. The date editor ("Series dates") opens with the 50 placeholder days (from 1 Feb 2027, marked TBC).
3. Give each day its real date (days need not be back to back). Use **Add a day** / **Remove the last day** if the count changes. Set the opening and last start times; a last start that would not leave the full 180 minutes before midnight is refused.
4. Tap **Save dates**. The first save clears TBC everywhere (Home, the explainer, the hub, the leaderboard days). Every save is kept in the **Edits** list (who, when, old → new date).
5. Give each day its paper (the day's paper button). A paper only goes to a day that has not opened yet.
6. After the series starts, days that have opened are locked; you can still move the days still to come.

## How you take it Live
- In the same series page, switch **Students ke liye khula** On. Students can then open the series inside NEET UG. Switch it Off to close it again; nothing is lost.
- Take it Live only after the real dates are saved and day 1 has its paper.

## Capacity (measured, not promised)
- On this preview machine (one server process), 1,000 students starting within 50 seconds all got in, with none lost and no errors (about 24 ms per start typically, 51 ms for the slowest 5%). More is planned and measured again in Phase 91 on the real servers.

## For checking only (TEST data)
- A separate hidden TEST series ("TEST G6 Series (fixture)") with 3 days and a TEST paper on today's day is on the preview for the independent check. It is listed with its removal command in `memory/test_credentials.md` → "Phase 62 G6 fixtures". The real series is not touched.
