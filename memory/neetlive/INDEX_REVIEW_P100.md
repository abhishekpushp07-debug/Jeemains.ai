# Index review, Phase 100 F (REQ-579)

Source: MongoDB profiler (level 2) on a disposable NEET database while 60 TEST students ran the whole hot path (sign-up, catalogue, live status, start + pack, 60 batch saves + 1 single save, status, submit, grading, result, analysis, board, my tests) plus signed Witcircle feed pulls. `planSummary` is the winning plan MongoDB used (the explain answer); keys / docs are totals across calls.
Re-run: `cd /app/backend && bash /root/p2/solo.sh python -u tests/index_review_iso100.py` (rewrites this file).

Query shapes: 200 · calls profiled: 4304 · COLLSCAN on a hot path: **0** · COLLSCAN on an empty filter (whole small collection, e.g. a settings list): 2

| collection | op | filter shape | calls | plan | keys / docs / returned |
|---|---|---|---|---|---|
| tejas_attempts | query | `{id, user_id}` | 360 | IXSCAN { id: 1 } · IXSCAN { user_id: 1, exam: 1, started_at: -1, id: -1 } | 360 / 300 / 360 |
| tejas_ledgers | query | `{id}` | 300 | IXSCAN { id: 1 } | 240 / 240 / 240 |
| tejas_attempts | command | `{$and}` | 240 | IXSCAN { user_id: 1, mode: 1, set_id: 1, started_at: -1, id: -1 } · IXSCAN { user_id: 1, status: 1, submitted_at: -1 } | 175 / 60 / 60 |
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
| tejas_operations | query | `{_id}` | 5 | EOF | 0 / 0 / 0 |
| tejas_catalog_exams | query | `{shown}` | 5 | COLLSCAN | 0 / 5 / 3 |
| tejas_feed_meta | command | `{_id}` | 5 | IDHACK | 3 / 3 / 3 |
| tejas_live_day | query | `{_id}` | 4 | EOF | 0 / 0 / 0 |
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
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7e57715bdf6d79eb06add8601a1ad6210091d0e32fc570e1cdac524668d44e8f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_student_packs | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f73092011a108957e41c8bcc8d0b203ee6dc140bcc4ce1f6f3545d67406de6d9: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b1c01e43d97777aec836a8c4540812839895fbb4636e8eb8c6260b6fb6f9ae21: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b515e515e95284160df0434bddfb04fa14a19b7ea874a6b819908b28c002be4f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0251e667f57ad3b51376e9084bde1729de0ea029db8dc23f7f3f36f897c15fc8: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.31909cbf4d2b32f649ca3cba17ceeea89d28207099506e93303d49581c3b8fbc: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.da261807accf87a3d1d3d7b7ead6eb304b6d830105dd1758452c6bb8f9baa4b2: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.060760b4083deaf94a4a3f0fd3059d245feb5dd2c2b16a9ca426de8cbb187ac3: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4f1f8bb4b1085fa08c8af8b1b6756cf1cee6c78d06c256db41d09fe984c00b1c: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f9c6fecf1866a586a343441a3433d8b000dc442f465837f96b25539241193895: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ef2e84f26c9a7b68bc00697ebf57d3e2a5599c5509a0ad7028bbee75818b9ff0: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.853f3ece59001db7a5fdf3e0a3fe948a6e77c5c202b6bfa388338b45504102a9: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.51544772ee4f53c2caf0aee9b449079e91c020a5a41fc86cac224287c85c5e38: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.275ca5d40c8dbf7000375bbb3f77f0d9e631933d87e5b4eaa1d25cf556f046f6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.76fdf96b5760c3e25129be09a690b5f8aff1060d83677979dc5be89631765854: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.eed1d1e6e2292dc195b9618563ecd3ad9f2f6774fa1ece5b813659883c1fb3b0: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.beee6a50d48e6eefb15e1793639d3a0c78ebfd03602046d69b957ec18aa550d4: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c60a29c37bef1ba34ee746fd4697ac29560fab720f215faa3c3c76ef8ff0e177: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.36b0511f37267b5dd337c9ff8a31fc6b76966c9036843664032907236b419d6e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c2e8b845bbc10a3ac84fc89bd722555d4cef70e3b01de4d19e7a08a75ea4d67c: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fde156acafe1477a8f0c67dd8fd020dd66ed9b2e9f0638ee36b2ea5daa2f3b7a: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.21cd37029c7df237ad816ecfad8a16db8a7d4e88a93b6e3ffe4884186f0f54ee: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.aadc4fa20bb8c0af188baa34d199b637fb47b9fc9a66682a87b5c427d31f5554: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a8d4f1fc94f6dca2b1dda5181c20bb81ed8e9b78dfeef146bc9174bbe6f2400d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.cfa03770b8332bae54cf46e2b2936d75a0cebe7c91e6febd085a32a286493202: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.dab56a8db6df0c1486c06757c4f84a61cee62647f93b5d78135b4f0db0f243bc: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c80c5c1fd96e3899ccddaf58bd6ef914de3f25b7390f64c07b31a4f7e97c11ab: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.72defe1c98ca5738ad16bb30872f16decc41a53610c6cbd74689c7414b2cff58: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8fa7736b5b0e0924527f6ca06de632719c4b4e9deb62878bc0b5b237d6c87dc6: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.103cbc110c7e73026fdfec6c20acf2f541d90dcd7d672a39786102ac4746fbcc: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c73123dc44eec37c498020ec5892b1e136f29c600c00604804e1bf31182197e6: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.4254e3f43b3e692278ea57f515ab2b750f2a1a2a1e786c91dd8dcdca9126edaa: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fb2aafcf35cebdfaf5f68e60db49cbae6c98270aab2ed037935a85081bd54171: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d63ea7d771653f184510e6efcee21ad8f02d3aa30c47c94f82aa33a8e7f6f172: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.6f86be27e1e9c29c62b39e289c0e4b02ffcdaf9d9eec739a387eeb6c90aae68f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b66036d7f3812ba0a8a1ef076b400b3d11859bbe10974e07c1274d636579056a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.527c331d1ca6739b7de1e2709373f6a145315f85c7787799dc5150979a6cd878: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.efec0f2245df51682d60b0c7361453bca47901eae2ef619712be65e3d5f38e83: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4c7a9e1abd5be2d2345e1f84e430a6221471d73fd33d725e931911eed6d17581: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d750646efb74631bf2a7632458587d702318678274a06af20861a271378268bd: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.6ebfee3e4c88ceae14a76ec1f9eb64ccc3800f2283c5d46a8034cb60d79e18b3: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e40c1d33000cf7f1d671c7300e3c9248e17d4f1d999daf46a2d7af93c3391378: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7ba291c4406a76d3d7f139e1dd40dcfc325b0080bdadccd75bbf2303bca759dd: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.21386ea5f9721a6aeadeda30154c8962a2456fa998a1fa8bcd98b495b5d36a45: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.245a88270900bc62ab93a0c4e500c74d45bb69475683c8b9bdda774fc89745fe: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.999cb75886e7cadcb530e60ea7fdabc4ac6e71a901ee0ea58c973645378a8205: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a4a4842a609e47fe4fb1a6baf477bbb7a9e28c8fdc27ef2f6c1ff1df5e87698c: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.87b3cd93f362eb373ab8ad034afa0995c88b4e347f78db3f302260bf899f9925: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.200d1825cd6d1ce87d21ec2051c3f6852f1ba1d954ecdad645c53282c0cbdabe: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.0e0d1f8380ad34a5f80c014672665d76adc92b08ef8f002f73d4e1558a74bbbf: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c427479dfcdb7e00654ee5381be56bec15b08facae788b58edc878d3bc2c6a22: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.471d94bd98416cacd74c2ec240ff160deb4d1fa7a214b9bd9e87a469cbd682c6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8279e99420abd33db763b2b425288255da3342abea5a8f75a9750e92db85e830: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.56fd836ecf78f9d79d9235456876ce19e5e7f5c998c28e674ecc82112f287979: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.9dbfc432b0321024f654821430a791f772253458d7699375474500ce212fbfac: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b4ce3c612ca65d99947c923c91ebc323b72ae7d17af04f0ed2b03d4c5126d8d1: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.cb33d76ab9baf7cee5298b8c7c25e4862bea2a1cdb6dab54058b31adb1721273: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.390b00c5c1e69fdf2e47e24e1463ae8578184e6418c451921dda793f40773d33: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a59519f0cc916530a533bf66a733e3313d5ee0954a8c433191179edfcdda63e5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.3aa7d3062798de50f3babd012c4a815eae89048bd0a2193d870139df781ff7f7: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0edefd8bbdf206a0c7a2c204f0d1851382a99ebe8b1c2801064bdf416fe70277: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.830a376b8341b54ecc39f1fd5672fce7338bf22825037866769a9750e101fa63: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.1a77ba12bdb0807e7fb45585fc7e3341837ecf520dfbb0246536799331baada3: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.35bd7416691b37214987fe9697979d94df9ee2bc18aa1ede8e24e01e6d4adcfc: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a7a38f313f9a727a89a7048954baaf1818d56ab25ccd4f50c2d61b3b1014ebd4: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.fb4313d0e8cf9bfb3ac43ba606b3d4a5cf135309cbf82409b0139577e34de1ce: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.05d2432a3ff20d13e75dddc923ff7fd4b64958151f7dbbb29976c8f168a047ff: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.fd20643735a32e9aca71559fcd5f10e3a19b65fc1f4832cfb58c204dcdbb0122: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b3f4d4c51b2a72d76251e24543046d80651d5b538a6c6b778b7f810fed071aea: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d112e8941956b15a566ac30205b53668bd71d7a6c39b1561ca4b130dd3505f44: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ea8553ea6d2af787235c42140ed168a06b33cbca2273472fb14a0cac055e556b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.4177bf1d5ce2f36412ee21f40faac56d373966122a5c76d6142f88050df4aa7e: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0f7d8c7d222820b506dbbdbe5391ca811915d6d9ba4ab29bb999ac6f551b46fe: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8d4e66487a7473ddca5aa5affc963f8a9bff73cf41330d32870ba2d0ba85acd6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ed438f08a466d020bd44b94d697bea041bdf8a343cfc784a0811919ab944ccdf: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.39f960ffaf8eb2f06ae0fefaee4ca3b70933b9dde2707213d8a50d086fe60880: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.31da7c793a9b94d9c92aeb8072f4ab1774fc0b731010d8b82fec212e5c00658f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.ab703696079f89bda50c0eeaa2b87081a13622598741b26ae5cde3603f3c8ec9: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4959fae2e7b7fac8ce7a7c9478ddecc35b67d3bfa4d8f85416325e449108e0e5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6e57af254331b5f82b1e1eccc26d185797f4655fa672843ff0d01c9a386a72f8: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.f94c35be834d7417fe67708e15091a04e6b4e4dd642be5fdefa94fcdcb09bb73: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.0d4cc76ca952074ecb9cdad4b27b3b16714c225b079a94adba1514a9993dedfc: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.31d1843f94672054e5b41f9ba9721fe959920f29d69c395a71b36c1775e4916e: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.0e831912a98602f62ba9f90f9651a6df43f002fb78e124f2dbb3d5fa5ce852c9: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.39094cfa7c1d384d20dc5c71bce14b4c4bddf0e19bc128e0e7d4352df06246c5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.55f62c7aff2782dd3908cf91d892018c8987c1f58b33440e7d41a4a89badcee9: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.17562f235f03d82745112b2e13497f065700a28f35752f5fc9785bdccae727bf: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.3c2b678b9be893056973f97d20d1779e1ade47f4862840528458d286451db116: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.04f34a02c9a072c005c209bc2e9a76b606bae7694c8e2890cea70c15ce8a0ce4: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e336b020d26720e1f1182fee763fb4e61b9ce50fdb7c51640830f40aff168b87: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_live_minutes | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7f1f499fcd700432eb11f082656b9750567ee109ecda2cd9d3f8d91e7bf70ee1: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.39c97cf53e1e6dfc782dd5e03a559d799dae0ed1a11a0719cdfe63e8b805ac64: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7b4069942f83ef04e8b792569310044592fbbe0370fe258fb365cff89c812da5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d305713f8ea141637628ce29071bccc2e1a4945bea31a83db6674b68a8cfe7a6: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8c19aef8ee6230d0c1528724a72435742ed53036a898f79d4cc1a6dfa83c5e41: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1c5bdb3d14ce9ce51abbf3ea9de992dc6a3452ccfe0ee1d9aff4b00488cabf4c: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d54631f9bf71f499846ad8a9fc3bca0f328da987a5133918dbe5db8b5e8b9764: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.bb46eb491d90a3083018d495a1b1c3329d4fe76b5e751e8398b4e4c772b7968c: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.494349408d3c1316eecceb4e26750a56fe238a669f58df082e3ed55d357cc533: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.caa7e360d17e2162f03070ba132f0da92f0c1b84ce0f58c024cc920594e553ab: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ef532c973746b6ee627ee329d889eeb2a0e465debc1609327342d2da3392c8ed: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.19304f8730fc2278f68a18fa317bdc5318064d9eff714e549178e8fb42b6e5ae: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.243d6c5c904b12519ca88284e837bed66f2b25465e5507f8cc2c6f87d659f7c4: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1e88c064e3e769aa789cd5eab5cd387ca07ca3206d969f230f320d0f62d9ca1f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.5732fd55060dfba211068f7221f8990fc92721d2a621e8b6821d5290d7d4e6e6: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2a2966395b9249b0cb916b4e67a4d7563ffc57918b2fd12ebdff7f1ad989cfc2: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.9ac8a17df4d223d24ad1d112d913e7eff33197abc643fdb60199c13de202d1aa: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.ba11b0b9fcc79181982d201cfdf9177da1b2d0b1117dc9a92436f6ab8810d8db: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.f7c31466bbf0e45e47ef793a7add3058faad7399c44632441569a730f5a06327: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f573b76a951f170846965818d456a8343e0eb9462c961053908c43e89c8f10f5: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4a9482dfab9cf6f37cc353c2074b3b0091a5a52c6f1cfa1c8a2ec8cfd33cff01: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a9cce0dc710f54781d095d69d6541903b0dde685a07bbb0ba751d45cf8679c1f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8c3da709918f1e18e000c2a2bf1d7192715f3c40c315e68d704ea006c54dbc23: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.f955f97784a6d7654be0364f650135c60683e95ac22022d4fbdef2e626bee619: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a6245ac57068df2a0c5a3ad1b5f1edf7cf66d786087af5897c92d0a4b47b91d8: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.3c8a40d0774caa14a3a96a5c8024800fbc8e9b3381972d6b8c750acdd90b179f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b429d43dcae08a7da7b817cd73414bbd2fed1839981818f1310903e2e91360b9: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1421aa407be761c27782e53b28df08b805bb3d7f37ad62669d70732d9fa46283: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.9e34a223b4cc7f36971ad5b43fae80dddbbc4b3abbc07acd3aecb633975568fd: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8fcb265f7ce94c64a1c8dfd4b2d580c6269d8dc775c8975b3785a1f253213743: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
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
