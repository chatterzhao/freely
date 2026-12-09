# Pre-Tests: fork 能力改由 registry 声明驱动
- issue_id: I-20261209T080904Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 自定义工具声明 fork 后，两校验器给出一致且与 registry 一致的 fork 结论
- acceptance_target: raw 验收「overlay 声明支持 fork 的自定义工具，fork 结论与 registry 一致」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-004
- case_design: 用临时 registry 声明 [qoder] supports_fork=true + launch_kinds 含 fork，调用两校验器的 fork 计算，断言均为 native
- target_environment: test-pre-merge-20261209T080904Z-fork-registry-driven
- required_evidence: 单测通过，两校验器 fork 值相同
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261209T080904Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-fork-mode-registry-driven.py
- expected_output: `[ok] custom tool fork is registry-driven`，全部用例 PASS
- expected_RED_output: `[FAIL]` 自定义工具 fork 为 unsupported/degraded
- actual_RED_output: `AssertionError: 'degraded' != 'native' — harness_config must honour registry fork declaration`
- actual_output: `Ran 2 tests ... OK`（自定义工具 native，两校验器一致）
- evidence_file: docs/B2-docs/config/tool-registry/raw-20261209T080904Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线单测复现自定义工具被硬编码 dict 判为 unsupported

### acceptance-2
- id: AT-002
- requirement: 4 个内建工具 fork 结论不变
- acceptance_target: raw 验收「现有 4 工具 fork 判定结果不变」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 断言 claude/opencode=native，codex/cline=degraded
- target_environment: fix/raw-20261209T080904Z-fork-registry-driven
- required_evidence: 单测通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261209T080904Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-fork-mode-registry-driven.py
- expected_output: `[ok] builtin fork modes unchanged`，全部用例 PASS
- expected_RED_output: 内建工具断言在基线通过（回归保护）
- actual_RED_output: 内建工具断言在基线通过（回归保护）
- actual_output: `Ran 2 tests ... OK`（claude/opencode native，codex/cline degraded）
- evidence_file: docs/B2-docs/config/tool-registry/raw-20261209T080904Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 回归保护，基线通过属预期

## Unit
- acceptance_target: fork_mode_for() 的直接输出
- testing_layer: unit
- target_environment: fix/raw-20261209T080904Z-fork-registry-driven
- required_evidence: 单测断言 helper 输出
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-fork-mode-registry-driven.py`，断言 helper 对声明与内建工具的输出正确。

## Integration
- acceptance_target: 两校验器共用 helper，结论一致
- testing_layer: integration
- target_environment: test-pre-merge-20261209T080904Z-fork-registry-driven
- required_evidence: 两校验器对同一 registry 输出相同
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行单测，断言 harness_status 与 harness_config 的 fork 结论一致。

## End-to-End
- acceptance_target: 自定义工具 fork 声明沿 fix → develop 晋级不回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T080904Z-fork-registry-driven → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 pr-create-guarded / pr-merge-guarded 的门禁收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: fork 结论为纯配置解析，无需真实 ACP server 即可验证；真实 fork 行为属下游工具环境
1. 以 test-gate run 的 EVIDENCE_SHA256 与单测真实输出作替身证据。
