# Pre-Tests: wt-create doing 标签认领
- issue_id: I-20261205T084654Z-A

## Acceptance Items

### acceptance-1: 无 doing 时各平台打标并 acquired
- id: AT-001a
- requirement: 全部平台无 `doing` → `claim_doing` 对每个可解析平台 `add_label(doing)`，返回 `acquired=True`
- acceptance_target: `claim_doing` 中 holders 为空 → 遍历 resolved 各平台 add_label
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 两端 FakeHandler 均收到 add_label("doing")
- evidence_level: real_env
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/verification/test-evidence/AT-001-green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py
- expected_output: test_no_doing_acquires_on_all_platforms ok
- expected_RED_output: AttributeError: module has no attribute claim_doing
- actual_RED_output: 'AttributeError: module platform_adapter_claim_at has no attribute claim_doing'
- actual_output: 'test_no_doing_acquires_on_all_platforms ... ok'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/verification/test-evidence/AT-001-green.log
- red-green-status: green
- status: passed
- blocker: none

### acceptance-2: 任一平台已有 doing → 拒绝且不写
- id: AT-001b
- requirement: 任一平台已带 `doing` → `claimed=True`、holders 含该平台，且**任何平台都不 add_label**
- acceptance_target: holders 非空即提前返回，不进入写循环
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: claimed=True；g.added==[] 且 h.added==[]
- evidence_level: real_env
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/verification/test-evidence/AT-001-green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py
- expected_output: test_any_doing_blocks_and_writes_nothing ok
- expected_RED_output: AttributeError (claim_doing 不存在)
- actual_RED_output: 'AttributeError: module platform_adapter_claim_at has no attribute claim_doing'
- actual_output: 'test_any_doing_blocks_and_writes_nothing ... ok'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/verification/test-evidence/AT-001-green.log
- red-green-status: green
- status: passed
- blocker: none

### acceptance-3: release 摘除 doing（幂等）
- id: AT-001c
- requirement: `release_doing` 对每个可解析平台 `remove_label(doing)`；已无该标签时 `already=True`
- acceptance_target: `release_doing` 遍历平台 remove_label
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 两端 removed 含 "doing"，且只保留 severity/p2
- evidence_level: real_env
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/verification/test-evidence/AT-001-green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py
- expected_output: test_release_removes_doing ok
- expected_RED_output: AttributeError (release_doing 不存在)
- actual_RED_output: 'AttributeError: module platform_adapter_claim_at has no attribute release_doing'
- actual_output: 'test_release_removes_doing ... ok'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/verification/test-evidence/AT-001-green.log
- red-green-status: green
- status: passed
- blocker: none

### acceptance-4: 读失败不认领、不写
- id: AT-001d
- requirement: 无可读平台能解析 issue（唯一平台解析失败）→ `claimed=False, acquired=False`，且不写
- acceptance_target: `_unique_raw_issue` 返回 error → degraded，resolved 空
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: claimed False、acquired False、h.added==[]
- evidence_level: real_env
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/verification/test-evidence/AT-001-green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py
- expected_output: test_unreadable_only_platform_does_not_claim ok
- expected_RED_output: AttributeError (claim_doing 不存在)
- actual_RED_output: 'AttributeError: module platform_adapter_claim_at has no attribute claim_doing'
- actual_output: 'test_unreadable_only_platform_does_not_claim ... ok'
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/verification/test-evidence/AT-001-green.log
- red-green-status: green
- status: passed
- blocker: none

## Unit

- acceptance_target: claim_doing / release_doing / add_label / remove_label 的单元逻辑（无doing→acquire、有doing→拒绝不写、release 幂等、读失败不认领）
- testing_layer: unit
- target_environment: feature/raw-20261205T084654Z-doing-claim
- required_evidence: AT-001 四项全绿（test-wt-create-doing-claim.py，Ran 4 tests OK）
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py

## Integration

- acceptance_target: 既有 platform-adapter 调用方（create/close/update/comment/close-raw）与 wt-create/wt-close 既有路径不退化
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 相关回归子集全绿（test-platform-handler-probe / test-closeout-chain / test-command-lifecycle-wt-create 均 PASS）
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-platform-handler-probe.py
2. python3 docs/system/workspace/scripts/tests/test-closeout-chain.py
3. python3 docs/system/workspace/scripts/tests/test-command-lifecycle-wt-create.py

## End-to-End

- acceptance_target: 真实 Gitee/GitHub 上 claim→二次 claimed→release 全流程
- testing_layer: end-to-end
- target_environment: 真实 issue（Gitee IL0NEM / GitHub #4843）
- required_evidence: 首次 acquired=[gitee,github]；二次 claimed=true holders=[gitee,github]；release 两端清空
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/sync/platform-adapter.py claim-doing 20261205T084654Z
2. python3 docs/system/workspace/scripts/sync/platform-adapter.py release-doing 20261205T084654Z

## Real-Environment

- real_environment_status: pass
- real_environment_reason: 已在真实 Gitee IL0NEM / GitHub #4843 完整验证 claim→二次 claimed→release 双向流程；release 后两端核对仅剩 kind/raw phase/proposed severity/P2，doing 已清空。
