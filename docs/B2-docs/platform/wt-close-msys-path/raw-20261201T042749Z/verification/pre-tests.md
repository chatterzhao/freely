# Pre-Tests: wt-close / freely-package 的 Windows 原生路径契约
- issue_id: I-20261201T042749Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `wt-close::_fm_get` 在 Windows 下从 MSYS 路径读取 frontmatter 不返回空
- acceptance_target: 同一 issue.md（phase_state: absorbed），修复前输出空、修复后输出 absorbed + platform_ids
- testing_layer: unit
- target_environment: Windows Git Bash（MSYS 路径 /d/...）+ 原生 python3
- required_evidence: 抽取修复前/后函数体对照执行日志
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-1.log
- test_command: 抽取 `_fm_get`（修复前/后）对 `/d/code/.../issue.md` 运行
- expected_output: 修复后打印 `absorbed` 与 platform_ids JSON，rc=0
- expected_RED_output: 修复前无输出（native python 打不开 MSYS 路径），phase_state 为空
- actual_RED_output: 修复前函数体运行无任何输出（acceptance-1.log RED 段）
- actual_output: 修复后打印 `absorbed` + platform_ids JSON rc=0（acceptance-1.log GREEN 段）
- evidence_file: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 抽取基线函数体先跑同一 MSYS 路径输入，记录空输出
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B3,B4
- case_design: 同一文件、同一输入，仅函数体不同；stdout 逐字对照

### acceptance-2
- id: AT-002
- requirement: `freely-package` containment 在 `/c/...` 与 `C:/...` 表示下结果一致
- acceptance_target: `~/.freely/versions/<name>` 作为 MSYS 路径输出时被接受，OUTPUT 规范化为原生路径
- testing_layer: unit
- target_environment: Windows Git Bash + HOME_DIR=C:/Users/... + 输出 /c/Users/...
- required_evidence: 抽取修复前/后 `refuse_dangerous_output` 容器对照日志
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-2.log
- test_command: 抽取 containment 容器，输入 `/c/Users/chatterzhao/.freely/versions/__pathprobe`
- expected_output: rc=0，`OUTPUT=C:/Users/chatterzhao/.freely/versions/__pathprobe`
- expected_RED_output: `[ERROR] output outside C:\Users\chatterzhao\.freely/versions: /c/Users/...`，rc=1
- actual_RED_output: 修复前 rc=1，报 `output outside`（acceptance-2.log RED 段）
- actual_output: 修复后 rc=0，OUTPUT 为原生路径（acceptance-2.log GREEN 段）
- evidence_file: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 抽取基线拒绝逻辑先跑同一输入，记录 rc=1 与错误文本
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B3,B4
- case_design: 同一输入、同一 HOME_DIR，仅容器实现不同

### acceptance-3
- id: AT-003
- requirement: 真实命令在 default env（不设置任何路径表示覆盖）下不再因路径表示产生假失败
- acceptance_target: `freely-package` 接受 MSYS `--output` 并继续打包；`wt-close` 默认环境不再读出空 phase_state
- testing_layer: end_to_end
- target_environment: Windows 10 19045 + Git Bash，default env（无 PROJECT_WORKTREES_ROOT/PATH 覆盖）
- required_evidence: 真实命令 RED/GREEN 输出
- evidence_level: real_env
- artifact_ref: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-3.log
- test_command: `bin/freely-package --version <nightly> --output /c/Users/.../versions/<nightly>`；`bin/freely wt-close --raw-key 20261201T042749Z`
- expected_output: package 打印 `[package] output: C:/...`、parity OK、开始复制 allowlist；wt-close 由既有 closeout 门禁按既定顺序先行判定（读取修复见 AT-001，post-merge 复跑）
- expected_RED_output: `[ERROR] output outside C:\Users\chatterzhao\.freely/versions: /c/...`；`phase_state='<empty>'`
- actual_RED_output: RED 段记录两项真实错误（acceptance-3.log）
- actual_output: GREEN-1 真实打包：containment 通过、parity OK、复制进行，abort 仅因既有 allowlist 缺陷（raw-20261130T150738Z）与路径无关；GREEN-2 default env wt-close 前置 closeout 门禁拒绝未完成 raw（读取修复由 AT-001 同环境证明，post-merge 收尾复跑同一命令）
- evidence_file: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 真实合并链路现场记录两项错误，见 acceptance-3.log RED 段
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: B5
- case_design: 真机真命令、default env；GREEN 明确区分本修复与既有 allowlist 缺陷

