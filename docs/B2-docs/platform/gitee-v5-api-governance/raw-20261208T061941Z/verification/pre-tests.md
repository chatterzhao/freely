# Pre-Tests: Gitee v5 API 使用矩阵与逐项收敛
- issue_id: I-20261208T061941Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: API 使用矩阵文档存在且逐项覆盖操作方法/v5 端点/当前实现/目标实现/优先级/契约测试点
- acceptance_target: AC-1 产出 api-usage-matrix.md 可验收交付物
- testing_layer: integration
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: 矩阵文件含通道边界、api_request、_api、label 子命令、list_open_issue_records、ensure_pr、merge_pr、RED→GREEN 状态；表格行数 ≥ 18
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-1.log
- test_command: python3 -c "from pathlib import Path; t=Path('docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/api-usage-matrix.md').read_text(encoding='utf-8'); need=['通道边界','api_request','GiteeHandler._api','label 子命令','list_open_issue_records','ensure_pr','merge_pr','RED → GREEN']; assert not [s for s in need if s not in t]; print('matrix-ok', t.count('| P'))"
- expected_output: matrix-ok 18
- expected_RED_output: FileNotFoundError 或 AssertionError（矩阵未物化）
- actual_RED_output: 未物化前文件不存在（B2 设计阶段）
- actual_output: matrix-ok: sections+methods present, rows= 18
- evidence_file: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker:
- red_how: feature RED——B2 设计前矩阵文件不存在；实现后以真实文件读取断言全部章节与表格行存在。

### acceptance-2
- id: AT-002
- requirement: GiteeHandler._api token 仅走 Bearer header，timeout 走 request_timeout_secs() 可配，PR 流程不回归
- acceptance_target: AC-2 统一 API 通道
- testing_layer: integration
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: URL/body 均无 access_token；Authorization=Bearer tok；env 4.5 生效；默认 15.0（非 20）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-gitee-api-unified.py GiteeApiTransportTests
- expected_output: Ran 4 tests ... OK
- expected_RED_output: AssertionError: 'access_token' unexpectedly found in URL / 20 != 4.5
- actual_RED_output: FAIL: 'access_token' unexpectedly found in '...pulls?state=open&access_token=tok'; 20 != 4.5; 20 != 15.0
- actual_output: Ran 4 tests ... OK
- evidence_file: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- blocker:
- red_how: fix RED——原 _api 把 token 拼进 URL 并硬编码 timeout=20；用 fake urlopen 捕获 Request 断言失败。

### acceptance-3
- id: AT-003
- requirement: label 子命令四动作参数形态正确；Handler.add_label/remove_label 改为单次原子写、无读-改-写
- acceptance_target: AC-3 原子 label 端点
- testing_layer: integration
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: add→POST JSON 数组 / replace→PUT / remove→DELETE 编码 path / list→GET；Handler 仅一次 label 调用
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-3a.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-issue-label.py GiteeIssueLabelCliTests
- expected_output: Ran 7 tests ... OK
- expected_RED_output: AttributeError: module has no attribute 'cmd_label'
- actual_RED_output: ERROR: 5x AttributeError: no attribute 'cmd_label'；2x TypeError: api_request() got unexpected keyword 'json_body'
- actual_output: Ran 7 tests ... OK
- evidence_file: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-3a.log
- red-green-status: green
- status: passed
- blocker:
- red_how: feature RED——label 子命令与 json_body 均不存在；另见 acceptance-3b 的 Handler 侧断言。

### acceptance-3b
- id: AT-003B
- requirement: Handler.add_label/remove_label 不再 get + update 全量覆盖
- acceptance_target: AC-3 消除读-改-写竞态
- testing_layer: integration
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: 调用序列仅 ['label']，不含 get/update；写失败不回退读改写
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-3b.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-gitee-api-unified.py GiteeAtomicLabelTests
- expected_output: Ran 3 tests ... OK
- expected_RED_output: AssertionError: ['get','update'] != ['label']
- actual_RED_output: FAIL: ['get','update'] != ['label']（add/remove 各一）
- actual_output: Ran 3 tests ... OK
- evidence_file: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-3b.log
- red-green-status: green
- status: passed
- blocker:
- red_how: fix RED——原实现先 get 再 update；stub _run 捕获调用序列断言失败。

### acceptance-4
- id: AT-004
- requirement: 已落地的 search 原语不回归（单读、裸 list、identity 校验、fail-closed）
- acceptance_target: AC-4 搜索原语保持不变
- testing_layer: integration
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: 17/17 契约测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-4.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-issue-search.py
- expected_output: Ran 17 tests ... OK
- expected_RED_output: 不适用（本项守门已落地实现，不应为新改动而回退）
- actual_RED_output: not_applicable（已有 commit dd258e415 的守门测试）
- actual_output: Ran 17 tests ... OK
- evidence_file: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 回归守门——本 raw 不重复实现 search；改动后重跑既有 17 测试确认未回退。

