---
b1_id: B1-20261210T081913Z
phase_state: completed
source_raw: raw-20261210T081913Z
source_url: https://github.com/chatterzhao/freely/issues/5259
produced_candidate: C-20261210T081913Z-A
created_at: 2026-12-11
---

# B1: 打包清单遗漏 docs/system/workspace/tools/

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族（`docs/`、`bin/`、`.freely/`）：
  - `package-allowlist` / `freely-package` → `docs/system/workspace/package-allowlist.txt`、`bin/freely-package`、`package-runtime-file-parity.py`
  - `tool-registry.toml` → `docs/system/workspace/scripts/runtime/paths.sh:15`、`docs/system/workspace/tools/`
  - `顶层文件` / `RUNTIME_DIRS` → `package-runtime-file-parity.py:_tracked_top_level_files` / `RUNTIME_DIRS`
- 三类分层：当前实现 = allowlist + parity checker；历史 = `raw-20261106T100938Z`（只修顶层文件，未覆盖子目录）；权威 = 本 raw 的 P0 结论。
- 矛盾清单：无文档冲突；parity checker 的 docstring 明说「not directories」，对本场景是真实盲区而非文档漂移。
- 平台 open issue 广搜：同类 claim 仅本 raw（GH #5259 / Gitee IL1WDB）；无重复 owner。
- 外部锚点：`bin/freely-package` 只复制 allowlist 路径；安装态 `freely harness-status` 因 registry 缺失不可用；`raw-20261205T071215Z` 新增 example 供用户自助接入。
- 判定（五选一）：**实现未完成 + 门禁盲区**——allowlist 清单漏 tools/，parity checker 只看顶层文件与四个 runtime 目录，无法发现子目录遗漏。
- 二元决策（Decision:）：**继续**——补 allowlist 条目 + 扩展 parity checker 覆盖被字面引用的子目录文件；新增 RED→GREEN 测试。
- 影响面：打包产物、安装态 harness/tool-registry、parity guard；不改其它门禁。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（打包完整性 + 复发门禁）。
- Q2 职责边界：allowlist 是打包唯一真源；parity checker 只校验不写。
- Q3 结构性冲突：无；不改成「自动包含整个 workspace」（#4157 明确禁止）。
- Q4 门禁失配：现有 checker 只测顶层文件，本轮维度是子目录字面引用 → 扩展判据模型，不放宽任何断言。
