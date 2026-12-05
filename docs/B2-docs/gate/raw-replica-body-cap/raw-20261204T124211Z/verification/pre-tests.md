# Pre-Tests: raw 副本对账比较基准同源与物化换行保真
- issue_id: I-20261204T124211Z-A
- related_issues: I-20261204T124211Z-B

## Acceptance Items

### acceptance-AT-101
- id: AT-101
- requirement: 人类正文超过 BODY_MAX_LINES 的 raw，本地投影与平台副本判定为一致
- acceptance_target: `_local_record()` 走 `platform_body()` 后，长正文 raw 不再报 content_diverged
- testing_layer: integration
- target_environment: test-pre-merge-20261204T124211Z-raw-replica-body-cap
- required_evidence: 对账收据 decision=allow，且 local 观测的正文等于 platform_body() 输出
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-101.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-replica-body-cap.py
- expected_output: 长正文用例判定一致，且 SUMMARY 无 failed
- expected_RED_output: 本地未投影正文比平台投影长，content_diverged + decision=block
- actual_RED_output: A2/A3 FAIL — 本地未投影正文比平台投影长，reconcile 报 content_diverged（基线 SUMMARY: 8 ok, 5 failed）
- actual_output: A1/A2/A3 全 ok，长正文 raw decision=allow 且 diagnostics 为空（SUMMARY: 13 ok, 0 failed）
- evidence_file: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-101.log
- red-green-status: green
- status: pass
- red_how: 先写「长正文必须一致」断言，在实现前运行，_local_record 仍用原文时必然失败
- task_refs: T1,T2,T5
- case_design: 构造人类正文 > BODY_MAX_LINES 的 raw 文档，平台副本取 platform_body() 投影，断言 reconcile 结果 allow

### acceptance-AT-102
- id: AT-102
- requirement: 平台正文与本地投影存在真实差异时仍然 content_diverged + block
- acceptance_target: 改投影不得降低判定强度
- testing_layer: integration
- target_environment: test-pre-merge-20261204T124211Z-raw-replica-body-cap
- required_evidence: 真实漂移用例 decision=block 且 diagnostics 含 content_diverged
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-102.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-replica-body-cap.py
- expected_output: 真实漂移用例仍然 block
- expected_RED_output: 不适用（本用例是防退化护栏，实现前后都必须 block）
- actual_RED_output: B1/B2 在基线已 ok（防退化护栏，实现前后都必须 block）
- actual_output: B1/B2 ok，真实漂移仍 decision=block 且 diagnostics 含 content_diverged
- evidence_file: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-102.log
- red-green-status: green
- status: pass
- red_how: 该断言在实现前已成立，作为防退化护栏保留；实现后必须仍然成立
- task_refs: T1,T5
- case_design: 平台正文取与本地投影不同的内容，断言 block

### acceptance-AT-103
- id: AT-103
- requirement: 带内联 comment-* 块的 raw，注释维度仍然非空且与平台评论一致
- acceptance_target: 改用投影正文后 drop_comment_channel 不会让注释维度退化为空
- testing_layer: integration
- target_environment: test-pre-merge-20261204T124211Z-raw-replica-body-cap
- required_evidence: local 观测的 comments 维度非空且与平台评论集合相等
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-103.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-replica-body-cap.py
- expected_output: 注释维度一致，decision=allow
- expected_RED_output: 若只把 body 换成投影而不显式传 comments，注释维度为空并报 content_diverged
- actual_RED_output: C1 FAIL — 基线不投影正文，内联 ### comment-* 块留在正文维度里，与平台副本漂移
- actual_output: C1/C2 ok，注释维度非空且两侧集合相等
- evidence_file: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-103.log
- red-green-status: green
- status: pass
- red_how: 先写注释维度断言，在只换 body 不传 comments 的中间态运行必然失败
- task_refs: T2,T3,T5
- case_design: raw 文档含 ### comment-* 内联块，平台副本带对应 comments，断言两侧注释集合相等

### acceptance-AT-104
- id: AT-104
- requirement: 缺 H1 的本地文档仍然报 missing_local_title
- acceptance_target: 改投影不得移除既有可操作诊断
- testing_layer: integration
- target_environment: test-pre-merge-20261204T124211Z-raw-replica-body-cap
- required_evidence: diagnostics 含 scope=local 且 code=missing_local_title
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-104.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-replica-body-cap.py
- expected_output: 无 H1 文档仍报 missing_local_title
- expected_RED_output: 不适用（防退化护栏）
- actual_RED_output: D1/D2 在基线已 ok（防退化护栏）
- actual_output: D1/D2 ok，仍报 scope=local 且 code=missing_local_title
- evidence_file: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-104.log
- red-green-status: green
- status: pass
- red_how: 该断言在实现前已成立，作为防退化护栏保留
- task_refs: T1,T5
- case_design: 物化一份无 H1 的本地文档，断言 gate 仍给出 missing_local_title

