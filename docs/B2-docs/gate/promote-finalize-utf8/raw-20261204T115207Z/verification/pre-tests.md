# Pre-Tests: promote-finalize UTF-8 输出
- issue_id: I-20261204T115207Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 收口评论子进程固定 PYTHONIOENCODING=utf-8
- acceptance_target: GBK 控制台下 issue.md 仍为合法 UTF-8
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 脚本静态检查
- required_evidence: 1 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/promote-finalize-utf8/raw-20261204T115207Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-promote-finalize-utf8.py
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed
- actual_RED_output: SUMMARY: 0 ok, 1 failed（基线无 PYTHONIOENCODING）
- actual_output: SUMMARY: 1 ok, 0 failed
- evidence_file: docs/B2-docs/gate/promote-finalize-utf8/raw-20261204T115207Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言 cmd-promote-finalize.sh 的 children_text 命令带 PYTHONIOENCODING=utf-8
- red_how: fix — 基线未设置，必 RED。

## Unit
- acceptance_target: 子进程编码固定
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-promote-finalize-utf8-01.sh

## Integration
- acceptance_target: strict UTF-8 文档不被 GBK 污染
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-promote-finalize-utf8.py

## End-to-End
- acceptance_target: GBK 控制台完整 promote-finalize
- testing_layer: end-to-end
- target_environment: 静态检查（Windows 环境不可用）
- required_evidence: 设置存在
- blocker_taxonomy: execution_pending_or_failed
1. grep -n PYTHONIOENCODING bin/issue-sync.d/cmd-promote-finalize.sh

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
