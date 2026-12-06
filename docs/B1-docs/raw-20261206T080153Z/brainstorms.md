---
b1_id: B1-20261206T080153Z
phase_state: completed
source_raw: raw-20261206T080153Z
source_url: https://github.com/chatterzhao/freely/issues/4863
produced_candidate: C-20261206T080153Z-A
created_at: 2026-12-06
---

# B1_IBM: dev-loop progress 路径与 governance gate 单一契约

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/、bin/、.freely/）:
  - 机制名/字段名：`progress_paths` / `parse_progress_file` / `issue_id` / `issue_path` → `docs/system/workspace/scripts/quality/governance-merge-gate`；`docs/system/workspace/scripts/tests/test-governance-merge-gate`
  - 目录名：`_legacy-progress` / `p-I-20261206T064906Z` → `docs/B2-docs/ibm/_legacy-progress/raw-20261206T064906Z/p-I-20261206T064906Z-A.md`；`docs/B2-docs/platform-sync/p-I-20261206T064906Z-A.md`
  - skill 名/命令名：`freely-dev-loop-execution` / `pr-create-guarded` / `governance-merge-gate` → `docs/system/workspace/skills/freely-dev-loop-execution/SKILL.md`；`docs/system/workspace/commands.md`
  - raw key：`raw-20261206T080153Z` / `raw-20261206T064906Z` → `docs/B1-docs/raw-20261206T080153Z/issue.md`；上一轮 merge `fd36af6d6`
