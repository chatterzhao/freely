---
b1_id: B1-20261210T102705Z
phase_state: completed
source_raw: raw-20261210T102705Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1Y77
produced_candidate: C-20261210T102705Z-A
created_at: 2026-12-10
---

# B1_IBM: raw issue 创建后无法改 severity/kind

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（3+ 组；搜 docs/ bin/ .freely/）:
  - 命令名族 `feedback` / `feedback edit` / `feedback create` → `docs/system/workspace/scripts/runtime/freely:25253-25649`（唯一 CLI 实现）
  - 字段名族 `severity` / `severity_from_replicas` / `severity/Pn` → `docs/system/workspace/scripts/sync/platform-adapter.py:3021`、`docs/system/workspace/scripts/tests/test-feedback-severity.py`、`test-doing-label-consistency.py`
  - 机制名族 `issue-sync update` / `_labels` → `bin/issue-sync.d/cmd-update.sh`、`docs/system/workspace/scripts/tests/test-issue-sync-modules.py`
  - 内部脚本族 `platform-adapter.py pull` / `pull_raw_issue` → `platform-adapter.py:3400-3411`
- 怀疑多份文档: 是——`feedback` 命令在 `runtime/freely` 内联实现；severity 权威在 `platform-adapter.py`；issue-sync 在 `bin/issue-sync.d/` 有独立 `_labels` 实现。三处各管一段，容易只看 `feedback` 而漏掉 label 真源。
- 三类分层表:
  - 当前生效实现: `runtime/freely`（feedback create/edit）、`platform-adapter.py`（severity_from_replicas / pull_raw_issue / update-issue）、`bin/issue-sync.d/cmd-update.sh`（_labels）
  - 历史局部文档: `docs/B1-docs/raw-20261105T121046Z/`（R15 只改 severity 数据链）、`raw-20261110T081029Z/`（severity 相关耦合测试）——仅背景
  - 当前权威恢复点: `docs/system/workspace/scripts/sync/` 下 severity 相关模块 + 本文件 §0 引用的两处原文
- 矛盾清单:
  - `feedback create` 接受 `--kind`/`--severity` 并写标签+meta，而 `feedback edit` 只接受 `--title`/`--body` → create/edit 可变更面不对等，edit 无法重分类。
  - `platform-adapter.py search-all` 在当前 HEAD 抛 `AttributeError: 'str' object has no attribute 'get'`，导致 B0 平台 open issue 广搜无法完成；这是独立 bug（不属本 candidate），已按下方的「平台广搜降级」替代取证。
- 二元决策: **继续** —— 方向 = 增加受支持的 severity/kind 重分类命令（见 Decision）。

### 平台 open issue 广搜（降级取证）

- `search-all` 命令本身触发 `platform-adapter.py` 内 bug，无法逐平台返回结构化命中；本文件不把「命令失败」当作「无命中」。
- 替代取证: 本轮 `freely task-source-scan --json` 已拉取双平台 open issue 状态（`platform-all-cache.json`）；并用本地 `grep -rniE "relabel|reclassif" docs/ bin/` 排查。命中判定:
  - `relabel` / raw 重分类命令: 无既有实现 → 本诉求为新增能力，非重复 claim。
  - `reclassif` 命中皆为「network-failure reclassification」与「progress 文档历史记录」，与 severity/kind 重分类无关 → 排除覆盖关系。
- issue 即 claim 表: 无同类 claim → 本 raw 是唯一 owner，无需多 issue 合并或 absorbed 治理动作。
- 治理动作: 继续（单 owner 新增能力）。

### 外部锚点（引用原文，至少两类）

