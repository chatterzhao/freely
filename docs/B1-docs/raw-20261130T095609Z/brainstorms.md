---
b1_id: B1-20261130T095609Z
phase_state: completed
source_raw: raw-20261130T095609Z
source_url: https://gitee.com/zhaoquan/freely/issues/IKZ2BK
produced_candidate: C-20261130T095609Z-A
created_at: 2026-11-30
---

# B1_IBM: UTF-8 text I/O contract

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表：
  - UTF-8 / GBK / cp936 / locale / PYTHONUTF8 / PYTHONIOENCODING：`bin/freely`、`bin/freely-package`、`docs/system/workspace/scripts/runtime/gitee-issue.py`
  - subprocess / text=True / check_output / decode：`docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/runtime/`
  - stdout / stderr / json.dump / ensure_ascii：`gitee-issue.py`、`docs/system/workspace/scripts/sync/issue_create_contract.py`、`pr_body.py`
  - issue body / raw-issue-pull / issue-sync / comment / PR：`bin/issue-sync.d/`、`docs/system/workspace/scripts/worktree/`
  - read_text / write_text / open / log / artifact：runtime、worktree、tests
  - `.freely/` 配置键与凭据文件名：只搜索 `config.toml`/`credentials.env` 的键名与路径，不读取令牌值；当前工位只见 agent-table 链接
- 怀疑多份文档：是。README 只声明 Python 版本；Python/Git 官方文档是编码契约锚点；历史 YAML/config issue 只说明局部风险，不能替代当前 I/O 边界普查。
- 三类分层表：
  - 当前生效实现：`platform-adapter.py`、`gitee-issue.py`、`bin/freely`、`bin/freely-package`、`bin/issue-sync.d/`、`raw-issue-pull`、`pr_body.py`
  - 历史局部文档：`raw-20260619T030248Z`（YAML 重序列化）、`raw-20261104T075810Z`（安装态不保证 PyYAML）
  - 当前权威恢复点：Python subprocess 文档、PEP 686、Git encoding 文档、本 raw 的 Windows 实测
- 矛盾清单：
  - README 声称 Python 3.11+，却没有声明 Windows locale/UTF-8 要求。
  - 多处测试文件已显式 UTF-8，但生产 subprocess/stdout 仍依赖 locale。
  - `gitee-issue.py` 读文件显式 UTF-8，却把 JSON 写到 locale stdout，形成不对称契约。
  - package 递归包含 scripts，但没有统一文本 helper 或编码回归门禁。
- 二元决策：继续。修复跨平台文本 I/O 契约，不做路径/config/worktree 同步问题。

### 外部锚点（引用原文，至少两类）

- Python 官方 subprocess 文档（https://docs.python.org/3/library/subprocess.html）：原文“If encoding or errors are specified, or text is true, the file objects stdin, stdout and stderr are opened in text mode with the specified encoding and errors”。当前 `text=True` 未指定编码时依赖宿主默认。
- PEP 686（https://peps.python.org/pep-0686/）：原文“JSON, TOML, YAML use UTF-8”，并计划在 Python 3.15 将 UTF-8 mode 作为默认；Freely 支持 3.11+，不能等待该默认。
- Git 官方编码文档（https://git-scm.com/docs/git-commit-tree/2.25.1）：原文“Although we encourage that the commit log messages are encoded in UTF-8, both the core and Git Porcelain are designed not to force UTF-8 on projects”。本 issue 不修改 git 引用或提交对象；该锚点只说明 UTF-8 是推荐约定，不能依赖 git 强制。
- 既有测试：`docs/system/workspace/scripts/tests/unit/t-raw-issue-pull-parity-01.sh` 已用 UTF-8 读写 issue.md，可作为 round-trip 基线。
- 现场证据（可复现）：Windows 10 + Git Bash，Python 3.12.6 实测；`PYTHONUTF8=0` 下 `sys.stdout.encoding=gbk`，输出 emoji 抛 `UnicodeEncodeError`；`subprocess.run(..., text=True)` 未指定 encoding 时把 `中文` 解码为替换字符乱码（证明解码路径失真）。日志：`docs/B1-docs/raw-20261130T095609Z/evidence/windows-gbk-repro.log`。

