# Pre-Tests: freely-package 缺 tool-boundary-bootstrap 兜底

- issue_id: I-20261130T150738Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 缺 .freely/tool-boundary-bootstrap.md 时 freely-package 生成占位、打印 WARNING、打包 rc=0，输出含该文件
- acceptance_target: raw-20261130T150738Z「缺失时…生成占位文件；不得静默跳过」+ comment-1「保证打包/安装态刷新可靠存在」
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261130T150738Z-package-bootstrap-guidance
- required_evidence: 回归测试 PASS；打包输出目录含 .freely/tool-boundary-bootstrap.md；日志含 WARNING 与 set-tool/init 指引
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/package-bootstrap-guidance/raw-20261130T150738Z/verification/test-evidence/AT-001-GREEN.log
- test_command: bash docs/system/workspace/scripts/tests/test-freely-package-generates-missing-bootstrap
- expected_output: rc=0；输出含 "[PASS] freely-package missing-bootstrap guidance (6 checks)"；含 "generated placeholder" 与 "freely set-tool"
- expected_RED_output: rc!=0；打包 abort，报 "missing file: .freely/tool-boundary-bootstrap.md"，无占位/无 WARNING
- actual_RED_output: rc=1；4/6 checks 失败——打包 abort 于 "[ERROR] missing file: .freely/tool-boundary-bootstrap.md"，输出无占位文件、无 WARNING、无修复命令
- actual_output: rc=0；[PASS] freely-package missing-bootstrap guidance (6 checks)；输出含占位文件与 WARNING / set-tool 指引
- evidence_file: docs/B2-docs/runtime/package-bootstrap-guidance/raw-20261130T150738Z/verification/test-evidence/AT-001-GREEN.log
- red-green-status: green
- status: passed
- red_how: 未改 freely-package 时运行回归测试，迷你工程缺 bootstrap → 打包 abort，AT-001 断言失败（rc=1，4/6 fail）。

### acceptance-2
- id: AT-002
- requirement: 其它未知 allowlist 缺失仍 fail-closed abort（不因本次兜底而静默成功）
- acceptance_target: raw-20261130T150738Z「不得静默跳过」/ fail-closed 保持
- testing_layer: integration
- target_environment: test-pre-merge-20261130T150738Z-package-bootstrap-guidance
- required_evidence: 回归测试第二个用例：额外加入不存在的未知 allowlist 条目 → 打包 rc!=0
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/package-bootstrap-guidance/raw-20261130T150738Z/verification/test-evidence/AT-002-GREEN.log
- test_command: bash docs/system/workspace/scripts/tests/test-freely-package-generates-missing-bootstrap
- expected_output: 测试整体 rc=0；输出含 "unknown missing entry still aborts (fail-closed)"
- expected_RED_output: 测试文件尚不存在时命令 rc!=0（No such file）
- actual_RED_output: 修前测试文件不存在，命令 rc!=0
- actual_output: 测试通过；含 "[ok] unknown missing entry still aborts (fail-closed)" 与 "names the unknown missing entry"
- evidence_file: docs/B2-docs/runtime/package-bootstrap-guidance/raw-20261130T150738Z/verification/test-evidence/AT-002-GREEN.log
- red-green-status: green
- status: passed
- red_how: 回归测试含 fail-closed 子用例；实现前后都验证未知缺失被拦截。

### acceptance-3
- id: AT-003
- requirement: 告警文案可操作，包含修复命令（freely set-tool 或 freely init）
- acceptance_target: raw-20261130T150738Z「给出明确修复指引」
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: bin/freely-package 源码含 `freely set-tool` 或 `freely init` 指引
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/package-bootstrap-guidance/raw-20261130T150738Z/verification/test-evidence/AT-003-GREEN.log
- test_command: grep -Eq 'freely set-tool|freely init' bin/freely-package
- expected_output: rc=0
- expected_RED_output: rc=1（修前无该指引）
- actual_RED_output: rc=1；未修改前 bin/freely-package 无 set-tool/init 指引
- actual_output: rc=0；源码含 'freely set-tool' 与 'freely init' 指引
- evidence_file: docs/B2-docs/runtime/package-bootstrap-guidance/raw-20261130T150738Z/verification/test-evidence/AT-003-GREEN.log
- red-green-status: green
- status: passed
- red_how: grep 未修改的 bin/freely-package 确认无 set-tool/init 指引。

## Unit
- acceptance_target: AT-003 文案含修复命令
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: grep 命中 set-tool/init
- blocker_taxonomy: execution_pending_or_failed
1. `grep -Eq 'freely set-tool|freely init' bin/freely-package` → rc=0（源码含可操作修复指引）

## Integration
- acceptance_target: AT-002 未知缺失仍 abort
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 回归测试子用例通过
- blocker_taxonomy: execution_pending_or_failed
1. `test-freely-package-generates-missing-bootstrap` CASE 2：未知 allowlist 条目缺失 → packaging rc!=0 且日志命名该条目（fail-closed）

## End-to-End
- acceptance_target: AT-001 迷你工程缺 bootstrap 时打包成功并生成占位
- testing_layer: end-to-end
- target_environment: test-pre-merge 工位
- required_evidence: 回归测试 PASS + 产物含占位文件
- blocker_taxonomy: execution_pending_or_failed
1. `test-freely-package-generates-missing-bootstrap` CASE 1：迷你工程缺 bootstrap → packaging rc=0、产物含 `.freely/tool-boundary-bootstrap.md`、日志含 WARNING 与修复命令

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 回归测试与真实 freely-package 运行都在真实 git 临时目录执行，无 mock。
