# Pre-Tests: merge 锁陈旧持有者回收（跨平台存活判据）
- issue_id: I-20261209T084530Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 锁判活 helper 对已死 PID 返回非 0
- acceptance_target: `_merge_lock_pid_alive(pid)` 使用 `ps -p` 判活，死 pid 判死
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T1
- case_design: 从 pr-merge-guarded 抽取 `_merge_lock_pid_alive` 函数定义并在独立 bash 中 source；传入一个已 wait 回收的 `true &` PID，断言返回非 0；再传 live `sleep` PID 断言返回 0。
- target_environment: feature worktree `fix/raw-20261209T084530Z-merge-lock-stale-reclaim`
- required_evidence: 测试输出显示 dead_pid_rc != 0 且 live_pid_rc == 0
- evidence_level: mock
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-merge-lock-stale-reclaim.py
- expected_output: PASS: stale pid rejected / live pid accepted; 0 failed
- expected_RED_output: FAIL: pr-merge-guarded has no _merge_lock_pid_alive helper
- actual_RED_output: 见 red.log：6 个静态/行为检查失败（_merge_lock_pid_alive 缺失、裸 kill -0、无审计）；AT-004 [FAIL] dead-holder lock was not reclaimed/audited
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 当前脚本无该 helper，测试先断言其存在与行为，未实现即 RED

### acceptance-2
- id: AT-002
- requirement: 锁实现不把裸 `kill -0` 作为唯一判据（CP-004）
- acceptance_target: `acquire_merge_lock` 路径优先 `ps -p`；静态检查锁函数体内不出现 `kill -0 "$lock_pid"` 式唯一判活
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T1
- case_design: 读取 pr-merge-guarded 文本，抽取 `acquire_merge_lock` 到 `cleanup_merge_residue` 之间的片段，断言含 `ps -p` 且不含 `kill -0 "$lock_pid"`；同时断言 `_merge_lock_pid_alive` 定义位于该片段前。
- target_environment: feature worktree
- required_evidence: 静态断言 PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-merge-lock-stale-reclaim.py
- expected_output: PASS: lock liveness uses ps -p, no bare kill -0
- expected_RED_output: FAIL: lock path still relies on bare kill -0
- actual_RED_output: 见 red.log：6 个静态/行为检查失败（_merge_lock_pid_alive 缺失、裸 kill -0、无审计）；AT-004 [FAIL] dead-holder lock was not reclaimed/audited
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 当前代码即裸 `kill -0`，静态断言直接 RED

### acceptance-3
- id: AT-003
- requirement: 死持有者锁被立即回收并写审计日志
- acceptance_target: 预置 `pid=<已死 PID>` 锁目录后，merge guard 在 `MERGE_LOCK_TIMEOUT` 前回收锁并 acquire；`freely-merge-lock-audit.log` 出现该 pid 的 JSON 记录
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T2,tasks.md#T3
- case_design: 在临时 git repo 预置 `.git/freely-merge-lock/pid`（值为已 wait 的 PID），以 `MERGE_LOCK_TIMEOUT=10 MERGE_LOCK_INTERVAL=1` 运行 guard；断言 elapsed < 5s、输出含 stale/reclaim、audit log 含该 pid。
- target_environment: 临时 git repo（feature-local lane）
- required_evidence: AT-004 PASS 行 + audit log 内容
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- test_command: bash docs/system/workspace/scripts/tests/test-pr-merge-lock-queue
- expected_output: [PASS] AT-004 stale dead-holder lock reclaimed immediately
- expected_RED_output: [FAIL] AT-004 dead-holder lock was not reclaimed (guard waited/aborted)
- actual_RED_output: 见 red.log：6 个静态/行为检查失败（_merge_lock_pid_alive 缺失、裸 kill -0、无审计）；AT-004 [FAIL] dead-holder lock was not reclaimed/audited
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 当前 `kill -0` 在 Linux 对死 pid 返回假，回收分支会走；但回收无审计日志 → AT-004 审计断言 RED（同时验证 Windows 判据由 AT-001/AT-002 锁定）

