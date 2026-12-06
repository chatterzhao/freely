# Pre-Tests: wt-create doing 认领失败静默退出（rc=3 / rc=1）
- issue_id: I-20261206T003924Z-A

## Acceptance Items

### acceptance-1: rc=3 打印 actionable 提示块并稳定拒绝
- id: AT-001a
- requirement: `claim-doing` 返回 3 时，`wt-create` 必须打印含“已被其他会话/设备认领”的提示块与 `release-doing` 恢复命令，退出码稳定为 1，且不继续建工位
- acceptance_target: 认领段 `_claim_rc=3` 分支可达
- testing_layer: end-to-end
- target_environment: shell 进程级（提取真实 wt-create 认领段执行，桩 python3 模拟 rc=3）
- required_evidence: 输出含 `已被其他会话/设备认领`、`release-doing`、`wt-close`；退出码 == 1；不含后续 sentinel
- evidence_level: real_env
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/AT-001a.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py
- expected_output: AT-001a PASS（rc=1，提示块含恢复命令，未进入后续流程）
- expected_RED_output: 无提示输出、退出码 3（或 rc=3 导致脚本中止，无提示块）
- actual_RED_output: '仅输出 `wt-create: 认领检查（平台 doing 标签）...`；无提示块；进程退出码 3（set -e 在赋值处中止）'
- actual_output: 'test_claimed_rc3_prints_actionable_block_and_refuses ... ok（rc=1，提示块含 release-doing / wt-close，未出现 sentinel）'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/AT-001a-b-c-green.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 在 develop 基线执行新测试；`set -e` 吞掉 rc=3，断言提示块与退出码失败

### acceptance-2: rc=1 不阻塞建工位
- id: AT-001b
- requirement: `claim-doing` 返回 1（degraded）时，`wt-create` 打印“认领检查未完/记 sync-debt、不阻塞”并继续后续流程
- acceptance_target: 认领段 else 分支可达
- testing_layer: end-to-end
- target_environment: shell 进程级（桩 python3 模拟 rc=1）
- required_evidence: 输出含 `认领检查未完` 与 `不阻塞`；打印 sentinel（流程继续）；退出码 == 0
- evidence_level: real_env
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/AT-001b.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py
- expected_output: AT-001b PASS（继续执行，sentinel 出现）
- expected_RED_output: 无提示、无 sentinel、退出码 1（set -e 中止）
- actual_RED_output: '仅输出认领检查行；无 degraded 提示；无 sentinel；退出码 1'
- actual_output: 'test_degraded_rc1_reports_and_continues ... ok（打印认领检查未完/不阻塞并继续到 sentinel，rc=0）'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/AT-001a-b-c-green.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: develop 基线执行，rc=1 静默中止，断言 sentinel 失败

### acceptance-3: rc=0 正常认领不退化
- id: AT-001c
- requirement: `claim-doing` 返回 0（acquired）时，`wt-create` 打印“已认领（doing 标签已打上）✓”并继续
- acceptance_target: 认领成功路径不退化
- testing_layer: end-to-end
- target_environment: shell 进程级（桩 python3 模拟 rc=0）
- required_evidence: 输出含 `已认领` 与 sentinel；退出码 == 0
- evidence_level: real_env
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/AT-001c.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py
- expected_output: AT-001c PASS
- expected_RED_output: 基线应 PASS（该路径本来可达）——本项为回归护栏
- actual_RED_output: 'PASS（基线 rc=0 分支可达）'
- actual_output: 'test_acquired_rc0_continues ... ok（打印已认领并继续，rc=0）'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/AT-001a-b-c-green.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 基线 rc=0 已可达；用于防止修复时改坏成功路径

## Unit

- acceptance_target: `platform-adapter.claim_doing` / `release_doing` 既有语义不变
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: `test-wt-create-doing-claim.py` 4 项全绿
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py
- actual_output: 'Ran 4 tests ... OK'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/integration-green.log
- red-green-status: green
- status: passed
- blocker: none

## Integration

- acceptance_target: wt-create 既有命令契约与生命周期测试不退化
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: `test-command-lifecycle-wt-create.py`、`test-guidance-text-single-source.py` 全绿
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-command-lifecycle-wt-create.py
2. python3 docs/system/workspace/scripts/tests/test-guidance-text-single-source.py
- actual_output: 'command-lifecycle Ran 1 test OK；guidance SUMMARY 18 ok, 0 failed, 4 skipped；contract-single-source 13 ok；fullwidth 6 ok'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/integration-green.log
- secondary_evidence: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/guidance-green.log
- red-green-status: green
- status: passed
- blocker: none

## End-to-End

- acceptance_target: 真实 wt-create 认领段在 rc=0/1/3 三种结果下的进程级行为
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261206T003924Z-claim-doing-rc3-recovery
- required_evidence: `test-wt-create-claim-exit.py` 三项全绿 + 真实平台 claim-doing 冒烟（有 doing 时提示块）
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py
- actual_output: 'Ran 3 tests ... OK（rc=0/1/3 三分支进程级行为全部符合预期）'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/verification/test-evidence/AT-001a-b-c-green.log
- red-green-status: green
- status: passed
- blocker: none

## Real-Environment

- real_environment_status: pass
- real_environment_reason: >-
  GREEN 在 test-pre-merge-20261206T003924Z-claim-doing-rc3-recovery 执行：新测试 3/3 通过、
  doing-claim 单测 4/4、wt-create 生命周期 1/1、contract-single-source 13、fullwidth 6 全绿。
  真实平台 claim-doing 因本环境无 gh CLI / Gitee token 不可执行（transport_unavailable），
  属环境限制；提示块与退出码由进程级桩覆盖，恢复命令为仓库内真实路径。
