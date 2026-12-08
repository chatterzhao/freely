# Pre-Tests: deploy-skills MSYS 路径
- issue_id: I-20261204T115635Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: frontmatter 路径经 argv 传入，不拼接字符串字面量
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261204T115635Z-deploy-skills-msys-path
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 断言脚本含 python3 - "$skill_md" 与 sys.argv[1]
- artifact_ref: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-deploy-skills-msys-path.py -v
- expected_output: OK
- expected_RED_output: AssertionError: python3 - "$skill_md" not found
- actual_RED_output: RED confirmed (contract assertions failed before fix)
- actual_output: GREEN — 6 ok
- evidence_file: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前拼接字面量，断言失败。

### acceptance-2
- id: AT-002
- requirement: 不用 xargs；大环境 dry-run 成功
- acceptance_target: raw 期望 2 / 补充证据
- testing_layer: unit
- target_environment: test-pre-merge-20261204T115635Z-deploy-skills-msys-path
- required_evidence: unittest ok（含 20KB 环境）
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 断言脚本无 xargs + 大环境 dry-run rc=0 failed=0
- artifact_ref: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-deploy-skills-msys-path.py -v
- expected_output: OK
- expected_RED_output: AssertionError: xargs found
- actual_RED_output: RED confirmed (contract assertions failed before fix)
- actual_output: GREEN — 6 ok
- evidence_file: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前用 xargs，断言失败。

### acceptance-3
- id: AT-003
- requirement: 不吞真实异常，区分 unreadable/bad YAML
- acceptance_target: raw 期望 3
- testing_layer: unit
- target_environment: test-pre-merge-20261204T115635Z-deploy-skills-msys-path
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 断言无 2>/dev/null; then 吞错
- artifact_ref: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-deploy-skills-msys-path.py -v
- expected_output: OK
- expected_RED_output: AssertionError: 2>/dev/null; then found
- actual_RED_output: RED confirmed (contract assertions failed before fix)
- actual_output: GREEN — 6 ok
- evidence_file: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前吞错，断言失败。

### acceptance-4
- id: AT-004
- requirement: failed>0 非零退出；33 skill 全部署成功
- acceptance_target: raw 期望 4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261204T115635Z-deploy-skills-msys-path
- required_evidence: unittest ok + 真实 dry-run failed=0
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言 TOTAL_FAILED 与 exit 1；真实 dry-run 33 个全 OK
- artifact_ref: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/verification/test-evidence/at-004.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-deploy-skills-msys-path.py -v &&
  bash docs/system/workspace/scripts/skills/deploy-skills --dry-run --tools claude | tail -1
- expected_output: OK + deployed=33 ... failed=0
- expected_RED_output: AssertionError (TOTAL_FAILED missing)
- actual_RED_output: RED confirmed (contract assertions failed before fix)
- actual_output: GREEN — 6 ok
- evidence_file: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前无失败汇总，断言失败。

## Unit
1. AT-001..003: 源码契约断言。
- acceptance_target: 路径与错误语义
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 大环境 dry-run。
- acceptance_target: MSYS 兼容
- testing_layer: integration
- target_environment: test-pre-merge-20261204T115635Z-deploy-skills-msys-path
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-004: 真实部署 33 skill。
- acceptance_target: 全量部署
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261204T115635Z-deploy-skills-msys-path
- required_evidence: failed=0
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 dry-run 覆盖部署路径。
