# Pre-Tests: 平台能力角色在 shell 侧真实生效（根路径修正 + 平台名→git remote 名解析）
- issue_id: I-20261210T133154Z-A

## Acceptance Items

### acceptance-AT-014
- id: AT-014
- requirement: 配置 primary=gitee / intake=github 时，shell 角色 helper 把平台名解析为真实 git remote 名
- acceptance_target: `freely_platform_primary` -> `origin`（gitee URL 的真实 remote）；`freely_platform_code_remotes` == `origin` 且不含 `github`；`freely_platform_ci` 空
- testing_layer: end-to-end
- target_environment: fix-raw-20261210T133154Z-platform-roles-root-dispatch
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
- status: passed
- red_how: 修复前根路径 off-by-one（4 级），`$root/bin/toml2env` 缺失 → config 读取失败 → `freely_platform_primary` 空 → `freely_platform_code_remotes` 退回 legacy 枚举 `github,origin`；修复后 5 级定位 + 平台名解析，primary=origin、code=['origin']

### acceptance-AT-015
- id: AT-015
- requirement: legacy（未配置 FREELY_PRIMARY_PLATFORM）语义逐字节不变
- acceptance_target: `freely_platform_primary` 空；`freely_platform_code_remotes` == 全部非 all remote（github,origin）；`freely_platform_ci` 空
- testing_layer: end-to-end
- target_environment: fix-raw-20261210T133154Z-platform-roles-root-dispatch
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
- status: passed
- red_how: legacy 分支不依赖角色配置读取，RED/GREEN 均绿；作为回归护栏确保未配置 primary 时全 remote 语义不被破坏

## Unit

- at-014 / at-015 通过 `bash -c 'source platform-roles.sh; ...'` 真 source + 真调用，断言输出。

## Integration

- 全量 `python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py`：GREEN `SUMMARY: 63 ok, 0 failed`（见 test-evidence/green-all.log）；RED 阶段 AT-014 失败、rc=1（见 test-evidence/red-all.log）。

## End-to-End

- 夹具为真实 `git init` 仓库 + `origin`(gitee URL)/`github`(github URL) 双 remote + `.freely/config.toml`，模拟本仓真实多 remote 场景。

## Real-Environment

- 真实 `git push` 到双平台在 pr-create/pr-merge 阶段由工位 owner 执行；本工位只到本地 commit。`freely check-cross-platform` 见 tasks.md A7。