### acceptance-AT-201
- id: AT-201
- requirement: CRLF 平台正文物化后，人类正文行数与平台正文一致且不含 \r\r\n
- acceptance_target: pull_raw_issue 写入前归一换行
- testing_layer: integration
- target_environment: test-pre-merge-20261204T124211Z-raw-replica-body-cap
- required_evidence: 物化文档无 \r\r\n，且人类正文行数等于平台正文行数
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-201.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-replica-body-cap.py
- expected_output: CRLF 输入物化后行数不翻倍
- expected_RED_output: write_text 把 \r\n 翻译成 \r\r\n，一次往返后行数翻倍
- actual_RED_output: E1/E2 FAIL — 物化产物含 \r\r\n，人类正文 157 行 vs 平台 79 行
- actual_output: E1/E2 ok，物化产物无 \r\r\n，人类正文 79 行 = 平台 79 行
- evidence_file: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-201.log
- red-green-status: green
- status: pass
- red_how: 先写行数断言，在实现前运行，CRLF 输入必然翻倍失败
- task_refs: T4,T5
- case_design: 平台正文使用纯 CRLF，物化到临时目录后统计人类正文行数与 \r\r\n 出现次数

### acceptance-AT-202
- id: AT-202
- requirement: LF 平台正文物化无回归
- acceptance_target: 归一化不得改变已是 LF 的输入
- testing_layer: integration
- target_environment: test-pre-merge-20261204T124211Z-raw-replica-body-cap
- required_evidence: LF 输入物化结果与实现前一致
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-202.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-replica-body-cap.py
- expected_output: LF 输入行为不变
- expected_RED_output: 不适用（防退化护栏）
- actual_RED_output: F1/F2 在基线已 ok（防退化护栏）
- actual_output: F1/F2 ok，LF 输入行为不变（79 vs 79）
- evidence_file: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-202.log
- red-green-status: green
- status: pass
- red_how: 该断言在实现前已成立，作为防退化护栏保留
- task_refs: T4,T5
- case_design: 平台正文使用纯 LF，物化后断言行数与内容不变

### acceptance-AT-301
- id: AT-301
- requirement: 全量门禁不降
- acceptance_target: 现有回归套件不因本轮改动出现新增失败
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261204T124211Z-raw-replica-body-cap
- required_evidence: bin/test-all --ci 输出 0 failed
- evidence_level: end-to-end
- artifact_ref: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-301.log
- test_command: bash bin/test-lane premerge-integration -- bash bin/test-all --ci
- expected_output: SUMMARY 0 failed
- expected_RED_output: 断言被删或成员变化
- actual_RED_output: 不适用（全量套件是防退化护栏，实现前后都必须 0 failed）；实现前 verified subset 为 69 项，0 failed
- actual_output: SUMMARY: 70 ok, 0 failed, known-broken=602（接入新回归后 69 → 70），freely test-gate run rc=0
- evidence_file: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-301.log
- red-green-status: green
- status: pass
- red_how: 全量套件作为防退化护栏，实现前后都必须 0 failed
- task_refs: T5,T6
- case_design: 在测试工位执行 bin/test-all --ci 并保存完整输出

### acceptance-AT-302
- id: AT-302
- requirement: 拥有多个 I-* 的 lane，review 通过后所有 I-* 都必须推进到 completed
- acceptance_target: `pr-review-guarded::_update_issue_phase_state()` 不再只处理 `find | head -1` 的第一个 I-*
- testing_layer: unit
- target_environment: test-pre-merge-20261204T124211Z-raw-replica-body-cap
- required_evidence: 真实 bash 函数在临时仓库里把两个 done_b2_ibm 的 I-* 都翻成 completed，且不动非 done_b2_ibm 的文档
- evidence_level: unit
- artifact_ref: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-302.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-review-multi-issue-phase.py
- expected_output: 两个 done_b2_ibm 的 I-* 都变 completed，in_dev 的保持不变，SUMMARY 无 failed
- expected_RED_output: 只有第一个 I-* 被翻转，第二个仍为 done_b2_ibm
- actual_RED_output: 基线 0db0c5395 实测 `2 ok, 4 failed`——B2 第二个 I-* 仍是 done_b2_ibm，B4 只报告 1 次翻转
- actual_output: `6 ok, 0 failed`——两个 I-* 都 completed，in_dev 未被触碰，报告 2 次翻转
- evidence_file: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/verification/test-evidence/AT-302.log
- red-green-status: green
- status: pass
- red_how: 先写「两个 I-* 都必须翻转」的断言，在修复前运行，head -1 必然只翻一个
- task_refs: T8
- case_design: 从脚本里抽出真实函数，在临时 git 仓库放 I-A/I-B（done_b2_ibm）与 I-C（in_dev），断言翻转范围