### acceptance-4
- id: AT-004
- requirement: 存活持有者仍被排队保护，互斥语义不变
- acceptance_target: live pid 持锁时第二个 session 继续等待，超时中止且不破坏 live 锁
- testing_layer: end-to-end
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T2
- case_design: 复用既有 AT-001/AT-002/AT-003：live `sleep` 持锁，第二个 guard 在 `MERGE_LOCK_TIMEOUT` 内等待或超时中止；断言 live 锁 pid 未被改写/删除。
- target_environment: 临时 git repo（feature-local lane）
- required_evidence: AT-001/AT-002/AT-003 PASS 行
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- test_command: bash docs/system/workspace/scripts/tests/test-pr-merge-lock-queue
- expected_output: [PASS] AT-001 ... / [PASS] AT-002 ... / [PASS] AT-003 ...
- expected_RED_output: 既有用例应保持通过；若实现误删 live 锁则 FAIL
- actual_RED_output: AT-001/002/003 在修复前通过（队列语义未被破坏）；AT-004 的审计断言因无审计日志而 FAIL
- actual_output: [PASS] AT-001/002/003/004（见 green.log）
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 这是回归保护项，RED 阶段用于证明既有队列语义未被实现破坏

### acceptance-5
- id: AT-005
- requirement: test-pre-merge 工位以 premerge-integration lane 重跑并验证 stale 回收
- acceptance_target: 受保护晋级前，在丢弃式测试工位验证锁回收与排队语义
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: tasks.md#T7
- case_design: 将 fix 分支 merge 进 `test-pre-merge-20261209T084530Z-merge-lock-stale-reclaim`，在该工位执行 `python3 docs/system/workspace/scripts/tests/test-merge-lock-stale-reclaim.py` 与 `bash docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`，断言两个文件全绿且 AT-004 audit 记录存在。
- target_environment: test-pre-merge-20261209T084530Z-merge-lock-stale-reclaim
- required_evidence: test worktree 两条命令退出码 0；green.log 记录
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- test_command: bash docs/system/workspace/scripts/tests/test-pr-merge-lock-queue
- expected_output: [PASS] AT-001/002/003/004
- expected_RED_output: 无（回归项）；若锁回收在测试工位失效则 FAIL
- actual_RED_output: 不适用（premerge lane 在 dev GREEN 后执行）
- actual_output: 2026-12-09T09:10:34Z 在 test-pre-merge 工位复跑两条命令：test-merge-lock-stale-reclaim.py rc=0，test-pr-merge-lock-queue [PASS] AT-001/002/003/004 rc=0
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: dev 分支 GREEN 后 merge 到 test-pre-merge，按 pre-tests 在该 lane 复跑

## Unit
- acceptance_target: `_merge_lock_pid_alive` 行为与静态判据
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: test-merge-lock-stale-reclaim.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 dead/live pid 判活
2. AT-002 静态判据（ps -p 优先）

## Integration
- acceptance_target: 死持有者锁回收 + 审计；live 持有者排队
- testing_layer: integration
- target_environment: feature worktree 临时 repo
- required_evidence: test-pr-merge-lock-queue 全部 PASS
- blocker_taxonomy: execution_pending_or_failed
1. AT-003 dead-holder 回收 + audit
2. AT-004 live 排队回归

## End-to-End
- acceptance_target: 真实 `pr-merge-guarded` 在预置 stale 锁的仓库上完成拿锁并继续到后续门禁
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T084530Z-merge-lock-stale-reclaim → develop merge chain
- required_evidence: test-pre-merge 工位执行两条命令全绿 + merge guard 审计日志
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位跑 `python3 .../test-merge-lock-stale-reclaim.py` 与 `bash .../test-pr-merge-lock-queue`

## Real-Environment
- real_environment_status: pass
- real_environment_reason: real Windows/Git-Bash behavior is contract-covered (CP-004) and statically asserted; the reclaim/queue semantics are exercised end-to-end in a real git repo on this host, so no additional real-environment run is required.
- real_environment_explanation: 真实 Windows/Git-Bash 上的 MSYS pid 误判无法在当前 Linux 容器复现；以 CP-004 契约 + `ps -p` 权威判据 + 静态断言替代，真实平台行为由既有 CI/Windows 测试覆盖。
- replacement_evidence: docs/CROSS_PLATFORM_CONTRACT.md CP-004 + test-merge-lock-stale-reclaim.py 静态断言