## 判定

- 判定：bug。产品意图是跨平台可靠流转非 ASCII 文本，但实现未完成。
- 与既有断言的冲突：有。机器数据边界必须严格 UTF-8，现有代码却依赖 locale；应修实现，不放宽坏编码。
- 影响面：feedback、raw pull、issue-sync、评论、PR、日志、artifacts、package install state。

## 0.1 全局适配反思（四问）

- Q1 类别：跨平台运行时契约 + 数据完整性修复。
- Q2 职责边界：统一 helper 拥有 UTF-8 文件/subprocess/stdio 原语；调用方负责选择 strict 或 display replace；平台适配器拥有 API 语义。
- Q3 结构性冲突：若每个脚本各设一次环境变量或各写一次 encoding，会继续漂移；应集中 helper 并由入口传递环境。
- Q4 门禁失配：现有测试没有 hostile locale，无法证明 Windows 默认 GBK 下安全；需新增三平台矩阵，不降低错误标准。

## Input

- raw issue：`raw-20261130T095609Z`，Gitee `IKZ2BK`。
- 实际环境：Windows 10、Git Bash 5.2、Python 3.13.15。
- 现场证据：Gitee raw 搜索/创建 stdout 编码失败，raw issue.md 乱码；UTF-8 环境变量可恢复。
- 边界普查：P0 为 platform-adapter、gitee-issue、`docs/system/workspace/scripts/sync/issue_create_contract.py`、pr_body、runtime raw/comment/scan 与 issue-sync shell 内容/状态；P1/P2 为 worktree/runtime 子进程与日志。

## Problem

Freely 的文本 I/O 没有单一 UTF-8 契约：文件、子进程、stdout、shell 内容与日志分别依赖 Python locale、Windows 代码页或调用方临时环境变量。非 ASCII issue/PR/comment 在 Windows 上会乱码或假失败，且现有测试无法捕获。

## Brainstorm

### Option A: 只在入口设置环境变量

- 优点：改动少，能修复当前 Python 子进程。
- 缺点：已启动进程的文件/stdout、第三方 subprocess、shell 文件读写仍可能漂移；无法证明 `PYTHONUTF8=0` 场景。
- 结论：否决作为完整方案，仅作为入口防线。

### Option B: 统一 helper + 显式边界 + hostile-locale 矩阵

- 新增模块 `docs/system/workspace/scripts/runtime/utf8_text_io.py`（随 package 进入安装态），接口固定为：
  - `read_text(path) -> str`：UTF-8 strict；仅边界允许 `utf-8-sig` 去 BOM。
  - `write_text(path, text) -> None`：UTF-8 无 BOM，`newline=""` 不做换行转换。
  - `dump_json(obj) -> str`：`ensure_ascii=False`，输出严格 UTF-8 JSON，不依赖 stdout 编码。
  - `run_text(args, **kwargs)`：强制执行 `encoding="utf-8", errors="strict"`。
  - `configure_stdio(errors="strict")`：把 `sys.stdout/stderr` reconfigure 为 UTF-8。
  - `display_text(value) -> str`：仅终端展示层使用的 replace 降级，禁止用于机器数据。
