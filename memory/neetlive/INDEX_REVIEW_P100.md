# Index review, Phase 100 F (REQ-579)

Source: MongoDB profiler (level 2) on a disposable NEET database while 60 TEST students ran the whole hot path (sign-up, catalogue, live status, start + pack, 60 batch saves + 1 single save, status, submit, grading, result, analysis, board, my tests) plus signed Witcircle feed pulls. `planSummary` is the winning plan MongoDB used (the explain answer); keys / docs are totals across calls.
Re-run: `cd /app/backend && bash /root/p2/solo.sh python -u tests/index_review_iso100.py` (rewrites this file).

Query shapes: 200 · calls profiled: 4302 · COLLSCAN on a hot path: **0** · COLLSCAN on an empty filter (whole small collection, e.g. a settings list): 2

| collection | op | filter shape | calls | plan | keys / docs / returned |
|---|---|---|---|---|---|
| tejas_attempts | query | `{id, user_id}` | 360 | IXSCAN { id: 1 } · IXSCAN { user_id: 1, exam: 1, started_at: -1, id: -1 } | 360 / 300 / 360 |
| tejas_ledgers | query | `{id}` | 300 | IXSCAN { id: 1 } | 240 / 240 / 240 |
| tejas_attempts | command | `{$and}` | 240 | IXSCAN { user_id: 1, mode: 1, set_id: 1, started_at: -1, id: -1 } · IXSCAN { user_id: 1, status: 1, submitted_at: -1 } | 173 / 60 / 60 |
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
| tejas_operations | query | `{_id}` | 4 | EOF | 0 / 0 / 0 |
| tejas_site_flags | query | `{_id}` | 4 | IDHACK | 1 / 1 / 1 |
| tejas_feed_items | update | `{_id}` | 4 | IDHACK | 0 / 0 / 0 |
| tejas_live_day | query | `{_id}` | 3 | EOF | 0 / 0 / 0 |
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
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7455d0f18c5c97989cb8c991454435b6a2075485940fab45a09ef560768cfa6f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_student_packs | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a91e36f1b17c579a7c12160ae23a5afe7957961c4fddea4906821bb6b2b87d33: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.103f666d28ca5b31930d036bb97ef51c8b1a3f10289ec3822a33c27b2021e04d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.be4a8bb61b3181ab74252cdfb6c80dd95f0c38369500e29a639ead1a013f3bd4: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d12563fdb529e1ccf1234605defa44f5f3dccb5a4753b32ccc2930386e793a0d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.46fa3802339b97ae4152f99ca4b928e71893983092d6eb7b5a66f99acd461d1e: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.2bb65865513df191ec33843c207026fcc933b535defd9f26ab6ff31fff152693: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.330727c578deaa2062114830fcbce47a6073c7291e2f3c050f75548f9c9e0803: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4ecf9ab8fd64ffe47a3c0546d07043961f256fb9b08462a4b16fd4533fee0b94: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.5f748d196b77161b4f1b591bac4216bd8b565b0232d058c227a65746b55eb1fc: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8acd59f6fcdb0a5e6e34b0c1c251194e481e8f29fc1520c7dc69d42eba617bc8: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.199b9eb0d151c10d005d609e31f2024fd0a2206af1badb4cb738948e4267d3bf: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8f5bbd74db3cd863c7014aa907d1ba0f897267b4def88781a2d61771581e0ef1: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8b9bdec2c76cb0e0ca6e0d669256959dfec3e82db35b52e6969484713c5fb963: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.6607a76efba1ede0c1a4f0963dcd681cd859e95789360f7be3bb8656ff28dcfa: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.dbf23091a373921d72e76c1ea1af091597cd7f5daa611481f01095db05e63124: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.bb297ff068a8a070cf4be4ffc75515dfc25d2f7983368ccc0741f22a358083d2: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f4248cbe5510445648b8bcd8416ee66718340b2d01284b303ae0ac2a31a84a36: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.be99a38be3e3a81429ba63edafc2828e94408297303fedd56b2ddffae1caa4ba: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2873694f689db3ba5607d5192514f8b65f9024c6a1a28b9a963361fe0120cfa2: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.61bdd207abde4ec05c07843c7ce82de57ffb72cdfa88bdb7966d0d4f6d74aed6: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d7f3b13c68f1a0fbf9dcc7d6b200f8386cf4e427ed5c87f3f965c754903159ef: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c46418f3cce41e63c42a11f70da572e594ce2e9a36f76bad503d15bf2412ab54: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.9c66197890cc14f3377b06cfc9850a3884cdf8a471f83de89fa878cfc319b68d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.56127f2ccd0a161890fc4d63b4bfc20aab56d4af1dae5d317ef9f927d9d53f6e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.238ab9c1221aabf93440d27ecd70bcd4590a90df98454c74947cb4e2e30730ef: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.48c54f3c09a785989318c21f7790bf8073977cfc8394d4dedc0eca03a2a5afeb: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8150a5ddfe3ac0d064a0f3ca9b3f66bb9ee9aee19140812818461c251b3d588c: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.52e7714995c58d6be0118d8f78f107b82cfe8c4bb9b5b5b5a0361b77902ba48a: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.def591d4c3e302a5e1d65761b31f2d0b39849ea00516dce459cc33a999600598: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a17ee7060ea32788568de654b419aca4cbed7e11cbed089f7fd019f152c4fbbc: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.23f0bbf141636f1a2a1867e25b5a61e905c4301c327d4d16fb4b70d38ef05098: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.27b0ef0ec5211942a597617676835827409af80d36efcf0d3576c6301901e678: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.457da5757ebcd29815e88bb6c8e8fb066f41788838cae475787fab92abec4f4b: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.85caba8055f16313c4444a8152886e6b6e123de92ed673eef3449dad16b36301: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.3aeed751823cb32ec258b708953f587c54dc2de4255dbeda777c91c69b185480: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d31c329176647a0e715a7230fd60cb4e5aa0932e99593ee13982006d67df9e09: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.9c2ddbbadea7575ea45e2d649958a8cd2d009f074bd5dd0e0a837fa4805a6540: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.69901e8c58175aee53cc3bcbf759e9d385ee84abe6202577da3834b50751ae2a: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1707de9408ee722c645028068ad2ff46d4193e6e538c11cb8d6225f09d5c2d91: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.1a7bd73886910d218377f7a83ffbbfba386228c18130e12797d00a782b5b0b4a: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.08dc25ce610303c5392583e8cd9c0513e78493e9a9f4d8d4510f4561ee9ba775: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a5feaa0b6dc7410ff7fadecc361524f07f55d9c30a3101f7b0c5cdefc87435d5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.5120cd09b2b6684c9147fe2a7b883abfe6c777e81f0f4eabf8b945e0faf3e083: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c7ff42281ea232418bfe9984ba50cf06cc6c0a5c6f28f99124d630379a2e31d9: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.97c0e09b6ae429c346fbb54ecd96bcb4f299bad20928e5778605ac27e83cbd6d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.344a768a9ac01ce50a7c2792610f9214f187f778aa287609f2ec2a8051e0ab8d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8ad7a7dacfb72f6e2a91ad34ec550e27fa6f9f9c740a7d706f2f75c510fbce61: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.80687ea17b88efef442c90f5d681c1de7e58bc3f5caccbf49f3cdef96a1b7773: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.14604b2f68554fad0b93a9f086b1d8e3a02b3b6f293e11e2c13fe9376a991ea3: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fc91b196ecc6fd6e7d82668f9deba875d07c877a3eca0299ccf269e2a3d1f2cb: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.975675d2a9b31ffd0a81f5a254beab4e714c4a6275bd932c548ad2b570939169: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ae8861d8520d45e961bf042d8b5f20e38f3158caea04ee06c2c836c01ae64126: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.0c54f771bc9f2889863b92c89c454a78092291058533e23c822ef995e0afb3af: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b396752d237b1c7232c232397989995dc1ace3556d0e46926fe9c36a55010b2f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.078d6056b3a6795c81d8f2f60eb1817b1230f96afef9755e460020af708527ab: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.37d69acd9e91dfc6136ca59818e0e245ad93ee8c15ecc4bfd553d86b43bfb197: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6fa78811aa14a74f2ef65a275b83886ea8fcea93d8a8a9c9816872db7958eb9f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c0fab8cb9c4401100d35fb7e35ec6a2f0ef97eeb621483b10796d1660e2f3d0e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c1db3d481427d80e5e4d171de394d6a29c477861f3f4128f607d4e535722adc5: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.e4f1aba45d2f376b8f71a5c29dd552b9d3626c8674291dd7877aa8d84a56794c: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.0eee55714b0d87584c94b3e72e1d1bccc185583806472c7e02ad09dce349485e: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ec6245cac01f05ea5a25a8429ebb36b995e96a2d5ee749b2d5b47940c47ecb43: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b4fad3f9aa25074c788c8d144327375f73251fe09d38511dbf4bc9b6f0e587ba: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fd76f1946c8854e683c426236d14f5f10e34688ebfaf58960e948b60b5c62e2b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e7352d01d671484a424290fccbd10af1ca80f56563051ea56cd9edbbc328e48a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.9652567954f846b04a99d7b59bdbea569f3f2851f229ecabb9bb6baae2785172: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.ea54622ce8734660d05cfedaf562bc082726ab4ad9da1f3576c10e26ea09a30a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.1ee5388c1d067db7f4b2750fbc2e1b51030950a7dd5318801e94a83f11a4e74e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.22b8bf8fbe3b5e163e83daa5c7b19c4bbda27272021f4837bf15d7b4a492c5c7: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.02c17eeeabdaa3affab8722e635667442e018a1a697ca69da39709bb5d6c9198: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6523f821400f9bb0ced7b58e70c4243f7b69b8a9a265902d2d89f6b9dafe66e8: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.e1f5c7e760d5e9414d4cd5a45dc8d155af878cc64c83a4c42d456960a6a081d0: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.cfa60b5bd1f69f118ae5ba6abd96a099b4aaebde13d11f94a02c53abaa6e9b64: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.9bd02031a34255c9874190eeb805515980c536fd37ae1f5953fe7d6f1bc6674f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d0dbc3806ce235b6cc474bdb44bc32ef203d29beff0f8a98c6073a6982cc0cb4: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d64efbff7e43b205fbacc618e3d9379bb829900b945e07d3ad8cc4264c2e9129: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1c1fa276177394bd43823b0ea29af74ad61891d4d481d7d7d100614278ae6fb1: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.af07d860d63c3d7697d0e4ece98fc02a5e2ee9ff3286352f468c1c838d1c4555: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.56feb9236b603e37dc2d07f3aaf4da956eec70e0e73ffc3d27626c6fbdecd432: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fae8ef5f5f903a9c47a2960947066b7599903dece8cea66defed8daf711299cc: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.dd6ce10fb16613678fc74c13e9e7695832806e12aa826f07aec1dbf21737c95f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.79280ce71c82c0047d81acee29b8ff650545e34ff63e3184b5e04b877190a5d2: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.975b40a4b2bf963cdfbf149b5f357951db6fd7f26aa90117140b776c9eae3349: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.2335bce83d47354f48e4c02935500be64d24191e1ba8c647efeb452ec737e4bd: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.25ddf90e63e6aefb8dcf95ea39e1412da8eef49a3afa1b977effe888e123ae46: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.2b133be8e6abb25887d7f70debce0b6c948f8daf84031e139ecc09814a26210d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.bc35297f22acdfd4703c620192e1850fa78db5c1f49f7ae101e2faf1dc9f4eb2: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.67b036249dcf600d60e6cc7db492cf6a8f63bca5e6332492fa1ea98e5d63b358: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.009c19d05562706ea063c7a3c8e09f037fca41dff0d2a9807f2b0793152c446f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.382c6b8f99d58e6913f6cbaa02d532d2abd9154c3f1b2e0dcec77dcba0f1f6ae: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d7c1c79ad5a6d76a804e33dfa3e1d5c66df8b6283905c22d5cc9d0fd58e891d4: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.9b9d127d51a81ae9208299bafbb07d547db6cf5dec55974e6f72ad10befc9742: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.22c7baf63464157828f65c4769cf640c5849c50c8eabc638b212b6470b34c858: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_live_minutes | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.6c18a0062019b7343fa77e4db8da441a67db28fd1bffc0f8a530077c8be4c7ca: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.19596bce742e21448d4993ec330bfc2e4535c1cca67380763cc48ea8e6dbd1fd: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.60949c565c76985c0f9f1bbe59e513943230f635cd3ec9f59d48a31cf3946f76: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.5122d68523bcf5556d7bd90cf94098b20f2a09bc3f395b991a4195cadb60b2b7: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.6561222cf504ec544e2d640b90a0e9098523ff39bc0357fc7a5f112bddcc1c75: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.75ae1fb60f92a5e7fa98c1b4d069852d5117088a35f62d96c8f669d5e373c70d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.1c0e914d78147d03882aea6ba1092fec66ae7bb924562bbe954912e3e57cbfb5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1d7d0b13d9763fe0679305870c1438e2168df43dfa291f8d4cb2ad99499c89c9: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.00d0fa3e24594fa058d9b0eef149ac99661a365c23e5defc4d1ec92a75624fcc: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.5ba9d99fd766b6adc1b9dabf10e2d4b7b32fc4f0108d03afdeaf194964e94dd5: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a4659cd95ec7b1e6476c2c1bd4e7edce04aaf929a98d3d8d27ffe0834984e1d5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.fb587c4c8c09d4ae29fab919f9a0e774a3fc6546b07ccb9ddd5af338b27a8349: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b5b2c2a80d9fbe0d1f5629779803613c14af92b96b599c75a41a5bb7aaeb2e5a: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b82696fdf6686e10d720340b0c9088f8ca8319dee05c77076b665ce50dd2b93a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.00c0f504b1998c9c60445e51b58fc0fc53c0e5b5e292771d7329cc29630ef457: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.39cdd1f8a6faad4efb01a5bceb68717fcf4194155dc455af426ca88c39b80283: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ff37fb7f235f40340160468d81b353e0e33a8ffae9b73708b5f6d37d8f3e6dd5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.446d478bfc3cea34ba014b75305d9fc354ff50286aa86df831a35e0732cace4d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.bd6d51ad0db252c2bab9475343a24341755b76d8775af8b1d34082b5c3c2154b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b28cdabe419ccd36865b5e0030b8eb579a3a17f90fc7493a575a091a1c149251: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.844b9ee1f59b73942c4853e22eb0ed8fe212c804ba7a6de799a5c92d95cf9a9f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.cd31342bbc6a15b81126f6de1636432dd1e9feec9adcad39e01dae50288f82c1: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3f5c52cfcb7f0bfdbb6df878118266905c7c6581a3bd8b0d2fef5aeb835dc37c: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b69d92ded286b822d0a84fc53a869a8086e7c159243dfcda6f77f53fe5f02e98: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.33d043f52b0f0b7c69f56546b06767491f2919c4d2442ef403d0a75e0d875c1b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.9cbe5cb74f735c391b46cfbae18040b750de41fae4c379b91d7781743abb8709: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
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
