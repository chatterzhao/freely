---
b1_id: B1-20261208T073734Z
phase_state: completed
source_raw: raw-20261208T073734Z
produced_candidate: C-20261208T073734Z-A
created_at: 2026-12-08
---
# B1_IBM: PR 生命周期认领协调（doing + 二次确认 + 适配层参数）

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 认领: `claim_doing` / `doing_status` / `wt_claim_decision` / `DOING_LABEL` → platform-adapter.py:1233/1272/1310
  - PR 创建: `create_pr` / `ensure_pr` / `create-pull` → platform-adapter.py:113/557/965/1953
  - 合并串行: `acquire_merge_lock` / `MERGE_LOCK_TIMEOUT` → pr-merge-guarded:86
  - 平台能力: Gitee v5 `POST /pulls`（labels/ref_pull_request_numbers/prune_source_branch/close_related_issue）
- 怀疑多份文档: 是——「issue 认领」与「PR 创建/合并」是两条独立链，PR 无认领；适配层能力与平台真实能力分两层（连接器 schema 又滞后一层）。
- 三类分层表:
  - 当前生效实现: platform-adapter.py `create_pr`（Gitee 只传 head/base/title/body，未用 labels）；issue `claim_doing`（先查后打，无二次确认）
  - 历史局部文档: raw-20261207T103836Z doing-status 只读（把 claim 改成 wt_claim_decision 二元组，但返回值 bug 见 raw-20261208T052604Z）
  - 当前权威恢复点: #4835 issue doing 租约设计（跨设备 label + 本地 ownership）；#5007 Gitee v5 API 重构（原子 label/消除全量枚举）
- 矛盾清单: Gitee v5 支持创建 PR 原子 labels，但本地 create_pr 未传；GitHub 无 labels 参数需两步；认领缺二次确认。
- 二元决策: 继续（PR 认领是 issue 认领的必要延伸，覆盖多设备抢合并场景）。

### 外部锚点（引用原文，至少两类）:
- 设计文档: raw-20261204T134806Z (#4835)「issue 认领租约机制，wt-create 内原子认领防重复」
- 设计文档: raw-20261208T061941Z (#5007)「全面梳理并正确使用 Gitee v5 API（统一通道/原子 label…）」
- 平台 API: Gitee v5 `POST /pulls` 参数含 `labels`/`ref_pull_request_numbers`/`prune_source_branch`/`close_related_issue`
- 平台 API: GitHub REST `POST /repos/{owner}/{repo}/pulls` 无 labels 参数
- 门禁源码: platform-adapter.py:1272 `claim_doing`（先 status 后 add_label，无二次确认）
- 判定（五选一）: 实现缺失（PR 无认领协调）+ 实现偏差（适配层未接平台 PR 能力；claim 缺二次确认）。
- 与既有断言的冲突: 无；本 raw 复用 #4835 的 doing 语义，仅延伸到 PR，不放宽。
- 影响面: pr-create 路径的认领、platform-adapter create_pr 契约、跨设备 PR 互斥真相。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（PR 生命周期协调）。
- Q2 职责边界: 认领真相归平台 doing label（跨设备）+ 本地 ownership（同设备）；本 raw 只补 PR 侧，issue 侧归 #4835/#5007。
- Q3 结构性冲突: 无。
- Q4 门禁失配: 不涉及；新增单元测试守认领三态与适配层参数。

## Input
- raw-20261208T073734Z（GitHub #5013 / Gitee IL1BJS）：多设备并发时 PR 无认领，适配层能力滞后，claim 缺二次确认。

## Problem
多 agent/设备对同一 raw-key 可能各建 PR 并抢合并；PR 无 doing 认领；Gitee 原子 labels 未接、GitHub 两步未封装；claim 无二次确认。

## Brainstorm
### Option A: 只补 claim 二次确认（最小）
仅修 claim_doing 增加二次读确认。PR 认领与适配层参数仍缺失，不解决抢合并。
### Option B: pr_create_with_claim 三态 + 适配层参数 + 二次确认（推荐）
新建 `pr_create_with_claim`：Gitee 原子 labels=doing，GitHub create→add_label，二次查询唯一持有返回 acquired/claimed/degraded；create_pr 暴露平台生命周期参数。根因修复、覆盖 PR 全生命周期。
### Option C: 依赖平台 merge queue 全部外置
Gitee 无等价 merge queue，跨平台语义不统一；且不解决"谁接管 PR 后续"，否决。

## Decision: Option B
- 理由: 覆盖 PR 认领全链路，复用 #4835 语义，适配层能力对齐平台，最小且根治。

## Candidate
- candidate_id: C-20261208T073734Z-A
- status: promoted
- milestone: M-20261208T073734Z-A