---
b1_id: B1-20261210T124316Z
phase_state: completed
source_raw: raw-20261210T124316Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1Z0W
produced_candidate: C-20261210T124316Z-A
created_at: 2026-12-10
---

# B1_IBM: scan 把 prunable 幽灵工位列为 ready 任务

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - `prunable` / `git worktree list --porcelain` / `list_all_worktrees` → 命中 `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:409`、`:432`
  - `find_worktree` / `wt_by_raw` / `station=收口` → 命中 `task-lifecycle-scan.py:409`、`:844`、`:181`
  - `git worktree prune` / 项目迁移 / `/workspace/freely-worktrees` → 命中 raw issue 现象描述与本次 codespace 迁移实操
- 怀疑多份文档: 是——`find_worktree` 与 `list_all_worktrees` 各自解析同一份 porcelain 输出，其中一份可能漏掉某状态；不能只读一处就下结论。
- 三类分层表:
  - 当前生效实现（权重：现状）: `task-lifecycle-scan.py:432 list_all_worktrees()`（忽略 `prunable` 行）、`:409 find_worktree()`（同样忽略）
  - 历史局部文档（权重：仅背景）: raw-20261210T120211Z B1（识别但未合并处理）
  - 当前权威恢复点（权重：判据）: `git worktree list --porcelain` 输出契约——`prunable <reason>` 明确标记目录缺失/不可用的注册；raw issue 验收「ready 批次不再包含这些 key」
- 矛盾清单:
  1. git 已用 `prunable` 标记失效工位，但 scan 仍把它们当有效工位索引（`wt_by_raw`），产生 ready 任务。
  2. `find_worktree` 与 `list_all_worktrees` 重复解析 porcelain，任一处漏判都会污染 scan；修复应收敛到单一解析函数。
- 二元决策: 继续（修 scan 的工位解析与过滤，附证据 Gitee IL1Z0W——本次迁移后 `git worktree list` 曾出现 6 个 prunable 条目被列为待办）

### B0 前置扩展：平台 open issue 广搜

- 平台 open issue 广搜表: `platform-adapter.py search-all fix` → gitee=ok / github=ok；命中 raw-20261210T124316Z（IL1Z0W，本 raw，唯一 owner）与 raw-20261210T120211Z（已识别未合并，背景）。无重复 owner。
- issue 即 claim: 「scan 把 prunable 工位列为 ready」已被本次项目迁移实操验证（手动 `git worktree prune` 前 scan 队列含幽灵 key），判定为支持。
- 多 issue 治理表: 与 raw-20261210T120211Z 为「部分覆盖」——其 B1 识别问题但边界独立未处理，本 raw 承接实现；不重复立项。
- 治理动作: 继续。
- 二元决策: 继续。

### 外部锚点（引用原文，至少两类）

1. 门禁/工具源码 `task-lifecycle-scan.py:432`：`git worktree list --porcelain` 解析循环只处理 `worktree` / `branch` / `HEAD` 行，无 `prunable` 分支。
2. 调用点 `task-lifecycle-scan.py:844`：`for wt in worktrees: ... wt_by_raw[key] = wt`，随后 `all_keys.update(wt_by_raw.keys())` 把幽灵 key 放进待办集合。
3. raw issue 验收：「含 prunable 注册的项目执行 task-source-scan，ready 批次不再包含这些 key」。
4. git 契约：`git worktree list --porcelain` 的 `prunable <reason>` 行表示该注册目录已不存在、不可执行。

### 判定（五选一）

**实现未完成**：扫描器已有 worktree 三层检查，但解析层没有消费 git 的 `prunable` 信号，导致失效注册被当成有效工位。

### 与既有断言的冲突

无。过滤 prunable 只会减少虚假 ready，不会把真实工位误判为不存在。

### 影响面

- 实现：`task-lifecycle-scan.py` 的 `list_all_worktrees` / `find_worktree`。
- 测试：新增 prunable 工位过滤的回归测试。
- 不改 scan 输出 schema、不改 raw/candidate/milestone 规则。

## 0.1 全局适配反思

- Q1 类别: 流程能力（任务发现队列的真实性）。
- Q2 职责边界: git porcelain 是工位注册真源；scan 只消费并过滤，不自行维护注册。
- Q3 结构性冲突: 无——不要求「每个幽灵工位一个工位」，只是过滤。
- Q4 门禁失配: 无——现有门禁测文档/测试存在性；本轮由新测试覆盖过滤行为。

## 1. 研究

- 方案 A（采用）：在 `list_all_worktrees` 解析时识别 `prunable` 行并过滤掉该条目，同时校验路径 `is_dir()`；`find_worktree` 改为复用 `list_all_worktrees`，消除重复解析。
- 方案 B：在 `wt_by_raw` 索引处过滤。否决——`find_worktree` 仍会被污染，且两处解析漂移。
- 方案 C：scan 前自动执行 `git worktree prune`。否决——scan 应为只读发现，不应修改 git 状态；prune 也可能删除用户尚未确认的注册。

## 2. 决策

- continue → C-20261210T124316Z-A（promoted）→ B2 物化 I-20261210T124316Z-A。
