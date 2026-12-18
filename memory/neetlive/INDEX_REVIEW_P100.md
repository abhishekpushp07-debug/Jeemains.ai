# Index review, Phase 100 F (REQ-579)

Source: MongoDB profiler (level 2) on a disposable NEET database while 60 TEST students ran the whole hot path (sign-up, catalogue, live status, start + pack, 60 batch saves + 1 single save, status, submit, grading, result, analysis, board, my tests) plus signed Witcircle feed pulls. `planSummary` is the winning plan MongoDB used (the explain answer); keys / docs are totals across calls.
Re-run: `cd /app/backend && bash /root/p2/solo.sh python -u tests/index_review_iso100.py` (rewrites this file).

Query shapes: 200 · calls profiled: 4303 · COLLSCAN on a hot path: **0** · COLLSCAN on an empty filter (whole small collection, e.g. a settings list): 2

| collection | op | filter shape | calls | plan | keys / docs / returned |
|---|---|---|---|---|---|
| tejas_attempts | query | `{id, user_id}` | 360 | IXSCAN { id: 1 } · IXSCAN { user_id: 1, exam: 1, started_at: -1, id: -1 } | 360 / 300 / 360 |
| tejas_ledgers | query | `{id}` | 300 | IXSCAN { id: 1 } | 240 / 240 / 240 |
| tejas_attempts | command | `{$and}` | 240 | IXSCAN { user_id: 1, mode: 1, set_id: 1, started_at: -1, id: -1 } · IXSCAN { user_id: 1, status: 1, submitted_at: -1 } | 176 / 60 / 60 |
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
| tejas_catalog_exams | query | `{shown}` | 5 | COLLSCAN | 0 / 5 / 3 |
| tejas_feed_meta | command | `{_id}` | 5 | IDHACK | 3 / 3 / 3 |
| tejas_live_day | query | `{_id}` | 4 | EOF | 0 / 0 / 0 |
| tejas_operations | query | `{_id}` | 4 | EOF | 0 / 0 / 0 |
| tejas_site_flags | query | `{_id}` | 4 | IDHACK | 1 / 1 / 1 |
| tejas_feed_items | update | `{_id}` | 4 | IDHACK | 0 / 0 / 0 |
| tejas_catalog_sections | command | `{hidden, kind}` | 3 | COLLSCAN | 0 / 15 / 0 |
| tejas_series | query | `{shown} sort {created_at}` | 3 | COLLSCAN | 0 / 3 / 0 |
| tejas_catalog_sections | command | `{_id: {$in}, hidden}` | 2 | IXSCAN { _id: 1 } | 2 / 2 / 0 |
| tejas_catalog_exams | query | `{}` | 2 | COLLSCAN | 0 / 2 / 2 |
| tejas_catalog_sections | query | `{}` | 2 | COLLSCAN | 0 / 10 / 10 |
| tejas_catalog_sections | query | `{_id: {$in}, hidden: {$ne}}` | 2 | IXSCAN { _id: 1 } | 6 / 2 / 2 |
| tejas_sets | query | `{archived: {$ne}, catalog_section_id: {$in}, is_deleted: {$ne}, qa_only: {$ne}, status}` | 2 | IXSCAN { status: 1, exam: 1 } | 2 / 2 / 0 |
| tejas_sets | command | `{$and, archived: {$ne}, high_chance_upload: {$exists}, owner_unlive: {$ne}, qa_only: {$ne}, series_id: {$exist` | 2 | IXSCAN { status: 1, audience: 1, exam: 1, created_at: -1 } · IXSCAN { test_kind: 1, status: 1, pyq_date: -1, pyq_shift: 1 }, IXSCAN { catalog_section_i | 1 / 1 / 0 |
| tejas_hc_settings | query | `{_id}` | 2 | EOF | 0 / 0 / 0 |
| tejas_sets | query | `{id, revision}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_profiles | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_packs | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.f76d4dd36a8efaf6bd3acf5fbe97d3b733abfcaba083500ea91e6f18756d6ca7: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_student_packs | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.ab4df7e41e611314c10693e9dc3f0320acd24ef94b67bd0f4d59d8228ea98c80: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c94072017de0b3623b41f4c40f4571819a387e0a20e85b23964e4fa1efc6c34f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.ebe3e9be47ff530630362d045c0f59bf3402dfcdb815a7502e5114d0f852e69d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.2bc570e4597d6edf063299f71356d636866c43291df9c0dd0ee96f1d0361be45: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.263952292374796f9be4a6a088f0ca2259dcd308ef43818bd771fc06cf5f8627: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3c76074bb575e4da47fd96b22ac29a2cda784695240b3a7a0517dd0237aa91e2: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1f40f62f178293839d91945a04ab5d3671e76ecaf492e74e01a9b1301f5e69a4: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.85d9caadc102bb8eb97b95ed4bfa146e4b7e4c8d683d4d1a7c9e655a506142a4: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2ba4fd782faa17b94d709c7629f6ce179f25d3001297b891b51a0e47899f23fe: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d5db6cbafd0e820f268cfb98cee1163cdba298353698107763f42ff2111c3b3a: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6cb302c200cd67b8bc84595ec381bd18a5b9e750e41abf1970825db1c4c437ee: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.da35d98b05104fe32b3a2ba412d62145f4ab526dfaf0113173165d174dc021ab: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1342a8bedd36727ddc63186bc52448901f6c5be0057084718ccfc10a70216d43: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b042c2702d80e8e8db80177ac9a440bdad7a05efda4c3404d0f82a0bc2ac0d7f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8f6ab6a585e02a9f9de7b295dc4a55d8066002be4db10eee894edfcd60775a4b: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.dae80ce9e8c2cb529aecc9b2cb78b31e5c4e1461d6bcb430fe5a06c26eda99ca: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6d5f33c4ab172a2570b662a416116e1f44e9cefd441c4291af6890cb9b4eef2c: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.f7949e056a56cf20f0ce56c597284f2d9db5de6bbd503baf0d39bef9a10fc9f4: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a1514845e6dc7ab233630030388b28245c63562ac7ac68a6ae0ca98dfee9acbe: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3fe39524666784b4082d084825a5bc13e74ef7c97f0e0d4d64497033b1a97eda: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.db51173c67ef31e97c6eb8f364055e7e862451db1e5e76f3e9d9fbbd4be90e47: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.492f430994767732dcfc06f45c7b06efe2e14262268f404017f8fd38bb63b584: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f9a13056b006bd7bae0e9fd79f9974d04dcfc537fc9ee2ca97a99bceeffd377b: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3dc18a3ba9e98da850936b3293651a4355e7f3dae79e545eb3f8f915ca25d799: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.61bd0a44d888de14c273c27faa90f5d45977d504895b59ffd351280ec1e70003: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.bea8d9a092faf8845a44019780f67ab49bf0a3530337fc3108afd04378dc20d6: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2bbd529b0fe6f982f9b4a4cfdf6770eb027e38b5c80fbb9f0afc872b27b0485f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.53256a65424b91714e20462d9c11dd4728ba8ba5f8c57c98ee164b6aff68d326: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7b2b10cd5122358ef68089f01ef450c36b395a10fedf1417a1bb96ba73a863c1: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.504933f59ed69da9196db1724d08b8ccb7c5c330a8aba84cf433c2388abaa259: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.0bd14453d270d5ed270347617331dc0a135aff769d4bdddb9c90dfbb8cdac489: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a6a55a4ccba0440d56b9d1f87d201672ef9b73ee403a18dc3f3a1bd9a3eccaa1: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.4ce19268290cffa57d0faf13afd390475d94ec9fa1717459b2dd1e3b78e276b0: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.28f777191be6af1bb914a27c4526eb8565d28c3c70ac1a2d15ae3990be488e5c: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c13b1c44961fcdecaf9320b4e03c6da549eb64d876ef0d6cb0f340db969e2ba2: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.43be82f36a0f930562013eb61ef4ca0600e4054824de46bbd71c37336c470b13: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.bf48594e0483c0a4ce54a626655de8e8a0f79b2d2fd0368557504de1084af9ef: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a63fed3f832bb367ac9c400e29cd59c6fb4f378af45f452c79d5138cae6136c5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.62f727d1de3f22427348215529fb72ca34f21f57d751ecdd7246029864446854: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ffe627ccdb8f170e643722ff494b7e02544a9913600b3c782c529493a9b7be26: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c857c7fd431790114b0abfde5b963564d6a8feeec3e0c1552c2e2797b20f471f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3260294cd3cc37fe1f9ee596c1808d6e24c0b2e3354255485c0024fc02797330: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1a8262b7e4d83ffa268e98f16f6062018d12eb4c55feb46b072543ff590a0e15: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0cf2702c59a8c5cb914225a1c8fe0eb6632cd89f34dbc17cfe72e9d7f839d4c7: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.4e85dbc5fb1d1284359463432c284a7b030344cc7342f53fd22d6a24c0f2ef7f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.84ac8fed8d307c17cc2802cb97c009700e61b12c7be2493ac8a9e975547d1262: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.3f36b3a3eff5ba58c1ce5805804f16e505d7362746aeb52d2394ed23c3d7dc6d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8bbbc21320eb3bd52f2f3014a92168702773f2efa656b7cdab0ab9f4c2826587: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.672ddd18fac05574410f7d21090c5b7026734647bedca34b04d8f9ccb167d97b: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d5c3f7be229cf974d4a6d5b5dc01a3dfbea1996592d7edb9ad596e4930ca2cd5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f79560cb8d9e8f108c55156b044c94fd2db6867a4c33e82e4d1be5de0caf2f68: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.da2d032403054e87320f41094099b7e69ead60d6160c3fb74805c27c6f000e73: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.073bab683dc3b7e6573df042ed53859095b0628eaebff158b735e50de47fe3d8: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4ab14373c3c057ed1cae5cc80992f78376c4dfc29723b99041194f979a47d7c1: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.074c2710e9eacf17683e11f04a71c8bcd493029d7151d8b41ade13f1419ee6a6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.1cee1733b7e07f7e706d7cb8439626a5f98cae144ddc306d50cfa7263851d33f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.09e4be1e8b0eb8b99cc765dacff22be18293c97e2ce75599f507ea44fff83399: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.aa94634316e00751dca48639b8f1b3ab9fbfdaed22d98b69a9aa5aafd0b53e14: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2c4e0165507de05762ebc295000f4039457110ab73f81dd56acb5b392b6263b0: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.5a2f516c40ae87f5da8a6852d87c39c0e2883c9466bfe0fda3d4e6cae3674843: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.321b05bcbae44ccb23505e0dc28f435b661da4251039151c4dec3223279b84ab: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b55f20b7ae2b4a24c9f68df0d496ccfb799042e2bab1416f8ded67c648dab5e2: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1efe29201bb09b8fc68daaba456552743d09237a03dc34763b0e435f1242c12a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.63f44642c1ad89b4c46a6614e45298195b49c57d6168ce96a96120291dff4623: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.0fdc17134542378392cff7fac456cdcb6770e664683226665d4b5c0c6e74b06c: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.adfcefdcbeebb7bf706735b7245439157297d4b8c8a717fb8e61e69088566c56: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6e0459b774780286f0599e15b87220f2fba635e5ddfdaac0d6522d77f45a0e02: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7689ba36c30ce56b5662f163e4cabb63151f71509cf613d4531f9c2712f2a5ac: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.0a582e2d8eb7258c23a6cbf3470626b09ad7d10229ef7196ecd0ec51ea41f3d6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.95ce84bbd7b4ba3b1b3bcb7a59f2757f6e655af265f901e8f0fbc25b7db201dd: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d6a228c001f0f78c7265cdce6888781a069d84dec4f775b7b5a7c75ab2610b44: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0990dab07c8bdc3b058efc230869ae3c85eea39b26bf7750249ee4bd2c8cc0f4: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.57b1e747dae7a6540815e9daf33444e23d359bd45091eec735286cf131e23200: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.e3a87581859ac218b9e2ef9abb751f652711f2cf02748f4797f86c098809676b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.3717111d7a261f2dabd5384482b410e5759bd8d01ab5aabc028c742a7dfee733: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.afb751a921dee8918e4cc99806b829e164bd4dc8ddb31249f93c21dd76d91c6b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f517b4685e7275d425d9708d89bae19ce26a02b13318c5adb033a242724d7593: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.6eca8d403ceae8abba65a7403fffa0519c3d3fa5b63e4153aca96a8f510c014f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.41cc291257e9e77eaf4066263c4eec37ab87d86f2c31063abedcb3fd2e4ceb32: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.36eacb54e674205d5ef5b3d3f525eefe058260601d68a0d47a05289450202bd3: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a7cda2d4281a85b8ec85409b0aa52f45de86a80c786fc394d75c863f2df8d333: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.e8d94e6f9e613ad4ea9e85de1f44fa5b754599848ff1c9c438dfa6890e278568: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.571539047f70e3b32a4ed6c7474e495c1864a458fa598f7de4e42976150ef821: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ad9291525d5a4a13ae905ffe23ac35cd5ce996e8e55ff6cc082099a15c48b5fc: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e6b13cbfd22a38658adfa3f65867e1be1cd88287ed94f64ea21f1f251c728599: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d245c76766fec7a316cb714501042ab2dce7b4c35f93ab927ae2d54961422abc: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.03429a93e55e35723cb09a132fc0a31c254945a11693e250d4d597d8fbe9bf83: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_live_minutes | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.bed4915e47a6740c4dc7d96cb2f7e4d744ed883e39bb3403991e38b5792970f8: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.485a6e8a4169b6bd7909d5cab278bb510d4550ab6ea0cb0c1bf6928e9c6bca5d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b0fc565624f4107ecd774328ed4c55703f1f0fb30c6583494438dce19c1b3d35: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2171399139c80a82c4d1f4903929f4daa5991e4d62bbe8c14a5ad6ecaf2fd594: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0a08ffd14272a922b0b66f80655eb95dc6ecfa3c3861c38ff38a4742cdffc725: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7c4f38793bccf2dec924fff0c720ba14db7c154588e4358ecfd2aec6f73465b8: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.1dc8f02222e66f71b8a079beb7ddd3b7f66566ba557527da201a61f2a0b26900: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b182473ff0ec6e149090f9c1eb98a3a66154bf833d31d1716a6eece3b07011bf: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.913f829bbb5334a5695edb0da1333a97a1c6662120a532f49b77caf9c0e633be: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b200121058f593a30326f0cc08551ada4beeee80e540cb09c58b2f0137199292: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.f324bc7104d3e492585cdc7687325e0eaf79c1481546eeef54ac0ce5d3aa5efc: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c44c3eb58f857bf0c5ec8e1a909cc89e0ea85d16d90018294d4d1f6945f35e8d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.af2fd18b12330ef9d3bde1d43c1d83133c10cee39438ab01dad27e2b7779e93e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.295f7868350ae3b1e80774adc46c26dfb85179ed69d650799d1fff763cbdb078: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7f61b3e59f23bbc704a9e2e9f8be72827a654cf9c4a6c48e0d4c6acf4b19ae2b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b042f94cfd65eea81ed42f269d850c5f0fcd07d763c37953ff909d9b367bae55: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.31c8ef475c738ea3162df4b8aad652a0c203d178d9a0690569b0d7d75f3e1944: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.5eb7adf8327d9c11d86973b2dcc5ce7e712709e84e842e3b13ee9d932ee0d6d3: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.52b1e2a95e4337c3a62c118d921620bc7a969077aa6d53697c43badc9acbc945: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.23a7529232087bcbcdfeb13537e78ac0eb725cd1cb076a349a4579f42c3e7c87: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.27a6ca5582b875775d86d4206a20198f15af2f8bcf246aea59d0cca780ab2060: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b8d894d9ae469f7210f2fbc2093b5a9d34cc1f77c7dd0bf191b70aad1ec5ccb1: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4cc84f8708d8a241338f0e386525fa0b4d110eeb73e95cbe35505eb2d104b9db: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a05694a8738f6ab68a41cb1d492fb582136f4a3a8ffee07ff9712f7d08303e01: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.13fbe405e52767213f5e1e1ebc69b92df2cd7385033c1a27a951171fd054049d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.26005c6681c067ec958eb22db7e20a00a63f6407bf0afbb3c470fc6619cb0f32: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ece9d271f2dec94b6929a0112895fa459109d8049d77360baa0c2e3e6ad5a55f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.bc1b40a9d1bd70554b94e4577ee9a80cb1f02247d418149a057bb2f7a019abe7: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.e18a07890dd7bd713190e53293f4ccd19229ce5dec48b07795a0351989f30017: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.882a0ea745d07b0d4eb5c8277aa516456246c51819a0ef71b788831dc701fcdc: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8eec892f46dbe56dcf755cfacfa2e27e98605f0ddec9b4c4b51280de59941b75: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.07416ffb49ee186a5175dea449396e4da9764cf15bb8a62ff6ab95282bd5af41: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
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
- tejas_catalog_exams query `{shown}` x5: bounded config list: exams list (owner adds), 1 docs a call (cap 50); kept, no index (row order must stay identical)
- tejas_catalog_sections command `{hidden, kind}` x3: bounded config list: sections (owner adds), 5 docs a call (cap 50); kept, no index (row order must stay identical)
- tejas_series query `{shown} sort {created_at}` x3: bounded config list: series (owner adds), 1 docs a call (cap 50); kept, no index (row order must stay identical)
