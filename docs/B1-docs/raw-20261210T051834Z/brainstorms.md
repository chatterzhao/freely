# Brainstorms — raw-20261210T051834Z

> 结论：继续，单一 candidate `C-20261210T051834Z-A`。存量 milestones.md 有 87 处「committed 已 completed 但缺 completed_issues 索引」的漂移，需一次性校准且幂等。

## 0. 设计意图审计
### B0 前置
- `docs/milestones.md` 三种队列写法并存；已知实例 M-20261209T080840Z-A 缺 completed_issues 索引。
- 只读扫描命中 87 处（校准后复核）。
- 二元决策: **继续（存量数据校准）**。证据：M-20261209T080840Z-A 的 I-* 本地 phase_state=completed、platform_state=closed，但 milestone 条目缺 completed_issues 索引。证伪结论：漂移是结构缺项而非状态错误——校准只补索引，不改已完成状态、不伪造平台时间。后继：B2 物化 I-20261210T051834Z-A → 脚本 + dry-run/apply 幂等测试 → PR。
### 锚点
- raw issue 校准方法（按 key 核对本地 + 平台）；`governance-check` 307 条对齐 FAIL。
### 判定
**bug**（存量数据漂移）：不改机制（由 raw-20261210T050048Z 负责），只校准历史。
### 影响面
- `docs/milestones.md`、`docs/system/workspace/scripts/runtime/milestone-calibrate.py`。

## 1. Brainstorm
- Option A（采用）：只读分析 + 按本地 I-* 证据补 completed_issues 索引，幂等；不确定项只报告不改。
- Option B（否决）：全量平台查询自动改——凭证/网络依赖强且易误判，本轮只做可本地证明的部分并显式标注不确定。

## 2. 收敛
采用 Option A；candidate `C-20261210T051834Z-A` 进入 B2。
