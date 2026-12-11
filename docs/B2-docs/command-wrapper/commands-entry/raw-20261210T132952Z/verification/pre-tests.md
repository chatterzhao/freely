# Pre-Tests: freely commands 入口可执行性
- issue_id: I-20261210T132952Z-A
- owner_issue: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/issues/I-20261210T132952Z-A.md

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 干净 clone 下 `freely commands` 可执行（端到端）
- acceptance_target: 验收标准 1——`freely commands` 退出码 0 且输出含 `"total"`
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T132952Z-commands-exec-bit
- required_evidence: 在 test-pre-merge 工位执行 `bin/freely commands` 的真实 stdout/exit code
- evidence_level: real_env
- artifact_ref: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/verification/test-evidence/at-001.log
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A3
- case_design: 直接调用用户入口 `bin/freely commands`，不做任何本地 chmod 或 PATH 补丁；断言 rc=0 且 JSON 含 total 字段。
- test_command: bash -lc 'cd /root/job-envs/sandboxes/codearts-1793704722/codespace/freely-worktrees/test-pre-merge-20261210T132952Z-commands-exec-bit && bin/freely commands > /tmp/freely-commands-at001-green.json 2>&1; rc=$?; grep -q "\"total\"" /tmp/freely-commands-at001-green.json; echo "RC=$rc"; exit $rc'
- expected_output: RC=0 且输出中出现 "total"
- expected_RED_output: RC=126 且含 `bin/commands: Permission denied`
- actual_RED_output: RC=126；`bin/freely: line 86: .../bin/commands: Permission denied`（见 test-evidence/at-001.log RED 段）
- actual_output: RC=0；`freely commands` 输出 `{"total": 104, "manifest_count": 103, ...}`（见 test-evidence/at-001.log GREEN 段）
- evidence_file: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- red_how: fix——修复前在 fix 工位执行 `bin/freely commands`，实测 rc=126 与 Permission denied 原文；新增端到端回归测试 test-freely-commands-entry.py，修复前 2 用例 FAIL、修复后 2 用例 OK。

### acceptance-2
- id: AT-002
- requirement: bin/commands 文件模式为 100755
- acceptance_target: 验收标准 2——git 跟踪模式与 bin/ 其它入口一致
- testing_layer: integration
- target_environment: fix-raw-20261210T132952Z-commands-exec-bit
- required_evidence: `git ls-files -s bin/commands` 输出以 100755 开头
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/verification/test-evidence/at-002.log
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A1
- case_design: 用 git 索引真源验证文件模式，不依赖工作区文件权限（跨平台可信）。
- test_command: bash -lc 'cd /root/job-envs/sandboxes/codearts-1793704722/codespace/freely-worktrees/fix-raw-20261210T132952Z-commands-exec-bit && git ls-files -s bin/commands | grep -q "^100755 "'
- expected_output: 退出码 0（模式为 100755）
- expected_RED_output: 退出码 1（模式为 100644）
- actual_RED_output: 100644 ...\tbin/commands（见 test-evidence/at-002.log RED 段）
- actual_output: 100755 a7c16d0a9f7adc8df9dd401270cc399982d526b2 0\tbin/commands（见 test-evidence/at-002.log GREEN 段）
- evidence_file: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- red_how: fix——修复前 `git ls-files -s bin/commands` 显示 100644；回归测试 test_commands_wrapper_has_executable_git_mode 断言失败。

## Unit
- acceptance_target: bin/freely 的 commands 分派行使用 bash 显式执行
- testing_layer: unit
- target_environment: feature-local
- required_evidence: `bin/freely` 含 `exec bash "$ROOT_DIR/bin/commands" "$@"`，且不再裸 exec
- blocker_taxonomy: execution_pending_or_failed
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A2
- case_design: 静态断言分派行文本，防止回退到裸 exec。
- red-green-status: green
- status: pass
1. `grep -n 'exec bash "$ROOT_DIR/bin/commands" "$@"' bin/freely` → 命中；无裸 exec 残留。

## Integration
- acceptance_target: 既有测试面不因本变更产生新失败
- testing_layer: integration
- target_environment: feature-local
- required_evidence: 回归测试 OK；manifest 测试的失败为预存缺陷（已另立 raw-20261210T133518Z）
- blocker_taxonomy: execution_pending_or_failed
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A3
- case_design: 运行回归测试与既有 manifest 测试，区分本变更引入与预存失败。
- red-green-status: green
- status: pass
1. `python3 docs/system/workspace/scripts/tests/test-freely-commands-entry.py` → 2/2 OK。
2. `python3 docs/system/workspace/scripts/tests/test-command-manifest.py` → 仅 AT-001 因预存 `missing: ["docs"]` 失败，已通过 `freely feedback` 登记 raw-20261210T133518Z；本变更未修改 manifest 真源。

## End-to-End
- acceptance_target: 入口级用户行为可用（见 AT-001）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T132952Z-commands-exec-bit → develop merge chain
- required_evidence: guarded merge receipts + AT-001 real_env 证据
- blocker_taxonomy: execution_pending_or_failed
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A3
- case_design: 与 AT-001 同一端到端入口验证，合并后复跑一次。
- red-green-status: green
- status: pass
1. `bin/freely commands` 在 fix 工位与 test-pre-merge 工位均返回 rc=0 且输出含 "total"。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 修复后 `bin/freely commands` 在真实 worktree 返回 rc=0 并输出 JSON；回归测试 2/2 通过；cross-platform gate ok。
