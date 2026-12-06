# Pre-Tests: feedback edit 平台发现独立模块

- issue_id: I-20261206T081327Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 独立模块从 search JSON 提取双平台 issue_id；部分失败与畸形输入非零退出且逐平台可操作
- acceptance_target: raw 验收 2、3
- testing_layer: unit
- target_environment: feature-local
- required_evidence: `test-feedback-edit-discovery-module.py --case module` 输出 OK: module-contract
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/test-feedback-edit-discovery-module.py
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-edit-discovery-module.py --case module
- expected_output: OK: module-contract
- expected_RED_output: ModuleNotFoundError / AssertionError（模块不存在或解析结果不符）
- actual_RED_output: FileNotFoundError: feedback_edit_discovery.py 不存在
- actual_output: OK: module-contract
- evidence_file: docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/verification/test-evidence/green-at-001.log
- red-green-status: green
- status: pass
- blocker:
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T1,T3
- case_design: 用合法双平台 JSON、单平台缺 issue_number、非 JSON 三组输入调用模块 CLI，断言 rc 与错误文案。
- red_how: 模块尚不存在，首次执行必然 ModuleNotFoundError。

### acceptance-2
- id: AT-002
- requirement: cmd_feedback edit 的无本地文档分支不再内联 python3 -c，改为调用独立模块
- acceptance_target: raw 验收 3、4
- testing_layer: integration
- target_environment: test-pre-merge-20261206T081327Z-feedback-edit-platform-discovery
- required_evidence: `test-feedback-edit-discovery-module.py --case static` 输出 OK: runtime-wiring
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-feedback-edit-discovery-module.py
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-edit-discovery-module.py --case static
- expected_output: OK: runtime-wiring
- expected_RED_output: AssertionError（edit 分支仍含 python3 -c 或未调用模块）
- actual_RED_output: AssertionError: feedback edit discovery must not inline python -c
- actual_output: OK: runtime-wiring
- evidence_file: docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/verification/test-evidence/premerge-test-gate.log
- red-green-status: green
- status: pass
- blocker:
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T2,T3
- case_design: 从 runtime/freely 提取 cmd_feedback 中 `if [[ ! -f "$_issue_file" ]]` 到 `fi` 的发现块，断言无 `python3 -c` 且含 feedback_edit_discovery.py 调用。
- red_how: 现有实现使用内联 python3 -c，静态断言失败。

### acceptance-3
- id: AT-003
- requirement: create → edit 无本地文档链路真实成功，临时 raw 用封装命令关闭
- acceptance_target: raw 验收 1、4
- testing_layer: end_to_end
- target_environment: test-pre-merge-20261206T081327Z-feedback-edit-platform-discovery
- required_evidence: `test-feedback-edit-dogfood` 输出 OK: feedback edit dogfood；临时 raw 双平台已 closed
- evidence_level: real_env
- artifact_ref: docs/system/workspace/scripts/tests/test-feedback-edit-dogfood
- test_command: bash docs/system/workspace/scripts/tests/test-feedback-edit-dogfood
- expected_output: OK: feedback edit dogfood
- expected_RED_output: [feedback] ERROR: no platform issue updated / SyntaxError
- actual_RED_output: [FAIL] feedback edit should succeed without a local raw document；SyntaxError 与双平台 no issue_id 均复现
- actual_output: OK: feedback edit dogfood
- evidence_file: docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/verification/test-evidence/premerge-test-gate.log
- red-green-status: green
- status: pass
- blocker:
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T1,T2,T4
- case_design: 用 freely feedback create 建临时平台 raw（无本地文档），freely feedback edit 改 title/body，校验 rc 与输出，再用 freely issue-sync close 关闭并清理 fixture。
- red_how: 修复前对临时 raw 执行 edit 会复现双平台 no issue_id 与 SyntaxError。

## Unit
- acceptance_target: 平台发现模块的 ID 提取与失败语义
- testing_layer: unit
- target_environment: feature-local
- required_evidence: AT-001 OK: module-contract
- blocker_taxonomy: execution_pending_or_failed
1. 运行模块三组输入用例。

## Integration
- acceptance_target: runtime 编辑分支正确接线到模块，无内联 python
- testing_layer: integration
- target_environment: test-pre-merge-20261206T081327Z-feedback-edit-platform-discovery
- required_evidence: AT-002 OK: runtime-wiring
- blocker_taxonomy: execution_pending_or_failed
1. 运行静态接线断言。

## End-to-End
- acceptance_target: 真实 create → edit → close 链路成功
- testing_layer: end_to_end
- target_environment: test-pre-merge-20261206T081327Z-feedback-edit-platform-discovery → develop merge chain
- required_evidence: AT-003 OK + dogfood-close-final.log 显示临时 raw 双平台 closed + premerge-test-all-ci.log 75 ok/0 failed + pr-create-final.log 指向被评审 HEAD 且 PR #4874 / Gitee #189 复用成功
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行 dogfood 脚本与 bin/test-all --ci。
2. 在 dev 工位跑 pr-create-guarded，证据见 verification/test-evidence/pr-create-final.log；关闭证据见 dogfood-close-final.log。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本 lane 的核心缺陷只在真实 bash + 平台回执链路上复现，已用真实 platform adapter 的 dogfood 用例验证（premerge-test-gate.log / premerge-test-all-ci.log）；不需要额外 GUI/守护进程环境。
