---
b1_id: B1-20261210T105100Z
phase_state: completed
source_raw: raw-20261210T105100Z
source_url: https://github.com/chatterzhao/freely/issues/5297
produced_candidate: C-20261210T105100Z-A
created_at: 2026-12-10
---

# B1_IBM: scan 重复上报 platform-open 项并误路由到收口

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（搜 docs/ bin/ .freely/）:
  - `task-source-scan` / `task-lifecycle-scan` → `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`（唯一实现）
  - `1a_fresh` / `1c_platform_only` / `_detect_station` → `task-lifecycle-scan.py:190`、`:1044`、`:1132`、`:163`
  - `收口` / `B1_proposed` / `station` → `task-lifecycle-scan.py`、`docs/system/workspace/scan-lifecycle-design.md`
  - 测试锚点 → `docs/system/workspace/scripts/tests/test-freely-task-source-scan*`
  - 相关 raw key → 已广搜平台 open issue，见下
- 怀疑多份文档: 是。扫描逻辑历史上有 `scan-lifecycle-design.md`（设计说明，非实现），实现真源唯一在 `task-lifecycle-scan.py`；`docs/B1-docs/raw-*/` 下有历史扫描讨论，仅作背景。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`（权重：现状）
  - 历史局部文档: `docs/system/workspace/scan-lifecycle-design.md`（权重：仅背景，station 语义设计意图）
  - 当前权威恢复点: `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`（权重：当前真相）
- 矛盾清单: 无文档冲突；缺陷在实现自我重复，不在文档漂移。`scan-lifecycle-design.md` 只定义了 5 个 B1/B2 阶段，未定义 `收口` 作为原始 station，而实现兜底 `return "收口"` 把未识别 subcategory 全塞进收口，属实现代码兜底偷懒。
- 二元决策: 继续（方向：修 `_detect_station` 路由 + 消除 1a/1c 双报）

### 外部锚点（引用原文，至少两类）

- 实现: `task-lifecycle-scan.py:190` 「`if subcategory in ("1a_fresh", "1b_reopen"): return "B1_proposed"`」——1c_platform_only 未列入，落到 `:219` 兜底「`return "收口"`」
- 实现: `task-lifecycle-scan.py:1044` 主循环产出 `1a_fresh`（"Platform OPEN, no local worktree or raw directory"）；`:1130-1138` 独立 1c 循环再次产出 `1c_platform_only`（"Platform issue OPEN but no local docs/B1-docs/raw-{rk}/"），`:1121` 只用 `seen_keys` 去重，未与主循环去重
- 设计意图: `docs/system/workspace/scan-lifecycle-design.md` 对未开始问题应输出 `B1_proposed`，`next_action` 为「进入 B1 预研」，而非收口
- 实测证据: 扫描后 `B1_proposed` 与 `收口` 两个 station 的 key 集合完全重合（45/45）

- 判定（五选一，附证据）: bug——实现把同一「platform OPEN 且本地无 docs」场景在两条代码路径各报一次，且其中一条被兜底误标为 `收口`，违反 station 语义。
- 与既有断言的冲突: 无。改的是扫描派生视图（scan 只读、不写回），不触碰任何门禁/副本契约。
- 影响面: `task-source-scan` / `task-scan` 输出（station、next_action、summary.total/ready/by_station）；`freely-auto-loop-orchestrator` 依赖 scan 判定派工，去重后不再误派收口。

## 0.1 全局适配反思（四问）

- Q1 类别: 流程能力（scan 派生视图的路由与去重）
- Q2 职责边界: scan 派生阶段归属（`_detect_station`）是「下一步该做什么」的唯一判定点，与 Manager 派工共享职责；最终判定归 `_detect_station`，不得在 Manager 里再打补丁
- Q3 结构性冲突: 无。修的是同源双报，不需要「每个文档一个工位」之类的反设计。
- Q4 门禁失配: 现有测试门禁测的是 scan 输出字段；本轮改动把 1c 归入 B1_proposed 并去重，与门禁维度（station 分类正确性）一致，不需要改判据模型。

## Input

- 现象与根因定位见 `docs/B1-docs/raw-20261210T105100Z/issue.md`

## Problem

- 同一 platform-open 无本地 docs 的 raw issue 被 scan 报两次，一次 `1a_fresh` → `B1_proposed`，一次 `1c_platform_only` → `收口`；summary.total/ready 翻倍，`收口` next_action 仍指「wt-create → B1」，误导 Manager。

## Brainstorm

### Option A: 路由修正 + 删除冗余 1c 循环（推荐）

- 把 `1c_platform_only` 加入 `_detect_station` 的 `B1_proposed` 分支（防御）；
- 删除 `task-lifecycle-scan.py:1115-1138` 的 1c 循环（主循环 `all_keys` 已覆盖同批 key，1c 100% 冗余）。
- 优点：根除双报，代码更短；缺点：需确认 1c 无独特消费方。

### Option B: 路由修正 + 1c 循环用 all_keys 去重

- 保留 1c 循环，把 `if rk in seen_keys` 改为 `if rk in all_keys` 判跳过（all_keys 已含全部平台 key）。
- 优点：改动最小（约 2 行）；缺点：1c 循环变成永不触发的死代码。

### Option C: 仅路由修正（不改去重）

- 只把 1c 归入 B1_proposed。缺点：双报仍在，total 仍翻倍，只换标签不治病。

## Decision: Option B

- 理由: 改动最小、最安全——保留 1c 代码路径（避免误删被隐藏的消费方），用 `all_keys` 成员判定天然去重（all_keys 是平台 key + 本地 + worktree 的超集，1c 只处理平台 key）；同时把 1c_platform_only 加入 B1_proposed 路由，即便未来 1c 以其他方式产出也能正确落 station。附带更新 `test-freely-task-source-scan*` 断言去重后同 key 只出现一次且不落 `收口`。

## Candidate

- candidate_id: C-20261210T105100Z-A
- status: promoted
- milestone: M-20261210T105100Z-A