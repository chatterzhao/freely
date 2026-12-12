# Pre-Tests: package-runtime-file-parity 注释误报
- issue_id: I-20261211T072052Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 注释中出现的 doc-only 文件不被判为 undeclared runtime file
- acceptance_target: checker 行为
- testing_layer: integration
- target_environment: test-pre-merge-20261211T072052Z-package-parity-comment-false-positive
- required_evidence: 行为断言 commands.md 不在 undeclared，而真实引用在
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: completion
- task_refs: S1
- case_design: 临时项目含 bin 注释引用 commands.md + 真实引用 runtime-needed.txt
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261211T072052Z/verification/test-evidence/at-001.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-package-runtime-parity-comments.py ParityCommentTests.test_comment_only_doc_file_not_flagged
- expected_output: ok
- expected_RED_output: AssertionError: 'docs/system/workspace/commands.md' unexpectedly found
- actual_RED_output: |
  RED: 旧 checker 把注释里的 commands.md 判为 undeclared
- actual_output: |
  ok — 注释引用被忽略，真实引用仍被检出
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261211T072052Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧 checker 拼接整文件文本含注释。

### acceptance-2
- id: AT-002
- requirement: 既有 packaging parity 测试全绿且真实仓库 checker 通过
- acceptance_target: 回归
- testing_layer: integration
- target_environment: test-pre-merge-20261211T072052Z-package-parity-comment-false-positive
- required_evidence: 8 checks 0 failed；checker OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: completion
- task_refs: S2
- case_design: 运行既有 parity 测试与 checker
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261211T072052Z/verification/test-evidence/at-002.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-package-runtime-parity-comments.py
  bash docs/system/workspace/scripts/tests/test-package-runtime-allowlist-parity
- expected_output: ok / PASS: 8 checks, 0 failed
- expected_RED_output: checker packaging aborted
- actual_RED_output: |
  RED: 旧 checker 在真实仓库即失败（commands.md undeclared）
- actual_output: |
  ok 2 tests；PASS 8 checks, 0 failed
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261211T072052Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 真实仓库 packaging 此前被误拦截。

## Unit
1. AT-001/002 的行为测试。
- acceptance_target: checker 文本过滤
- testing_layer: unit
- target_environment: feature-local
- required_evidence: py_compile + 2 tests ok
- blocker_taxonomy: execution_pending_or_failed

## Integration
1. AT-001/002: 临时项目与真实仓库运行。
- acceptance_target: packaging 门禁
- testing_layer: integration
- target_environment: test-pre-merge-20261211T072052Z-package-parity-comment-false-positive
- required_evidence: 行为测试 + 既有 parity 测试全绿
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
1. RED（旧 checker 2 failures）→ GREEN（2 ok + 8 checks）。
- acceptance_target: 全链路
- testing_layer: end_to_end
- target_environment: test-pre-merge-20261211T072052Z-package-parity-comment-false-positive
- required_evidence: test-evidence 日志
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
真实 packaging 已在既有 parity 测试中端到端验证（real packaging + installed-state self-bootstrap）。
- real_environment_status: pass
- real_environment_reason: 既有 test-package-runtime-allowlist-parity 覆盖真实打包与安装态自举，8 checks 全绿。
