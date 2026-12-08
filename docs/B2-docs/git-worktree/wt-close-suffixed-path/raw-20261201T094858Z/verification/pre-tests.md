# Pre-Tests: wt-close 使用真实工位路径
- issue_id: I-20261201T094858Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: resolve 段把 PROJECT_WORKTREE_PATH/ISSUES_DIR 覆盖为 $wt_path
- acceptance_target: wt-close 源码中该覆盖存在
- testing_layer: unit
- target_environment: test-pre-merge-20261201T094858Z-wt-close-suffixed-worktree-path
- required_evidence: 静态断言 resolve 块含 `PROJECT_WORKTREE_PATH="$wt_path"`
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/wt-close-suffixed-path/raw-20261201T094858Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-close-suffixed-worktree-path.py at-001
- expected_output: PASS at-001: wt-close resolve block overrides path with wt_path
- expected_RED_output: FAIL at-001: wt-close keeps derived PROJECT_WORKTREE_PATH
- actual_RED_output: FAIL at-001: wt-close keeps derived PROJECT_WORKTREE_PATH
- actual_output: PASS at-001: wt-close resolve block overrides path with wt_path
- evidence_file: docs/B2-docs/git-worktree/wt-close-suffixed-path/raw-20261201T094858Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前 resolve 块无覆盖赋值，静态断言失败

### acceptance-AT-002
- id: AT-002
- requirement: 带后缀工位时从真实路径读取 raw issue
- acceptance_target: 抽取 resolve 块执行后 ISSUES_DIR 指向 `<branch>-<8hex>` 目录且 issue.md 可读
- testing_layer: integration
- target_environment: test-pre-merge-20261201T094858Z-wt-close-suffixed-worktree-path
- required_evidence: 行为测试 FINAL_ISSUES_DIR == 后缀路径且文件存在
- evidence_level: real_env
- artifact_ref: docs/B2-docs/git-worktree/wt-close-suffixed-path/raw-20261201T094858Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-close-suffixed-worktree-path.py at-002
- expected_output: PASS at-002: wt-close reads raw issue from suffixed worktree path
- expected_RED_output: FAIL at-002: ISSUES_DIR points to derived path without suffix
- actual_RED_output: FAIL at-002: ISSUES_DIR points to derived path without suffix
- actual_output: PASS at-002: wt-close reads raw issue from suffixed worktree path
- evidence_file: docs/B2-docs/git-worktree/wt-close-suffixed-path/raw-20261201T094858Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 修复前抽取块保留反推目录，ISSUES_DIR 指向无后缀目录（不存在）

## Unit
- acceptance_target: resolve 块覆盖为 wt_path
- testing_layer: unit
- target_environment: test-pre-merge-20261201T094858Z-wt-close-suffixed-worktree-path
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-wt-close-suffixed-worktree-path.py at-001`，断言覆盖赋值存在（AT-001，证据 at-001.log）。

## Integration
- acceptance_target: 抽取块行为测试读取真实路径
- testing_layer: integration
- target_environment: test-pre-merge-20261201T094858Z-wt-close-suffixed-worktree-path
- required_evidence: AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-wt-close-suffixed-worktree-path.py at-002`，构造后缀目录并断言 ISSUES_DIR（AT-002，证据 at-002.log）。

## End-to-End
- acceptance_target: 带后缀工位 wt-close 从真实路径读到 raw issue
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T094858Z-wt-close-suffixed-worktree-path → develop merge chain
- required_evidence: AT-002 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-002 覆盖（stub git worktree 解析 + 真实文件读取），证据 at-002.log。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 bash 子进程执行抽取值，文件系统真实目录，非 mock
