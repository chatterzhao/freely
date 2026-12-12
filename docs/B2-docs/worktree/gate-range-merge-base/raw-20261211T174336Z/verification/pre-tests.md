# Pre-Tests: gate range merge-base
- issue_id: I-20261211T174336Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: two-dot 规范化为 merge-base，上游编辑不被误报
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-gate-range-merge-base.py 临时 repo 模拟 develop 前进 + fix 落后
- target_environment: fix/raw-20261211T174336Z-two-dot-merge-base
- required_evidence: 6 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/gate-range-merge-base/raw-20261211T174336Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gate-range-merge-base.py
- expected_output: OK
- actual_output: 6 ok/0 failed
- actual_RED_output: 修复前无 _normalize_range helper、main 未规范化；two-dot develop..HEAD 把上游编辑的 shared.py 反向算入 changed_paths（'dropped 但含 code 文件'误判根因）。
- evidence_file: docs/B2-docs/worktree/gate-range-merge-base/raw-20261211T174336Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix — 旧实现 two-dot 反向-diff，shared.py 被误报
### acceptance-2
- id: AT-002
- requirement: cross-raw governance 回归不破
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: test-cross-raw-governance-repair.py
- target_environment: fix/raw-20261211T174336Z-two-dot-merge-base
- required_evidence: 9 ok
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/gate-range-merge-base/raw-20261211T174336Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py
- expected_output: OK
- actual_output: 9 ok
- evidence_file: docs/B2-docs/worktree/gate-range-merge-base/raw-20261211T174336Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: normalizer + 反向-diff 修复
- testing_layer: unit
- target_environment: fix/raw-20261211T174336Z-two-dot-merge-base
- required_evidence: 6 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-gate-range-merge-base.py
## Integration
- acceptance_target: cross-raw 回归
- testing_layer: integration
- target_environment: fix/raw-20261211T174336Z-two-dot-merge-base
- required_evidence: 9 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-cross-raw-governance-repair.py
## End-to-End
- acceptance_target: 并发下 pr-create 不再因 two-dot 误判反复阻塞
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T174336Z-two-dot-merge-base
- required_evidence: 上游编辑不出现在 gate diff
- blocker_taxonomy: execution_pending_or_failed
1. 临时 repo git 模拟
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 git init/commit/diff 模拟并发推进，非模拟
