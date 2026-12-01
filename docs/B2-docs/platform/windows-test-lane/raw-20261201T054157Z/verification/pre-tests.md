# Pre-Tests: Windows 测试车道路径/编码/执行契约与 fcntl 可移植
- issue_id: I-20261201T054157Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: Windows test-pre-merge station 上 `bin/test-all --ci` rc=0，且测试集合与结果未被删减/放宽：`verified subset: 69 tests`、`SUMMARY: 69 ok, 0 failed, known-broken=598`（本机实测基线，667 个 test- 文件中 598 个仍未 onboard）
- acceptance_target: raw-20261201T054157Z 验收 1；candidate C-20261201T054157Z-A acceptance_criteria 第 1 条
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T054157Z-windows-test-all-green
- required_evidence: 基线 RED（脱敏后的 32 failed 日志）+ station 完整 SUMMARY 日志 + CI_CORE 名单与 develop 基线逐一比对
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-001-test-all.log
- test_command: bash bin/test-all --ci
- expected_output: "`[test-all] verified subset: 69 tests` 且 `SUMMARY: 69 ok, 0 failed, known-broken=598`，rc=0"
- expected_RED_output: "`SUMMARY: 37 ok, 32 failed, known-broken=598`，rc=1（develop 3147c0f2a 基线）"
- actual_RED_output: "B1 evidence/test-all-ci-windows.log 记录 `Result: 37 ok, 32 failed (69 CI_CORE)` 与 32 条按用例指纹（该 log 无 SUMMARY 行；rc=1 为该次运行实测）；known-broken=598 由 667−69 计算；本目录 acceptance-RED-path-exec.log 为代表性 3 例定向复现"
- actual_output: "待 GREEN 填充：station 上 rc=0、SUMMARY: 69 ok, 0 failed, known-broken=598"
- evidence_file: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-001-test-all.log
- red-green-status: red
- status: in_progress
- red_how: 在 develop 基线 station 上原样跑 `bin/test-all --ci`，捕获 32 条失败指纹；不修改用例、不放宽断言、不删除文件。
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T1-T6
- case_design: 以“集合规模 + 三条计数 + rc”四元组锁定，拒绝靠删除/移出用例变绿的路径；对比 develop 与 fix 的 CI_CORE 数组逐项一致。

### acceptance-2
- id: AT-002
- requirement: 测试→bash 调用统一经共享支撑模块（drive→`/c/...` 规范化、一律 `bash <posix-path>` 执行、UTF-8 + errors=replace 解码），且已失败调用点完成迁移；模块自身不进入 CI_CORE 计数
- acceptance_target: raw 验收第 2/5 条；candidate acceptance_criteria 第 4 条
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: 模块 self-check 输出（正反例：`C:\a\b`→`/c/a/b`、`D:/a`→`/d/a`、相对路径原样、cp936 字节宽松解码不抛错）+ 迁移清单 grep 锚点（不再出现 `subprocess.run([str(path)])` 直执行 .sh）
- evidence_level: unit
- artifact_ref: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-002-support-contract.log
- test_command: python3 docs/system/workspace/scripts/tests/windows_test_support.py --self-check
- expected_output: "self-check ok（posix_path/bash_args/run/decode 各断言通过）"
- expected_RED_output: "ModuleNotFoundError: windows_test_support（模块尚不存在）"
- actual_RED_output: "ModuleNotFoundError: windows_test_support（B2 时模块尚未创建）"
- actual_output: "GREEN：`python3 docs/system/workspace/scripts/tests/windows_test_support.py --self-check` 输出 `self-check ok: posix_path/bash_args/decode/run`，RC=0；迁移锚点：CI_CORE 用例以 `wbs.bash()/wbs.posix_path()/wbs.run()` 执行 .sh，不再 `subprocess.run([str(path)])` 直执行脚本。helper 文件名无 test- 前缀，不进入 667/668 与 69 名单。"
- evidence_file: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-002-support-contract.log
- red-green-status: green
- status: pass
- red_how: B2 阶段模块不存在，same command 必然 ModuleNotFoundError；GREEN 阶段模块带 --self-check 被子进程直接验证。
- surface_kind: unit
- target_lane: fix
- promotion_gate: develop_merge
- task_refs: T2-T4
- case_design: helper 文件命名不带 `test-` 前缀（不进入 667 计数，保持 AT-001 的 69/598 钉住）；self-check 覆盖四条纯函数契约 + 一个真实 subprocess 往返。

