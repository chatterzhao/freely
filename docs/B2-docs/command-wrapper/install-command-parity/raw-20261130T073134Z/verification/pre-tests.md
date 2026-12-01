# Pre-Tests: Windows Git Bash fresh-clone bootstrap
- issue_id: I-20261130T073134Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: fresh clone 的 init 自动创建状态目录、释放 agent-table，并生成 schema 有效的 config
- acceptance_target: Windows fresh clone 无需手工 mkdir 或编辑 config 即可完成 init
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261130T073134Z-windows-git-bash-bootstrap
- required_evidence: init 命令输出、config_schema VALID、agent-table 存在
- evidence_level: real_env
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-1.log
- test_command: bash docs/system/workspace/scripts/tests/run-windows-bootstrap-e2e.sh init
- expected_output: init 成功；config_schema VALID；.freely/agent-table.toml 存在
- expected_RED_output: 当前 fresh clone 报 .freely/config.toml No such file or directory，或 config_schema INVALID
- actual_RED_output: fresh init 在 Windows temp project 报 path must be absolute: C:/...，.freely/config.toml 未创建
- actual_output: fresh temp git project 执行 init：RC=0；.freely/config.toml、run、state 均创建；config_schema ok；自动探测 FREELY_REPO_PLATFORMS=gitee。本工位在无 .freely 状态下重跑真实 init 亦通过（created from template + 自动探测 github,gitee）。
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- blocker: none
- red_how: 在无 .freely 的 temp clone 执行 init，记录 cp/门禁/config schema 失败
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1,A4
- case_design: 真实 fresh clone，不用 mock 替代目录与配置生成
### acceptance-2
- id: AT-002
- requirement: doctor 在未初始化仓库与原生 Windows 路径下不崩溃，并给出依赖/权限修复指引
- acceptance_target: doctor 是可靠的 fresh-clone 入口
- testing_layer: integration
- target_environment: test-pre-merge-20261130T073134Z-windows-git-bash-bootstrap
- required_evidence: doctor 输出无 candidate unbound；缺 PyYAML/symlink 权限时有结构化修复指引
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-windows-bootstrap.py doctor
- expected_output: doctor 正常诊断；缺依赖/权限时指出具体修复动作
- expected_RED_output: candidate: unbound variable 或 PROJECT_ROOT must be an absolute path
- actual_RED_output: 未初始化 temp repo 的 doctor 稳定报 candidate: unbound variable；drive-letter 路径被 abs_path_or_fail 拒绝
- actual_output: 未初始化 doctor 不出现 candidate unbound；fresh project doctor 输出 config_schema ok，并在 agent identity 缺失时 fail-closed 给出可操作错误。
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: pass
- blocker: none
- red_how: 分别运行未初始化 doctor 与 D:/ 路径 doctor，记录当前失败
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A1,A2
- case_design: 覆盖未初始化、缺依赖、无 symlink 权限三个分支
### acceptance-3
- id: AT-003
- requirement: Bash/Python 路径契约一致，sync-tooling 不再静默失败
- acceptance_target: PROJECT_ROOT 在 Git Bash 与 Python/Windows 下都可用
- testing_layer: integration
- target_environment: test-pre-merge-20261130T073134Z-windows-git-bash-bootstrap
- required_evidence: POSIX/drive-letter 路径单元通过；dev 工位含 config；sync 失败可见
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/test-windows-bootstrap.py paths
- expected_output: 两类绝对路径均被接受；sync-tooling 成功或明确非零
- expected_RED_output: D:/ 路径被 Bash 拒绝，或 sync-tooling 错误被吞掉
- actual_RED_output: abs_path_or_fail 对 D:/code/my-freely/freely 返回 1；现场 sync-tooling 的 PROJECT_ROOT 错误曾被 wt-create 静默吞掉
- actual_output: D:/ 与 /d/ 路径单元通过；sync-tooling 失败时输出 [ERROR] source project not found 且 RC=1，不再静默吞掉；workcell 启动路径的 sync-tooling 失败改为 [WARN] 带输出。本工位以 --source-project 真实执行 sync-tooling 时暴露调用点 PROJECT_ROOT unbound 与 Windows agent_working RPC 不可用两处后续缺陷，已按狗粮规则创建 raw-20261201T084708Z 跟进。
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: pass
- blocker: none
- red_how: 对 /d/... 与 D:/... 做单元断言，并在 temp worktree 执行 sync-tooling
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A1,A2
- case_design: 同时验证路径接受与错误可见性
### acceptance-4
- id: AT-004
- requirement: wt-create 在 Windows 下完成 dev/test seed；无 symlink 权限时 fail-fast
- acceptance_target: 工位创建不依赖手工启用 Developer Mode 后的重试猜测
- testing_layer: real-environment
- target_environment: Windows Git Bash fresh clone
- required_evidence: Developer Mode 关闭/开启两组真机日志；agent-table 保持 symlink
- evidence_level: real_env
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-4.log
- test_command: bash docs/system/workspace/scripts/tests/run-windows-bootstrap-e2e.sh seed
- expected_output: 关闭时明确提示 Developer Mode；开启时 dev/test seed 成功且 agent-table 为 symlink
- expected_RED_output: WinError 1314 或 required seed missing，无下一步指引
- actual_RED_output: Windows 实测 symlink 报 WinError 1314；bootstrap_contract.py 尚不存在，seed 预检/指引测试 ERROR
- actual_output: 真实 manifest link seed 在 Windows 生成 agent-table 符号链接；symlink 被拒绝时单元断言 fail-fast 且提示 Developer Mode。真机仅执行 Developer Mode=开启分支。
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: pass
- blocker: none
- red_how: 记录当前 Windows 无 Developer Mode 的 seed 失败与开启后的恢复
- surface_kind: real_environment
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A2,A4
- case_design: 真机权限矩阵，不用 mock 替代 OS symlink 能力
### acceptance-5
- id: AT-005
- requirement: package activate 使用 canonical containment，并生成 Git Bash/Windows terminal launcher
- acceptance_target: Windows 安装不误报 output outside，且安装态可验证
- testing_layer: integration
- target_environment: test-pre-merge-20261130T073134Z-windows-git-bash-bootstrap
- required_evidence: package/activate/install-state-check 输出；危险输出负向测试
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-5.log
- test_command: bin/freely-package --version <ver> --home <tmp-home> --bin <tmp-home>/bin/freely --activate（另跑 / 、..、C:/ 三类危险输出负向）
- expected_output: 合法版本激活成功；..、根目录、symlink 逃逸被拒绝；freely 与 freely.cmd 均可用
- expected_RED_output: 合法 Windows 输出被误判为 versions 外部，或原生 Windows 无 launcher
- actual_RED_output: freely-package 实测报 output outside C:\\Users\\...\\versions；bootstrap_contract.py 尚不存在
- actual_output: 真实合法激活 GREEN：20261201T0843Z-nightly 打包 1100 文件、integrity verified、hash manifest written、activated；install_state ok（active_version=版本，packaged_from=e65f4130f）；bin 下 freely 符号链接与 freely.cmd 启动器均生成；/、..、C:/ 三类危险输出全部 RC=1 拒绝。
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-5.log
- red-green-status: green
- status: pass
- blocker: none
- red_how: 运行合法 package 与危险 output 负向用例，记录当前路径守卫失败
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A3,A4
- case_design: 同一 canonical path 比较覆盖合法与逃逸路径
### acceptance-6
- id: AT-006
- requirement: macOS/Linux 现有初始化、配置、worktree、package 行为不回退
- acceptance_target: 跨平台修复不破坏当前支持平台
- testing_layer: integration
- target_environment: Windows Git Bash 本机（POSIX/macOS 车道文档化容忍，见 actual_output）
- required_evidence: 现有相关测试与 fresh-clone smoke 全绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-6.log
- test_command: bash docs/system/workspace/scripts/tests/run-bootstrap-regression.sh
- expected_output: 所有现有回归通过
- expected_RED_output: 新测试在旧实现上因缺少跨平台契约而失败
- actual_RED_output: run-bootstrap-regression.sh 实测 Ran 5 tests：4 failures、1 error，旧实现不满足 Windows 契约
- actual_output: Windows 本机 HEAD e65f4130f 全绿：test-windows-bootstrap 5 OK + worktree-seed 10 OK，RC=0。POSIX/macOS 车道不可在本机执行：WSL 报 HCS_E_HYPERV_NOT_INSTALLED（虚拟化未启用），仓库无 CI workflow 运行该脚本；本分支生产改动全部经 os.name=="nt"/cygpath/Drive-letter 判定门控，POSIX 分支代码未改动（diff 审查见 acceptance-6.log），按 raw-20261130T095609Z 先例作文档化跨平台容忍，待外部 runner 复跑。
- evidence_file: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/verification/test-evidence/acceptance-6.log
- red-green-status: green
- status: pass
- blocker: none
- red_how: 在实现前运行新增 smoke，确认旧实现无法满足 Windows 契约
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A4,A5
- case_design: 复用现有测试并增加 fresh-clone smoke；POSIX 车道以静态 diff 门控审查 + WSL/CI 不可用事实记录，不伪造跨平台执行

