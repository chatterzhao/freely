# Pre-Tests: wt-adopt-pr 根语义拆分
- issue_id: I-20261210T080526Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 默认工具根解析到仓库/安装根而非 docs/
- acceptance_target: 验收标准1—工具文件从安装根解析，不再落到 `<root>/docs/bin/freely`
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A4
- case_design: 构造 install_root（含 bin/freely、adapter、seed、worktree-common）与 user_project 分离；不设置 FREELY_ROOT 的回退验证由脚本相对定位断言覆盖。
- target_environment: test-pre-merge-20261210T080526Z-wt-adopt-pr-root-dir
- required_evidence: 分离场景测试全绿，worktree 分支出现在 user_project 而非 install_root
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/wt-adopt-pr/raw-20261210T080526Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py
- expected_output: OK（全部测试通过）
- expected_RED_output: FAILED (failures=1) — test_user_project_root_not_install_root 因 worktree 建到 install_root 而失败
- actual_RED_output: FAILED (failures=1) — test_user_project_root_not_install_root: `fatal: not a git repository` / `cannot fetch github/fix/raw-20260101T000000Z-adopt-target`（ROOT_DIR 指向 install_root）
- actual_output: OK (10 tests) — python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py
- evidence_file: docs/B2-docs/worktree-lifecycle/wt-adopt-pr/raw-20261210T080526Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- blocker:
- red_how: fix—在临时目录构造 install_root≠user_project，运行 adopt，检查 git worktree list 输出路径前缀；修复前 worktree 落在 install_root。

### acceptance-2
- id: AT-002
- requirement: 用户项目场景 worktree 与 .freely 状态落在项目根
- acceptance_target: 验收标准2—worktree 建在项目根旁，.freely 本地状态写项目根
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A4
- case_design: 断言 dev worktree 绝对路径以 user_project 的 worktrees 根为前缀，且 user_project/.freely 状态被写入。
- target_environment: test-pre-merge-20261210T080526Z-wt-adopt-pr-root-dir
- required_evidence: 路径前缀断言通过，.freely 状态存在
- evidence_level: real_env
- artifact_ref: docs/B2-docs/worktree-lifecycle/wt-adopt-pr/raw-20261210T080526Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py WtAdoptPrTests.test_worktree_lands_in_user_project
- expected_output: OK（1 test）
- expected_RED_output: FAILED — worktree 不在 user_project 路径下
- actual_RED_output: FAILED (failures=1) — test_user_project_root_not_install_root: `fatal: not a git repository` / `cannot fetch github/fix/raw-20260101T000000Z-adopt-target`（ROOT_DIR 指向 install_root）
- actual_output: OK (1 test) — python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py WtAdoptPrTests.test_worktree_lands_in_user_project
- evidence_file: docs/B2-docs/worktree-lifecycle/wt-adopt-pr/raw-20261210T080526Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: pass
- blocker:
- red_how: fix—路径前缀断言；修复前 DEV_PROJECT_ROOT 未拆分，worktree 落在 install_root。

### acceptance-3
- id: AT-003
- requirement: 所有治理 gate 保留且自举场景回归通过
- acceptance_target: 验收标准3+4—doing claim / duplicate PR / base lane / unpushed divergence 生效，自举场景通过
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A5-A6
- case_design: 运行 test-wt-adopt-pr.py 既有 gate 测试集（foreign claim、duplicate、unpushed、fork）+ 自举兼容测试。
- target_environment: test-pre-merge-20261210T080526Z-wt-adopt-pr-root-dir
- required_evidence: 既有测试全绿，无 gate 被放宽
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/wt-adopt-pr/raw-20261210T080526Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py
- expected_output: OK（全部测试通过，含既有 gate 测试）
- expected_RED_output: FAILED（修复初期若误改 gate 逻辑则相关测试失败）
- actual_RED_output: FAILED (failures=1) — test_user_project_root_not_install_root: `fatal: not a git repository` / `cannot fetch github/fix/raw-20260101T000000Z-adopt-target`（ROOT_DIR 指向 install_root）
- actual_output: OK (10 tests) — python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py
- evidence_file: docs/B2-docs/worktree-lifecycle/wt-adopt-pr/raw-20261210T080526Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: pass
- blocker:
- red_how: fix—运行既有测试集；本项主要防止实现时误伤 gate。

## Unit
- acceptance_target: SELF_ROOT 默认值脚本相对解析为 5 级、DEV_PROJECT_ROOT 用 git rev-parse --show-toplevel
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 脚本顶部分支解析断言
- blocker_taxonomy: execution_pending_or_failed
1. 断言 `SELF_ROOT` 默认从脚本相对路径解析到仓库/安装根（5 级），`DEV_PROJECT_ROOT` 取自 `git rev-parse --show-toplevel`；证据为 test-wt-adopt-pr.py 中 install_root≠user_project 的 fixture 场景。
2. 断言脚本中不再出现裸 `$ROOT_DIR`（`grep -n '\$ROOT_DIR' docs/system/workspace/scripts/worktree/wt-adopt-pr` 无输出）。

## Integration
- acceptance_target: install-root/user-project 分离场景调用 adopt 的端到端行为
- testing_layer: integration
- target_environment: test-pre-merge-20261210T080526Z-wt-adopt-pr-root-dir
- required_evidence: test-wt-adopt-pr.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py WtAdoptPrTests.test_worktree_lands_in_user_project`，断言 dev worktree 绝对路径以 user_project 为前缀。
2. 运行 `python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py` 全量 10 项，断言 doing claim / duplicate PR / base lane / unpushed divergence 四项 gate 测试仍通过。

## End-to-End
- acceptance_target: 用户项目场景 E2E + 自举场景回归 + gate 保留
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T080526Z-wt-adopt-pr-root-dir → develop merge chain
- required_evidence: guarded merge receipts + test evidence
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位 merge dev 提交后运行 `python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py`，证据写入 `verification/test-evidence/acceptance-3.log`。
2. 运行 `freely pr-merge-guarded --dry-run develop fix/raw-20261210T080526Z-wt-adopt-pr-root-dir`，确认 merge gate 无本分支引入的阻断。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 在 fix 工位以真实临时 git 仓库运行 test-wt-adopt-pr.py 10 项测试全绿（含 install-root≠user-project 分离场景与全部 gate 回归）；test-pre-merge 工位证据见 acceptance-*.log