### acceptance-3
- id: AT-003
- requirement: UTF-8 单一 owner：`bin/test-all` 与 `tests/run-utf8-regression.sh` 在首个 python3 前 source `runtime/utf8-env.sh`，后者删除手写 `export PYTHONUTF8/PYTHONIOENCODING`（不得出现第二份 export）
- acceptance_target: candidate acceptance_criteria 第 5 条
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: source 顺序断言（utf8-env 行号 < 首个 python3 行号）+ 全仓库 grep 无第二份 PYTHONUTF8 export（除 utf8-env.sh 自身）
- evidence_level: unit
- artifact_ref: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-003-utf8-owner.log
- test_command: bash docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/verify-utf8-owner.sh
- expected_output: "ok  bin/test-all sources utf8-env.sh before first python3; ok  run-utf8-regression.sh sources utf8-env.sh before first python3; ok  no second PYTHONUTF8 export"
- expected_RED_output: "FAIL  bin/test-all: no utf8-env.sh source; FAIL  run-utf8-regression.sh: hand-written export PYTHONUTF8"
- actual_RED_output: "FAIL bin/test-all: 0 处 utf8-env.sh；FAIL run-utf8-regression.sh:5-6 手写 export（人工核对，见 B1 §0 关键词扫描）"
- actual_output: "GREEN：`verify-utf8-owner.sh` rc=0 —— bin/test-all 与 run-utf8-regression.sh 均在首个 python3 前 source utf8-env.sh；全仓库无第二份 PYTHONUTF8/PYTHONIOENCODING export。合并 bootstrap 后首轮发现 run-bootstrap-regression.sh 与 run-windows-bootstrap-e2e.sh 新增手写 export（第二 owner），已改为 source utf8-env.sh 并复验 rc=0。"
- evidence_file: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-003-utf8-owner.log
- red-green-status: green
- status: pass
- red_how: develop 上 `grep -c utf8-env.sh bin/test-all` = 0，且 run-utf8-regression.sh 自带 export；复核命令可重复。
- surface_kind: unit
- target_lane: fix
- promotion_gate: develop_merge
- task_refs: T2
- case_design: 校验 owner 唯一性而非行为重复；若未来再有人手写 export，断言立即红。

### acceptance-4
- id: AT-004
- requirement: fcntl 可移植：`freely_db_manager.py` 在 Windows 可 import；POSIX 保留 `fcntl.flock` 文本锚点（test-concurrency-singletons.py:71 不变）；Windows 用 `msvcrt.locking`；两种后端都不可用时 fail-closed 抛错（不得静默无锁）
- acceptance_target: raw 验收第 4 条；candidate acceptance_criteria 第 6 条
- testing_layer: integration
- target_environment: fix worktree（Windows 实机）
- required_evidence: import 探针 rc=0 + 文本锚点 grep + 模拟“两后端皆无”时抛错（monkeypatch sys.modules）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-004-lock-portable.log
- test_command: bash docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/verify-portable-lock.sh
- expected_output: "ok  import freely_db_manager on Windows; ok  fcntl.flock anchor retained; ok  msvcrt.locking path selected on win32; ok  both-missing raises (fail-closed)"
- expected_RED_output: "Traceback ModuleNotFoundError: No module named 'fcntl'（t-db-01 / test-runtime-unit 基线）"
- actual_RED_output: "ModuleNotFoundError: No module named 'fcntl'（station 日志 test-runtime-unit.log；dbm:15 无条件 import）"
- actual_output: "GREEN：`verify-portable-lock.sh` rc=0 —— Windows 下 fcntl 缺失、msvcrt 存在；freely_db_manager.py 保留 fcntl.flock 文本锚点；双后端缺失时 RuntimeError(fail-closed)；runtime/freely 内嵌锁 2 处委托 freely_lock。"
- evidence_file: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-004-lock-portable.log
- red-green-status: green
- status: pass
- red_how: Windows 原生 python import 即失败；锚点断言在 develop 上为真，修复后必须仍为真。
- surface_kind: integration
- target_lane: fix
- promotion_gate: develop_merge
- task_refs: T5
- case_design: 三个维度同时锁：可导入、POSIX 文本锚点不退化、fail-closed 语义；显式模拟双缺失避免“Windows 上没测到分支”。

### acceptance-5
- id: AT-005
- requirement: test-gate 机器证据：`freely test-gate run --worktree <station> --command "bin/test-all --ci"` 写入 `.freely/run/test-gate.env`（TEST_STATUS=completed、TEST_EXIT_CODE=0），且证据 sha256 绑定 station HEAD；SKIP 清单（若存在）写入本 I-issue 证据文档
- acceptance_target: raw 验收第 3 条；candidate acceptance_criteria 第 2/3 条
- testing_layer: end-to-end
- target_environment: test-pre-merge station
- required_evidence: test-gate.env 全文（脱敏）+ `.freely/run/test-gate.sha256` 与 HEAD 对照 + SKIP.md（无 SKIP 时写 “none”）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-005-test-gate.log
- test_command: python3 docs/system/workspace/scripts/quality/test-evidence.py validate --dir <station/.freely/run>
- expected_output: "test-gate evidence valid: completed, exit 0, sha256 matches HEAD"
- expected_RED_output: "未执行：修复前 station 无 test-gate 记录（test-all rc=1 无法产生完成证据）"
- actual_RED_output: "无 test-gate.env（基线 rc=1，test-gate 按设计 refused）"
- actual_output: "待 GREEN 填充"
- evidence_file: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-005-test-gate.log
- red-green-status: red
- status: in_progress
- red_how: 修复前 `bin/test-all --ci` rc=1，test-gate 拒绝写 completed，属预期 RED。
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T7
- case_design: 读回产物而非信任回显；sha256/HEAD 双绑定防止拿旧证据过门。

