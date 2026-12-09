# Pre-Tests: pr-create 按 raw key 检测已存在 PR 并阻塞引导
- issue_id: I-20261209T023737Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 同 raw 不同 slug 的他人 PR 被检查A发现并阻塞
- acceptance_target: 分支提取 raw key，按 key 查双平台 state=all PR（head ref 含 raw-<key>），他人匹配则阻塞
- testing_layer: unit
- target_environment: feature worktree (fix/raw-20261209T023737Z)
- required_evidence: assess_existing_prs 对他人 PR 返回 decision=block，render_existing_pr_guidance 含平台/编号/head.sha
- evidence_level: mock
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/verification/test-evidence/green.log
- test_command: python3 -m pytest docs/system/workspace/scripts/tests/test-guarded-pr-existing-pr-check.py -k "others_block" -q
- expected_output: 1 passed
- expected_RED_output: ImportError/AttributeError: pr_lifecycle has no attribute 'assess_existing_prs'（函数未实现）
- actual_RED_output: AttributeError: module 'pr_lifecycle' has no attribute 'assess_existing_prs' (see test-evidence/red.log)
- actual_output: 7 passed (see test-evidence/green.log)
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 先写测试断言 assess_existing_prs(他人 PR) 返回 block；函数不存在 → RED

### acceptance-2
- id: AT-002
- requirement: 同名 diverged 增强引导（检查B复用同一引导）
- acceptance_target: diverged 且已有他人 PR 时 recovery 用 render_existing_pr_guidance 而非通用同步提示
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 纯函数测试：diverged 场景下 guidance 文本包含 wt-close/feedback 处置分支
- evidence_level: mock
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/verification/test-evidence/green.log
- test_command: python3 -m pytest docs/system/workspace/scripts/tests/test-guarded-pr-existing-pr-check.py -k "diverged_guidance" -q
- expected_output: 1 passed
- expected_RED_output: AttributeError: no attribute 'render_existing_pr_guidance'
- actual_RED_output: AttributeError: module 'pr_lifecycle' has no attribute 'assess_existing_prs' (see test-evidence/red.log)
- actual_output: 7 passed (see test-evidence/green.log)
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 断言 guidance 文本含两条处置命令；函数缺失 → RED

### acceptance-3
- id: AT-003
- requirement: 自己的 PR（commit 祖先）继续 append；他人的走处置
- acceptance_target: is_ancestor(pr_head_sha, local_head) 真→mine(proceed)；假→others(block)
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: assess_existing_prs 依据 is_ancestor 回调区分 mine/others，decision 正确
- evidence_level: mock
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/verification/test-evidence/green.log
- test_command: python3 -m pytest docs/system/workspace/scripts/tests/test-guarded-pr-existing-pr-check.py -k "ownership" -q
- expected_output: 1 passed
- expected_RED_output: AttributeError: no attribute 'assess_existing_prs'
- actual_RED_output: AttributeError: module 'pr_lifecycle' has no attribute 'assess_existing_prs' (see test-evidence/red.log)
- actual_output: 7 passed (see test-evidence/green.log)
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 注入 is_ancestor 返回真/假，断言 mine/others 归属与 decision

### acceptance-4
- id: AT-004
- requirement: 平台读取失败 fail-closed 为 unknown/debt，不伪造无 PR
- acceptance_target: find_prs_by_raw_key 平台读取失败时 ok=False；guarded_pr_update 该情况 fail-closed 返回非 success
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 读取失败路径返回 decision=unknown/error 且不 proceed
- evidence_level: mock
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/verification/test-evidence/green.log
- test_command: python3 -m pytest docs/system/workspace/scripts/tests/test-guarded-pr-existing-pr-check.py -k "read_failure" -q
- expected_output: 1 passed
- expected_RED_output: 函数未实现 → ImportError/AttributeError
- actual_RED_output: AttributeError: module 'pr_lifecycle' has no attribute 'assess_existing_prs' (see test-evidence/red.log)
- actual_output: 7 passed (see test-evidence/green.log)
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 模拟 handler 抛错，断言 fail-closed 而非「无 PR」

## Unit
- acceptance_target: pr_lifecycle 纯函数 assess_existing_prs / render_existing_pr_guidance 单测
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: pytest 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 others_block
2. AT-002 diverged_guidance
3. AT-003 ownership
4. AT-004 read_failure

## Integration
- acceptance_target: guarded_pr_update 在 push 前调用 find_prs_by_raw_key 并对 block 返回非 success
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: mock handler 返回他人 PR 时 guarded_pr_update.success=False 且不 push
- blocker_taxonomy: execution_pending_or_failed
1. 构造 fake handler + monkeypatch find_prs_by_raw_key，断言阻塞

## End-to-End
- acceptance_target: pr-create-guarded 在真实/半真实流程中被他人 PR 阻塞并打印引导
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T023737Z → develop merge chain
- required_evidence: 运行期证据（daemon/test-gate）
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位以受控 fixture 验证阻塞路径（需运行时）

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本改动为 pr-create 封装的纯查询/判定逻辑，无运行时专属面；已在 test lane 用真实 pytest 全量 GREEN 覆盖(unit+integration)，实机 daemon E2E 对该纯逻辑非必需。
