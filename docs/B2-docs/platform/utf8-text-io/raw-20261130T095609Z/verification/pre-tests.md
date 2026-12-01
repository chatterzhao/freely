# Pre-Tests: 跨平台 UTF-8 文本 I/O 契约
- issue_id: I-20261130T095609Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 统一 helper 在 hostile locale 下提供 strict 文件/JSON/subprocess/stdio 契约
- acceptance_target: helper 单测全绿，且 replace 只能用于展示层
- testing_layer: unit
- target_environment: Windows PYTHONUTF8=0；POSIX LC_ALL=C
- required_evidence: test-utf8-text-io.py 通过；模块缺失时 RED
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-utf8-text-io.py
- expected_output: read/write/dump_json/run_text/configure_stdio 全部按 UTF-8；坏字节 strict 失败；display_text 降级
- expected_RED_output: utf8_text_io 模块不存在，测试 ImportError
- actual_RED_output: 模块尚不存在；现场以 GBK stdout/subprocess 行为证明缺契约（evidence/windows-gbk-repro.log）
- actual_output: helper 单测 9/9 通过（PYTHONUTF8=1）
- evidence_file: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 先写测试并运行，确认 ImportError；同时保留现场 GBK 日志
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B1
- case_design: 空环境变量、非 ASCII、BOM、坏字节、subprocess 编码

### acceptance-2
- id: AT-002
- requirement: 机器数据 stdout 在 Windows 默认 GBK 下不损坏
- acceptance_target: 中文/emoji JSON 输出与写给管道不抛 UnicodeEncodeError
- testing_layer: integration
- target_environment: Windows PYTHONUTF8=0
- required_evidence: 修复前后对照日志
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-2.log
- test_command: PYTHONUTF8=0 python3 docs/system/workspace/scripts/tests/test-utf8-text-io.py
- expected_output: configure_stdio/dump_json 后 emoji 输出成功且可 round-trip
- expected_RED_output: UnicodeEncodeError: 'gbk' codec can't encode character '\U0001f600'
- actual_RED_output: 实测 `sys.stdout.encoding=gbk`，输出 emoji 抛 UnicodeEncodeError（evidence/windows-gbk-repro.log A 段）
- actual_output: PYTHONUTF8=0 host-GBK 下 9/9 通过；configure_stdio 输出 utf-8 + emoji
- evidence_file: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 在 PYTHONUTF8=0 下直接 print emoji 与 json.dump，记录异常
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B1,B3
- case_design: 真实 GBK 解释器，不用 mock 替换编码

### acceptance-3
- id: AT-003
- requirement: 文件读取不依赖 locale，manifest/issue.md 中文不损坏
- acceptance_target: worktree_seed.load 与 issue 正文读写显式 UTF-8
- testing_layer: integration
- target_environment: Windows PYTHONUTF8=0
- required_evidence: 修复前后 manifest 读取日志
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-3.log
- test_command: PYTHONUTF8=0 python3 -c "import worktree_seed; worktree_seed.load(<manifest 含中文>)"
- expected_output: manifest 正常解析；issue.md round-trip 无乱码
- expected_RED_output: UnicodeDecodeError 'gbk' codec
- actual_RED_output: `UnicodeDecodeError: 'gbk' codec can't decode byte 0xad in position 16`（evidence/manifest-gbk-repro.log）；package-seed-parity 同因失败（evidence/package-seed-parity-gbk-failure.log）
- actual_output: 中文 manifest 在 PYTHONUTF8=0 下 load 成功（path 完全相等）；package-seed-parity OK
- evidence_file: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 用中文/破折号 manifest 在 PYTHONUTF8=0 下调用 load，记录异常
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B4
- case_design: 真实 Windows Python 默认编码，覆盖 manifest 与 issue.md

### acceptance-4
- id: AT-004
- requirement: `freely feedback` 在 Windows 默认环境创建中文 issue 成功，无需手工设环境变量
- acceptance_target: 入口自身导出 UTF-8，平台创建不再假失败
- testing_layer: end-to-end
- target_environment: Windows Git Bash + Gitee
- required_evidence: 修复后真实 raw 创建成功；修复前失败日志
- evidence_level: real_env
- artifact_ref: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-4.log
- test_command: freely feedback create --kind fix --severity P1 --title <中文> --body <中文>
- expected_output: 平台创建成功，输出 issue 编号，命令退出 0
- expected_RED_output: gitee 创建失败，adapter rc=1
- actual_RED_output: `freely feedback` 输出 raw-20261130T135652Z 后 Gitee 创建失败：gitee-issue.py 异常，adapter rc=1（evidence/feedback-platform-create-failure.log）
- actual_output: 真实 feedback 创建 raw-20261130T150738Z，Gitee #IKZ4S0 created，RC=0
- evidence_file: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 真实平台创建中文 raw，记录 gitee-issue.py 失败
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: B2,B3
- case_design: 使用真实平台与真实中文内容

### acceptance-5
- id: AT-005
- requirement: 机器数据 strict 失败，展示层才 replace
- acceptance_target: 坏字节不会被静默替换写回 issue/PR
- testing_layer: unit
- target_environment: feature-local
- required_evidence: helper 单测覆盖 strict/replace
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-5.log
- test_command: python3 docs/system/workspace/scripts/tests/test-utf8-text-io.py
- expected_output: strict 读坏字节抛错；display_text 返回替换字符
- expected_RED_output: 现有代码无 strict/replace 区分，无法断言
- actual_RED_output: 现实现无统一 helper，机器数据与展示不分（issue.md:74-82 记录）
- actual_output: strict 读坏字节抛 UnicodeDecodeError；display_text 返回 U+FFFD；3 个 strict/display 用例通过
- evidence_file: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-5.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 先写 contract 测试，确认无 helper
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B1
- case_design: 同一字节串分别走 strict 与 display 路径

