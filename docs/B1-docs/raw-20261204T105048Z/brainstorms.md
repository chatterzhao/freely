---
b1_id: B1-20261204T105048Z
phase_state: completed
source_raw: raw-20261204T105048Z
source_url: https://github.com/chatterzhao/freely/issues/4830
produced_candidate: C-20261204T105048Z-A
created_at: 2026-12-04
---

# B1_IBM: Freely 自举收口一致性

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

**关键词族表（≥3 组）**

| 组 | 关键词 | 主要命中 |
|---|---|---|
| 元数据脚手架 | `meta scaffold`, `LEGAL_PHASE`, `schema_version`, `linked` | `scripts/lifecycle/meta_scaffold.py`、`scripts/quality/governance-merge-gate`、`skills/freely-doc-B2_IBM-execution/SKILL.md` |
| 收口语义 | `superseded`, `dropped`, `absorbed`, `transition`, `closeout_note` | `scripts/lifecycle/raw_metadata_contract.py`、`scripts/lifecycle/dropped_lane.py`、`docs/B1-docs/raw-20261201T093053Z/issue.md`、`docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/code-reviews/pr-review-raw-20261201T093053Z.md` |
| 工位残留 | `orphan`, `leftover`, `worktree`, `wt-close`, `sync-tooling` | `scripts/worktree/wt-close`、`scripts/worktree/wt-create`、`freely-worktrees/fix-raw-20261130T073134Z-windows-git-bash-bootstrap/.freely/config.toml` |

**怀疑多份文档**：是。同一个「linked 元数据格式」至少有 B2 skill 的 YAML 示例、B2 skill 的 bullet 推荐、merge gate 的严格 YAML 校验三份表述；同一个「raw 收口」至少有 `raw_metadata_contract`、`dropped_lane`、`ibm-framework`、093053Z 实物四份证据。

**三类分层表**

| 层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `scripts/quality/governance-merge-gate`、`scripts/lifecycle/meta_scaffold.py`、`scripts/lifecycle/raw_metadata_contract.py`、`scripts/worktree/wt-close` | 现状真源 |
| 历史局部文档 | `docs/B1-docs/raw-20261201T093053Z/**`、`docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/**`、`docs/milestones.md` 的 `M-20261201T093053Z-A` | 仅背景；其结论已被 PR review 推翻 |
| 当前权威恢复点 | `docs/LAWS.md`（raw/candidate 状态机）、`docs/system/workspace/ibm-framework.md`（phase_state 流转）、gate 源码断言 | 当前真相 |

**矛盾清单**

1. B2 skill 约 455 行写「I-* frontmatter 使用 bullet 格式，不用 YAML `---` 包裹」，同文件约 427 行也建议去掉 YAML；但 gate `_validate_linked_strict_frontmatter`（约 980–997 行）要求被触碰的 linked 文档必须有 `---` YAML 且 `schema_version: '1'`。B2 skill 内部还另有一份 YAML 示例（约 153–174 行）却缺少 `schema_version`。
2. `meta_scaffold.py:44` 允许 linked 的 `{"completed","done_b2_ibm","proposed"}`，gate `LEGAL_LINKED_PHASE`（约 2084 行）允许 `{"in_b2_ibm","done_b2_ibm","in_dev","blocked_dev","in_verification","completed"}`；两个「合法集合」互不相等，且都无法表达 superseded 的 linked 终态。
3. `raw-20261201T093053Z` 的 PR review 原文写「纯治理文档 PR，用于按 superseded 情形收口 093053Z」「旧 REST fallback 实现已被更强的 130058Z 凭据发现能力取代」，但 raw 为 `absorbed` + `completed_at`，I-* 为 `completed`，milestone 把它放进 `completed_issues`；`tasks.md` T1–T7 全未勾选。
4. 残留目录 `fix-raw-20261130T073134Z-windows-git-bash-bootstrap` 不在 `git worktree list`、无 `.git`、无分支，但 `wt-close --raw-key` 以分支为入口，无法发现它；目录内只有 `.freely/config.toml` + `.githooks/**`（`sync-tooling` 生成物）。

**二元决策**：继续。三个问题都能在当前架构内修正，不需要引入新状态机哲学；但必须分别验收。

### 外部锚点（引用原文，至少两类）

- 设计文档：`docs/LAWS.md`「raw issue `phase_state`: `proposed | absorbed | dropped`」；`docs/system/workspace/ibm-framework.md`「issue phase_state：`in_b2_ibm` → `done_b2_ibm` → `in_dev` → `blocked_dev` → `in_verification` → `completed`」。
- 既有验收/门禁：`governance-merge-gate`「touched linked issue must declare schema_version: '1' with a real YAML frontmatter block」；同文件「phase_state must be in legal set per kind」。
- 门禁源码理由：`governance-merge-gate`「dropped means the issue was abandoned without code changes」，禁止把 dropped 当作完成代码合并的捷径。
- 既有同类实现：`raw_metadata_contract.transition("dropped")` 当前只允许 `proposed`；`dropped_lane.py` 只覆盖 promote 前的 docs-only dropped。
- 现场证据：`fix-raw-20261130T073134Z-windows-git-bash-bootstrap/.freely/config.toml` 的 `PROJECT_ROOT` 指向自身、`FREELY_HOME` 指向主仓，证明是 tooling 残留而非业务工位。

### 判定（五选一，附证据）

