# For the CEO dashboard team (9 Dec 2026)

The app's server has these read-only endpoints. All use `Authorization: Bearer <CEO_API_TOKEN>`, return 30 days by default, and were checked from the preview on 9 Dec 2026:

| Endpoint | What it gives |
|---|---|
| `GET /api/ceo/rapid/guests` | Rapid Fire guests: `totals` (guests, seen_1d/7d/30d, guests_played) and daily `rows` (new_guests, guest_players, guest_matches, student_players) |
| `GET /api/ceo/rapid/daily` | Rapid Fire daily players, solo, duels, by mode |
| `GET /api/ceo/stories/daily` | Stories taps per day, per story (open, main, second, card, cards) |
| `GET /api/ceo/contacts` | "Dost dhundo": `totals` (students_yes, students_stopped, contacts_kept, numbers, numbers_on_jeelive), daily `rows`, and `top` numbers (with `top` up to 200, plus whether each number is already a student) |

If the dashboard doesn't show one of these yet, please add a panel that reads the endpoint above. The app side needs no change.
