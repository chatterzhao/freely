# PRD: Windows 测试车道契约（I-20261201T054157Z-A）

## Goal

在 Windows 10 + Git Bash（MSYS）+ 原生 python3 上，让 `bin/test-all --ci` 真实全绿，
使 `freely test-gate run` 能记录 `TEST_STATUS=completed / TEST_EXIT_CODE=0` 的机器证据；
同时修复同一套件暴露的产品级 POSIX 依赖（`fcntl`），不降低任何断言强度。

非目标：不修改 `test-gate` 判据；不删除用例；不改 Windows 不相关产品的行为。

## 设计

### D1. UTF-8 入口统一（单一 owner）

`bin/test-all` 在首个 `python3` 调用前 source
`docs/system/workspace/scripts/runtime/utf8-env.sh`（与 `bin/freely`、`bin/issue-sync` 等 6 个入口一致）。
所有测试及其子进程默认 `PYTHONUTF8=1`、`PYTHONIOENCODING=utf-8`。

### D2. 测试→bash 支撑模块（新，唯一实现）

新增 `docs/system/workspace/scripts/tests/windows_test_support.py`（纯标准库，~60 行；不带 `test-` 前缀，不进入 test-all 的 667 计数，保持 69/598 基线）：

- `posix_path(path)`：把 `D:\a\b` / `D:/a/b` 规范化为 `/d/a/b`；已是 POSIX 表示时透传；
- `bash_args(script, *args)`：返回 `["bash", posix_path(script), *args]`，脚本一律交给 bash 解释；
- `run(cmd, **kw)`：`subprocess.run` 包装，固定 `encoding="utf-8", errors="replace"`，
  并保证子环境带 `PYTHONUTF8/PYTHONIOENCODING`（不清洗调用方显式传入的 env）；
- `decode(data)`：bytes 宽松解码（utf-8 → gbk 兜底）。

约束：测试可直接 `sys.path` 同目录导入（tests 目录本身就是模块目录）；不改变任何断言内容，
只改变“如何把路径/字节交给 bash”。

### D3. 迁移失败用例到 D2

按失败类别迁移，不重写断言：

| 类别 | 代表用例 | 改法 |
|---|---|---|
| 路径表示 | test-retirement-gate-equivalence, test-projection-consistency, test-runtime-split, test-obs-ops-backlog, test-batch-scope-filter, test-bin-projection, test-close-orphans-*, test-actionable-comment-error, test-fullwidth-variable-boundary, test-command-lifecycle-raw-metadata, test-comment-root-variable | `str(path)` → `posix_path(path)`；`["bash", str(x)]` → `bash_args(x)` |
| 执行方式 | test-install-state-cli | 直接 exec 脚本 → `bash_args(script)` |
| 解码 | test-wt-close-dryrun-safety, test-close-orphans-* | `text=True` → `run(...)` 的 utf-8 + replace；stdout 永不为 None |
| 测试自身缺陷 | test-single-platform-materialize（183）、test-issue-sync-batch-closeout / test-wt-close-children（32）、test-merge-followthrough-evidence（quoting）、test-example-runtime-parity（TOML 转义）、test-guidance-text-single-source（`as_posix`） | 用 `os.replace`/删除目标、临时目录 `ignore_cleanup_errors=True` 或先 join 子进程、`shlex.quote`、写 TOML 前转义反斜杠、`relative_to(...).as_posix()` |
| 嵌套运行 | test-ci-machine-independence | `["bash", str(TEST_ALL)]` → `bash_args(TEST_ALL)`；总时长按实际测量决定是否调整预算（只调整预算，不改断言） |

### D4. 产品锁可移植

- `docs/system/workspace/scripts/runtime/freely_db_manager.py`：顶层 `import fcntl` 改为
  `try: import fcntl except ImportError: fcntl = None`，并新增
  `_lock_exclusive(handle)` / `_unlock(handle)`：POSIX 用 `fcntl.flock`，Windows 用
  `msvcrt.locking(fd, LK_NBLCK, 1)`（失败重试短退避），两者都不可用时 **fail-closed 抛错**，
  不得静默降级为无锁（与 candidates.md 验收一致）。
- `docs/system/workspace/scripts/runtime/freely` 内嵌 Python 的 lifecycle trace 锁：同样按
  `fcntl` → `msvcrt` → fail-closed 抛错处理；POSIX 分支字节不变。

### D5. 证据与验收

- RED：迁移前在 Windows 上运行 `bin/test-all --ci`，保存 32 failed 的按用例指纹（已有
  `docs/B1-docs/raw-20261201T054157Z/evidence/test-all-ci-windows.log`），并新增一次
  目标子集 RED 运行（代表性用例逐一失败）作为本 I-issue 的 RED 证据。
- GREEN：fix 工位完成 → merge 到 test-pre-merge 工位 → `bin/test-all --ci` rc=0 →
  `freely test-gate run --worktree <station> --command "bin/test-all --ci"` 记录完成状态。
- POSIX 回归：Linux（WSL/CI）同套件 rc=0；无 WSL 时以 CI 结果替代并记录。

## Dev-Loop Handoff

1. 先实现 D1 + D2，跑一次全量观察失败数下降（预期解码类先消失）。
2. 按 D3 表逐类迁移，目标子集用 `python3 <test>` 直接跑，收敛后再全量。
3. D4 单独提交，附 Windows 导入探针与 POSIX 静态断言。
4. 每个逻辑块一个 commit；不混无关改动。
