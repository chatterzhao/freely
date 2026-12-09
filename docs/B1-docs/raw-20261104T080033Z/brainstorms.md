---
b1_id: B1-20261104T080033Z
phase_state: completed
source_raw: raw-20261104T080033Z
source_url: https://gitee.com/zhaoquan/freely/issues/IKSWAQ
produced_candidate: C-20261104T080033Z-A
created_at: 2026-11-04
---

# B1_IBM: A2A 设计文档与实现状态对齐

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

| 关键词族 | 关键词 | 命中 |
|---|---|---|
| 文档名 | `protocol-design.md`、`agent-card-schema.md`、`exit-kind-mapping.md` | `docs/system/workspace/a2a/` 三个文件 |
| 机制名 | `实现状态`、`Agent Card JSON Schema`、`exit_kind`、`A2A Task state` | 同上；`docs/system/workspace/scripts/runtime/freely:11795-16032` |
| 命令/门禁名 | `a2a-exit`、`test-all`、`--ci` | `bin/test-all`、`.gitee-ci.yml`、`docs/system/workspace/scripts/runtime/a2a_task.py` |
| raw key | `raw-20261104T080033Z`、相关 A2A issue | `docs/B2-docs/a2a/**` 历史条目 |

- 怀疑多份文档：是。`docs/B2-docs/a2a/**` 有历史设计条目，`docs/system/workspace/a2a/` 是当前能力真源；历史文档只作背景。
- 三类分层表：当前实现真源 `docs/system/workspace/a2a/` + `docs/system/workspace/scripts/runtime/a2a/`；历史局部 `docs/B2-docs/a2a/ibm/_legacy*`；权威恢复点 `a2a_server.py` / `a2a_client.py` / `a2a_registry.py` 与 `exit-kind-mapping.md`。
- 矛盾清单：`protocol-design.md:250-258` 多数实现状态未勾选，但 `a2a_server.py`、`a2a_client.py`、`a2a_registry.py`、`test_a2a.py` 已存在；`agent-card-schema.md` 把 schema 内嵌在 Markdown，无机器校验；文档称 `exit_kind` 废弃，但 runtime 仍有 `exit_kind` 内部参数（语义不同，需澄清）。
- 二元决策：继续（文档对齐 + 独立 schema + CI 契约测试）。不 dropped：无覆盖者。

### 外部锚点（引用原文）

- 设计文档：`docs/system/workspace/a2a/protocol-design.md:250-258`「## 实现状态 … [ ] A2A Server 实现 (Worker 端) / [ ] A2A Client 实现 (Manager 端) / [ ] 集成测试」。
- 既有同类实现：`docs/system/workspace/scripts/runtime/a2a/a2a_server.py`、`a2a_client.py`、`a2a_registry.py`、`test_a2a.py` 均已落地。
- 门禁源码/配置：`.gitee-ci.yml`「bash bin/test-all --ci」——CI  executes tracked tests。
- 既有验收测试：`docs/system/workspace/scripts/tests/test-config-schema-validation.py` 表明 schema 校验是既有模式。
- 配置约束：`docs/system/workspace/a2a/exit-kind-mapping.md:5`「旧 `exit_kind` 已废弃」，而 `runtime/freely:11795` 仍用 `exit_kind` 作为 loop-guard 参数。

- 判定（五选一）：**bug（文档与实现漂移）**。设计本身合格，文档滞后。
- 与既有断言的冲突：无。改文档与新增测试，不删既有断言。
- 影响面：A2A 能力文档、新增 schema 文件、CI 契约测试。

## 0.1 全局适配反思（四问）

- Q1 类别：治理元数据修复 + 流程能力（文档契约可校验）。
- Q2 职责边界：runtime 拥有 A2A 实现；文档拥有状态声明；新增测试只校验一致性，不改 runtime 语义。
- Q3 结构性冲突：若把每个文档条目都建成独立 schema 真源会碎片化；只在 Agent Card schema 拆一份机器可读文件。
- Q4 门禁失配：现有门禁不校验文档状态与代码符号；先补契约测试再纳入 CI。

## Input / Brainstorm / Decision

- Input：raw issue 列出四类文档漂移。
- Option A：仅勾选状态清单（最小但不可持续）。
- Option B：勾选 + 独立 schema + 契约测试（可防回归）。
- Option C：改 runtime 迎合文档（拒绝：实现已落地，文档应跟代码）。
- Decision：Option B。

## Candidate

- candidate_id: C-20261104T080033Z-A
- status: promoted
- milestone: M-20261104T080033Z-A
- promoted_issue_id: I-20261104T080033Z-A
