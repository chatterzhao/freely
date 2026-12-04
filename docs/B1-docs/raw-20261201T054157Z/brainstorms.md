---
b1_id: B1-20261201T054157Z
phase_state: completed
source_raw: raw-20261201T054157Z
source_url: https://github.com/chatterzhao/freely/issues/4785
produced_candidate: C-20261201T054157Z-A
created_at: 2026-12-01
---

# B1_IBM: Windows 下 bin/test-all --ci 无法全绿，test-gate 证据不可得

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

**关键词族表（≥3 组，搜 docs/ bin/ .freely/）：**

| 关键词族 | 命中文件 | 说明 |
|---|---|---|
| `utf8-env` / `PYTHONUTF8` / `PYTHONIOENCODING` | `docs/system/workspace/scripts/runtime/utf8-env.sh`；`bin/freely`、`bin/freely-package`、`bin/gitee-issue`、`bin/issue-sync`、`bin/pretests-gate`、`bin/raw-issue-pull`；`docs/system/workspace/scripts/tests/run-utf8-regression.sh:5-6`（第二处手写 export） | UTF-8 入口约定已存在，但 `bin/test-all` 未 source，且测试侧存在第二份手写 owner |
| `test-all --ci` / `test-gate` / `TEST_EXIT_CODE` | `bin/test-all`；`bin/test-gate`；`docs/system/workspace/scripts/quality/test-evidence.py` | 机器证据链要求 rc=0，测试永不绿 → 证据不可得 |
| `text=True` / `subprocess.run(["bash"` / `WinError` | `docs/system/workspace/scripts/tests/test-*.py`（79 个文件用 `text=True`；15 个把 `str(path)` 直接交给 bash） | 测试编写时的 POSIX 假设 |
| `fcntl` / `flock` | `docs/system/workspace/scripts/runtime/freely_db_manager.py:15`；`docs/system/workspace/scripts/runtime/freely:1751,2727` | 产品级 POSIX-only 依赖，Windows 无该模块 |
| `machine-independent` / `--source-dir` | `docs/system/workspace/scripts/tests/test-ci-machine-independence.py`；raw-20261112T015715Z / #4307 | 既有同类缺陷的先例与判据 |

**怀疑多份文档：** 是。`bin/test-all` 的 UTF-8/跨平台语义散落在 runtime 入口约定（utf8-env.sh）、测试文件各自的 subprocess 调用、`test-gate` 的证据契约三处，没有单一 owner。

**三类分层表：**

| 分层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `bin/test-all`（运行 69 个 CI_CORE 用例）；`utf8-env.sh`（bin 入口统一 UTF-8）；`runtime/freely_db_manager.py`（SQLite 守护进程） | 现状 |
| 历史局部文档 | `test-ci-machine-independence.py` 注释中记录的 300s→1200s 预算调整；`bin/test-all` 中 per-test 诊断日志（raw-20261124T054201Z / #4670） | 仅背景 |
| 当前权威恢复点 | raw-20261112T015715Z / #4307（“机器差异不得让 test-all 永久红”）；raw-20261130T095609Z（UTF-8 入口约定，已合并 develop 3147c0f2a） | 当前真相 |

**矛盾清单：**

