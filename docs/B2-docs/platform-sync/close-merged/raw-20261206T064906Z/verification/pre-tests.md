# Pre-Tests: 吸收归属与 content_diverged 处置引导
- issue_id: I-20261206T064906Z-A

## Acceptance Items

### acceptance-1: platform scope 的 content_diverged 携带建议命令
- id: AT-001
- requirement: 两个可读平台副本内容不一致时，platform scope 的 `content_diverged` 诊断必须包含 `suggested_command`，且值指向 `freely issue-sync update <raw_key>`
- acceptance_target: 诊断可操作，不靠人工识别方向
- testing_layer: integration
- target_environment: test-pre-merge-20261206T064906Z-b1
- required_evidence: 测试断言 receipt.diagnostics 中存在 scope=platform、code=content_diverged、suggested_command 含 issue-sync update
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-001-to-004-dev-GREEN.log
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A4
- case_design: 构造两个 status=ok 但 canonical fingerprint 不同的平台副本，调用 reconcile() 检查 diagnostics 结构
- test_command: python3 docs/system/workspace/scripts/tests/test-absorb-finalize-guidance.py
- expected_output: AT-001 ok（platform scope suggested_command 存在且含 issue-sync update）
- expected_RED_output: KeyError 或断言失败——基线 diagnostics 无 suggested_command
- actual_RED_output: 'test-absorb-finalize-guidance.py: 7 ok / 10 failed（suggested_command 缺失、pr-create 文案缺失、3 SKILL + ibm-framework 未提 promote-finalize）；既有 title/reconciliation 护栏 rc=0'
- actual_output: 'AT-001..004: 17 ok / 0 failed；AT-005: 三脚本全绿（17/17、20/20、4/4）；证据 AT-005-e2e.log'
- evidence_file: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-005-e2e.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 在 develop 基线运行新增测试文件；断言 suggested_command 存在会失败，证明诊断当前不可操作

### acceptance-2: local scope 的 content_diverged 携带建议命令
- id: AT-002
- requirement: 本地投影与平台基线不一致时，local scope 的 `content_diverged` 诊断必须包含 `suggested_command`，并提示 absorbed/open 时走 promote-finalize
- acceptance_target: 本地漂移同样可操作
- testing_layer: integration
- target_environment: test-pre-merge-20261206T064906Z-b1
- required_evidence: 测试断言 scope=local 的 content_diverged 含 suggested_command 与 promote-finalize 或 issue-sync 命令
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-001-to-004-dev-GREEN.log
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A4
- case_design: 平台副本一致、本地 body 不同，调用 reconcile() 检查 local 诊断
- test_command: python3 docs/system/workspace/scripts/tests/test-absorb-finalize-guidance.py
- expected_output: AT-002 ok（local scope suggested_command 存在）
- expected_RED_output: 基线 local 诊断无 suggested_command
- actual_RED_output: 'test-absorb-finalize-guidance.py: 7 ok / 10 failed（suggested_command 缺失、pr-create 文案缺失、3 SKILL + ibm-framework 未提 promote-finalize）；既有 title/reconciliation 护栏 rc=0'
- actual_output: 'AT-001..004: 17 ok / 0 failed；AT-005: 三脚本全绿（17/17、20/20、4/4）；证据 AT-005-e2e.log'
- evidence_file: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-005-e2e.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: develop 基线运行新增测试，local scope 字段缺失导致断言失败

### acceptance-3: pr-create 失败块给出可执行判据与命令
- id: AT-003
- requirement: `pr-create-guarded` Step 0b 失败文案必须含 `promote-finalize`、`freely issue-sync update`、`freely issue-sync close` 与「本地 absorbed + 平台 open」判据，且仍 exit 1
- acceptance_target: 报错不再只说 resolve explicitly
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261206T064906Z-b1
- required_evidence: 结构断言读取 pr-create-guarded 失败块；既有 sentinel 保证未改成放行
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-001-to-004-dev-GREEN.log
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A2
- case_design: 读取 guarded 脚本失败块源码，断言四类文案同时出现且 exit 1 未被改
- test_command: python3 docs/system/workspace/scripts/tests/test-absorb-finalize-guidance.py
- expected_output: AT-003 ok（文案齐全、保留 exit 1）
- expected_RED_output: 基线只有 resolve explicitly，断言失败
- actual_RED_output: 'test-absorb-finalize-guidance.py: 7 ok / 10 failed（suggested_command 缺失、pr-create 文案缺失、3 SKILL + ibm-framework 未提 promote-finalize）；既有 title/reconciliation 护栏 rc=0'
- actual_output: 'AT-001..004: 17 ok / 0 failed；AT-005: 三脚本全绿（17/17、20/20、4/4）；证据 AT-005-e2e.log'
- evidence_file: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-005-e2e.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: develop 基线运行新增测试，文案缺失导致断言失败