- 怀疑多份文档: 是——同一个 progress 产物同时存在「skill 指引路径」「gate 实际识别路径」「实践回流路径」，其中还有历史迁移隔离区；只读任意一份都会得出错误结论。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/quality/governance-merge-gate:1150`（`progress_paths` 仅匹配 `docs/B2-docs/ibm/_legacy-progress/.+\.md$`）（权重：门禁现状）
  - 历史局部文档: `docs/B2-docs/ibm/_legacy-progress/raw-20261206T064906Z/p-I-20261206T064906Z-A.md`（权重：兼容对象，不是新 lane 规范）
  - 当前权威恢复点: `docs/LAWS.md` §2A/§2B（progress 只跟踪 dev-loop，绑定 I-* → progress/recovery → completed）+ `docs/B1-docs/raw-20261206T080153Z/issue.md` 的独立分析（权重：应然契约）
- 矛盾清单:
  - `freely-dev-loop-execution/SKILL.md:59` 写 `docs/B2-docs/{epic-name}/p-{issue}.md`，gate 完全不识别；两份冲突，skill 已过期（afbc9607d 引入泛化路径）。
  - 上一轮同时存在 epic 级 `docs/B2-docs/platform-sync/p-I-20261206T064906Z-A.md` 与 legacy 副本，证明「按 skill 写 → 被拦 → 人工搬进 legacy」的返工是真实回路，不是单次放错。
  - `docs/system/workspace/scripts/tests/test-governance-merge-gate` 大量使用 `docs/progress/sample/p-*.md`，这些用例从未进入 `progress_paths`，因此不能作为路径契约证据。
- 二元决策: 继续（附方向）——把 progress 路径提升为 gate 可执行、skill 文本引用的单一契约；新 lane 落 `docs/B2-docs/{epic}/{story}/raw-{key}/progress/p-I-{key}-{suffix}.md`，legacy 只读兼容；不降低 owner 绑定强度。

### 外部锚点（引用原文，至少两类）

- 设计文档: `docs/LAWS.md` §2B「`progress` 只跟踪 dev-loop 中的实现、测试、阻塞、恢复与回写，不跟踪 candidate 收敛或纯 B2 文档收敛。」
- 门禁源码: `docs/system/workspace/scripts/quality/governance-merge-gate:1150`「`progress_paths: Set[str] = {p for p in changed_paths if re.match(r"docs/B2-docs/ibm/_legacy-progress/.+\.md$", p)}`」
- skill 现状: `docs/system/workspace/skills/freely-dev-loop-execution/SKILL.md:59`「仅把执行态写入 `docs/B2-docs/{epic-name}/p-{issue}.md`」
- 既有实现证据: `docs/B2-docs/platform-sync/p-I-20261206T064906Z-A.md:3-5`「`- issue_id: I-20261206T064906Z-A` / `- issue_path: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/issues/I-20261206T064906Z-A.md`」——显式 owner 绑定已经在实践中存在。
- 门禁错误文案: `docs/system/workspace/scripts/quality/governance-merge-gate:1924-1928`「carries no same-line progress artifact」
- 既有验收测试: `docs/system/workspace/scripts/tests/test-governance-merge-gate:605-609` 断言「governance-merge-gate should reject capability changes in in_dev without same-line progress」，并要求输出含 `carries no same-line progress artifact`——这条强度必须保留。

- 判定（五选一，附证据）: 实现偏差（gate 路径判据滞后于 LAWS 的职责定义与近期实践；skill 又引入了第三种泛化路径）。不是 design 本身错误，也不是文档 typo。
- 与既有断言的冲突: 有。gate 的「无同链 progress 必须拦」断言与「按 skill 写了 progress 仍被判无 progress」冲突；正确修法是改路径判据（扩大到 issue 共置 canonical 路径），不是放宽或跳过断言。
- 影响面: `governance-merge-gate` 的 `progress_paths` 判据；`freely-dev-loop-execution` skill 的情景 B；回归测试；新 lane 的 progress 落点约定。不改 review verdict、phase_state 时序、owner 解析强度。

## 0.1 全局适配反思（四问）

- Q1 类别: 流程能力（progress 证据的可发现性与 skill/gate 契约一致性）。
- Q2 职责边界: dev-loop skill 拥有「写什么、写在哪」的执行指引；governance-merge-gate 拥有「什么算同链 progress」的合并判定；LAWS §2A/§2B 拥有职责语义。最终判定归 gate，但 gate 的判据必须由可执行契约暴露给 skill 与测试共同消费。
- Q3 结构性冲突: 若按「每个文档一个工位」或「每次 progress 都走完整 IBM」字面处理，会产生反设计；本方案只新增路径识别与文档约定，不改变工位模型或治理链。
- Q4 门禁失配: 现门禁测的是「legacy 目录 + 可解析 owner」，本轮变更维度是「owner 共置 + 显式绑定」。维度不一致，因此先改判据模型（canonical 路径 + legacy 兼容），不绕过、不就地放宽 owner 检查。

## Input

- raw issue `raw-20261206T080153Z`（GitHub #4863 / Gitee IL0S5A，P1）。覆盖域：dev-loop skill 情景 B、governance-merge-gate progress 判据、回归测试、上一轮返工证据；不改 `raw-20261206T064906Z` 的实现范围。

## Problem

- 同一个 progress 产物有三套说法，导致按 skill 执行的实现 lane 在 pr-create 阶段被误拦，执行者只能靠报错反推真实落点，反复出现会诱导绕过或凑字段。

## Brainstorm

### Option A: 只改 skill，把路径改成 legacy 目录

- 优点：改动最小，立刻消除误拦。
- 缺点：把 2026-07 迁移隔离区固化成新 lane 规范，与 LAWS 的 issue 共置语义相反；未来再次迁移会重演漂移。否决。

### Option B: 只改 gate，把 canonical 路径加进正则

- 优点：修掉误拦，保留 owner 解析。
- 缺点：skill 仍写 epic 级 `p-{issue}.md`，与 canonical 仍不一致；没有单一契约，下次仍会漂。不充分。

### Option C: 单一契约 + 双路径识别 + 回归绑定（选中）

- gate 暴露 `is_progress_path()`：canonical `docs/B2-docs/<epic>/<story>/raw-<key>/progress/p-I-*.md` 与 legacy `_legacy-progress/**` 均识别；owner 解析仍要求 `issue_id`/`issue_path` 且能回溯到 candidate。
- skill 情景 B 改为 canonical 路径并显式要求 owner 绑定；测试从 skill 示例路径与 gate 谓词双向钉住。
- 优点：修根因、不降门禁、兼容历史、可回归。缺点：需要同时改 gate/skill/test 三处，但属于同一契约事务。

## Decision: Option C

- 理由：唯一同时满足「按 skill 写即可过门禁」「legacy 历史可继续读」「owner 绑定强度不降」「测试能钉住契约」的方案。
- 验收映射：raw 验收 1→canonical 路径识别；验收 2→owner 解析与 in_dev 拦截断言不变；验收 3→skill 示例与 gate 谓词一致性测试；验收 4→不触碰上一轮实现范围。

## Candidate

- candidate_id: C-20261206T080153Z-A
- status: promoted
- milestone: M-20261206T080153Z-A
- design_verdict: 实现偏差
- next_recommended_route: freely-doc-B2_IBM-execution