### acceptance-6
- id: AT-006
- requirement: POSIX 无回退：同一套件在 WSL Ubuntu 22.04（u-2204-m-1）上 rc=0，且 CI_CORE 名单一致
- acceptance_target: candidate acceptance_criteria 第 7 条
- testing_layer: real-environment
- target_environment: WSL2 u-2204-m-1（/mnt/d 挂载）
- required_evidence: WSL 内 `bin/test-all --ci` SUMMARY 日志（69 ok / 0 failed）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-006-posix-rerun.log
- test_command: wsl.exe -d u-2204-m-1 -- bash -lc 'cd /mnt/d/code/my-freely/freely-worktrees/fix-raw-20261201T054157Z-windows-test-all-green && bin/test-all --ci'
- expected_output: "SUMMARY: 69 ok, 0 failed, known-broken=598，rc=0"
- expected_RED_output: "在 develop 基线上预期部分用例因其它原因失败（非本 issue 判据）；仅作为 GREEN 阶段 POSIX 对照"
- actual_RED_output: "未采集（RED 判据只需 Windows 32 failed）"
- actual_output: "待 GREEN 填充"
- evidence_file: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/verification/test-evidence/acceptance-AT-006-posix-rerun.log
- red-green-status: pending
- status: pending
- red_how: 不适用；GREEN 阶段执行以证明跨平台锁与 helper 未破坏 POSIX。
- surface_kind: real_environment
- target_lane: premerge
- promotion_gate: develop_merge
- task_refs: T8
- case_design: 同仓库、同名单、同 SUMMARY 结构；若 WSL 超时（>1200s）按 open_questions 记录并在证据中说明分段执行。

## Unit
- acceptance_target: AT-002 / AT-003 / AT-004 的纯函数与静态契约
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: 每条断言打印 ok/FAIL，脚本 rc 与断言一致
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
  1. 新建 `docs/system/workspace/scripts/tests/windows_test_support.py`（不带 test- 前缀），实现 `posix_path` / `bash_args` / `run` / `decode`，`--self-check` 覆盖正反例。
  2. `bin/test-all` 与 `tests/run-utf8-regression.sh` source `runtime/utf8-env.sh`，删除后者手写 export。
  3. 用 grep 锚点断言 `fcntl.flock` 文本仍在 `freely_db_manager.py`，且 `msvcrt.locking` 分支存在。
  4. 模拟 `sys.modules['fcntl']=None` 且 `msvcrt` 不可用，断言锁实现抛错而非静默。

## Integration
- acceptance_target: 迁移后的失败用例逐个转绿，且 CI_CORE 其余用例不回归
- testing_layer: integration
- target_environment: test-pre-merge-20261201T054157Z-windows-test-all-green
- required_evidence: `bin/test-all --ci` 完整日志；逐用例 FAIL→ok 对照（32 条）
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
  1. 在 station 上跑 AT-001，按失败类（路径/193/解码/183/32/quoting/TOML/as_posix/fcntl）逐类收敛。
  2. 每类收敛后重跑，记录 remaining failing 列表，直到 0。
  3. 对照 develop 的 CI_CORE 名单与实际执行名单 diff 为空。

## End-to-End
- acceptance_target: guarded 生命周期不被本改动破坏
- testing_layer: end-to-end
- target_environment: test station → develop merge chain
- required_evidence: test-gate completed + pr-merge-guarded dry-run rc=0 + 合并后重刷 test-gate
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
  1. station merge fix 提交后 `freely test-gate run` 通过（AT-005）。
  2. `freely pr-create-guarded` / `pr-review-guarded` / `pr-merge-guarded --dry-run` 通过；合并 develop 后重跑 test-gate。
  3. `freely wt-close` 收口，两个平台 issue 状态一致。

## Real-Environment
- real_environment_status: pending
- real_environment_reason: AT-006 需在 WSL u-2204-m-1 复跑同一套件；GREEN 阶段执行并留档。WSL 不可用时必须在证据中说明并改用 Linux CI 容器等已授权通道，不得省略。