- 元数据脚手架：**实现未完成**。`freely meta` 的单源目标正确，但 linked 物化仍缺口，白名单与 gate 漂移，skill 仍教旧格式。
- superseded 收口：**设计不完整 + bug**。状态机只有 promote 前的 dropped，没有 post-promotion supersede；现有实物把「未交付」误记为「已完成」。
- 残留工位：**实现未完成**。清理入口只认分支，未覆盖「目录存在但分支/注册已消失」的残骸。

### 与既有断言的冲突

有。B2 skill 的 bullet 推荐、`meta_scaffold` 的 linked 白名单、093053Z 的 completed 记录都与 gate 的严格 YAML / 合法阶段 / dropped 语义冲突。必须改文档和工具，不能改 gate 去迁就旧格式；gate 是当前权威恢复点。

### 影响面

`meta_scaffold.py`、`governance-merge-gate`、`raw_metadata_contract.py`、B2 skill、`wt-close`、093053Z 的 raw/I-*/milestone、以及对应回归测试。历史文档不做批量重写。

## 0.1 全局适配反思（四问）

- **Q1 类别**：治理元数据修复 + 流程能力（工位生命周期）。
- **Q2 职责边界**：`raw_metadata_contract` 拥有 raw 状态真源；`governance-merge-gate` 拥有合并判据；`meta_scaffold` 只负责生成/检查；`wt-close` 拥有工位收口。本轮只补齐各自缺口，不另造第二套真相。
- **Q3 结构性冲突**：按字面给每个历史文档补 `schema_version` 会变成批量改写反设计。因此只对被触碰文档严格，历史文档默认跳过；超集语义只加在 linked 的 dropped 终态，不新建 parallel state machine。
- **Q4 门禁失配**：现有 gate 已能测 YAML/schema/phase，但 `meta check` 的白名单与 gate 不同步，属于判据模型漂移。先把常量收敛到同一真源，再让工具跟随；不绕过 gate。

## Input

- raw：`raw-20261204T105048Z`（GitHub #4830 / Gitee IL0GG5）
- 来源：2026-12-04 自举审计，三个独立缺口合并为一个 raw 的三个 candidate。
- 相关实物：`raw-20261201T093053Z`、`I-20261201T093053Z-A`、`M-20261201T093053Z-A`、残留工位目录。

## Problem

1. `freely meta` 无法 scaffold linked I-*，且 linked 合法阶段与 merge gate 不一致；B2 skill 仍教 bullet 格式，导致手写漂移。
2. promote 后实现被取代时，没有受支持的 superseded/dropped 收口；093053Z 被误记为已交付完成。
3. 失败/中断留下的未注册工位目录无法被 `wt-close` 发现，形成永久残留。

## Brainstorm

### 选项 A（元数据）：扩展 `meta scaffold linked` + 共享阶段常量 + skill 单一格式

- `scaffold_linked()` 生成完整 YAML（含 `schema_version: '1'`、`promoted_from`、`source_candidate`、`milestone`、`pre_tests_path`、`verification_artifact_dir`）。
- 把 `LINKED_PHASES` 放进 `raw_metadata_contract.py`，gate 和 meta 都 import，消除双份白名单。
- B2 skill 删除 bullet 推荐，只保留一种 YAML 模板，并写明用 `freely meta scaffold linked` 生成。

### 选项 B（元数据）：从 candidate + milestone 自动推导并整篇生成

更强，但需要解析 candidate 状态、milestone 路径和 epic/story；本轮只缺骨架，不值得引入新的生成器架构。否决。

### 选项 A（收口）：允许 absorbed → dropped，并清空吸收指针

- `transition("dropped")` 允许从 `proposed` 或 `absorbed` 进入；从 absorbed 进入时必须提供 reason，清空 `absorbed_into` / `canonical_issue_path`，保留 `promoted_children` 作为历史。
- linked 合法阶段增加 `dropped`，被触碰的 dropped linked 必须带 `closeout_note`。
- gate 的 dropped-code 检查只在「被 dropped 的 raw key 与本分支 raw key 相同」时生效，避免历史治理修复被误判为本分支夹带代码。

### 选项 B（收口）：新增 `superseded` 状态

语义最直白，但要同步平台标签、issue-sync、所有 gate 和 1700+ 历史文档，成本远超收益。否决。

### 选项 A（残留）：扩展 `wt-close --prune-orphan-dir`

- 在 raw-key 解析、分支缺失的分支里增加残留目录扫描；只匹配 `<project>-worktrees/*raw-<key>*`。
- 必须 `--force --reason`；默认 dry-run 列出目录与文件；拒绝已注册 worktree、含 `.git`、含业务文件（`.freely/`、`.githooks/` 之外）的目标。
- 复用现有 `wt-close`，不新增 bin 投影。

### 选项 B（残留）：新增 `freely wt-prune` 命令

职责更单一，但要新增 bin 入口、投影锁和 skill 文档；本轮先复用 wt-close 的收口语义。否决。

## Decision: 元数据 A / 收口 A / 残留 A

三个候选都选择最小可验证方案：不新建状态机、不批量改写历史、不新增独立命令。共同底线是「单一真源 + 可 dry-run + 有证据」。

## Candidate

- C-20261204T105048Z-A：linked 元数据脚手架与合法阶段单一真源
- C-20261204T105048Z-B：post-promotion superseded 收口与 093053Z 语义修复
- C-20261204T105048Z-C：残留工位目录的可审计清理
