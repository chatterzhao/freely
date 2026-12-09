---
b1_id: B1-20261209T032410Z
phase_state: completed
source_raw: raw-20261209T032410Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1J1S
produced_candidate: C-20261209T032410Z-A
created_at: 2026-12-09
---

# B1_IBM: 治理文档与能力真源漂移（AGENTS.example / ibm-framework / project-docs）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - `AGENTS.md.example` / `example-runtime-parity` / `ensure_project_agents_md` → 命中 `docs/system/workspace/AGENTS.md.example`、`docs/system/workspace/scripts/tests/test-example-runtime-parity.py`、`docs/system/workspace/scripts/tests/test-agents-md-merge-chain.py`
  - `project-docs` / `能力索引` / `能力面` → 命中 `docs/project-docs/README.md`、`docs/B2-docs/docs/project-docs/`（raw-20261208T152050Z）、`docs/system/workspace/scripts/tests/test-project-docs.py`
  - `ibm-framework` / `B2 物化` / `I-* 物化目录` → 命中 `docs/system/workspace/ibm-framework.md`、`docs/LAWS.md` §2C
- 怀疑多份文档: 是——`AGENTS.md`（根，较新真源）与 `docs/system/workspace/AGENTS.md.example`（模板，滞后）；`ibm-framework.md` 内部对 I-* 物化目录自相矛盾。
- 三类分层表:
  - 当前生效实现（权重：现状）: 根 `AGENTS.md`；`docs/system/workspace/ibm-framework.md`（其余章节）；`docs/project-docs/README.md`（现状内容但链接断）
  - 历史局部文档（权重：仅背景）: `docs/system/workspace/AGENTS.md.example`（滞后模板）；`docs/B2-docs/docs/project-docs/raw-20261208T152050Z/*`（prior index 立项记录）
  - 当前权威恢复点（权重：判据）: `docs/CONSTITUTION.md` §5 基线结构、`docs/LAWS.md` §2C（I-* 物化到 `docs/B2-docs/{epic}/{story}/raw-{raw key}/issues/`）、`check-epics-map`（story↔SVG 对齐）
- 矛盾清单:
  1. `AGENTS.md.example` 不具备根的 4 处较新内容（check-cross-platform 速查行 / CROSS_PLATFORM_CONTRACT 权威第 5 条 / `wt-close --raw-key` / `freely-package`）——example 过期。
  2. 根 `AGENTS.md` 仓库分层清单 `docs/B2-docs/` 重复两次——排版残留。
  3. `ibm-framework.md:149` 称 I-* 物化到 `docs/B1-docs/`，与 `docs/LAWS.md` §2C 及同文件 243/272/291 行（均指向 `docs/B2-docs/`）冲突——单行笔误。
  4. `docs/project-docs/README.md` 内 `bin/issue-sync`、`docs/system/.../platform-adapter.py`、`templates/...`、`docs/system/workspace/skills/` 等路径缺 `../` 前缀，从 `docs/project-docs/` 解析断链；且该目录未登记进 AGENTS/README/CONSTITUTION 三处分层。

### B0 前置扩展：平台 open issue 广搜

- 平台 open issue 广搜表: `platform-adapter.py search-all` 调用抛 `AttributeError: 'str' object has no attribute 'get'`（工具级错误）→ GitHub/Gitee 均为 **unknown**，不得当作「无命中」。同一 raw 已由 `wt-claim-decision` 与本次平台清单确认无重复治理 issue（本 raw 即唯一 owner）。
- issue 即 claim: 本 raw 的 claim「治理文档已漂移」已由本地逐行 diff 与路径解析验证（见矛盾清单），孤证已补强为多文件交叉。
- 多 issue 治理表: 与 raw-20261208T152050Z（project-docs 立项）为「部分覆盖」关系——本 raw 修复其 README 链接与登记缺口，不重做索引；其余 AGENTS 相关 issue 无，本 raw 继续作为唯一 owner。
- 治理动作: **继续**（docs-only 对齐修复），不 absorbed / 不 dropped。
- 二元决策: 继续——回写真源（证据 https://gitee.com/zhaoquan/freely/issues/IL1J1S）

### 外部锚点（引用原文，至少两类）

1. 设计文档 `docs/LAWS.md` §2C：「物化到 `docs/B2-docs/{epic}/{story}/raw-{raw key}/issues/`」——I-* 物化目录唯一真源，ibm-framework.md:149 与它冲突。
2. 既有验收测试 `docs/system/workspace/scripts/tests/test-example-runtime-parity.py`（AT-003 check_agents）：「AGENTS.md.example -> AGENTS.md」parity 不变式——本次把该检查从「H2 标题+锚点」加强为「逐字对齐」，直接钉住漂移。
3. 门禁源码 `bin/check-epics-map`（projection_verify/check-epics-map）：「SVG 与 docs/B2-docs/ 目录树对齐」——project-docs 注册后 story 归属需保持可检索。
4. 既有同类实现 `docs/B2-docs/docs/project-docs/raw-20261208T152050Z/issues/I-20261208T152050Z-A.md`：project-docs 索引的立项 owner，本 raw 为其收口补丁。

### 判定（五选一）

**实现偏差**（文档副本/索引偏离能力真源，无需改设计，只需把文档对齐真源）。附证据：根 AGENTS.md 是现状真源（含 check-cross-platform、CROSS_PLATFORM_CONTRACT、`wt-close --raw-key`、`freely-package`），example 滞后 4 处；`docs/B2-docs/` 是 I-* 物化唯一真源，ibm-framework 单行笔误为旧值；project-docs 索引存在但链接与登记未随创建落地。

### 与既有断言的冲突

无。AGENTS.md.example 是模板副本（无独立语义），对齐不会与任何「必须拒绝/必须阻止」断言冲突；project-docs 登记与链接修复不触碰门禁判据。

### 影响面

- 契约/门禁：不改门禁判据；仅加强 `test-example-runtime-parity.py`（agents 检查）与 `test-project-docs.py` 的断言覆盖，属测试补强。
- 文档：AGENTS.md、AGENTS.md.example、ibm-framework.md、project-docs/README.md、README.md、CONSTITUTION.md §5。

## 0.1 全局适配反思

- Q1 类别: 治理元数据修复（docs-only）。
- Q2 职责边界: `AGENTS.md.example` 真源即根 `AGENTS.md`（由 parity 测试消费）；`I-*` 物化目录真源为 `docs/LAWS.md` §2C；project-docs 索引真源为其 README + 立项记录。修复即「让副本回指真源」，不另造真源。
- Q3 结构性冲突: 无——不要求「每份文档一个工位」；一次性对齐即可。
- Q4 门禁失配: 无——现有 parity/epics-map 门禁与本次变更维度（内容对齐/链接可解析）一致，只需补强断言。

## 1. 研究

- 根因：`AGENTS.md.example` 是根 `AGENTS.md` 的模板副本，但根更新 4 处后未回写 example；`ibm-framework.md:149` 单行笔误；project-docs 索引（raw-20261208T152050Z）落地后未完成「登记进分层 + 相对链接」收尾。
- 方案（唯一，无需发散）：以根 AGENTS.md 为真相回写 example（逐字对齐）；删重复目录行；修 ibm-framework 物化目录；修 project-docs 链接并登记进 AGENTS/README/CONSTITUTION；补强两处测试断言以钉住回归。

## 2. 决策

- continue → candidate C-20261209T032410Z-A（promoted）→ B2 物化 I-20261209T032410Z-A。