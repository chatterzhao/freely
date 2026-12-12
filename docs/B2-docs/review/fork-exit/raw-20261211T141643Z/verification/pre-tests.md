# Pre-Tests: Review fork-exit
- issue_id: I-20261211T141643Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: pr-abandon 放弃收口安全不变量（reason 必填/fail-closed/先归档后删/置 dropped+证据）
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-pr-abandon.py 归档 ref 形状、close error 拒绝、mark_dropped 写证据
- target_environment: fix/raw-20261211T141643Z-review-fork-exit
- required_evidence: 11 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/review/fork-exit/raw-20261211T141643Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-abandon.py
- expected_output: OK
- actual_output: 11 ok/0 failed
- actual_RED_output: 修复前 review_verdict.VALID 仅 {pass,fail,needs_changes}（无 dropped），且 scripts/worktree/pr-abandon.py 与 bin/pr-abandon 不存在；test-pr-abandon.py 在 import pr_abandon 阶段 ModuleNotFoundError 失败（FAILED），parse_verdict('verdict: dropped') 返回 unknown。
- evidence_file: docs/B2-docs/review/fork-exit/raw-20261211T141643Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix — 旧实现无 pr-abandon/dropped，测试断言失败
### acceptance-2
- id: AT-002
- requirement: 既有 verdict 契约回归（727 真实文档全解析，pass-only 门禁不破）
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: test-verdict-contract
- target_environment: fix/raw-20261211T141643Z-review-fork-exit
- required_evidence: 13 ok
- evidence_level: integration
- artifact_ref: docs/B2-docs/review/fork-exit/raw-20261211T141643Z/verification/test-evidence/at-002.log
- test_command: bash docs/system/workspace/scripts/tests/test-verdict-contract
- expected_output: OK
- actual_output: 13 ok
- evidence_file: docs/B2-docs/review/fork-exit/raw-20261211T141643Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: abandon 安全不变量
- testing_layer: unit
- target_environment: fix/raw-20261211T141643Z-review-fork-exit
- required_evidence: 11 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-pr-abandon.py
## Integration
- acceptance_target: verdict 契约回归
- testing_layer: integration
- target_environment: fix/raw-20261211T141643Z-review-fork-exit
- required_evidence: 13 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-verdict-contract
## End-to-End
- acceptance_target: dry-run 输出归档 ref + PR 列表
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T141643Z-review-fork-exit
- required_evidence: 归档 ref + closeout_note
- blocker_taxonomy: execution_pending_or_failed
1. pr-abandon --dry-run
## Real-Environment
- real_environment_status: pass
- real_environment_reason: dry-run 真实分支解析 tip、adapter PR 发现；单测/回归真实运行
