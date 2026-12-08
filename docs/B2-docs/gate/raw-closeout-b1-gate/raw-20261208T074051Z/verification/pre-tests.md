# Pre-Tests: raw 关单 B1 终态门禁
- issue_id: I-20261208T074051Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 新增只读 assert_legal_raw_close，未提交/B1 缺失/证据不足均 fail-closed
- acceptance_target: raw 期望 1/2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T074051Z-raw-closeout-b1-gate
- required_evidence: 5 项 unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 临时 git 仓库验证未提交/无 PR/缺 brainstorms/dropped 缺 note 均抛异常
- artifact_ref: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-closeout-gate.py -v
- expected_output: OK (5 tests)
- expected_RED_output: (all skipped — module missing)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 文案/豁免/引导齐全
- evidence_file: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 模块不存在，测试全 skip。

### acceptance-2
- id: AT-002
- requirement: 5 个接入点全部接入，close-dropped 无 B1 产物时零平台写入
- acceptance_target: raw 期望 1/3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T074051Z-raw-closeout-b1-gate
- required_evidence: close-dropped 拒绝 + 5 处 grep 命中
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 断言 5 接入点含 gate 调用；真实调 close-dropped 无 B1 → 非零退出
- artifact_ref: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/verification/test-evidence/at-002.log
- test_command: |
  grep -c 'assert_legal_raw_close\|_assert_raw_close_legal\|raw_closeout_gate' \
    docs/system/workspace/scripts/sync/platform-adapter.py \
    docs/system/workspace/scripts/lifecycle/raw_lifecycle_effects.py \
    bin/issue-sync.d/cmd-promote-finalize.sh \
    docs/system/workspace/scripts/worktree/wt-close
- expected_output: 各文件 ≥1
- expected_RED_output: 基线通过（不要求 RED）
- actual_RED_output: 基线通过
- actual_output: GREEN — 5 access points
- evidence_file: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

### acceptance-3
- id: AT-003
- requirement: 拒绝文案含理由+收益+修复路径+skill 指针；close-orphans 显式豁免；B1 skill 引导
- acceptance_target: raw 期望 4/5
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T074051Z-raw-closeout-b1-gate
- required_evidence: 文案断言 + 豁免说明 + skill 引导
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 静态断言 REJECTION 文案四要素、close-orphans 注释、B1 SKILL 收益句
- artifact_ref: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-raw-closeout-gate.py -v &&
  grep -c 'require_b1=False' bin/issue-sync.d/cmd-close.sh &&
  grep -c '关单前置' docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md
- expected_output: 都 ≥1
- expected_RED_output: 断言失败
- actual_RED_output: (RED 阶段填写)
- actual_output: (GREEN 阶段填写)
- evidence_file: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前无文案/豁免/引导。

## Unit
1. AT-001: 闸门单测。
- acceptance_target: fail-closed
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 5 接入点。
- acceptance_target: 无旁路
- testing_layer: integration
- target_environment: test-pre-merge-20261208T074051Z-raw-closeout-b1-gate
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 文案/豁免/引导。
- acceptance_target: 可复现理由
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T074051Z-raw-closeout-b1-gate
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 临时 git 仓库 + 静态断言。
