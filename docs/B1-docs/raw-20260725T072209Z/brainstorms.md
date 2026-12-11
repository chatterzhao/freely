---
b1_id: B1-20260725T072209Z
phase_state: completed
source_raw: raw-20260725T072209Z
produced_candidate: ''
created_at: 2026-11-26
---

# B1_IBM: #4075 gate failure governance followthrough

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：issue 标题机制名 / 相关命令 / 相关 raw key 与覆盖 commit → 见下表证据。
- 三类分层：当前生效实现 = 既有 merge 后的代码；历史局部 = 本 raw 原文；权威恢复点 = develop HEAD 源码与 git log。
- 矛盾清单：raw 原文描述的缺陷在当前源码中已不存在；goal 历史「→覆盖者」标注部分不准，以源码为准。
- 二元决策：**dropped**（附覆盖者证据）。
- 外部锚点 URL：https://gitee.com/zhaoquan/freely/issues/IK3YJ0 https://github.com/chatterzhao/freely/issues/4075
- 证伪结论：若覆盖者提交被 revert 且缺陷在原测试下重新 RED，则本 dropped 判定被推翻；当前覆盖者提交仍在 develop，判定成立。

### 外部锚点（引用原文）
- 既有验收测试 / 门禁源码 / 同类实现：见「覆盖证据」表。

## 覆盖证据（先于本轮存在）
| 覆盖者 | 证据 |
|---|---|
| 见下表 | contracts/coordination/contract.yaml:20-33 含 12 类结构化失败；freely:7669-7727 blocked_reason→recovery 回流、:1130 bypass 必须 --reason、:16682-16721 与 a2a_task.py:396-422 max_retries。对应 #4151 merge 6ab036e29、#4162 merge c159e6cef。 |

## 判定
**过时/已覆盖（dropped）**：不写实现、不放宽任何门禁、不产生新 worktree。

## 0.1 四问
- Q1 类别：历史治理残留。
- Q2 职责边界：既有 merge 已拥有该能力，本 raw 不再拥有独立 scope。
- Q3 结构性冲突：若按字面实现会造第二套机制 → dropped。
- Q4 门禁失配：无门禁相关改动。
