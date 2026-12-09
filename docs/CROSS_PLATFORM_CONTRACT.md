# Cross-Platform Contract — 单一真源

> 本文件是 freely 跨平台兼容的**唯一事实源**。所有实现、门禁、AI 引导必须引用本文件，
> 不得在别处重复编写规则正文。机器可读规则见
> `docs/system/workspace/scripts/quality/cross-platform-gate.py` 的 `RULE_HELP` / `CHECKS`。
> 来源：raw-20261202T095732Z（规则落地）、raw-20261207T100345Z（接线 + 修规则 + 单一真源）。

## 为什么需要单一真源

跨平台问题（裸 bash、编码乱码、路径盘符、临时文件）曾多次建 raw 修复，但下次实现仍会重犯——
因为约束既没进入 AI 每次必读的上下文，也没接进 fail-closed 门禁，只存在于已归档 raw 和没人调用的脚本里。
本文件把约束放到 AI 必读入口（AGENTS.md / workflow skill 强制引用），门禁脚本从此文件派生的规则表执行。

## 规则清单（机器可读 = gate 的 RULE_HELP）

| 规则 | 约束 | 违规写法 | 合规写法 |
|---|---|---|---|
| CP-001 | shell 临时文件用 literal `/tmp` 模板 | `mktemp -t x` / `mktemp "${TMPDIR:-/tmp}/x"` | `mktemp /tmp/x.XXXXXX` |
| CP-002 | PYTHONPATH 拼接按 OS 分支 | `PYTHONPATH="a:$PYTHONPATH"`（无 OS 判断） | Windows `;` / POSIX `:` 分支 |
| CP-003 | `import fcntl` 有 ImportError 回退 | 裸 `import fcntl` | `try/except ImportError` + `msvcrt` 且 fail-closed |
| CP-004 | MSYS pid 用 `ps -p`/`process_alive` | 裸 `os.kill(pid, 0)` | `ps -p` / `process_alive` |
| CP-005 | bash 必须可移植解析 | `subprocess.run(["bash", "x.sh"])`（Windows 命中 `System32/WindowsApps\bash.exe` WSL 启动器） | `wbs.bash()` + `wbs.posix_path()`（`windows_test_support.py`） |
| CP-006 | subprocess 输出解码指定 `errors=` | `.decode("gbk")`（无 errors，GBK 崩溃） | `.decode(..., errors="replace")` |
| CP-007 | 文本 I/O 锁定 `encoding="utf-8"` | `open(p).read()`（Windows 默认 GBK） | `open(p, encoding="utf-8")` |

注：`bash -c` / `bash -n` 是把 bash 当命令解释器（非执行 `.sh` 文件），不在 CP-005 范围；
CP-007 为契约规则，已交付断言与规则定义，待存量 `.py` 违规清零后纳入自动扫描（不放宽任何既有规则）。

## 约定分层

1. **OS 分支**：任何依赖平台差异的逻辑（路径分隔符、进程信号、临时目录）必须显式分支，
   禁止假设单一 OS。判据：CP-002/CP-003/CP-004。
2. **bash / 终端解析**：所有 shell 执行经 `wbs.bash()`（Windows 测试支持）；裸 `bash` 视为违规。
   判据：CP-005。
3. **路径转换**：Windows 与 MSYS 路径边界用 `wbs.posix_path()` 转换，禁止硬编码盘符路径。
4. **UTF-8**：文本 I/O 统一 `encoding="utf-8"`，解码失败 `errors="replace"`；
   仓库通过 `runtime/utf8-env.sh` 统一 locale。判据：CP-006/CP-007。
5. **锁 / 进程 / 临时文件**：`fcntl` 有 Windows 回退、pid 检查用 `ps -p`、
   临时文件用 literal `/tmp` 模板。判据：CP-001/CP-003/CP-004。
   **陈旧锁回收**（raw-20261209T084530Z）：锁持有者判活必须用 `ps -p`/`process_alive`，
   不得以裸 `kill -0` 作为唯一判据（MSYS 会把死 pid 误判为存活）；回收必须二次确认
   （pid 文件未变 + 判死）并写可审计日志，禁止仅凭一次探测直接删除锁目录。

## 路径长度（Windows MAX_PATH）— CP-008

- Windows 下 Python 的 `pathlib` / 内建 `open` 不会自动应用 `core.longpaths`：
  绝对路径超过 260 字符时 `read_text` / `write_text` 抛 `FileNotFoundError`，
  `Path.exists()` 静默返回 `False`（fail-open，治理扫描会漏检）。
- 绝对路径超过 260 字符时，Python 文件 I/O 必须使用 `\\?\` 扩展长度前缀；
  统一走 `docs/system/workspace/scripts/util/longpath_io.py`（POSIX 原样透传）。
- `chdir` + 相对路径与 8.3 短名均不是可移植回退（内部仍解析为绝对路径 / 短名可能被禁用）。
- 规则唯一真源是本段；实现与门禁引用本规则，不重复写规则正文。

## 如何执行

- 本地随手跑：`freely check-cross-platform`（扫描全仓，fail-closed）。
- 提交前：pre-commit 自动跑 `--staged`。
- 提 PR：`pr-create-guarded` 的 cross-platform gate Step（与 epics-map/governance 同层）。
- CI：`bin/test-all --ci` 的 `test-cross-platform-gate.py`。

## 禁止

- 为了让 CI 绿而放宽规则或改 `RULE_HELP` 弱化约束。
- 在别处复制粘贴本文件规则正文（应引用本文件 + gate 规则 ID）。
- 用 `# cpgate-allow`（裸）静默屏蔽全部检查；只允许规则级 `# cpgate-allow CP-00x`
  且必须给出理由（仅限测试夹具中的故意违规字面量）。
