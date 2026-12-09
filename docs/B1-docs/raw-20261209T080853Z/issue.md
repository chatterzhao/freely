---
schema_version: '1'
local_id: raw-20261209T080853Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T080853Z-A
platform_ids:
  gitee:
    issue_id: IL1N4D
    url: https://gitee.com/zhaoquan/freely/issues/IL1N4D
    synced_at: ''
  github:
    issue_id: '5193'
    url: https://github.com/chatterzhao/freely/issues/5193
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/issues/I-20261209T080853Z-A.md
last_synced_comment_at:
  github: '2026-12-09T13:12:58Z'
  gitee: '2026-12-09T13:12:58Z'
hash: ''
created_at: '2026-12-09T08:08:53Z'
updated_at: '2026-12-09T13:13:15Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T080853Z-A
source_candidate: ''
completed_at: '2026-12-09T13:15:00Z'
closeout_note: absorbed into I-20261209T080853Z-A
severity: P1
---

# fix: 绝对路径超 260 字符时 Python pathlib 读文件失败

## 现象
在真实仓库执行 `python3 docs/system/workspace/scripts/quality/docs-migrate.py scan --limit 3` 直接崩溃：

```
FileNotFoundError: [Errno 2] No such file or directory:
'D:\code\my-freely\freely-worktrees\fix-raw-20261209T075227Z-docs-migrate-cli-entry\docs\B2-docs\gate\governance-check-protected-merge-history-source-policy-governance\raw-20260406-0045\brainstorms\b-governance-check-protected-merge-history-source-policy-governance.md'
```

**文件实际存在**：`ls` 成功、`git ls-files` 成功。
- 相对路径 184 字符 → 可读
- 绝对路径 **267 字符** → Python 文件 I/O 失败

## 实测结论（决定性，已排除错误方案）

在同一 worktree 内对同一文件实测：

| 方案 | 结果 |
|---|---|
| `Path(abs).read_text()` | **FAIL** FileNotFoundError |
| `Path(rel).read_text()`（相对路径） | **FAIL** FileNotFoundError —— Windows 内部仍解析为 267 字符绝对路径 |
| `open("\\\\?\\" + abs)` 扩展长度前缀 | **OK**（读到 508 字符；`os.stat` size=519） |
| `Path.exists()`（rel 与 abs） | **均返回 False** |
| `GetShortPathNameW`（8.3 短名） | **返回 0** —— 本机 8.3 短名已禁用，无回退 |

**唯一可行修法是 `\\?\` 扩展长度前缀。** 「chdir + 相对路径」**无效**（已实测排除）。

## 根因
1. 绝对路径 267 字符 **超出 Windows MAX_PATH(260)**。
2. `git config core.longpaths` 已是 `true` —— **git 能处理超长路径，但 Python 的 `pathlib`/`open` 不会自动加 `\\?\` 前缀**。
3. `docs/CROSS_PLATFORM_CONTRACT.md` **完全没有路径长度规则**（grep `260` / `MAX_PATH` / `longpaths` 零命中），所以 `freely check-cross-platform` 也拦不住。
4. 单元测试 `tests/unit/test-docs-migrate.py` 4 passed —— 因为用 tmp 短路径，缺陷被掩盖。

## 危害升级：不止崩溃，还会静默漏检
`Path.exists()` 对超长路径返回 **False**。因此任何 `if path.exists(): ...` 形式的守卫会**静默跳过**这些文件 —— 这是 fail-open，比崩溃更危险：治理扫描会「看起来成功」但实际漏掉深层文档。

## 影响面
`docs/system/workspace/scripts/` 下 **20+ 个脚本**使用 `read_text` / `write_text` / `read_bytes` / `write_bytes` / `exists()`，均存在同类风险，例如：
`commands/check_entry_links.py`、`commands/usage_check.py`、`lifecycle/meta_scaffold.py`、`lifecycle/raw_closeout_gate.py`、`quality/docs-migrate.py`、`quality/docs_validate.py`、`quality/cross-platform-gate.py` 等。

深层 B2-docs 路径（`docs/B2-docs/gate/<long-story>/raw-<key>/brainstorms/<long-name>.md`）在 worktree 内很容易越过 260 字符 —— worktree 前缀本身就占约 90 字符。

## 期望
1. **先在 `docs/CROSS_PLATFORM_CONTRACT.md` 补路径长度规则**（唯一真源）：Windows 下绝对路径超过 260 字符时，Python 文件 I/O 必须使用 `\\?\` 扩展长度前缀；并明确 `Path.exists()` 在该场景返回 False 的陷阱。
2. 新增共享 I/O 封装（`docs/system/workspace/scripts/util/` 目前只有 `count-lines.sh`，无 Python I/O helper），统一提供 `read_text` / `write_text` / `exists` 的长路径安全版本；**不要**依赖 `utf8-env.sh`（它只设 `PYTHONUTF8` / `PYTHONIOENCODING`，不解决路径长度）。
3. 给 `freely check-cross-platform` 增加检测规则：识别「对可能超长的路径直接 `read_text`/`write_text`/`exists()`」的反模式。
4. 修复实际受影响脚本；`docs-migrate.py scan` 不得因单个超长路径整体崩溃，也不得静默漏掉该文件。

## 边界
- 不改 `docs-migrate.py` 的 migrate/scan 语义，只修路径 I/O 与错误处理。
- 不降低 UTF-8 编码要求；不引入 locale 依赖。
- 规则先进 `CROSS_PLATFORM_CONTRACT.md`，实现与门禁引用它，不重复写规则。
- 不使用 8.3 短名作为回退（本机已禁用，且不可移植）。

## 验收
- GREEN：`docs-migrate.py scan` 在含 267 字符路径的真实仓库上不再崩溃，且**能正确统计该文件**（不是跳过）。
- GREEN：共享 I/O 封装的 `exists()` 对超长路径返回 True。
- GREEN：`docs/CROSS_PLATFORM_CONTRACT.md` 含路径长度规则；`freely check-cross-platform` 能对新增同类反模式报错（有针对性单测）。
- 回归：`python3 -m pytest docs/system/workspace/scripts/tests/unit/test-docs-migrate.py -q` 仍全绿；**新增一个用深层真实路径的用例（不能用 tmp 短路径）**。

## 来源
为 raw-20261209T075227Z（docs-migrate CLI 入口）做 B1 预研时发现。若先补 CLI 入口而不修本条，等于把一个在 Windows 上必崩、且会静默漏检的命令暴露给使用者，故本条应**先于** raw-20261209T075227Z 落地（依赖排序）。

> **Freely 治理**：这是 raw issue `raw-20261209T080853Z`。实现前请用 `wt-create --raw-key 20261209T080853Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261209T131258Z
- source: system
- event: promote_finalized
- children: ["I-20261209T080853Z-A"]

拆解为以下任务:
1. [I-20261209T080853Z-A](will-be-updated)
