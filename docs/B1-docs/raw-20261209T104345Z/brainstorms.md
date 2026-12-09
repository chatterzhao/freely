---
b1_id: B1-20261209T104345Z
phase_state: completed
source_raw: raw-20261209T104345Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1P09
produced_candidate: C-20261209T104345Z-A
created_at: 2026-12-09
---

# B1_IBM: scan 排除 doing 标签并支持 label 参数

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族（≥3 组，搜 docs/ bin/ .freely/）:
  - 功能名/机制名：`list_open_issue_records` / `get_platform_open_issues` / `scan` / `--label` → `docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`。
  - 字段名：`labels` / `doing` / `DOING_LABEL` → `platform-adapter.py:1486,1664,2111`、`task-lifecycle-scan.py:531`。
  - 命令名/门禁名：`freely task-source-scan` / `freely doing-status` / `pretests-gate` → `bin/freely`、`platform-adapter.py:1640`。
  - 相关 raw key：raw-20261209T104345Z（本条）、raw-20261209T104351Z（标题前缀身份，已合并）、raw-20261209T060938Z（doing 认领按 session，同域）。
- 怀疑多份文档：平台 open issue 读取逻辑有多份——GitHub GraphQL 主路径、GitHub REST 回退、Gitee CLI 分页，三者各自构造 record；doing 标签真源在 platform-adapter，scan 过滤在 task-lifecycle-scan。只读一份必误判。
- 三类分层表:
  - 当前生效实现：`platform-adapter.py` Gitee `list_open_issue_records`（~L1360）与 GitHub 主/回退（~L970 / ~L940）构造 record；`task-lifecycle-scan.py:531 get_platform_open_issues` 消费。
  - 历史局部文档：`_open_issue_records_via_rest` 注释说明 GraphQL 504 回退历史——只作背景，不能当现状。
  - 当前权威恢复点：`platform-adapter.py:1486 DOING_LABEL` + `doing_status` 把 labels 当跨设备 doing 真源；raw issue 验收「默认排除 doing / --label doing 可带回」。
- 矛盾清单：record 构造丢弃 labels，但 doing 认领/状态又依赖 labels → 读通道与写通道字段不一致；scan CLI 无 `--label`，无法表达「按指定标签过滤」。
- 二元决策：**继续**。方向：三个 record 构造点统一补 `labels`；scan 增加 `--label`，不传=默认排除 doing，显式传=按该标签过滤（不再隐式排除 doing）。

### 外部锚点（引用原文，至少两类）
- 既有实现：`platform-adapter.py:1667` `"doing": DOING_LABEL in [x.lower() for x in labels]`——doing 身份来自 labels。
- 既有实现：`platform-adapter.py:2111` `labels = issue.get("labels") or []`——search-all 已带出 labels，证明 record 也应带。
- 既有 raw 验收：「默认 scan 不返回带 doing 的候选；`--label doing` 时能返回带 doing 的候选；Gitee/GitHub 两侧 labels 都能带出」。
- 门禁源码理由：`_open_issue_records_via_rest` docstring「READ is independent and stays available, so it is the fallback instead of returning {}」——回退路径同样要带 labels，否则降级时过滤失效。

- 判定：**实现偏差**（读通道丢弃 labels，导致 scan 无法履行 doing 过滤契约）。
- 与既有断言的冲突：无；与 raw 验收一致。
- 影响面：`platform-adapter.py` 三处 record 构造 + `task-lifecycle-scan.py` 过滤与 CLI + 新增单测。

## 0.1 全局适配反思（四问）
- Q1 类别：流程能力（scan 候选选取与平台读通道字段对齐）。
- Q2 职责边界：labels 身份真源归 platform-adapter（与 doing 认领共享）；scan 只消费过滤，不重写标签语义。
- Q3 结构性冲突：按字面实现不会产生「每文档一个工位」类反设计；过滤是纯函数。
- Q4 门禁失配：现有门禁测存在性/阶段，本轮改的是读通道字段与过滤维度；用纯函数单测钉住维度，不放宽门禁。

## Input
- raw-20261209T104345Z（gitee IL1P09 / github 5208），P2。`list_open_issue_records` 丢弃 labels，scan 不排除 doing，导致自驱抢占他人 doing 任务。

## Problem
平台 open issue 的 `labels` 在三个 record 构造点被丢弃；scan 没有 `--label` 也没有默认 doing 过滤。被别的设备认领（doing）的 issue 仍被当候选。

## Brainstorm
### Option A: 在 scan 侧额外调用 fetch_issue 取 labels
- 每个候选一次 API，慢且放大限流；放弃。
### Option B: record 构造点补 labels + scan 纯函数过滤
- 一次读取带全字段，过滤纯函数可单测，最小改动。选 B。

## Decision: Option B
- 理由：与既有 `search_all_platform_open_issue` 已带 labels 的做法一致；默认排除 doing / 显式 label 覆盖，语义单一可测。

## Candidate
- C-20261209T104345Z-A（promoted，M-20261209T104345Z-A）
