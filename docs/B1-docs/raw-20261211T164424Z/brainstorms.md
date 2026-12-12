---
b1_id: B1-20261211T164424Z
phase_state: completed
source_raw: raw-20261211T164424Z
produced_candidate: ''
created_at: 2026-12-11
---

# B1_IBM: 关闭 3 个已对齐 B1 终态的 raw 平台副本

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：`platform_close` / `closeout_gate` / 3 个 raw key；命中 `task-lifecycle-scan.py`、`raw_closeout_gate.py`、3 份 `docs/B1-docs/raw-*/brainstorms.md`。
- 三类分层：当前实现 = closeout gate 与 issue-sync；历史局部 = 3 raw 原文；权威恢复点 = 已合并到 develop 的 B1 §0 证据（raw-20261211T155247Z）。
- 矛盾清单：无结论冲突；上次合并只补齐证据、未执行平台关单，故 scan 仍报 platform_close。

### 外部锚点
- https://gitee.com/zhaoquan/freely/issues/IL295E
- 3 个副本：https://gitee.com/zhaoquan/freely/issues/IK3YJ0 / https://github.com/chatterzhao/freely/issues/4075 / https://gitee.com/zhaoquan/freely/issues/IK7894 / https://github.com/chatterzhao/freely/issues/4108 / https://gitee.com/zhaoquan/freely/issues/IKSKUZ / https://github.com/chatterzhao/freely/issues/4135

### 判定
二元决策：**absorbed**——本 raw 的诉求（对齐 3 个平台副本）由已合并的治理 owner `I-20261211T155247Z-A` 承接，本工位只执行其收口动作。
证伪结论：若 closeout gate 在证据已合并后仍拒绝关单，则 absorbed 判定被推翻；实测 3 个 raw 均通过 gate 并完成双平台 close，判定成立。

## 0.1 四问
- Q1 类别：副本传播 / 治理收口。
- Q2 职责边界：关单判定归 closeout gate，平台写入归 issue-sync；不新增第二判定通道。
- Q3 结构性冲突：无，一个工位对齐 3 副本符合现有生命周期。
- Q4 门禁失配：gate 检查证据可复现，本轮只执行已合法化的关单，维度一致。