1. 设计文档（severity 权威定义）— `docs/system/workspace/scripts/sync/platform-adapter.py:3021` `severity_from_replicas`：「Resolve the one authoritative severity from platform labels (#4231)… `freely feedback --severity` writes the priority into BOTH the raw frontmatter and a `severity/Pn` label on every platform.… Two different *explicit* values are a hard conflict: guessing one would hide a real replica divergence, so the caller must fail closed.」
2. 既有实现（edit 可变更面）— `runtime/freely:25270-25280` `feedback edit` help：「Edit an existing raw issue — update its title and/or body on all configured platforms」+ 「At least one of --title or --body must be provided」→ 无 `--severity`/`--kind`。
3. 既有实现（create 可变更面）— `runtime/freely:25440-25441` create 参数解析接受 `--kind`「issue_kind=…」与 `--severity`「severity=…」。

### 判定（五选一，附证据）

- **实现未完成**。severity/kind 的数据链与权威语义已存在（`severity_from_replicas` fail-closed、`severity/Pn` label、body `<!-- freely-raw-meta -->` 快照），但「创建后变更 severity/kind」的 CLI 写路径 missing——`feedback edit` 只能改 title/body，`platform-adapter.py pull` 无 `freely` 包装。不是设计偏差（机制已定），也不是 bug（行为符合当前实现），而是能力未暴露。

### 与既有断言的冲突

- 有，但可控: `feedback edit` 的「At least one of --title or --body」断言与「edit 应可重分类」冲突。冲突解法：不扩展 `edit` 的既有断言，而是新增独立 `relabel` 子命令，`edit` 保持 title/body 单一职责——避免破坏既有验收测试 `test-feedback-severity.py`。

### 影响面

- `freely feedback` CLI 新增 `relabel` 子命令（能力目录 `runtime/freely` + 可能的 `bin/` 外抽辅助脚本）。
- 复用 `severity/Pn` label 与 body meta 快照写入路径；新增一条「create → relabel → 双平台一致」回归测试。
- `bin/check-runtime-size` 当前 RED（27309 > 27166），本变更不得继续往 monolith 追加行数（实现须净减或外抽到 `bin/`）。

## 0.1 全局适配反思（四问）

- Q1 类别: 流程能力（新增受支持的 raw 元数据重分类命令）。
- Q2 职责边界: severity 权威 = 平台 `severity/Pn` label（`severity_from_replicas` 最终判定）；kind 权威 = body `<!-- workflow_kind -->`。`relabel` 是这些字段的唯一 CLI 写入口；label 写入复用 `issue-sync` 的 `_labels` 语义，禁止另造第二套 label 计算。
- Q3 结构性冲突: 无。relabel 是元数据写操作，不需要「每次重分类都走完整 IBM 流程」或「每个文档一个工位」——那是反设计。本命令定位为「raw issue 生命周期内的元数据修正」，不新增 issue、不触发生命周期。
- Q4 门禁失配: 现有门禁测的是文档存在性/路径/身份；本变更测的是「label 与 meta 快照一致性」这一新维度。处理：不改门禁判据、不绕过，在 B2 pre-tests 增加一致性回归断言（create → relabel 后双平台 label 与 `<!-- freely-raw-meta -->` 快照一致）。

## Input

- 来源: 平台 raw issue（gitee `IL1Y77` / github `#5296`），`workflow_kind: feature`，severity P2。
- 诉求: 一条 raw issue 的 severity/kind 在 `freely feedback` 创建后没有受支持的重分类路径。

## Problem

- `feedback edit` 只能改 title/body，不能改 kind/severity。
- `feedback create` 之后本地可能无 `issue.md`（raw-20261125T100958Z / raw-20261206T081327Z 刻意不物化），`issue-sync update` 无素材可读。
- 唯一本地物化入口是内部脚本 `platform-adapter.py pull`，无 `freely` 包装。
- 实测：dogfood 中 `raw-20261210T083136Z`（FREELY_HOME 两义冲突）复盘后应从 P2 升 P1，但无法通过 freely 命令完成。

## Brainstorm

### Option A: 新增 `freely feedback relabel`

- 子命令 `freely feedback relabel --raw-key <key> [--severity P0|P1|P2] [--kind fix|feature]`
- 复用 `severity_from_replicas` fail-closed 语义做冲突校验；更新双平台 `severity/Pn` / `kind/*` 标签 + body `<!-- freely-raw-meta -->`（severity/workflow_kind）快照。
- 无本地 issue.md 时先走「物化 → 改 meta → 写回」，隐藏 pull 细节。

### Option B: 暴露 `freely issue-sync pull`

- 将 `platform-adapter.py pull` 包装为受支持命令，使「物化 → 手改 frontmatter → issue-sync update」成为正式路径。
- 解决「无物化入口」，但不直接解决「reclassify」——仍需两步手工 + `issue-sync update`。

### Option C: 仅文档化手工流程

- 不新增命令，写清「手改平台标签 + meta 快照」三步。成本为零，但脱离「CLI First」宪法（§10.1：所有功能必须有 CLI 接口）。

## Decision: Option A

- 理由: 痛点本质是「创建后无法重分类」，Option A 是唯一 CLI First、一步到位、复用既有 fail-closed 语义的解法；Option C 违反 §10.1；Option B 作为独立 follow-up（暴露 pull 仍有价值）不阻塞本候选。
- 硬约束落地: 实现不往 `runtime/freely` 单体内联扩展命令体量，改为在 monolith 仅保留薄 dispatch + 参数解析，核心逻辑外抽到 `docs/system/workspace/scripts/sync/` 下的独立脚本（参照 `feedback_edit_discovery.py` 既有外抽模式），以满足 `check-runtime-size` 净减不成色。

## Candidate

- candidate_id: C-20261210T102705Z-A
- status: promoted
- milestone: M-20261210T102705Z-A