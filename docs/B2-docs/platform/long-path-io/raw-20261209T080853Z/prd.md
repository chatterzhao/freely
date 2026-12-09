# PRD: 长路径安全 I/O（Windows MAX_PATH）

## Goal
Windows 绝对路径超过 260 字符时，Python 文件 I/O 必须使用 `\?\` 扩展长度前缀；`Path.exists()` 在该场景返回 False 的 fail-open 陷阱必须在契约中钉死，门禁能识别新增同类反模式。

## 实现方案
1. `docs/CROSS_PLATFORM_CONTRACT.md` 新增「路径长度（Windows MAX_PATH）— CP-008」规则（唯一真源）。
2. 新增 `docs/system/workspace/scripts/util/longpath_io.py`：`to_long_path/read_text/write_text/exists/is_file/is_dir`，POSIX 原样透传。
3. `cross-platform-gate.py` 新增 CP-008 规则（rollout enforced-set，当前覆盖 docs-migrate.py）。
4. `docs-migrate.py` 改用 helper；`cmd_scan` 对单文件 I/O 错误记为 `io_error` 而非崩溃/静默跳过。
5. 功能级单测：前缀逻辑、深层真实路径 I/O、CP-008 定向检测。

## Dev-Loop Handoff
- RED：helper/CP-008 不存在 → ImportError/断言失败。
- GREEN：4 unittest PASS；cross-platform gate rc=0；原 test-docs-migrate 不回归。
