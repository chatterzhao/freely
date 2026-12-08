---
b1_id: B1-20261104T080152Z
phase_state: completed
source_raw: raw-20261104T080152Z
produced_candidate: C-20261104T080152Z-A
created_at: 2026-12-08
---
# B1_IBM: 生成的 AGENTS 引导文本注入错误合并链

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 命令/生成器: `ensure_project_agents_md` → docs/system/workspace/scripts/runtime/freely:8784
  - 模板真源: `AGENTS.md.example` → docs/system/workspace/AGENTS.md.example
  - 合并链/门禁: `test-pre-merge` / `pr-merge-guarded` / `合并链` → docs/LAWS.md:52-54, AGENTS.md:100-105
  - 测试守卫: `test-guidance-text-single-source.py`, `test-example-runtime-parity.py`
- 怀疑多份文档: 是——生成路径有两处真源：① `AGENTS.md.example`（新项目 cp）② runtime/freely 内联 heredoc（已有 AGENTS.md 追加），二者可能漂移。
- 三类分层表:
  - 当前生效实现: docs/system/workspace/scripts/runtime/freely:8784 `ensure_project_agents_md` 内联 heredoc（权重：现状，真正写入已有项目）
  - 历史局部文档: 已废弃 skill 名 `freely-fix-execution` / `freely-feature-execution`（权重：仅背景，已被 `freely-workflow-guarded-execution` 取代）
  - 当前权威恢复点: docs/LAWS.md:52-54（权重：当前真相，明确 `test-pre-merge-*` 不得作为 develop merge source）
- 矛盾清单: runtime 内联模板写 `合并链: fix/feature → test-pre-merge-* → develop`，与 LAWS:53「`test-pre-merge-*` 本身不得作为 develop merge source」直接冲突；AGENTS.md.example 已用正确 guarded 链，二者不一致。
- 二元决策: 继续（修内联模板使其与 LAWS/example 对齐，并加回归测试；已废弃 skill 名已在此前修复，本次补齐合并链残留）。

### 外部锚点（引用原文，至少两类）:
- 设计文档: docs/LAWS.md:53「`test-pre-merge-*` 本身不得作为 develop merge source」
- 设计文档: AGENTS.md:100-105「fix/* → develop；feature/* → develop；hotfix/* → main + develop」
- 既有验收测试: test-guidance-text-single-source.py「不得出现 retired skill 名 / `--skill`」
- 门禁源码: runtime/freely:8784 `ensure_project_agents_md` 内联模板即生成文本真源
- 判定（五选一）: 实现偏差——生成器实现与其应遵循的 LAWS 合并链契约不一致（非设计错，是残留旧文本）。
- 与既有断言的冲突: 有；以 LAWS 为准，须改 runtime 内联模板；example 已正确无需改。
- 影响面: 所有执行 `freely init` / 追加 AGENTS.md 的项目生成文本；无运行时行为改变，仅引导文本。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（生成引导文本正确性）。
- Q2 职责边界: 引导文本单一真源由 AGENTS.md.example + runtime 内联模板共同构成；本 issue 只对齐合并链语义，skill 集合由既有 test-guidance-text-single-source 守。
- Q3 结构性冲突: 无——仅修正文本，未要求反设计。
- Q4 门禁失配: 现门禁只校验 example↔AGENTS.md parity 与 retired skill 名，未校验内联模板合并链；本次新增回归测试补齐该维度，非放宽。

## Input
- raw-20261104T080152Z：生成的 AGENTS 仍注入已废弃的 skill 名与参数（GitHub #4174 / Gitee IKSWC2）。
- 复核：已废弃 skill 名与 `--skill` 已在历史提交移除（re-grep 零命中）；残留缺陷为内联模板合并链仍把 `test-pre-merge-*` 当 develop merge source。

## Problem
`ensure_project_agents_md` 追加的内联模板写 `合并链: fix/feature → test-pre-merge-* → develop`，教错流程：`test-pre-merge-*` 是一次性测试沙箱，绝不能作为 develop 的 merge source（LAWS:53）；且模板未写 guarded 合并命令。

## Brainstorm
### Option A: 仅改内联模板一行（最小）
把合并链改为 guarded 链并注明 test-pre-merge 仅提供证据。风险：无回归守卫，未来易漂移。
### Option B: 改模板 + 新增生成物一致性回归测试（推荐）
Option A + 新增 `test-agents-md-merge-chain.py`，检查 runtime 内联模板与 example 均不含「test-pre-merge → develop」错链、且含 guarded 链与现存 skill 名；接入 bin/test-all CI_CORE。
### Option C: 让生成器直接引用 example 单一真源（重构）
把追加段改为读 example 对应 section。改动面大、易破坏现有 append 语义，超出本 fix 边界，否决。

## Decision: Option B
- 理由: 修根因（文本漂移）+ 加守卫（防回归），面小、可测、切合 LAWS。

## Candidate
- candidate_id: C-20261104T080152Z-A
- status: promoted
- milestone: M-20261104T080152Z-A
