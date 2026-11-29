---
b1_id: B1-20260715T152714Z
phase_state: completed
source_raw: raw-20260715T152714Z
produced_candidate: ''
created_at: 2026-11-26
---

# B1_IBM: #3918 inject recovery context into manager prompt

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：issue 标题机制名 / 相关命令 / 相关 raw key 与覆盖 commit → 见下表证据。
- 三类分层：当前生效实现 = 既有 merge 后的代码；历史局部 = 本 raw 原文；权威恢复点 = develop HEAD 源码与 git log。
- 矛盾清单：raw 原文描述的缺陷在当前源码中已不存在；goal 历史「→覆盖者」标注部分不准，以源码为准。
- 二元决策：**dropped**（附覆盖者证据）。

### 外部锚点（引用原文）
- 既有验收测试 / 门禁源码 / 同类实现：见「覆盖证据」表。

## 覆盖证据（先于本轮存在）
| 覆盖者 | 证据 |
|---|---|
| 见下表 | freely:17178-17455 `_append_worker_fleet_status_if_needed()` 从 scan + agent_working + git worktree + A2A working 任务组装恢复上下文并附委派规则；调用点 :20920,20988；commit c6b2baf97/73081e68b。 |

## 判定
**过时/已覆盖（dropped）**：不写实现、不放宽任何门禁、不产生新 worktree。

## 0.1 四问
- Q1 类别：历史治理残留。
- Q2 职责边界：既有 merge 已拥有该能力，本 raw 不再拥有独立 scope。
- Q3 结构性冲突：若按字面实现会造第二套机制 → dropped。
- Q4 门禁失配：无门禁相关改动。
