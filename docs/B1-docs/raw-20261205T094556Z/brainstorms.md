---
b1_id: B1-20261205T094556Z
phase_state: completed
source_raw: raw-20261205T094556Z
source_url: https://github.com/chatterzhao/freely/issues/4844
produced_candidate: C-20261205T094556Z-A
created_at: 2026-12-05
---

# B1_IBM: freely-package 在 MSYS 大环境下残留缓存

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

| 组 | 关键词 | 主要命中 |
|---|---|---|
| 打包卫生 | `__pycache__`, `*.bak.py`, `package-allowlist`, `copied`, `find -exec` | `bin/freely-package:205-220`、`docs/system/workspace/scripts/tests/test-obs-ops-backlog.py:177-209` |
| MSYS 执行边界 | `environment is too large for exec()`, `xargs`, `-exec {} +`, `wbs.posix_path` | 本次最小复现、`bin/deploy-skills`、`docs/system/workspace/scripts/runtime/utf8-env.sh` |
| 历史验收 | `raw-20261110T120124Z`, `raw-20261106T100938Z`, `#4281` | `docs/B1-docs/raw-20261110T120124Z/issue.md:56,63`、已关闭的 #4281 |

**怀疑多份文档**：是。`bin/freely-package` 源码、`test-obs-ops-backlog.py` 的卫生断言、历史 raw 的验收文字各表述一次「打包产物无缓存」，但没有任何一处覆盖「删除命令本身失败」的情形。

| 层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `bin/freely-package`、`bin/deploy-skills` | 现状真源 |
| 当前断言 | `test-obs-ops-backlog.py`、`test-contract-single-source.py` | 判据 |
| 历史文档 | raw-20261110T120124Z / #4281 | 背景，仅说明当时意图 |

**矛盾清单**：历史验收写「打包产物无 `__pycache__` 与 `*.bak.py`」；当前实现用 `find ... -exec rm -rf {} +`，在 MSYS 大环境下该命令报 `The environment is too large for exec()`，但被 `2>/dev/null || true` 吞掉——断言与实现的前提不一致。

**二元决策**：继续。修实现与错误可见性，不放宽卫生断言。

### 外部锚点

- 实现原文：`bin/freely-package`「never ship interpreter caches or dead backups. Count the post-prune output so the log matches what was actually installed.」
- 测试原文：`test-obs-ops-backlog.py`「package output has no cache / dead backups」，`expect(not leftovers, ...)`。
- 现场证据：`find "$out/docs" -name __pycache__ -type d -prune -exec rm -rf {} +` → `find: The environment is too large for exec()`；最小环境同一命令 rc=0。

### 判定

- 五选一：**bug**。删除动作在 MSYS 大环境下失败且错误被吞，导致卫生断言红色。
- 与既有断言冲突：无；断言正确，实现没有兑现。
- 影响面：`bin/freely-package`、打包卫生回归测试；不改 allowlist 语义。

## 0.1 全局适配反思

- Q1 类别：流程能力健壮性（打包写路径）。
- Q2 职责边界：`freely-package` 拥有复制后清理；卫生测试拥有断言；本轮不改 allowlist。
- Q3 结构性冲突：无。
- Q4 门禁失配：现有门禁测产物内容，测不到删除命令的 rc；补「大环境」用例让门禁覆盖该维度。

## Input

`raw-20261205T094556Z`（GitHub #4844 / Gitee IL0O8Y）。本轮在 develop `ed067448f` 上以最小 fake root 稳定复现：产物含 `docs/__pycache__/x.pyc`。

## Problem

MSYS `find -exec ... +` 在环境变量很大时无法批量 exec；错误被吞，打包仍报告成功但违反卫生断言。`test-contract-single-source.py` 的 `xargs` 失败是同族现象，归属 deploy-skills raw，不在本工位范围。

## Brainstorm

- 方案 A：把 `-exec ... +` 改为 `-exec ... \;`，逐项删除，避免一次 exec 携带过大环境；同时去掉吞错，让清理失败可见。
- 方案 B：改用 `find ... -print0 | while read -d ''`；更稳，但引入循环与子壳，改动面更大。
- 方案 C：在打包前用 Python 过滤 allowlist 源；改变工具职责，否决。

决策：方案 A 加一条大环境回归用例；若逐项删除仍失败再升级到 B。

## Decision

一个 candidate（`C-20261205T094556Z-A`），交付「清理逐项执行且失败不再静默」+ 大环境回归证据。
