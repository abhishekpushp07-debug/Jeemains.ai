# Phase 10 journeys · Proof of the cut · G1 closed

Cumulative with phases 1–9 (JRN-1..101 stay valid).

- id: JRN-102
  steps: Run the host ledger script fresh; scan .env files and crons.yml.
  expected: 0 JeeLive hosts in live code, public files, served data or configuration; only harmless rows remain, each with a reason.

- id: JRN-103
  steps: Build the production frontend and scan build/.
  expected: 0 JeeLive hosts; no JeeLive IndexNow key file; no downloads/ app packets; no assetlinks.json of JeeLive.

- id: JRN-104
  steps: Walk the full student set (way in, Home, hub, sections, instructions, player, result, analysis on the bridge TEST paper, series, practice products, Rank, Mission, My Tests, Profile) at 390 px with the network log.
  expected: 0 JeeLive requests; no console error other than the expected 503s.

- id: JRN-105
  steps: Walk every Super Admin tab and the 12 Matched tabs at 1440 px with the network log.
  expected: 0 JeeLive requests.

- id: JRN-106
  steps: Read the backend outbound recorder for the walk window plus one maintenance and one IndexNow cron run.
  expected: 0 JeeLive requests (only Emergent integrations, if any).

- id: JRN-107
  steps: Store a TEST picture and read it back.
  expected: NeetLive's own store, path under neetlive/, sha256 equal.

- id: JRN-108
  steps: Present the old JWT session, the old staff password and an old-key media link; then check /root/p2/old_secrets.
  expected: All three refused; then the folder no longer exists (deletion recorded).

- id: JRN-109
  steps: Re-read SWITCH_LEDGER against Super Admin; call the app-server relays, Rapid Fire doors, CEO API; trigger IndexNow on preview.
  expected: All student-exposure switches Off; relays 503; doors "not available"; CEO 503; IndexNow skipped.

- id: JRN-110
  steps: Open the G1 gate record and G1_OWNER_SUMMARY.md.
  expected: G1 closed with the full proof list; the owner summary in plain words, ≤ 15 lines.

- id: JRN-111
  steps: Re-measure the speed baseline.
  expected: Within +5 % of SPEED_BASELINE.md.
