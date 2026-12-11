# R. The CEO dashboard's numbers and fields (10 Dec 2026)

Every CEO route, read once on this preview with the CEO key (read-only routes: `backend/ceo_api.py`, `ceo_rf_v2.py`, `contacts_ceo.py`, `rf_numbers.py`). Only the field names are written here, never a value. Phase 33 adds the student type to these without changing a field.

## `/api/ceo/overview` (status 200)

`generated_at`, `app_users`, `test_profiles_left_out`, `active`, `active.today`, `active.last_7_days`, `active.last_30_days`, `on_streak`, `rapid_fire_players`, `best_streak_seen`, `contacts`

## `/api/ceo/users` (status 200)

`total`, `page`, `pages`, `limit`, `items`, `items[].uid`, `items[].is_test`, `items[].name`, `items[].player_code`, `items[].coins`, `items[].diamonds`, `items[].current_streak`, `items[].best_streak`, `items[].last_active`, `items[].phone_last4`, `contacts`

## `/api/ceo/rapid/daily` (status 200)

`from`, `to`, `rows`, `rows[].date`, `rows[].players`, `rows[].solo_completed`, `rows[].duels_finished`, `rows[].daily_plays`, `rows[].by_mode`, `rows[].by_mode.solo`, `rows[].by_mode.offline`, `rows[].by_mode.daily`, `rows[].by_mode.duel`, `rows[].by_mode.quick`, `rows[].by_mode.rival`, `rows[].by_mode.cup`, `rows[].by_mode.gang`

## `/api/ceo/economy/daily` (status 200)

`from`, `to`, `rows`, `rows[].date`, `rows[].coins_awarded`, `rows[].diamonds_awarded`, `rows[].xp_awarded`, `totals`, `totals.coins_balance`, `totals.diamonds_balance`

## `/api/ceo/mission` (status 200)

`links_total`, `helped_total`, `visits_daily`, `visits_daily[].date`, `visits_daily[].visits`, `visits_daily[].helped`

## `/api/ceo/mission/links` (status 200)

`total`, `page`, `pages`, `limit`, `items`, `items[].uid`, `items[].code`, `items[].helped`, `items[].created_at`

## `/api/ceo/dream` (status 200)

`students_with_dream`, `top_colleges`, `top_colleges[].college`, `top_colleges[].count`

## `/api/ceo/signups` (status 200)

`total`, `page`, `pages`, `limit`, `items`, `items[].uid`, `items[].is_test`, `items[].mobile`, `items[].mobile_state`, `items[].number_verified`, `items[].name`, `items[].exam`, `items[].first_seen_at`, `items[].app_created`, `items[].app_created_at`, `items[].changed_at`, `items[].erased_at`, `items[].first_friend`, `numbers`, `first_friend`

## `/api/ceo/signups/daily` (status 200)

`from`, `to`, `rows`, `rows[].date`, `rows[].first_seen`, `rows[].app_created`, `rows[].by_exam`

## `/api/ceo/stories/daily` (status 200)

`from`, `to`, `rows`, `rows[].date`, `rows[].stories`, `rows[].stories.friends`, `rows[].stories.friends.open`, `rows[].stories.friends.main`, `rows[].stories.friends.second`, `rows[].stories.friends.card`, `rows[].stories.friends.cards`, `rows[].stories.pyq`, `rows[].stories.pyq.open`, `rows[].stories.pyq.main`, `rows[].stories.pyq.second`, `rows[].stories.pyq.card`, `rows[].stories.pyq.cards`, `rows[].stories.bitsat`, `rows[].stories.bitsat.open`, `rows[].stories.bitsat.main`, `rows[].stories.bitsat.second`, `rows[].stories.bitsat.card`, `rows[].stories.bitsat.cards`, `rows[].stories.bloodline`, `rows[].stories.bloodline.open`, `rows[].stories.bloodline.main`, `rows[].stories.bloodline.second`, `rows[].stories.bloodline.card`, `rows[].stories.bloodline.cards`, `rows[].stories.wingfire`, `rows[].stories.wingfire.open`, `rows[].stories.wingfire.main`, `rows[].stories.wingfire.second`, `rows[].stories.wingfire.card`, `rows[].stories.wingfire.cards`, `rows[].stories.chapters`, `rows[].stories.chapters.open`, `rows[].stories.chapters.main`, `rows[].stories.chapters.second`, `rows[].stories.chapters.card`, `rows[].stories.chapters.cards`, `rows[].stories.comedk`, `rows[].stories.comedk.open`, `rows[].stories.comedk.main`, `rows[].stories.comedk.second`, `rows[].stories.comedk.card`, `rows[].stories.comedk.cards`, `rows[].stories.wb`, `rows[].stories.wb.open`, `rows[].stories.wb.main`, `rows[].stories.wb.second`, `rows[].stories.wb.card`, `rows[].stories.wb.cards`, `rows[].stories.advanced`, `rows[].stories.advanced.open`, `rows[].stories.advanced.main`, `rows[].stories.advanced.second`, `rows[].stories.advanced.card`, `rows[].stories.advanced.cards`

## `/api/ceo/v2/rapid-fire/summary` (status 200)

`contract_version`, `source`, `generated_at_utc`, `data_as_of_utc`, `coverage_start`, `evidence_state`, `data`, `data.from`, `data.to`, `data.unique_signed_in_players`, `data.completed_games`, `data.unique_guest_identities`, `data.by_day`, `data.by_day[].date`, `data.by_day[].players`, `data.by_day[].games`, `data.by_day[].guest_identities`, `data.by_mode`, `data.by_mode.solo`, `data.by_mode.duel`, `data.by_mode.daily`, `data.by_mode_detail`, `data.by_mode_detail.solo`, `data.by_mode_detail.offline`, `data.by_mode_detail.friend_duel`, `data.by_mode_detail.quick`, `data.by_mode_detail.practice_bot`, `data.by_mode_detail.cup`, `data.by_mode_detail.gang`, `data.by_mode_detail.daily`

## `/api/ceo/v2/rapid-fire/compare` (status 200)

`contract_version`, `source`, `generated_at_utc`, `data_as_of_utc`, `coverage_start`, `evidence_state`, `data`, `data.from`, `data.to`, `data.rows`, `data.rows[].date`, `data.rows[].old`, `data.rows[].old.players`, `data.rows[].old.games`, `data.rows[].new`, `data.rows[].new.players`, `data.rows[].new.games`, `data.rows[].why`

## `/api/ceo/contacts` (status 200)

`from`, `to`, `version`, `totals`, `totals.students_yes`, `totals.students_stopped`, `totals.contacts_kept`, `totals.numbers`, `totals.numbers_on_jeelive`, `top`, `rows`, `rows[].date`, `rows[].yes`, `rows[].stops`, `rows[].contacts_added`, `rows[].students_sent`, `at`

## `/api/ceo/contacts/list` (status 200)

`contract_version`, `source`, `generated_at_utc`, `data_as_of_utc`, `coverage_start`, `evidence_state`, `data`, `data.total`, `data.page`, `data.pages`, `data.limit`, `data.items`

## `/api/ceo/rapid/guests` (status 200)

`from`, `to`, `totals`, `totals.guests`, `totals.seen_1d`, `totals.seen_7d`, `totals.seen_30d`, `totals.guests_played`, `rows`, `rows[].date`, `rows[].new_guests`, `rows[].guest_players`, `rows[].guest_matches`, `rows[].student_players`