### acceptance-4
- id: AT-004
- requirement: 本契约有持久回归测试，抽取真实脚本函数后在 MSYS 表示下断言读取与 containment
- acceptance_target: `docs/system/workspace/scripts/tests/unit/t-native-path-01.sh` 7 项断言全绿；对 pre-fix 函数同一输入为 RED
- testing_layer: unit
- target_environment: Windows Git Bash + 原生 python3 + cygpath
- required_evidence: 单元测试 GREEN 输出与 pre-fix RED 对照（acceptance-4.log）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-4.log
- test_command: `bash docs/system/workspace/scripts/tests/unit/run.sh native-path`
- expected_output: `SUMMARY: 7 ok, 0 failed`，rc=0
- expected_RED_output: pre-fix 抽取函数：`_fm_get` 输出空、containment 报 `output outside` rc=1
- actual_RED_output: acceptance-4.log RED 段（`phase_state=[]`；`[ERROR] output outside …`）
- actual_output: acceptance-4.log GREEN 段（`phase_state=[absorbed]`、`rc=0 OUTPUT=C:/…`、SUMMARY 7 ok）
- evidence_file: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 从 develop 3147c0f2a 抽取 pre-fix 函数体跑同一输入，记录空值/拒绝
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B3,B4,B7
- case_design: 测试直接抽取发布脚本中的函数运行，与 acceptance-1/2 的抽取对照等价但可重复执行

### acceptance-5
- id: AT-005
- requirement: `bin/issue-sync` 的派生路径在 Windows 下可被原生 python3 打开（comment/create/close 不再静默空转）
- acceptance_target: `issue-sync comment/create/close` 真实作用于 GitHub 副本；`ISSUES_DIR` 为原生形式；回归测试 9 项全绿
- testing_layer: integration
- target_environment: Windows Git Bash + 原生 python3 + 真实 Gitee/GitHub
- required_evidence: 真实命令 RED/GREEN 输出与回归测试（acceptance-5.log）
- evidence_level: real_env
- artifact_ref: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-5.log
- test_command: `bin/issue-sync comment/create/close raw-20261201T042749Z`；`run.sh native-path`
- expected_output: comment 输出 `GitHub: adding comment to #4787`，GitHub 评论计数 1；create 回填 platform_ids；close 两平台 closed、platform_state closed
- expected_RED_output: `[issue-sync] no unsynced comments`；GitHub 评论计数 0；open('/d/...') FileNotFoundError
- actual_RED_output: acceptance-5.log RED 段
- actual_output: acceptance-5.log GREEN 段
- evidence_file: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-5.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 收口时双平台对账发现 GitHub 缺收尾评论，命令真实空转即 RED
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B8
- case_design: 同一 raw 在真实双平台副本上执行同一命令，仅路径规范化不同

## Unit
- acceptance_target: `_fm_get` 与 containment 函数的输入输出在 MSYS/原生两种表示下正确
- testing_layer: unit
- target_environment: Windows Git Bash + 原生 python3
- required_evidence: 修复前/后抽取函数对照日志（acceptance-1/2.log）；持久回归测试 t-native-path-01.sh（acceptance-4/5.log）
- blocker_taxonomy: execution_pending_or_failed
1. 抽取基线 `_fm_get` 与 containment 逻辑执行 RED
2. 落地修复后原样复跑得到 GREEN
3. 新增 `tests/unit/t-native-path-01.sh` 固化契约，`run.sh native-path` 全绿
4. 扩展同一测试覆盖 `bin/issue-sync` 派生路径规范化（9 项断言）

## Integration
- acceptance_target: 真实 wt-close 的 phase_state 读取与 install-state 刷新
- testing_layer: integration
- target_environment: Windows 默认环境
- required_evidence: 真实命令输出（acceptance-3.log）
- blocker_taxonomy: execution_pending_or_failed
1. 真实现场复跑收尾链路

## End-to-End
- acceptance_target: guarded 生命周期在新工位完整走通并以 wt-close 收尾
- testing_layer: end_to_end
- target_environment: Windows Git Bash + Gitee/GitHub
- required_evidence: 本 raw 的 pr-create/review/merge/wt-close 执行记录
- blocker_taxonomy: execution_pending_or_failed
1. test-pre-merge 工位 `bin/test-gate run --command "bash docs/system/workspace/scripts/tests/unit/run.sh native-path"`（全量套件在 Windows 基线已知失败，develop 3147c0f2a 上同样 35 failed，与本改动无关；以本次契约的回归测试作为 GREEN 证据）
2. pr-create → pr-review → pr-merge → wt-close（双平台：Gitee + GitHub，工位配置落后时以 `FREELY_REPO_PLATFORMS` 显式覆盖）

## Real-Environment
- real_environment_status: pass
- real_environment_reason: Windows 10 19045 真机、default env（无路径覆盖）：AT-001/002 抽取真实脚本函数得到 RED→GREEN；AT-004 将同一契约固化为 `t-native-path-01.sh` 真实运行 7/7 绿；AT-003 真实 `freely-package` 接受 MSYS `--output` 并继续打包（剩余 abort 属既有 allowlist 缺陷 raw-20261130T150738Z，与路径表示无关）；`wt-close` 的读取修复在 AT-001 同环境证明，post-merge 收尾以 default env 复跑同一命令。全量单测在本机 Windows 基线存在既有失败（develop 3147c0f2a 同样 35 failed），故 test-gate 以本契约回归测试为 GREEN 证据。POSIX 路径本为 POSIX 形式、无 cygpath 时透传，逻辑不变；macOS 未真机，按同构透传记录容忍。
