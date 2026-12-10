---
b1_id: B1-20261210T050124Z
phase_state: completed
source_raw: raw-20261210T050124Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1TV1
produced_candidate: C-20261210T050124Z-A
created_at: 2026-12-10
---

# B1_IBM: I-* 模板验收章节写相对路径 verification/pre-tests.md 不可达

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（搜 docs/ bin/ .freely/）:
  - `scaffold_linked` / `meta scaffold` / `meta_scaffold` → `docs/system/workspace/scripts/lifecycle/meta_scaffold.py`（唯一生成器）
  - `见 \`verification/pre-tests.md\`` → `meta_scaffold.py:167`（硬编码正文）；全仓 154 个历史 I-* 文档同款写法
  - `pre_tests_path` / `verification_artifact_dir` → I-* frontmatter 字段（已是仓库根相对真源）
  - 测试锚点 → `docs/system/workspace/scripts/tests/test-meta-scaffold.py`
- 怀疑多份文档: 是。历史 I-* 文档（154 份）是「历史局部产物」，不作为现状基线；当前生成器是唯一真源，历史文档默认不回填。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/lifecycle/meta_scaffold.py::scaffold_linked`（权重：现状）
  - 历史局部文档: `docs/B2-docs/**/issues/I-*.md`（154 份，权重：仅背景，含旧写法）
  - 当前权威恢复点: `pre_tests_path` frontmatter 字段（仓库根相对，权重：当前真相）
- 矛盾清单: 无文档冲突。缺陷在于生成器正文硬编码相对路径，与同文档 frontmatter `pre_tests_path` 真源不一致（同文档内自相矛盾）。
- 二元决策: 继续（方向：让验收章节复用 `pre_tests_path` 真源；历史文档不批量改，只保证新建可达且有测试固定）

### 外部锚点（引用原文，至少两类）

- 实现: `meta_scaffold.py:167`「`## 验收\n\n见 \`verification/pre-tests.md\`。\n`」硬编码相对路径，未使用已接收的 `pre_tests_path` 参数（`:114`/`:136`/`:152`）
- 实现: I-* 文档所在目录是 `docs/B2-docs/{epic}/{story}/raw-{key}/issues/`，而 `verification/pre-tests.md` 相对该目录实际在 `.../raw-{key}/verification/pre-tests.md`，差两级，故相对路径不可达
- 既有验收测试: `test-meta-scaffold.py` 已断言 linked skeleton 的 frontmatter 字段（`tasks_path` 等），但未断言「验收」章节正文链接可达 → 可在此补断言
- 既有同类实现: 同文档 frontmatter 已给出 `pre_tests_path` 仓库根相对路径（真源）

- 判定（五选一，附证据）: 实现偏差——生成器已有 `pre_tests_path` 真源却未用于正文，导致正文链接与 frontmatter 不一致且不可达。
- 与既有断言的冲突: 无。补断言是加强而非放宽。
- 影响面: `freely meta scaffold linked` 生成的 I-* 正文「验收」章节；`test-meta-scaffold.py`。

## 0.1 全局适配反思（四问）

- Q1 类别: 流程能力（B2 文档生成器正文契约）
- Q2 职责边界: `scaffold_linked` 是 I-* 骨架的唯一生成器，正文链接可达性由它负责；不引入第二套路径推导
- Q3 结构性冲突: 无。按字面修不会要求「每个文档一个工位」之类反设计。
- Q4 门禁失配: 现有测试门禁不断言正文链接；本轮补测试固定，不绕过门禁、不放宽判据。

## Input

- 现象、证据、根因、影响见 `docs/B1-docs/raw-20261210T050124Z/issue.md`

## Problem

- `scaffold_linked()` 的验收章节写死相对路径 `verification/pre-tests.md`，相对 I-* 文档目录不可达，且与本文件 frontmatter 的 `pre_tests_path` 真源不一致。

## Brainstorm

### Option A: 验收章节直接用绝对（仓库根相对）`pre_tests_path`（推荐）

- `## 验收\n\n见 \`{pre_tests_path}\`。`（如 `docs/B2-docs/{epic}/{story}/raw-{key}/verification/pre-tests.md`）
- 优点：与 frontmatter 真源一字不差，任何工作目录都能解析；缺点：正文里出现较长绝对路径。

### Option B: 写相对 I-* 文档的可达路径 `../verification/pre-tests.md`

- 优点：短；缺点：仍引入第二套路径推导，跨工位/软链时易错，且与 frontmatter 不一致。

### Option C: 只改历史 154 文档，不改生成器

- 缺点：治标不治本，新建文档继续错。

## Decision: Option A

- 理由：`pre_tests_path` 已是仓库根相对真源且写入 frontmatter，正文直接复用即可彻底消除双源；不引入相对路径推导；历史文档不批量回填（避免大范围噪声 PR），仅用测试锁定新建文档行为。
- 附带：`test-meta-scaffold.py` 增加断言——`scaffold_linked(... pre_tests_path=X ...)` 的 `## 验收` 章节必须包含 X。

## Candidate

- candidate_id: C-20261210T050124Z-A
- status: promoted
- milestone: M-20261210T050124Z-A