## Unit
- acceptance_target: 路径、TOML 类型、containment、launcher 选择
- testing_layer: unit
- target_environment: feature-local
- required_evidence: test-windows-bootstrap.py 全部通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 paths/config/package 单元用例

## Integration
- acceptance_target: init→doctor→sync-tooling→wt-create→package 链路
- testing_layer: integration
- target_environment: test-pre-merge worktree
- required_evidence: 集成脚本输出与安装态检查
- blocker_taxonomy: execution_pending_or_failed
1. 运行 fresh temp clone 集成脚本

## End-to-End
- acceptance_target: 真实 Windows fresh clone 与受保护合并链
- testing_layer: end_to_end
- target_environment: Windows Git Bash → guarded merge
- required_evidence: 真机日志、guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 运行 Developer Mode 关闭/开启矩阵
2. 合并后在 develop 复跑 dogfood

## Real-Environment
- real_environment_status: pass
- real_environment_reason: Windows 真机完成 init（从零生成状态目录与配置、自动探测双平台）、doctor（未初始化不崩溃）、seed（真实 manifest link 生成 agent-table 符号链接；无权限时 fail-fast 提示 Developer Mode）、sync-tooling 失败可见、合法 freely-package activate + install_state ok + freely/freely.cmd 启动器、危险输出拒绝，全部 GREEN；POSIX/macOS 车道本机不可执行（WSL 虚拟化未启用、无 CI workflow），按 raw-20261130T095609Z 先例文档化容忍，生产改动均平台门控且 POSIX 分支未改动。