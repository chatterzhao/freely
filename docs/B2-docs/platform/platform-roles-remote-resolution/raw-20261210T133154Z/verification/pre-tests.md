# Pre-Tests: 平台能力角色在 shell 侧真实生效（根路径修正 + 平台名→git remote 名解析）

- issue_id: I-20261210T133154Z-A

## Acceptance Items

### acceptance-AT-014
- id: AT-014
- requirement: 配置 primary=gitee / intake=github 时，shell 角色 helper 把平台名解析为真实 git remote 名
- acceptance_target: 真实 git 仓库中 `freely_platform_primary` -> `origin`（gitee URL 的真实 remote）；`freely_platform_code_remotes` == `origin` 且不含 `github`；`freely_platform_ci` 空
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T133154Z-platform-roles-root-dispatch
- required_evidence: 5 断言通过（helper exists / primary=origin / code=['origin'] / github 不在 code / ci 空）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/verification/test-evidence/green-at-014.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-014
- expected_output: 5 条 ok；rc=0
- expected_RED_output: FAIL primary resolves to real git remote 'origin' — primary=''；FAIL code remotes == ['origin'] — code=['github', 'origin']；FAIL intake github NOT in code remotes；rc=1
- actual_RED_output: FAIL primary resolves to real git remote 'origin' — primary='' / FAIL code remotes == ['origin'] — code=['github', 'origin'] / FAIL intake github NOT in code remotes — code=['github', 'origin']（见 test-evidence/red-at-014.log 与 red-all.log，rc=1）
- actual_output: ok AT-014 helper exists / ok primary resolves to origin / ok code ['origin'] / ok github not in code / ok ci empty；rc=0（见 test-evidence/green-at-014.log）
- evidence_file: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/verification/test-evidence/green-at-014.log
- red-green-status: green
- status: pass
- surface_kind: function
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A7
- case_design: 真实 `git init` 仓库 + origin(gitee URL)/github(github URL) 双 remote + `.freely/config.toml` 配 primary=gitee/intake=github，真 source platform-roles.sh 后逐函数断言；修复前根路径 off-by-one 让配置读取失败，三个断言 RED
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: 修复前根路径 off-by-one（4 级），`$root/bin/toml2env` 缺失 → config 读取失败 → `freely_platform_primary` 空 → `freely_platform_code_remotes` 退回 legacy 枚举 `github,origin`；修复后 5 级定位 + 平台名解析，primary=origin、code=['origin']

### acceptance-AT-015
- id: AT-015
- requirement: legacy（未配置 FREELY_PRIMARY_PLATFORM）语义逐字节不变
- acceptance_target: `freely_platform_primary` 空；`freely_platform_code_remotes` == 全部非 all remote（github,origin）；`freely_platform_ci` 空
- testing_layer: unit
- target_environment: feature worktree / test-pre-merge-20261210T133154Z-platform-roles-root-dispatch
- required_evidence: 3 断言通过（primary 空 / code == github,origin / ci 空）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/verification/test-evidence/green-at-015.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-015
- expected_output: 3 条 ok；rc=0
- expected_RED_output: 同为 ok（legacy 回归护栏，RED 阶段即绿，守护不被新解析逻辑破坏）
- actual_RED_output: ok（red-all.log 中 AT-015 三断言均 ok，作为回归护栏）
- actual_output: ok legacy primary empty / ok code == github,origin / ok ci empty；rc=0（见 test-evidence/green-at-015.log）
- evidence_file: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/verification/test-evidence/green-at-015.log
- red-green-status: green
- status: pass
- surface_kind: function
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A7
- case_design: 同一临时 git 仓库去掉 FREELY_PRIMARY_PLATFORM，断言 helper 退回全 remote 语义
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: legacy 分支不依赖角色配置读取，RED/GREEN 均绿；作为回归护栏确保未配置 primary 时全 remote 语义不被破坏

### acceptance-AT-016
- id: AT-016
- requirement: 函数级 unit 测试覆盖角色解析与 legacy 回归
- acceptance_target: docs/system/workspace/scripts/tests/unit/t-platform-roles-remote-resolution-01.sh 的 7 条断言
- testing_layer: unit
- target_environment: test-pre-merge-20261210T133154Z-platform-roles-root-dispatch
- required_evidence: SUMMARY: 7 ok, 0 failed；rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/verification/test-evidence/green-all.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-platform-roles-remote-resolution-01.sh
- expected_output: SUMMARY: 7 ok, 0 failed；rc=0
- expected_RED_output: 修复前 primary 解析为空、code remotes 含 github，断言失败
- actual_RED_output: 修复前 AT-014 的 RED 已覆盖同一函数契约（red-at-014.log）
- actual_output: 7 ok, 0 failed（test-pre-merge 工位 machine evidence rc=0）
- evidence_file: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/verification/test-evidence/green-all.log
- red-green-status: green
- status: pass
- surface_kind: function
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A4-A7
- case_design: harness.sh + 临时 git 仓库，逐函数断言；与主测试文件互补，满足 core-runtime RED gate 的函数级证据要求
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: 与主 AT-014 同一 bug；unit 测试在修复后新增，RED 由 AT-014 的历史 RED 日志代表

## Unit

- acceptance_target: platform-roles.sh 各函数的返回值契约（primary/ci/code_remotes）
- testing_layer: unit
- target_environment: feature worktree / test-pre-merge-20261210T133154Z-platform-roles-root-dispatch
- required_evidence: AT-015、AT-016 全部断言通过
- blocker_taxonomy: execution_pending_or_failed
1. `bash docs/system/workspace/scripts/tests/unit/t-platform-roles-remote-resolution-01.sh` — 7 条函数级断言，覆盖角色模式与 legacy 模式。
2. `python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-015` — legacy 回归护栏。
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:

## Integration

- acceptance_target: 角色模式在真实多 remote 仓库的端到端解析，且 intake 不进入 code remotes
- testing_layer: integration
- target_environment: test-pre-merge-20261210T133154Z-platform-roles-root-dispatch
- required_evidence: AT-014 的 5 条断言 + test-gate machine evidence
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-014` — 真 source helper，断言 primary=origin、code=['origin']。
2. `./bin/freely test-gate run --worktree <test wt> --command "python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py && bash docs/system/workspace/scripts/tests/unit/t-platform-roles-remote-resolution-01.sh"` — 记录真实 rc=0 与 SHA256 证据。
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:

## End-to-End

- acceptance_target: dev → test-pre-merge → develop 的受控 PR 与门禁合并链路
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T133154Z-platform-roles-root-dispatch → develop merge chain
- required_evidence: pr-create-guarded / pr-review-guarded / pr-merge-guarded 回执
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely check-cross-platform --project <project>` — 跨平台门禁。
2. `./bin/freely pr-create-guarded` → `./bin/freely pr-review-guarded <branch>` → `./bin/freely pr-merge-guarded develop <branch>` — 受控 PR 与合并回执。
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:

## Real-Environment

- real_environment_status: pass
- real_environment_reason: 在本仓真实多 remote（origin=gitee、github=intake）与 .freely/config.toml（primary=gitee）配置下，直接 source platform-roles.sh 实测 primary=origin、code_remotes=origin，github 不在 code remotes；AT-014/AT-016 与 test-gate machine evidence 均 rc=0。真实平台 push/PR 由 pr-create-guarded/pr-merge-guarded 执行，未做绕过。