### acceptance-4: 引导文档覆盖 promote-finalize 且判定不变
- id: AT-004
- requirement: workflow/B1/B2 三个 SKILL、`commands.md` 全链路图、`ibm-framework.md` sync 触发表必须出现 `promote-finalize`；同一输入下 reconcile 的 `ok` / `decision` 与基线一致（content_diverged 仍 block）
- acceptance_target: 根因引导补齐且强度不降
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261206T064906Z-b1
- required_evidence: 文档结构断言 + 既有 reconciliation 测试全绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-001-to-004-dev-GREEN.log
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A3-A4
- case_design: 逐文件读取并断言关键字；对固定副本集合断言 ok=False、decision=block
- test_command: python3 docs/system/workspace/scripts/tests/test-absorb-finalize-guidance.py && python3 docs/system/workspace/scripts/tests/test-raw-reconciliation.py
- expected_output: AT-004 ok；test-raw-reconciliation 全绿；diverged 仍 ok=False decision=block
- expected_RED_output: 三个 SKILL / commands / ibm-framework 缺 promote-finalize，断言失败
- actual_RED_output: 'test-absorb-finalize-guidance.py: 7 ok / 10 failed（suggested_command 缺失、pr-create 文案缺失、3 SKILL + ibm-framework 未提 promote-finalize）；既有 title/reconciliation 护栏 rc=0'
- actual_output: 'AT-001..004: 17 ok / 0 failed；AT-005: 三脚本全绿（17/17、20/20、4/4）；证据 AT-005-e2e.log'
- evidence_file: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-005-e2e.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: develop 基线运行新增测试与既有 reconciliation 测试，文档覆盖断言失败

### acceptance-5: 端到端回归不破坏既有诊断体系
- id: AT-005
- requirement: 新增引导字段后，`test-raw-title-normalize.py` 与 `test-raw-reconciliation.py` 必须保持全绿，suggested_command 渲染链不退化
- acceptance_target: 增量兼容
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261206T064906Z-b1
- required_evidence: 三个测试脚本在 test 工位连续执行成功
- evidence_level: real_env
- artifact_ref: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-005-e2e.log
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A5
- case_design: 新增测试 + suggested_command 既有测试 + reconciliation 既有测试连跑
- test_command: python3 docs/system/workspace/scripts/tests/test-absorb-finalize-guidance.py && python3 docs/system/workspace/scripts/tests/test-raw-title-normalize.py && python3 docs/system/workspace/scripts/tests/test-raw-reconciliation.py
- expected_output: 三脚本全部 ok / OK，无 FAIL
- expected_RED_output: 基线新增脚本 FAIL；既有两脚本可 PASS（作为护栏）
- actual_RED_output: 'test-absorb-finalize-guidance.py: 7 ok / 10 failed（suggested_command 缺失、pr-create 文案缺失、3 SKILL + ibm-framework 未提 promote-finalize）；既有 title/reconciliation 护栏 rc=0'
- actual_output: 'AT-001..004: 17 ok / 0 failed；AT-005: 三脚本全绿（17/17、20/20、4/4）；证据 AT-005-e2e.log'
- evidence_file: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/verification/test-evidence/AT-005-e2e.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 在 test-pre-merge 工位执行整组命令；RED 阶段只有新增脚本失败，证明护栏未掩盖问题

## Unit

- acceptance_target: `raw_reconciliation.reconcile()` 的 diagnostics 结构
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 新增测试对 platform/local 两个 scope 做结构断言；`ok` / `decision` 不变
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-absorb-finalize-guidance.py
- red-green-status: green
- status: passed
- blocker: none

## Integration

- acceptance_target: pr-create 失败文案与文档链路覆盖
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: 新测试 AT-003 / AT-004 全绿
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-absorb-finalize-guidance.py
2. python3 docs/system/workspace/scripts/tests/test-raw-reconciliation.py
- red-green-status: green
- status: passed
- blocker: none

## End-to-End

- acceptance_target: test-pre-merge 工位下新增 + 既有诊断测试连跑
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261206T064906Z-b1
- required_evidence: AT-005 命令全绿并有日志
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-absorb-finalize-guidance.py && python3 docs/system/workspace/scripts/tests/test-raw-title-normalize.py && python3 docs/system/workspace/scripts/tests/test-raw-reconciliation.py
- red-green-status: green
- status: passed
- blocker: none

## Real-Environment

- real_environment_status: pass
- real_environment_reason: test-pre-merge-20261206T064906Z-b1 实跑：新增测试 17/17、title-normalize 20/20、reconciliation 4/4，epics-map 对齐（254 total）。
