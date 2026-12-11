---
b1_id: B1-20261210T080546Z
phase_state: completed
source_raw: raw-20261210T080546Z
source_url: https://github.com/chatterzhao/freely/issues/5256
produced_candidate: N/A (dropped: 研究结论已被 raw-20261210T102417Z / GH #5292 覆盖)
created_at: 2026-12-11
---

# B1_IBM: 研究 Freely 源码位于 docs/system/workspace 的成因与迁出可行性

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（分别搜 `docs/`、`bin/`、`.freely/`）：
  - `freely_root` / `dev_project_root` → `docs/system/workspace/scripts/runtime/network-proxy-resolver.sh`；本 raw `issue.md`；平台 GH #5292 / #5293 / #5294
  - `docs/system/workspace` / 能力目录归属 → `docs/CROSS_PLATFORM_CONTRACT.md`；`docs/LAWS.md`；`docs/CONSTITUTION.md`；`docs/system/workspace/README.md`；`docs/system/workspace/hooks/README.md`
  - `wt-adopt-pr` / 根路径相对层级 → `docs/system/workspace/scripts/worktree/wt-adopt-pr`；`docs/system/workspace/scripts/runtime/merge_lane.py`；`docs/milestones.md`；`docs/system/workspace/scripts/tests/test-wt-adopt-pr.py`
  - `SELF_ROOT` / `FREELY_HOME` / `PROJECT_ROOT` → `docs/system/workspace/scripts/runtime/freely`；`sse-watchdog.sh`；`ai-cli`；`split-plan.md`；`.githooks/pre-commit`
  - raw key 族 `20261210T080546Z` / `20261210T102417Z` / `20261210T102458Z` / `20261103T132614Z` → 本 raw `issue.md`；`docs/B1-docs/raw-20261210T102417Z`（平台侧，本地未物化）；`docs/milestones.md`
- 怀疑多份文档：是。该议题横跨「能力目录归属设计说明」「scan / platform-roles 当前实现」「历史 pre-brainstorm 决策记录」三类文档；只读其中一份会误判「源码在 docs 内是历史垃圾」。
- 三类分层表：
  | 文档 | 层 | 权重 |
  |---|---|---|
  | `docs/pre-brainstorms/20260306-0248--issue-brainstorm-routing-guard/brainstorms.md:86-100` | 当前权威恢复点（设计原则） | 现状真相：明确 `docs/system/workspace/` 是能力统一入口 |
  | `docs/system/workspace/scripts/runtime/freely`（薄投影） + `projection.lock`（82 条投影） + `docs/system/workspace/package-allowlist.txt` | 当前生效实现 | 现状真相：源码真源与安装树同构 |
  | `docs/B1-docs/raw-20261210T102417Z/issue.md`（GH #5292） | 当前权威恢复点（待决策 owner） | 全局根路径统一方案在这里收敛 |
  | `docs/B1-docs/raw-20261103T132614Z/issue.md` 中的 75:14 统计 | 历史局部文档 | 仅背景，比例已扩大到 91:16 |
- 矛盾清单：
  - 「打包后源码就不在 docs 内」的假设与实测冲突。实测 `/root/.freely/versions/latest/` 顶层 `bin/ contracts/ docs/ templates/`，`docs/system/workspace/scripts/runtime/freely` 存在——假设**不成立**，源码树与安装树同构。
  - `network-proxy-resolver.sh:19` / `platform-roles.sh:13` 按 BASH_SOURCE 上溯 4 层（落到 `<repo>/docs`），`freely:32` 上溯 5 层——同一「根」概念出现两种解析深度（`raw-20261210T102458Z`）。
  - `$SELF_ROOT/docs/system/workspace` 与 `$project/docs/system/workspace` 的分裂仍未解决，且比例从 75:14 扩大到 91:16。
- 二元决策（Decision）：**dropped**。本 raw 是纯研究/决策记录，其结论是「原始设计在当时合理，物理搬迁是正式 B1 重构评审而非立即动作；根路径语义必须与目录问题一起决策」。该决策的 owner 是 `raw-20261210T102417Z`（GH #5292），本地尚无 I-* owner。本 raw 的诉求已被该覆盖者承接，按 B1 dropped 语义收敛，研究结论全文留在本记录并镜像到双平台，避免工位删除后证据丢失。

### 平台 open issue 广搜 + 多 issue 治理

- 执行 `platform-adapter.py search-all freely_root dev_project_root`，逐平台结果：
  | platform | issue_id | title | state | 命中关键词 |
  |---|---|---|---|---|
  | github | 5292 | [RAW-20261210T102417Z] refactor: 根路径统一为 freely_root / dev_project_root | OPEN | freely_root, dev_project_root |
  | github | 5293 | [RAW-20261210T102458Z] fix: network-proxy-resolver 与 platform-roles 根路径少走一层致静默降级 | OPEN | freely_root, dev_project_root |
  | github | 5294 | [RAW-20261210T102516Z] fix: sync-tooling 自举时对 config.toml 与 agent-roles.toml 同文件 cp 致终止 | OPEN | freely_root, dev_project_root |
  | gitee | (本 raw IL1W6C 及同族) | — | OPEN | docs/system/workspace |
  - 两个平台均返回 `ok`（gitee 本 raw 已确认存在，github 已确认 #5256 存在），无 `unknown`。
- issue 即 claim 验证：本 raw 的核心断言「源码在 docs 内是刻意设计、打包后仍在 docs、迁出需正式 B1 评审」→ 可证伪断言「当前 develop 已把源码迁出 docs 或已确立新目录布局」→ **未被推翻**：`projection.lock` 仍为 82 条 docs→bin/hooks/agents 投影，`bin/freely` 仍按 docs 路径解析，GH #5292 仍 OPEN/proposed。断言成立，但「怎么办」的 owner 是 #5292。
- 多 issue 治理表：
  | 命中 issue | 与本 raw 关系 | 治理动作 |
  |---|---|---|
  | GH #5292 / raw-20261210T102417Z | 全局根路径决策 owner，覆盖「目录与根路径必须一起决策」 | dropped 本 raw，引用其 URL；不另开平行工位 |
  | GH #5293 / raw-20261210T102458Z | 根路径解析深度 bug，是本 raw 所述脆弱性的具体实例 | 保留独立 issue，依赖排序指向 #5292 的统一方案 |
  | GH #5294 / raw-20261210T102516Z | 自举下路径解析相关，范围不同 | 保留独立 issue，部分覆盖，写交叉引用 |
- 治理动作追问：本 raw 的治理动作是 **dropped + 双平台 comment 留证**，覆盖者证据为 GH #5292 URL 与本 raw 的「关联（复盘补充）」原文；保留 #5293/#5294 为独立依赖排序项。

### 外部锚点（引用原文，≥2 类）

1. 设计文档：`docs/pre-brainstorms/20260306-0248--issue-brainstorm-routing-guard/brainstorms.md:86-100`「路径归属总原则：`docs/system/workspace/` 是 Freely 对外暴露工作能力的统一入口；agents/skills/scripts/hooks 都应在 system/workspace 下有清晰归属或映射；`bin/`、`.githooks/` 等运行时位置不应作为主定义源，而应视为安装或投影后的落点」。
2. 既有同类实现 / commit：`a79782bdf`（refactor: move runtime sources into workspace scripts）把 369 行 `bin/freely` 拆成薄投影，真源移到 `docs/system/workspace/scripts/runtime/freely`。
3. 门禁源码 / 配置约束：`projection.lock` 82 条投影（bin 72 / hooks 8 / agents 2），每条 source 均为 docs 路径；`docs/system/workspace/package-allowlist.txt` 按 docs 路径列举；`.githooks/pre-commit` 包装层回退到 `$FREELY_HOME/docs/system/workspace/hooks/<name>.sh`。
4. 覆盖者 issue：`docs/B1-docs/raw-20261210T102417Z/issue.md`（GH #5292）「收敛为 `freely_root` / `dev_project_root`，并要求自举时语义仍然正确」。
5. 实测验收：打包版 `/root/.freely/versions/latest/` 顶层仅 `bin/ contracts/ docs/ templates/`，`docs/system/workspace/scripts/runtime/freely` 存在——「打包后不在 docs 内」假设被推翻。

- 判定（五选一，附证据）：**设计正确（但成本显性化）**——原始设计解决了「能力真源与安装落点分裂」，不是历史垃圾；近千文件硬编码同一前缀、相对层级反复出错是维护成本，不是设计本身的错误。物理搬迁属于新的 B1 重构评审，不是本 raw 要立即交付的实现。
- 二元决策：**dropped**——诉求（研究与决策记录）已由本记录完整承载，后续决策 owner 是 GH #5292 且无 I-* owner；本 raw 不进入 B2/dev。
- 与既有断言的冲突：无。dropped 不改任何门禁/契约；被覆盖者 #5292 仍是开放研究项，本 raw 的关闭不降低能力。
- 影响面：仅本 raw 的生命周期终结（本地 B1 记录 + 双平台 comment 留证 + doing 释放）；不改 `projection.lock`、不改目录布局、不改 `freely check-bin-projection` / package-runtime-file-parity 门禁。

## 0.1 全局适配反思（四问）

- Q1 类别：治理元数据修复（研究型 raw 的终态收敛与证据持久化），非生命周期变更、非副本传播、非流程能力。
- Q2 职责边界：目录/根路径决策的唯一 owner 是 `raw-20261210T102417Z`（GH #5292）；`docs/system/workspace` 能力目录归属由 CONSTITUTION / LAWS / pre-brainstorm 设计原则共同拥有；本 raw 不持有实现职责。
- Q3 结构性冲突：按字面「立即物理搬迁」会要求近千文件同步改路径前缀 + 全部投影/门禁/兼容层重构，且会把 #5293 的根路径解析 bug 二层化——这是反设计。正确做法是改问题定义：把决策收束到 #5292，本 raw 只留研究结论。
- Q4 门禁失配：closeout gate 要求 dropped 具备已提交 B1 终态记录 + 覆盖者证据 URL，本记录满足；不绕过、不放宽任何门禁，也不使用 `FREELY_SKIP_IBM_GATE` 把它当 doc-only 处置态。

## Input

- `docs/B1-docs/raw-20261210T080546Z/issue.md`（本 raw，GitHub #5256 / Gitee IL1W6C，P1，纯研究/决策记录，明确「不实现」）

## Problem

-  dogfood 中发现 `wt-adopt-pr` 根路径 bug（raw-20261210T080526Z），引出三个待澄清问题：源码为何在 `docs/system/workspace/`、打包后是否仍在、能否/应否迁出。本 raw 负责研究与决策记录，不负责实现。

## Research

- 现状核实：源码在 docs 内是刻意设计（pre-brainstorm 路径归属总原则 + commit a79782bdf）；打包后源码树与安装树同构（实测 `/root/.freely/versions/latest/`）；迁移规模约 833 个脚本引用 + 92 skills + 39 hooks + 23 agents + 82 条投影。
- 脆弱性实证：`wt-adopt-pr` 相对层级少退一级；`network-proxy-resolver.sh` / `platform-roles.sh` 上溯 4 层而 `freely:32` 上溯 5 层；`$SELF_ROOT/...` 与 `$project/...` 分裂比例 75:14 → 91:16。
- 关键约束：若决定移动，必须二选一兼容策略（保留 thin re-export 兼容层 / 版本化硬切换 + 迁移脚本），并区分 Freely 安装根与用户项目根；移动本身不能成为修复 `wt-adopt-pr` 类 bug 的借口。
- 关联决策：全局根路径统一方案由 `raw-20261210T102417Z`（GH #5292）承载；「目录是否合理」与「根路径如何命名/解析」必须一起决策。

## Brainstorm

### Option A: 立即物理搬迁到顶层 `freely/` 或 `runtime/`

- 收益：消除近千文件共享 docs 前缀的认知负担；`src/` 已被前端占用不宜复用。
- 成本：833+ 文件引用面 + 82 条投影 + package-allowlist + .githooks 回退路径 + skills/agents 相对引用 + 测试 `parents[N]` 全部同步；需兼容旧 FREELY_HOME 与用户项目 hook 回退；与根路径统一决策耦合。
- 结论：净收益未证明，且本 raw 明确「不实现」，不应在本工位承诺。

### Option B: 维持现状，仅修复具体路径解析 bug

- 收益：最小改动；#5293 / wt-adopt-pr 类 bug 可独立修复。
- 成本：docs 同时承载治理文档与可执行源码的认知负担仍在；分裂比例继续扩大。
- 结论：能止血但不能解决「目录 + 根路径必须一起决策」的根本问题。

### Option C（采用）: 研究结论落 B1 记录，决策收束到 GH #5292，本 raw dropped

- 收益：忠实于本 raw「只做研究与决策记录、不实现」的边界；研究证据以 brainstorms + 双平台 comment 持久化；不产生与 #5292 平行的第二套语义；不绕过任何门禁。
- 成本：需要把研究结论显式镜像到双平台，并确认 #5292 的 worker 能看到这些证据。
- 结论：唯一同时满足「原始设计判定正确」「根路径 owner 唯一」「本 raw 不实现」三项约束的选项。

## Decision: Option C — dropped

- 理由：本 raw 的交付物是研究/决策记录，已由本 brainstorms 完整承载；后续决策 owner 是 `raw-20261210T102417Z`（GH #5292），本地无 I-* owner，符合 B1 dropped 的「诉求已被其它 issue 覆盖且无 I-* owner」条件。研究结论按纪律镜像到双平台，工位删除后不丢证据。
- 不做：不开 I-* issue、不进入 B2、不物理搬迁、不修改门禁或投影。

## Candidate

- candidate_id: C-20261210T080546Z-A
- status: dropped
- milestone: M-20261210T080546Z-A
- 覆盖者: raw-20261210T102417Z / https://github.com/chatterzhao/freely/issues/5292