### acceptance-5
- id: AT-005
- requirement: ensure_pr/list_open_issues/list_open_issue_records 枚举读带短 timeout + fail-fast，无无上限重试
- acceptance_target: AC-5 全量枚举残留处理
- testing_layer: integration
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: timeout ≤5 且 env 可配；读失败仅一次调用；ensure_pr 读失败不创建 PR
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-5.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-gitee-api-unified.py GiteeEnumerationDegradationTests
- expected_output: Ran 7 tests ... OK
- expected_RED_output: AssertionError: unexpectedly None : enumeration read must be time-bounded
- actual_RED_output: FAIL: None != 2.0; unexpectedly None; TypeError: _run() got unexpected keyword 'timeout'
- actual_output: Ran 7 tests ... OK
- evidence_file: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-5.log
- red-green-status: green
- status: passed
- blocker:
- red_how: fix RED——原枚举无 timeout 参数；stub 捕获 kwargs 断言 timeout 存在且 ≤5 失败。

### acceptance-6
- id: AT-006
- requirement: merge_pr/close_pr 给出书面结论且默认不实现
- acceptance_target: AC-6 能力缺口评估
- testing_layer: integration
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: 矩阵 §4/§6 有结论与依据；两方法仍返回 skipped
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-6.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-gitee-api-unified.py GiteeDocumentedGapTests
- expected_output: Ran 1 test ... OK
- expected_RED_output: 不适用（书面评估项，代码维持现状）
- actual_RED_output: not_applicable（本项不要求代码变化，结论见矩阵）
- actual_output: Ran 1 test ... OK
- evidence_file: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-6.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 守门测试 pin 当前 skipped 语义，任何实现须为显式决策。

### acceptance-7
- id: AT-007
- requirement: fail-closed 纪律——读取失败/超时返回 unknown 或明确 error
- acceptance_target: AC-7 fail-closed
- testing_layer: integration
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: search 失败返回 None、非 list 拒绝；label 写失败返回 status=error
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-7.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-issue-search.py GiteeHandlerSearchTests
- expected_output: Ran 9 tests ... OK
- expected_RED_output: 不适用（fail-closed 语义已由既有测试覆盖）
- actual_RED_output: not_applicable（已有守门测试覆盖失败路径）
- actual_output: Ran 9 tests ... OK
- evidence_file: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-7.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 回归守门——重跑既有 fail-closed 断言；新增 label 失败断言在 AT-003B 中。

### acceptance-8
- id: AT-008
- requirement: 全部契约测试与既有 Gitee 回归通过，且登记进 bin/test-all
- acceptance_target: AC-8 契约测试 + 不回归
- testing_layer: end-to-end
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: 7 个测试文件全绿（11+15+17+2+8+2+3）；test-all CORE/CI_CORE 含四个新测试
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-8.log
- test_command: python3 -c "from pathlib import Path; t=Path('bin/test-all').read_text(); assert all(n in t for n in ['test-gitee-issue-search.py','test-platform-adapter-gitee-search.py','test-gitee-issue-label.py','test-platform-adapter-gitee-api-unified.py']); print('test-all-ok')"
- expected_output: test-all-ok；acceptance-8.log 中 7 个测试文件 SUMMARY/OK
- expected_RED_output: AssertionError（测试未登记）
- actual_RED_output: AssertionError: 'test-gitee-issue-label.py' not in test-all（改动前未登记）
- actual_output: test-all-ok；7 个测试文件全绿
- evidence_file: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/verification/test-evidence/acceptance-8.log
- red-green-status: green
- status: passed
- blocker:
- red_how: fix RED——新增测试与原 search 测试未登记 bin/test-all；登记后以完整测试文件运行确认无回归。

## Unit
- acceptance_target: gitee-issue.py 的 label 子命令与 api_request json_body 参数形态
- testing_layer: unit
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: AT-003 的 7 个 CLI 契约断言 + 4 个传输断言通过
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. `python3 docs/system/workspace/scripts/tests/test-gitee-issue-label.py`（11 OK）
2. 断言 Bearer header / URL 无 token / JSON body 形态

## Integration
- acceptance_target: Handler 的原子 label、_api 统一策略、枚举有界降级、搜索不回归
- testing_layer: integration
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified
- required_evidence: AT-002/003B/005/007 全绿
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. `python3 docs/system/workspace/scripts/tests/test-platform-adapter-gitee-api-unified.py`（15 OK）
2. `python3 docs/system/workspace/scripts/tests/test-gitee-issue-search.py`（17 OK）

## End-to-End
- acceptance_target: 全部 Gitee 测试与 bin/test-all 登记确认无回归
- testing_layer: end-to-end
- target_environment: fix-raw-20261208T061941Z-gitee-v5-api-unified → develop merge chain（PR 由 team-lead 集中协调）
- required_evidence: 7 个测试文件全绿 + test-all 登记断言
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. 逐个运行 7 个测试文件（见 evidence/acceptance-8.log）
2. 断言 bin/test-all CORE/CI_CORE 均含 4 个相关测试

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本工位为真实 feature worktree，所有契约测试以真实 Python 运行时执行；无需真实 Gitee 写操作（凭证/网络在 test-pre-merge 侧由 daemon 覆盖）。
