---
b1_id: B1-20261212T081731Z
phase_state: completed
source_raw: raw-20261212T081731Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL2BHB
produced_candidate: C-20261212T081731Z-A
created_at: 2026-12-12
---

# B1_IBM: 重命名 skill freely-test-execution → freely-test-GREEN-execution

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  1. 命令/skill 名族: `freely-test-execution` / `freely-test-RED-execution` / `freely-test-GREEN` → 命中 `docs/system/workspace/skills/{freely-test-execution,freely-test-RED-execution}/SKILL.md`、`skill-map.yaml`、`AGENTS.md`、`agents/agent-roles.toml`、`agents/worker-agent.md`、`skills/freely-workflow-guarded-execution/SKILL.md`、`three-loop-capability-lifecycle.md`、`scripts/runtime/freely`、`scripts/runtime/task-lifecycle-scan.py`、`scripts/worktree/*`、`templates/AGENTS.project.md.template`
  2. 元数据族: `loop: green` / `loop: red` / `"green":` / `"red":` → `skill-map.yaml`（loop 映射表）、各 SKILL.md frontmatter
  3. 语义族: `test-GREEN` / `GREEN 阶段` / `RED/GREEN` / `TDD GREEN` → `freely-test-execution/SKILL.md` 正文（自称 test-GREEN）
- 怀疑多份文档: 是——命名信息分散在 skill 目录 / frontmatter / skill-map / AGENTS / workflow 全链路 / runtime 脚本提示串 / 历史 B1·B2 记录，存在遗漏或失配风险。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/skills/freely-test-execution/SKILL.md`（frontmatter name + `loop: green`）、`skill-map.yaml`（skill key + `"green":` 映射）——权重：现状真源
  - 历史局部文档: `docs/B1-docs/raw-*/**`、`docs/B2-docs/**/verification|code-reviews|progress`——权重：仅背景，不能当现状
  - 当前权威恢复点: `docs/system/workspace/agents/agent-roles.toml`（worker skills 列表）、`skills/freely-workflow-guarded-execution/SKILL.md`（全链路）——权重：当前真相
- 矛盾清单: 无实质冲突；唯一不对称——RED skill 名带 `RED`，GREEN skill 名不带 `GREEN`（仅靠 `loop: green` 元数据区分）。历史记录中旧名/新名会短暂共存（本 issue 统一，测试证据 `.log` 保留旧名）。
- 二元决策: 继续（方向：将 GREEN skill 重命名为 `freely-test-GREEN-execution`，与 RED 对称，并同步全部引用）

### 外部锚点（引用原文，至少两类）
- 设计/元数据文档: `docs/system/workspace/skills/skill-map.yaml`「"red": "freely-test-RED-execution"」/「"green": "freely-test-execution"」——明确红绿配对，但命名不对称。
- skill frontmatter: `docs/system/workspace/skills/freely-test-execution/SKILL.md`「loop: green」/ 描述「TDD GREEN 阶段」；`freely-test-RED-execution/SKILL.md`「loop: red」。
- 既有验收/门禁: `bin/check-skill-frontmatter` 输出「skill-frontmatter: ok (33 skills, 12 loops)」——校验目录名==frontmatter name==loop 注册，重命名必须保持该不变量。
- 既有同类实现: RED skill 命名为 `freely-test-RED-execution`——GREEN 应对称。
- 判定（五选一，必须给证据）: **设计不完整**（命名不对称、缺 GREEN 标识；功能与 loop 语义本身正确）。
- 与既有断言的冲突: 无（不改变 loop 语义、不改变 skill 职责，仅命名对称化）。
- 影响面: skill 目录名、frontmatter `name`、`skill-map.yaml`（key + `"green"` 映射 + keep_separate 列表）、`AGENTS.md`、`agents/agent-roles.toml`、`agents/worker-agent.md`、workflow skill 全链路、runtime 脚本提示串、`three-loop-capability-lifecycle.md`、`templates/AGENTS.project.md.template`、各 SKILL.md 交叉引用。

## 0.1 全局适配反思（四问）
- Q1 类别: 治理元数据修复 / 流程能力（skill 命名一致性）
- Q2 职责边界: 与 `check-skill-frontmatter` 门禁共享"命名一致"职责；最终判定权在 skill 真源（目录 + frontmatter + skill-map），非历史文档。
- Q3 结构性冲突: 否——仅为标识符重命名，不产生"每 skill 一工位""每次同步走 IBM"这类反设计。
- Q4 门禁失配: 门禁测"目录名==name==loop 注册"，本变更正是维持该维度；一致，无需改判据模型。

## Input
- raw-20261212T081731Z（gitee #IL2BHB / github #5512），kind: fix，severity: P2

## Problem
- RED/GREEN 两个 TDD 阶段 skill 命名不对称：RED 名含 `RED`，GREEN 仅靠 `loop: green` 元数据识别，名字层面看不出红绿配对，增加心智负担。

## Brainstorm
### Option A: 仅文档备注（在 SKILL.md 说明 GREEN 阶段），不改名
- 优点：零改动风险。缺点：名字仍不对称，认知负担未根本降低；与 RED 命名惯例不一致。
### Option B: 重命名 `freely-test-execution` → `freely-test-GREEN-execution` 并同步全部引用（推荐）
- 优点：命名对称、名实一致、门禁不变量保持。缺点：跨多处引用需一次改全；历史测试证据 `.log` 保留旧名。
### Option C: 反向把 RED 改名（如 `freely-test-execution-red`）求对称
- 优点：也能对称。缺点：RED 名已被大量引用且语义清晰，改动面更大、收益更低。

## Decision: Option B
- 重命名 GREEN skill 为 `freely-test-GREEN-execution`，同步目录 / frontmatter / skill-map / 文档 / 脚本；保持 `check-skill-frontmatter` 通过；历史证据 `.log` 不改。

## Candidate
- candidate_id: C-20261212T081731Z-A
- status: promoted
- milestone: M-20261212T081731Z-A
