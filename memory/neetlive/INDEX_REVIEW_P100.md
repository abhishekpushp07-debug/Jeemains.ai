# Index review, Phase 100 F (REQ-579)

Source: MongoDB profiler (level 2) on a disposable NEET database while 60 TEST students ran the whole hot path (sign-up, catalogue, live status, start + pack, 60 batch saves + 1 single save, status, submit, grading, result, analysis, board, my tests) plus signed Witcircle feed pulls. `planSummary` is the winning plan MongoDB used (the explain answer); keys / docs are totals across calls.
Re-run: `cd /app/backend && bash /root/p2/solo.sh python -u tests/index_review_iso100.py` (rewrites this file).

Query shapes: 200 · calls profiled: 4310 · COLLSCAN on a hot path: **0** · COLLSCAN on an empty filter (whole small collection, e.g. a settings list): 2

| collection | op | filter shape | calls | plan | keys / docs / returned |
|---|---|---|---|---|---|
| tejas_attempts | query | `{id, user_id}` | 360 | IXSCAN { id: 1 } · IXSCAN { user_id: 1, exam: 1, started_at: -1, id: -1 } | 360 / 300 / 360 |
| tejas_ledgers | query | `{id}` | 300 | IXSCAN { id: 1 } | 240 / 240 / 240 |
| tejas_attempts | command | `{$and}` | 240 | IXSCAN { user_id: 1, mode: 1, set_id: 1, started_at: -1, id: -1 } · IXSCAN { user_id: 1, status: 1, submitted_at: -1 } | 172 / 60 / 60 |
| tejas_attempts | command | `{$and, mode: {$ne}, test_pass: {$ne}, user_id}` | 240 | IXSCAN { user_id: 1, status: 1, submitted_at: -1 } | 0 / 0 / 0 |
| tejas_attempts | command | `{id, user_id}` | 240 | IXSCAN { id: 1 } | 240 / 240 / 240 |
| tejas_attempts | query | `{id}` | 180 | IXSCAN { id: 1 } | 120 / 120 / 120 |
| tejas_jobs | query | `{$expr: {$gt}, id, lease, status}` | 180 | IXSCAN { status: 1, lease_until: 1 } | 180 / 180 / 180 |
| tejas_score_versions | query | `{attempt_id, user_id} sort {created_at, key_version}` | 180 | IXSCAN { attempt_id: 1, user_id: 1, created_at: -1 } | 0 / 0 / 0 |
| tejas_phone_profiles | query | `{id}` | 120 | IXSCAN { id: 1 } | 120 / 120 / 120 |
| tejas_saved_tests | command | `{user_id}` | 120 | COUNT_SCAN { user_id: 1, set_id: 1 } | 120 / 0 / 0 |
| tejas_attempts | query | `{$and, mode: {$ne}, test_pass: {$ne}, user_id} sort {id, started_at}` | 120 | IXSCAN { user_id: 1, status: 1, submitted_at: -1 } | 0 / 0 / 0 |
| tejas_sets | query | `{id}` | 120 | IXSCAN { id: 1 } | 120 / 120 / 120 |
| tejas_attempts | query | `{$or}` | 120 | IXSCAN { user_id: 1, start_key: 1 }, IXSCAN { user_id: 1, start_request_keys: 1 }, IXSCAN  | 60 / 60 / 60 |
| tejas_sets | command | `{id}` | 120 | IXSCAN { id: 1 } | 120 / 120 / 120 |
| tejas_attempt_timeline | query | `{_id}` | 120 | IDHACK | 0 / 0 / 0 |
| tejas_sessions | query | `{expires_at: {$gt}, id, revoked_at, user_id}` | 61 | IXSCAN { id: 1 } | 61 / 61 / 61 |
| tejas_phone_limits | command | `{_id}` | 60 | IDHACK | 0 / 0 / 0 |
| tejas_phone_profiles | query | `{phone}` | 60 | IXSCAN { phone: 1 } | 0 / 0 / 0 |
| tejas_phone_profiles | update | `{id}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_catalog_exams | query | `{$and} sort {created_at, order}` | 60 | COLLSCAN | 0 / 60 / 60 |
| tejas_preflight | update | `{set_id, user_id}` | 60 | IXSCAN { user_id: 1, set_id: 1 } | 0 / 0 / 0 |
| tejas_attempts | command | `{}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_attempts | command | `{id, status}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_jobs | query | `{id}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_jobs | command | `{$and, id}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_attempts | command | `{id}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_ledgers | update | `{}` | 60 | IXSCAN { id: 1 } | 0 / 0 / 0 |
| tejas_attempts | update | `{id, status}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_jobs | update | `{$expr: {$gt}, id, lease, status}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_jobs | query | `{$and, kind, status} sort {created_at}` | 60 | IXSCAN { kind: 1, status: 1, created_at: 1 } | 0 / 0 / 0 |
| tejas_score_versions | query | `{attempt_id, user_id} sort {created_at}` | 60 | IXSCAN { attempt_id: 1, user_id: 1, created_at: -1 } | 0 / 0 / 0 |
| tejas_reviews | query | `{attempt_id, score_version, user_id}` | 60 | IXSCAN { user_id: 1, attempt_id: 1, score_version: 1 } | 0 / 0 / 0 |
| tejas_analysis | query | `{_id, mark, user_id}` | 60 | IXSCAN { _id: 1 } | 0 / 0 / 0 |
| tejas_analysis | update | `{_id}` | 60 | IDHACK | 0 / 0 / 0 |
| tejas_learnings | query | `{_id, user_id}` | 60 | IXSCAN { _id: 1 } | 0 / 0 / 0 |
| tejas_learnings | query | `{items.0: {$exists}, submitted_at: {$lt}, user_id} sort {submitted_at}` | 60 | IXSCAN { user_id: 1, submitted_at: -1 } | 0 / 0 / 0 |
| tejas_feed_meta | query | `{_id}` | 28 | IDHACK | 27 / 27 / 27 |
| tejas_feed_meta | update | `{_id}` | 20 | IDHACK | 18 / 18 / 18 |
| tejas_feed_rate | command | `{_id}` | 15 | IDHACK | 14 / 14 / 14 |
| tejas_feed_items | query | `{feed}` | 15 | IXSCAN { feed: 1, seq: 1 } | 0 / 0 / 0 |
| tejas_feed_items | query | `{feed, seq: {$gt}} sort {seq}` | 14 | IXSCAN { feed: 1, seq: 1 } | 4 / 4 / 4 |
| tejas_catalog_exams | query | `{shown}` | 6 | COLLSCAN | 0 / 6 / 3 |
| tejas_operations | query | `{_id}` | 5 | EOF | 0 / 0 / 0 |
| tejas_feed_meta | command | `{_id}` | 5 | IDHACK | 3 / 3 / 3 |
| tejas_live_day | query | `{_id}` | 4 | EOF | 0 / 0 / 0 |
| tejas_site_flags | query | `{_id}` | 4 | IDHACK | 1 / 1 / 1 |
| tejas_feed_items | update | `{_id}` | 4 | IDHACK | 0 / 0 / 0 |
| tejas_catalog_sections | command | `{_id: {$in}, hidden}` | 3 | IXSCAN { _id: 1 } | 3 / 3 / 0 |
| tejas_catalog_exams | query | `{}` | 3 | COLLSCAN | 0 / 3 / 3 |
| tejas_catalog_sections | query | `{}` | 3 | COLLSCAN | 0 / 15 / 15 |
| tejas_catalog_sections | query | `{_id: {$in}, hidden: {$ne}}` | 3 | IXSCAN { _id: 1 } | 9 / 3 / 3 |
| tejas_sets | query | `{archived: {$ne}, catalog_section_id: {$in}, is_deleted: {$ne}, qa_only: {$ne}, status}` | 3 | IXSCAN { status: 1, exam: 1 } | 3 / 3 / 0 |
| tejas_catalog_sections | command | `{hidden, kind}` | 3 | COLLSCAN | 0 / 15 / 0 |
| tejas_series | query | `{shown} sort {created_at}` | 3 | COLLSCAN | 0 / 3 / 0 |
| tejas_sets | command | `{$and, archived: {$ne}, high_chance_upload: {$exists}, owner_unlive: {$ne}, qa_only: {$ne}, series_id: {$exist` | 2 | IXSCAN { status: 1, audience: 1, exam: 1, created_at: -1 } · IXSCAN { test_kind: 1, status: 1, pyq_date: -1, pyq_shift: 1 }, IXSCAN { catalog_section_i | 1 / 1 / 0 |
| tejas_hc_settings | query | `{_id}` | 2 | EOF | 0 / 0 / 0 |
| tejas_sets | query | `{id, revision}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_profiles | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_packs | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8c5b794acd86817a385e0825d2dbccc820b281661923d87a8b48a211fad3bf7f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_student_packs | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e3f03d610c8a33e689212c0117387168476588e73ad9979bab52878bd869e3f4: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.e184a93a0a945b057b35ca8fff30c9bd89afe5d6dde08ab036aedf51e9265f0a: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e594d00cfe48977a83f3943affd1d92308a962253e5ad4b539ea19d9937ee710: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.66d546a512cc3fb31acfbc73641611b29b59048921d798f9f144d3618a240656: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2a4e3dbaf36add18cf52bdb489ea5c88b3e59dd321e0c1cd2ad7f3007632bcd5: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.6fe29e3650f10d8d143134a6440f6c790129a889369cf09434ab691a97301ed9: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c014e6c5f2608d4efee2815e5ac21cd70eb1a932838824eabe3dd6b6a001c4ca: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b726adea5a2e180f551bf5c1d20cc30289e1d6052fcd446a1e8226e65e45a51a: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d48988ed4bcc9089e9d62049c77284218c862ac4b65c9cf00c04bdbd1a0a51ef: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c7819705c74d572f61aaca8b11915eb733c6012bad1766e7516ec2cbc6657366: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7e98018d9245e28156eb55edacca464e2a68d60652d13aba19e092b6e3329690: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8a95a71f26eded47d32cf82fe864d8d82d3d9569a2fef775c10f06f67d87682e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d6fc04c20e70681a930a4e37b6f4edf213bfb25a49b9ae7fcc1ad56850790212: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fccd4e0ca290cd24d5ea2187132fca62cd5d85afdf60d2e710617a824dc1a71e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.4c8b4c80a66d662120d8186114f3b56353e869d96f642f6cad0caf7725e724c6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ae1e6629c5e6b43dd94e1ce8689710e0565b001ab1b675f8e7699f285b6b3700: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.143d6e13b650753778690496f32a46c97331a12105d322eb1756d1fa915e2ad8: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fdf6a52793a9ec8a27726fcc2ef49b8a86f81d8d17295d724908f1dd1397c91d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.ac35e058582fdf542ecc2252aa7e9b2af0e18cf88e575c503d2de691a0ca5fc6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8b47cbc28728bde0a731a9b0dad67988659dacf29d22583b7d660c304fa9ed09: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8bf77bde700f42e5ba6564570632a7472070b3f7b1b536dbe1a53ef31032b006: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8795544494fc4ebd65039be08a2dcffdabf06ee672e0f5ec9b39f4f3228456c6: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e99cd279a4043c9e47b32574e7da3cdb4619a59c4983e0d4428ff7433d29956a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.63faa1564f23e20af6f13527732b430fcea967c72a431a1e931ea0a040975606: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.bbeccc36d43cd32b26bcc7d37efd28940cff0855c96e82f516a52a8cc8d2aa18: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.559b9212dc9bbc576b7a3ae4fe04510696955aed8cfa861857f4b93c9bd49634: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.18bb07ad968f16b65966e150bba9b96103d0adf69f2eacfba6250a50596aa462: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.426ea53f479f0d94d0ce3235bdff6a0880e779b9b1ee5da21bbc208c011b116c: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.340b0d208541bd100fb1cc6d6ee0770abcc8e6b3609aaa2b95a3c4476f84a6ce: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.071859ec40b8aa2407835ff570d21d107c06e29e05eec8d3208498370af1b14b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6252710307ebb4d1db02b055a86ef9adb0db8e936d5025c11a9134dd6dc3a077: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.507b5e3c9f6b5dc251aa120c8030eb7dfc4943f6ed332889cbf6bc7ebe7acc92: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.322a9930758a2e9bf7f28b4d0b36a4edf84a61c49ef42d69e6aa21770e12f6e1: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.e74225da7e238b51321e72ca71bf453c4cec04e586d0ba96bab71a84d96ec56c: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.dee5d3fa883cd0da6664ab3ffdd83c2b1f96dccf819c24d0bff7b1c2f065e803: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c072569c08265f6b3458bcfc6a7a0f1fd7a423f48d3662b0e8375a19701eb159: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.df282ec929f85038c0c16227ae32ac5265265624a14edbfbd1b3f1a2b40c3500: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.2ce6c3753846b6375d80ce144b953dd9a33a1b30095ac6855be7da5305e6c5dc: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.64f0e2a5c144a4a295d2f5f3824a531d4e7f984481899446b610c40a9765ce9d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.22994fc2a810c98a36c2026fab49a6cde49c578bf2d1ea21f134c88cd36e9539: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.5da7be53f4c4b1ba3ccde08c0f3a661d239e1c1d4c561bd62d5f28b9063732c7: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.dfd265f55219b60225953d3aa8bb699ddc8141f624b3e865f936c214b9328260: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.9cafb6d80bad99c3bb7495a81dda4157476426ec6fc49baf698b6f5bea57bb5e: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.6e387374ac4cba7e84f1c611e2429b26bf5024128493240cc88e499ecc3fbf68: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.dae1eb9a4d0749ac3830a6237fc215ebad61cc05305dcaab9e2de090bdc4ed9e: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.5341661ee92772f5746e5cda970e15d28efff3fcb7e9810b51daf75242809d86: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1c3b14655b41ed4038841ee46ff1d7d74c3c587104c18e870dbf8f158fc4aa7c: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.13c4f825a7f83dcb53d85215ce612dfdf093c91655d9729bf5367860a17cd808: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7a766f2d735fdae9c300ded97740786b7ed968be51d57f4bcf077a0a21bf3b58: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.27e093e9518922b5c98ba621ff8ca2c57c1886d7fc28bf385209005f0b88fbce: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7e03eee1ba7a5731812c20b04f6019d4cf0656b76030cb7833f73a139fdeb569: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.811c4e7703620e7e7e23de8d9569dc75ef05ec7fb57660ac21e71353774004be: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6d8a9961a68942baceda825afb07d13924cc313f74321a491b0ddcbe0c49fbb2: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3edce2c81d689e5037475ce08ead584e099b9e9e8931f5943cf338dbada37afc: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.9829474a151efadebc6a6597c4a63bbcb0160526342597387177b10746f573ea: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.1c9b157e86cfb4dc6d86dd791e330f1e506db136f6903ca51966e2d1a790573b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6d161c87f2bd04d634b51912949277f2d38bd3c5d43059acb3111da05488f560: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0d90d82fa5009dd158e33bfe79e954226084337c4c4f8345a0173f8285670f20: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2dfc46a457f4f3671da334cde496fd1fa4b40e5b050df45bc82f3768caf69b16: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.bd45a1138c5c294d519368c4ea0db5acb4bb81fbb790293e0b80236d4089744e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.5a4368d79d85e4fa83f2b7f16107d3b1046a50bf60bba47d6795648df0ad6258: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.48a2c06530b28363f877141d20820a5c65898648a3f3ab9004077bcbc1a6e2e2: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.93a102653852fedf6dc42ce9cee575dff163b887eca387506b47027b4b13cb91: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.be0843f3869a4ffbd7778fe23a4f6f78e6a75a049d0115027b7aec5514d58550: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.fa533c085d83079d88bddb99e4c65a243db27867be56409552c2cca9bb4e7c39: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.69558091e3be62c41a272f4ab727aac4d084486d4bc2a80fe9ee55b50041d33f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.4769aeb4ffba99a837a473054f77d29cb82410cd8d89af0820ff05e3e1220039: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b170953a3f0dd03b7a336eb22640d35f42583b81ab8bec3171c7593a9faa9c51: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8e7d5bdcf23cca640ce2222ba4c926e917f78763811442ff3a1d33e4fe42436a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a7fd43dc9f4d89ebdaa2f7867f4176ecd921ccd156d2ee2b66e3b8e79477edea: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.9a396487667d6ed9b9c3d9fed9fa5f3817907474c29393a05278bdeeb109f7a4: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.031318478a350425f958a72215208abe764ccefd69d05f6857816784be854f9e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c9bb42c2cff25d06619c8a139ed27fa20d91b8390fe18b89d350d938213a94a6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.aea00d46fb28a7eef5cbb3139231b09e09b59fbf72309b5e5ed778c4856ca6aa: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.dc13f3d6752f7b76596f701449f4c5400d6d99ac52969c73c977340acd8ec860: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3877ec8922e2049b67e807a3e29e93d77c479ebeb8346da7c1ec4bdd289ba2aa: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d50986f201b91dc6d28f0b1b87288f42086ff05dacab9bd62ad057344c37daeb: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ba7cc0d5d9c73357c9863541af18ea058938d3e62afb4f2c11447a6304254219: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a756abb5d8703682a2ecbcb9bc6aeabc93e232257f8fc2bbd4ef54d30c8b1782: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.690555fda93ad78219a125a184860769462f697ae91f7cd524444894240a9607: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.70b0687d8d2d0d5e978825e64cd1db0d4c2e7b3b49c13c9889f640fa1f841547: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_live_minutes | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7c10f9ba5a6735e74e2e83ad84844b07cbd73fedf2abd4303621e9bfdfe90357: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a9a55642d91daea95b27c4067b2a02befff42c720f1b826e71a23cd22820b259: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b12de82a59d27fe2bfb0d873cca677659af2163cf78a2a9afdbef868e04614ac: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.89d679563e30c67f6206e68f54a5dfb448767879b665ce0c486de703a16c4d03: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.e82bcc9cdb588d760794338f409db13624c7290ebe6694de6fb5151834cf0643: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f2efd55a341a534f09559c42eb57f6d24ef7338bbc0bc3e528f2fe174c90abb2: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7a6dab5ea64486f6c2285f3a6a717d1baca6af5d241afca6ecea34a54da15767: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.5d5ca2ca605e00bdb8eb12124f7afd28b7f5deadf68f5bab04c094ea92f16782: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.df53140c47079aa594f4f70e1bff587aaa73e5e5117f79263b7f695b468230cf: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.154898ac94ff8a9c8f7745fd531266568569fd610c2d4e3778977c43d148bf4e: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.6608c35f9e4d6807a284a8a484474f6902e11d19ef7216c7ee39faf626097b5f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.da8b88e36a14328dc19729f559a4b3d95c3981db14183d70f141aec700aa0e44: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4dd0898d4ca1c97de84d013fd1e1bbe50b4e100e4fe7431ea315ec911568c6e8: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.08611e0330d40adc2834552c688d7b314f44efdd35bb9594771035bc11ff16a0: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0b2c3943c2af2c3c27e7f5696c42872a2fc460d4d72454ff90440965648d9bc8: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7fa2e3e82540684ce7776665b614047f8529419cf244b0d79e530645fcd629a2: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a7407d86b9e1f53526b5d6e781980084505ed0daa98a0e6ecb98fcef5a0ba781: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f7d3e457ecad56d987d57fe4f8a676205b94ede4be367aadc1500be847713310: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.e27966a484d76ee697c48d4db4ab9ffd7544aee882165672cfa9e516f2aa693d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.25d204a488d7f09f0ee9c9274037a326aa2f3035b52d066c81603efe3844150d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.38ffd66cb134a0276f43e10bf1baf9cf321d3c3f12c13b3bae11d1caf8ebdd40: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.59ecaada6fcdb92b1d00b7b21f1de0b426962aecb8ee9c0498165bffafdaaf40: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fbe331eb4c690da37c549ffeed5aed4a266c7f93622db4af35068c4a3833e504: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.9dd89f131d102a6d808f98c2ad6cf2c3ed5cd8bd7126e60c44d2ae039f88d808: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7f35b7fe08928fe516f9a0811b68fcdb0aec1c584a6712ee2cefec5ce965654c: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.243e939885e0e63fe84e568e73174b029915061acb485a254c3bde6058479137: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.473097f0872de8dc147e4e363fe0813af7a0581ff1af7f9c90b0c58ce9d017ef: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8c640c8b70489eb1f5dd32d24608a112d819f7aa88b4961b5f433602be869dc6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.bd8f6eab03263e552fc01551b7cd82d0076b0d48b91aae6b1563994c95525615: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f30a67d4f165cd5a876878fd7046faa4958b4f99b6af2e4c8e0a2638587707a0: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c96bc5311e85807b304c1ed6ecfa3a3467fa19b27ed0635d5b1b145fcc3c807f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.defdf4e3669fdfdb06b58df693e8c0c462288fa9319106ce931a2cbd2cd7dd70: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.58aac58ec1b6311d2feed3590dc1ece8c35499019e18efd027b19651dac74908: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.967b858ffd9a995f637064f2e14e3d242a97595e1bbed76b6d29c01a8b904e10: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8e3ae0e72c60c3e8a1b2deb0ec8a2ed2966d67e9892f3b52605a6458a99987fe: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.885a15ec4285e97c9ef9bccbda94aef8a36789b87526887b75ff66b1d1c62a4c: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.284e822746f625c66d77be9d4d62320d6a53ebd401e3e50de0be1e0ccdeea89e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6281af033dccc20b11b88ab0b61c1e6f2ef25e29c8e8d4b73c4e4ead8618112a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_series | query | `{_id}` | 1 | IDHACK | 1 / 1 / 1 |
| tejas_level_settings | query | `{_id}` | 1 | EOF | 0 / 0 / 0 |
| tejas_choice_settings | query | `{_id}` | 1 | EOF | 0 / 0 / 0 |
| tejas_users | query | `{id}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_site_flags | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_feed_meta | command | `{_id, until: {$lt}}` | 1 | IXSCAN { _id: 1 } | 0 / 0 / 0 |
| tejas_sets | query | `{$and, archived: {$ne}, exam: {$in}, high_chance_upload: {$exists}, owner_unlive: {$ne}, series_id: {$exists},` | 1 | IXSCAN { status: 1, audience: 1, exam: 1, created_at: -1 } | 1 / 1 / 0 |
| tejas_sets | query | `{archived: {$ne}, audience, exam: {$in}, owner_unlive: {$ne}, series_id: {$in}, status}` | 1 | IXSCAN { status: 1, audience: 1, exam: 1, created_at: -1 } | 1 / 1 / 0 |
| tejas_catalog_exams | query | `{_id}` | 1 | IDHACK | 1 / 1 / 1 |
| tejas_catalog_sections | query | `{exam_slug, hidden} sort {created_at, order}` | 1 | IXSCAN { exam_slug: 1, slug: 1 } | 5 / 5 / 4 |
| tejas_choice_papers | query | `{open, test_kind, user_id}` | 1 | IXSCAN { user_id: 1, created_at: -1 } | 0 / 0 / 0 |
| tejas_hc_items | query | `{removed: {$ne}, subject: {$in}}` | 1 | IXSCAN { subject: 1, removed: 1, position: 1 } | 0 / 0 / 0 |
| tejas_attempts | query | `{mode: {$ne}, set_id: {$in}, status, summary: {$exists}}` | 1 | IXSCAN { set_id: 1, status: 1, version: 1 } | 0 / 0 / 0 |
| tejas_phone_profiles | command | `{test_account}` | 1 | IXSCAN { test_account: 1 } | 0 / 0 / 0 |
| tejas_phone_profiles | command | `{deleted_at, id: {$in}}` | 1 | IXSCAN { id: 1 } | 0 / 0 / 0 |
| tejas_matched_shifts | query | `{published} sort {_id}` | 1 | EOF | 0 / 0 / 0 |
| tejas_matched_mocks | query | `{published} sort {number}` | 1 | EOF | 0 / 0 / 0 |
| tejas_matched_students | query | `{_id}` | 1 | EOF | 0 / 0 / 0 |
| tejas_yaad_cards | query | `{exam, gone: {$ne}}` | 1 | EOF | 0 / 0 / 0 |

## COLLSCAN rows

- tejas_catalog_exams query `{$and} sort {created_at, order}` x60: bounded config list: exams list (owner adds), 1 docs a call (cap 50); kept, no index (row order must stay identical)
- tejas_catalog_exams query `{shown}` x6: bounded config list: exams list (owner adds), 1 docs a call (cap 50); kept, no index (row order must stay identical)
- tejas_catalog_sections command `{hidden, kind}` x3: bounded config list: sections (owner adds), 5 docs a call (cap 50); kept, no index (row order must stay identical)
- tejas_series query `{shown} sort {created_at}` x3: bounded config list: series (owner adds), 1 docs a call (cap 50); kept, no index (row order must stay identical)