- `utf8-env.sh` 注释要求 “Source this before the first python3 invocation in bin/ entrypoints”，但 `bin/test-all` 与 15+ 个测试脚本自身/其子进程都不 source、不透传，导致 Windows 代码页（cp936）参与解码。
- `test-ci-machine-independence.py` 明确把“机器差异导致 test-all 永久红”定义为 bug（#4307），但 Windows 上同一套件 32 个用例因路径/编码/`fcntl` 失败——已被判过的缺陷类别在 Windows 维度复发。
- UTF-8 raw-20261130T095609Z 只覆盖产品入口（bin/*），未覆盖测试→bash 边界；两者不冲突，属覆盖缺口。
- `run-utf8-regression.sh:5-6` 手写 `export PYTHONUTF8/PYTHONIOENCODING` 与 `utf8-env.sh` 并存，违背“单一 owner”；本轮把两处都收敛到 `utf8-env.sh`。
- 早期 raw body 写“约 17 个失败”，真机全量为 37 ok / 32 failed；以 32 为基线（raw body 已修正）。
- 既有静态断言 `test-concurrency-singletons.py:71` 要求 `"fcntl.flock" in dbm`：fcntl 可移植改造必须保留 POSIX 分支的 `fcntl.flock` 文本锚点，不能整体移除。

**二元决策：继续（方向：建立 Windows 测试车道契约，而不是逐个打地鼠）。**

### 外部锚点（引用原文，至少两类）

- 设计/约定文档：`docs/system/workspace/scripts/runtime/utf8-env.sh`
  「Shared entry hardening: every child Python speaks UTF-8 regardless of the host code page (cp936 on Windows) or LC_ALL. Source this before the first python3 invocation in bin/ entrypoints.」
- 既有验收测试：`docs/system/workspace/scripts/tests/test-ci-machine-independence.py` 模块注释
  「Before the fix, a machine without cline makes `bin/test-all --ci` permanently red, which blocks `freely test-gate run` and therefore every issue closeout.」
- 门禁契约：`bin/test-gate` cmd_run 仅在 rc=0 时写 `status=completed`；`test-evidence.py` validate 要求 `TEST_STATUS=completed` + `TEST_EXIT_CODE=0`。
- 真机失败证据（本次）：test station `.freely/run/test-all-logs/` 32 个失败日志：
  - `/bin/bash: D:\code\...\pretests-retirement-gate: No such file or directory`（test-retirement-gate-equivalence）
  - `OSError: [WinError 193]`（test-install-state-cli）
  - `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x8c`（test-wt-close-dryrun-safety）
  - `WinError 183` / `WinError 32`（test-single-platform-materialize / test-issue-sync-batch-closeout）
  - `ModuleNotFoundError: No module named 'fcntl'`（test-runtime-unit → `t-db-01-schema-version.sh` 真导入产品模块）
  - `config unparseable: Invalid hex value`（test-example-runtime-parity 用未转义 Windows 路径替换 `PROJECT_ROOT = ""`）
- 同类实现：`bin/freely`、`bin/issue-sync` 等 6 个入口已 source `utf8-env.sh`，证明单一策略已被采用。

### 判定（五选一）

**设计不完整**：Windows 支持在产品入口层已声明并部分实现（UTF-8 raw、cygpath 规范化），但“测试→bash 子进程”边界没有契约：路径表示、解码、脚本执行方式各自为政；`freely_db_manager` 的 `fcntl` 是无条件 POSIX 依赖。不是单点 bug，而是缺一层跨平台测试支撑契约。

### 与既有断言的冲突

有，且必须显式处理：

- `test-concurrency-singletons.py:71` 断言 `"fcntl.flock" in dbm`（静态文本）。fcntl 可移植改造只能在“fcntl 不可用时”走向 msvcrt 分支，POSIX 分支必须保留 `fcntl.flock` 文本，断言不修改。
- `run-utf8-regression.sh` 的手写 UTF-8 export 将与 `utf8-env.sh` 并存 → 本轮改为 source 单一 owner，断言（行为）不变。
- 不放宽任何“必须失败/必须拒绝”类断言；目标是在不放宽 `test-gate` 证据要求、不跳过用例的前提下让 Windows 真实变绿。平台确实不支持的用例必须显式 SKIP + 原因，并列入本 raw 证据文档与 I-issue 的 SKIP 清单，而不是静默删除或从 CI_CORE 移除。

### 影响面

- `bin/test-all`（新增 UTF-8 入口）
- `docs/system/workspace/scripts/tests/*`（共享调用约定 + 约 20 个用例的调用点）
- `docs/system/workspace/scripts/runtime/freely_db_manager.py`、`runtime/freely`（跨平台锁）
- `test-gate` 证据链（无需修改，收益方）

## 0.1 全局适配反思（四问）

- **Q1 类别**：流程能力（测试车道的可移植性）+ 少量产品可移植性（fcntl 锁）。
- **Q2 职责边界**：UTF-8 的单一 owner 是 `utf8-env.sh`；测试→bash 调用的单一 owner 应是新增的测试支撑模块，而不是每个测试自己拼字符串。`test-gate` 仍拥有“证据是否有效”的最终判定，本 raw 不碰其判据。
- **Q3 结构性冲突**：按字面“让 Windows 每个用例都过”不会要求反设计；但“每个用例自带一套路径/解码逻辑”是反设计，会在下个测试再次复发。因此选共享契约（helper），并把已失败用例迁移过去。
- **Q4 门禁失配**：现有 `test-gate` 只测“rc=0 + sha256 + HEAD”，不测“是否因平台差异静默跳过”。本轮不修改门禁；用 pre-tests 显式覆盖“变绿”是否被伪造：`bin/test-all` SUMMARY 无 SKIP 字段，故以 `verified subset: 69 tests` + `known-broken=598`（=667−69，本机实测）不变来钉住名单，平台确实不支持的用例显式 SKIP 并在 I-issue 证据文档列出原因。

## Input

- raw-20261201T054157Z（GitHub #4785 / Gitee IKZ9QB，P1，kind: fix）
- 真机环境：Windows 10 19045 + Git Bash（MSYS）+ 原生 python3；develop HEAD 3147c0f2a；
  失败日志采自 test-pre-merge-20261201T042749Z-wt-close-msys-path（station HEAD 4657fe93a，
  其产品代码与 develop 的测试相关面一致；本条 LANE 的 fix/test 工位从 develop 3147c0f2a 创建）
- 证据：test station `.freely/run/test-all-logs/` 的 32 个失败日志（`bin/test-all --ci`，37 ok / 32 failed）

## Problem

Windows 上 `bin/test-all --ci` 无法通过，`freely test-gate run` 永远记录 failed，导致“合并前必须有机器证据”的链路在 Windows 只能人工豁免。32 个失败可归为五类：

1. **路径表示**：Python 把 `D:\...`（或经 bash 双引号/单引号后丢失反斜杠的 `D:codemy-...`）直接交给 MSYS bash 执行或字符串比较（约 15 个用例）。
2. **执行方式**：`subprocess.run([str(script), ...])` 直接 exec 无扩展名/bash 脚本 → WinError 193。
3. **解码**：父进程 `text=True` 按 UTF-8 解码子进程 cp936 输出 → UnicodeDecodeError，stdout 变 None。
4. **产品 POSIX 依赖**：`freely_db_manager.py` 顶部无条件 `import fcntl`，Windows 无法导入 → 影响真实 `freely` 守护路径与测试探针；同时 `test-concurrency-singletons.py:71` 以 `fcntl.flock` 文本为锚点，改造必须保留 POSIX 分支。
5. **测试自身平台缺陷**：WinError 183（rename 到已存在目标）、WinError 32（子进程未退净即删临时目录）、`bash -c` 拼接引号不平衡、TOML 中以未转义反斜杠写 `PROJECT_ROOT`、`str(relative_to())` 产生 `docs\...` 与白名单 `/` 不匹配。

## Brainstorm

### Option A：逐个修 32 个用例

- 优点：改动局部、每个 diff 可单独解释。
- 缺点：同一类错误在 15+ 处重复；新测试仍会复发；review 负担大；没有回答“为什么整个车道没有 Windows 契约”。

### Option B：只改 `bin/test-all` 注入 UTF-8 + PATH

- 优点：一处改动，可能消掉大部分解码类失败。
- 缺点：路径表示与执行方式（193/183/32/quoting）不受影响；测试内部若清洗 env 仍会复发；不能根治。

### Option C（选择）：建立“测试→bash 边界契约” + 产品锁可移植

1. `bin/test-all` 在首个 python3 之前 source `runtime/utf8-env.sh`（单一 owner，与其他 6 个入口一致），使所有测试及其子进程默认 UTF-8；`run-utf8-regression.sh` 的手写 export 同样改为 source，消除第二 owner。
2. 新增测试支撑模块（放在 `docs/system/workspace/scripts/tests/`，由测试以同目录 import 使用）：提供
   - `bash_path(p)`：把 Windows/相对路径规范化为 `/c/...`（cygpath -m 语义，纯 Python 实现，无外部依赖）；
   - `run_bash(script_or_args, ...)`：一律通过 `bash` 执行目标脚本，`encoding="utf-8", errors="replace"`（并用宽松解码兜底，避免宿主代码页导致的 None）；
   - 统一 `subprocess` 默认参数（不改变各用例断言）。
3. 把失败的调用点迁移到该契约（路径表示、执行方式、解码一次修对），并修测试自身缺陷（183 用 `os.replace`/删除目标、32 用 `ignore_cleanup_errors` 或等待、quotes 用 `shlex.quote`、TOML 写值用转义、`relative_to().as_posix()`）。
4. `freely_db_manager.py` 与 `runtime/freely` 的 `fcntl` 改为跨平台锁：POSIX 继续 `fcntl.flock`（保留文本锚点），Windows 用 `msvcrt.locking`；两者都不可用时 **fail-closed 抛错**，不静默降级为无锁。
5. 以 test station 的 `bin/test-all --ci` rc=0 作为唯一验收，且必须同时满足 `[test-all] verified subset: 69 tests`、`SUMMARY: 69 ok, 0 failed, known-broken=598` 与 CI_CORE 名单不变（防止靠删用例变绿）；残留失败逐个消除，平台确实不支持的用例显式 SKIP 并在证据文档列出原因。

### Option D：Windows 上把 test-all 标记为 not executed

- 拒绝：等于把平台失败翻译成通过，违反 test-gate 证据契约，也与 #4307 的判据直接冲突。

## Decision: Option C

- 理由：五类失败同源于“测试→bash 边界无契约”；Option C 一处定义、全量应用，能在不放松断言的前提下真实变绿，且防止新测试复发。产品级 `fcntl` 是最小必要的可移植修复，避免“测试绿了但 Windows 用户跑 daemon 崩”。
- 边界：不改 `test-gate` 判据；不放宽断言；不引入第二条路径策略（只用一种 `bash_path` 规范化）；POSIX 行为保持不变（cygpath 缺失时透传，fcntl 分支不变）；锁在两种后端都不可用时 fail-closed，不静默降级。

## Candidate

- candidate_id: C-20261201T054157Z-A
- status: promoted
- milestone: M-20261201T054157Z-A
- promoted_issue_id: I-20261201T054157Z-A
