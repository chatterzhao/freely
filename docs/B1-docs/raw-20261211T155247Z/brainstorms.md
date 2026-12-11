---
b1_id: B1-20261211T155247Z
phase_state: completed
source_raw: raw-20261211T155247Z
produced_candidate: C-20261211T155247Z-A
created_at: 2026-12-11
---

# B1_IBM: platform sync batch — 对齐 3 个 dropped 但平台 open 的 raw

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（≥3 组）：

| 关键词族 | 命中文件 |
|---|---|
| `platform_close` / `phase_state=dropped` / `platform_state=open` | `.freely/run/manager-task-source-scan-latest.json`、`docs/system/workspace/scripts/runtime/task-lifecycle-scan.py` |
| `raw_closeout_gate` / `close-platforms` / `promote-finalize` | `docs/system/workspace/scripts/lifecycle/raw_closeout_gate.py`、`bin/issue-sync.d/cmd-close.sh` |
| 3 个 raw key（20260725T072209Z / 20260807T120649Z / 20261103T063348Z） | `docs/B1-docs/raw-{key}/issue.md`、`docs/B1-docs/raw-{key}/brainstorms.md` |

三类分层表：

| 分层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `raw_closeout_gate.py`、`cmd-close.sh`、scan 的 `platform_close` 判定 | 权威：决定什么条件下允许关平台 |
| 历史局部文档 | 3 个 raw 的 issue.md 原文（提出时的 bug 描述） | 仅背景：缺陷早已被覆盖者修复 |
| 当前权威恢复点 | 3 个 raw 的 brainstorms.md（已提交的 dropped 结论） | 权威：关单理由的可复现证据 |

矛盾清单：raw 原文描述的行为已在后续提交中消失；brainstorms 的 dropped 判定成立，但 §0 缺少可被 `raw_closeout_gate.py` 识别的 URL / 证伪 token，导致关单被 fail-closed 拒绝。两份"文档"不冲突——是**证据表达形式**不满足 gate 判据，不是结论错误。

### 外部锚点（引用原文）

- `docs/system/workspace/scripts/lifecycle/raw_closeout_gate.py:238-240`：关平台前要求 brainstorms §0 含 `Decision:`/`二元决策`/`决策:` 之一，且含 `http://`/`https://`/`(was #`/`证伪` 之一。
- `bin/issue-sync.d/cmd-close.sh:12-20`：raw 关闭必须经 `_raw_effect close-platforms`，本地 `platform_state=closed` 只有在全平台关闭成功后才允许写入。
- 平台证据 URL：https://gitee.com/zhaoquan/freely/issues/IL290A 、https://github.com/chatterzhao/freely/issues/5464
- 被对齐的 3 个副本：https://gitee.com/zhaoquan/freely/issues/IK3YJ0 、https://github.com/chatterzhao/freely/issues/4075 、https://gitee.com/zhaoquan/freely/issues/IK7894 、https://github.com/chatterzhao/freely/issues/4108 、https://gitee.com/zhaoquan/freely/issues/IKSKUZ 、https://github.com/chatterzhao/freely/issues/4135

### 判定

**设计正确、实现未完成（证据表达未满足 gate 判据）**。二元决策：**继续（附方向）**——通过 `C-20261211T155247Z-A` 补齐 3 份 B1 §0 的证据 token，并调用 `freely issue-sync close` 完成双平台状态对齐。

证伪结论：若 3 个 raw 的 brainstorms 补齐 URL/证伪 token 后 gate 仍拒绝，则说明本判定错误，需回到 B1 重新分析 gate 判据；否则判定成立。

### 影响面

3 份 `docs/B1-docs/raw-*/brainstorms.md`、3 个双平台副本状态、`.freely/run/manager-task-source-scan-latest.json` 的 `platform_close` 条目。

## 0.1 四问

- Q1 类别：治理元数据修复 + 副本传播（非生命周期变更、非新流程能力）。
- Q2 职责边界：B1 终态记录归 B1_IBM 产物；平台关单归 `issue-sync close`；`raw_closeout_gate` 拥有"能否关"的最终判定。本任务只补证据、不新增判定通道。
- Q3 结构性冲突：无。不要求"每个平台副本一个工位"，一个 batch 工位对齐 3 个副本符合现有生命周期。
- Q4 门禁失配：gate 检查"证据 token 存在"，本轮变更的维度正是"证据表达"，维度一致；因此补 token 而不是放宽 gate。

## 发散 → 收敛

| 方案 | 优点 | 缺点 | 结论 |
|---|---|---|---|
| A. 直接裸关双平台 issue | 最快 | 违反 `raw_closeout_gate` 与"关单前置"约束，留下无理由关单 | 拒绝 |
| B. 补齐 3 份 B1 §0 证据 token 后走 `issue-sync close` | 证据可复现、gate 通过、平台状态真正对齐 | 多一步提交与 PR | 采纳 |
| C. 把 3 个 raw 重新 wt-create 走完整 B1 | 最"正统" | 结论已 dropped，重做浪费且会与覆盖者冲突 | 拒绝 |

## 决策

采纳方案 B。candidate `C-20261211T155247Z-A`：在 fix 工位补齐证据 token → 提交 → PR → 调用 `issue-sync close` 对齐 3 个双平台副本 → 验证 scan 的 `platform_close` 清零。