- 边界决策：机器数据（issue/PR/comment/JSON/平台 API）一律 strict；只有 TUI/终端日志展示允许 replace。`gitee-issue.py` 的 stdout 双重角色拆开：机器输出只经 `dump_json` + `configure_stdio(strict)`，人类提示写 stderr，展示降级只走 `display_text`。
- 新增共享 shell 环境片段 `docs/system/workspace/scripts/runtime/utf8-env.sh`，导出 `PYTHONUTF8=1` 与 `PYTHONIOENCODING=utf-8`；由 `bin/freely`、`bin/freely-package`、`bin/issue-sync`、`bin/gitee-issue`、`raw-issue-pull`、`pr-create-guarded` 等 Python-facing 入口 source。Python 内部仍显式 UTF-8，环境变量只是入口防线。
- 生产 subprocess 显式 UTF-8；机器数据 strict，展示层才 replace。
- 文件与日志统一 UTF-8 无 BOM；外部 BOM 仅在边界处理。
- 三平台测试中文、emoji、组合字符，Windows `PYTHONUTF8=0`，POSIX `LC_ALL=C`。
- 优点：单一契约、可测试、可安装态复用。
- 缺点：需要修改多个 P0/P1 文件并做完整回归。
- 结论：推荐。

### Option C: 等待 Python 3.15 UTF-8 默认

- 优点：未来默认值可能减少显式配置。
- 缺点：Freely 支持 3.11+，当前用户已失败；不能把修复推迟到未来版本。
- 结论：否决。

## Scope Contract

- **P0（必须修复）**：`docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/runtime/gitee-issue.py`、`docs/system/workspace/scripts/sync/issue_create_contract.py`、`docs/system/workspace/scripts/worktree/pr_body.py`、runtime `freely` 的 raw/comment/scan 文本边界、`bin/issue-sync.d/` 的正文/评论/platform_ids/状态读写，以及上述 Python-facing 入口。
- **P1（必须修复）**：worktree 的 `merge_issue_sync.py`、`phase_gate.py`、`postmerge_commit_guard.py`、`wt-create`、`wt-close`、`pr-create-guarded`、`pr-merge-guarded`、`worktree_seed.py`；runtime 的 `task-lifecycle-scan.py`、`acp-bridge.py`、`stream-json-bridge.py`、`owner_lane.py`、`harness_select.py`、`watchdog_sse.py`、`a2a_task.py`、`agent_working.py`、`freely_db_manager.py` 中文本 subprocess/decode。
- **P2（仅日志/配置显示）**：`tool-launchers.sh`、`sse-watchdog.sh`、`issue-index` 等；不承载 issue/PR 机器数据。若修改，必须复用同一 UTF-8 helper/环境，不新造编码策略。
- issue.md 修复方案第 5 条（Git commit message 编码）归入 P2 且仅做文档说明：在开发者文档建议仓库设置 `i18n.commitEncoding=utf-8` 与 `i18n.logOutputEncoding=utf-8`。不自动修改任何 git config，不修改 git 引用或工作树状态。
- 明确不在本 issue 范围：路径表示、config schema、worktree seed/sync 与 package containment 由 `raw-20261130T073134Z` 拥有（分支 `fix/raw-20261130T073134Z-windows-git-bash-bootstrap`）；`git update-ref` 造成的主工作树污染是另一缺陷，本 issue 不触碰，见 Decision。

## Decision: Option B

采用统一 UTF-8 helper、入口环境和显式 I/O 边界。所有权边界：

- `raw-20261130T073134Z`（Gitee IKYZ5R，分支 `fix/raw-20261130T073134Z-windows-git-bash-bootstrap`）：路径表示、config schema、worktree seed/sync、package containment。
- `raw-20261130T095609Z`（本 issue，Gitee IKZ2BK）：文本编码契约 —— 文件、JSON、subprocess、stdio、日志与 issue/PR 正文。
- `git update-ref` 造成的主工作树污染：既不属 073134Z 也不属本 issue；尚无已创建的 raw，待独立 raw 跟踪，本 issue 不修改 git 引用或工作树状态。

## Candidate

- candidate_id: C-20261130T095609Z-A
- status: promoted
- milestone: M-20261130T095609Z-A
- promoted_issue_id: I-20261130T095609Z-A
- next_action: 进入 B2 物化 I-20261130T095609Z-A（issue/PRD/brainstorm/tasks/pre-tests/decision note）
- revisit_trigger: 三平台证据发现新的编码边界