### acceptance-6
- id: AT-006
- requirement: 无 BOM 且 macOS/Linux 现有行为不回退
- acceptance_target: 新契约在 POSIX 通过，不回退现有测试
- testing_layer: integration
- target_environment: macOS/Linux LC_ALL=C；Windows 回归
- required_evidence: 现有回归 + 新编码测试全绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-6.log
- test_command: bash docs/system/workspace/scripts/tests/run-utf8-regression.sh
- expected_output: UTF-8 无 BOM；LC_ALL=C 下 round-trip；现有测试不回归
- expected_RED_output: 现测试无法在 LC_ALL=C 下证明
- actual_RED_output: 仓库无 hostile-locale 测试；BOM 契约未断言
- actual_output: Windows 本地 hostile-locale 回归 18/18（PYTHONUTF8=1 与 PYTHONUTF8=0+LC_ALL=C 两模式）；WSL Ubuntu 22.04 LC_ALL=C 下同一脚本 18/18。POSIX 首跑暴露测试用 argv 传非 ASCII 源码的缺陷，改 stdin 后 GREEN
- evidence_file: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-6.log, docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-6-posix.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 新增 hostile-locale 测试，先确认当前失败
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: B5
- case_design: Windows 本地执行 GBK/C locale；POSIX 车道以 WSL Ubuntu 22.04 LC_ALL=C 执行（macOS 未真机）

### acceptance-7
- id: AT-007
- requirement: `freely package` 的 seed parity 在 Windows 默认环境通过
- acceptance_target: package 不再因 manifest 解码失败中止
- testing_layer: end-to-end
- target_environment: Windows Git Bash
- required_evidence: 修复前后 package 日志
- evidence_level: real_env
- artifact_ref: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-7.log
- test_command: bash bin/freely-package --version <ver> --home <tmp> --bin <tmp>/bin/freely --activate
- expected_output: seed-parity OK；安装目录与 launcher 生成
- expected_RED_output: seed-parity ERROR 'gbk' codec / packaging aborted
- actual_RED_output: `[seed-parity] ERROR: 'gbk' codec can't decode byte 0x94 in position 19`，packaging aborted（evidence/package-seed-parity-gbk-failure.log）
- actual_output: seed-parity GBK 下 OK，package 已越过 manifest 解码缺陷；完整 activate 被非编码的 packaging/bootstrap 缺陷阻断（worktree 未物化 .freely/tool-boundary-bootstrap.md；sync-tooling 报 PROJECT_ROOT unbound），归 packaging 域 raw-20261130T153553Z / bootstrap 域 raw-20261130T073134Z，本 issue 只保证编码契约到 parity
- evidence_file: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-7.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 真实 package 运行，记录 parity 解码失败
- surface_kind: real_environment
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: B4
- case_design: 真机 package，不 mock 编码失败

### acceptance-8
- id: AT-008
- requirement: 运行时/守卫在 Windows Git Bash 下接受原生盘符绝对路径
- acceptance_target: abs_path_or_fail 接受 /posix 与 D:/、D:\，拒绝相对与空路径
- testing_layer: unit
- target_environment: Windows Git Bash
- required_evidence: 函数级单测 RED→GREEN
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-8-path.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-path-01-abs-path-guard.sh
- expected_output: 7/7 ok；D:/ 与 D:\ 均原样返回
- expected_RED_output: drive-letter path is refused (want rc=0, got rc=1)
- actual_RED_output: `[FAIL] drive-letter path is accepted (want rc=0, got rc=1)` 等 3 项失败，SUMMARY: 4 ok, 3 failed（guard 回退运行时）
- actual_output: SUMMARY: 7 ok, 0 failed
- evidence_file: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/verification/test-evidence/acceptance-8-path.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 将 runtime 临时回退到修前行，运行同一单测并记录失败，随后恢复修复版
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B6
- case_design: 同一函数输入 POSIX、D:/、D:\、相对、空五种路径

## Unit
- acceptance_target: helper strict/replace、BOM、JSON、subprocess
- testing_layer: unit
- target_environment: feature-local
- required_evidence: test-utf8-text-io.py 全部通过
- blocker_taxonomy: execution_pending_or_failed
1. 新增 helper 与测试并执行 RED

## Integration
- acceptance_target: P0 机器数据边界与 manifest/issue.md
- testing_layer: integration
- target_environment: Windows PYTHONUTF8=0
- required_evidence: 修复前后对照日志
- blocker_taxonomy: execution_pending_or_failed
1. 迁移 P0 后复跑编码矩阵

## End-to-End
- acceptance_target: feedback 创建与 package parity
- testing_layer: end_to_end
- target_environment: Windows Git Bash + Gitee + 本机 package
- required_evidence: 真实命令输出
- blocker_taxonomy: execution_pending_or_failed
1. 真实 raw 创建
2. 真实 package activate

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 feedback 中文创建 GREEN（raw-20261130T153553Z / Gitee IKZ4XQ）；package seed-parity 在 GBK 下 GREEN；POSIX 车道以 WSL Ubuntu 22.04 LC_ALL=C 18/18 代表（macOS 未真机，文档化容忍）。完整 activate 受 packaging/bootstrap 域缺陷阻断（raw-20261130T153553Z），不影响本 issue 编码契约。
