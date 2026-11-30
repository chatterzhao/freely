---
b1_id: B1-20261130T100418Z
phase_state: completed
source_raw: raw-20261130T100418Z
source_url: https://github.com/chatterzhao/freely/issues/4779
produced_candidate: C-20261130T100418Z-A
created_at: '2026-11-30'
---

# B1_IBM: 升级所有 example 模板使其与运行时真源同步进化

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组，搜 `docs/` `bin/` `templates/` `contracts/` `tests/`）：
  - **功能名/文件名**：`config.toml.example` / `AGENTS.md.example` / `.env.example` / `zshrc-aliases.example` → 命中 `docs/CONSTITUTION.md`、多个历史 B1 文档（`raw-20260616T110714Z`、`raw-20261106T100938Z`、`raw-20261112T031638Z` 等）、`templates/`、本 raw issue。
  - **机制名/字段名**：`contracts/config/schema.yaml` / `AI_MODEL` / `AGENT_AI_TOOL_ADAPTER` / `allowed_paths` → 命中 `docs/system/workspace/scripts/quality/config_schema.py`、`runtime/freely`、`harness_status.py`、`interruption-manager-handler`、`signal-intent-handler`、`monitor-ai-acp.sh`、`test-config-schema-validation.py`。
  - **命令名/门禁名**：`freely feedback --repo` / `--skill` / `test-guidance-text-single-source.py` → 命中 `runtime/freely:25160-25161,25366-25367`（拒绝 `--repo`）、`docs/system/workspace/scripts/tests/unit/t-guidance-01.sh`、`test-guidance-text-single-source.py`（AT-001/AT-002）。
  - **raw key 族**：`raw-20261112T031638Z` / `raw-20261106T100938Z` / `raw-20261104T075810Z` → 命中 guidance 单一真源、打包 allowlist、config TOML 解析健壮性三条已完成issue，各自只覆盖单一面。
  - **slot 生成逻辑**：`OPENCODE_CONFIG` / `CODEX_HOME` / `--settings` → 命中 `docs/system/workspace/scripts/runtime/ai-cli:1445-1454`、`tool-launchers.sh`、`session-evidence-resolver.sh`。
- **怀疑多份文档**：是。example 模板、运行时真源、历史 B1 文档、权威 schema 四者并存；历史 B1 文档描述当时的局部 gap，不能当现状。
- 三类分层表：
  - **当前生效实现**：`contracts/config/schema.yaml`（58 键，config 结构单一真源）、`docs/system/workspace/scripts/runtime/freely`（CLI 命令真源）、`docs/system/workspace/scripts/runtime/ai-cli`（slot/alias 生成真源）、`AGENTS.md`（运行时实际加载的代理入口）。
  - **历史局部文档**：`docs/B1-docs/raw-20261112T031638Z/*`（只修幽灵 skill 名与 `--skill`，当时未覆盖 `--repo`）、`docs/B1-docs/raw-20261106T100938Z/*`（只管打包 allowlist 纳入 `AGENTS.md.example`，不管内容同步）、`docs/B1-docs/raw-20260511T134300Z/*` 等旧模板讨论。
  - **当前权威恢复点**：本 raw issue 的 6 文件差异清单、`contracts/config/schema.yaml`、各运行时 consumer 源码、`test-guidance-text-single-source.py` 的「跨所有 live code 与 user-facing docs」约束。
- 矛盾清单：
  - `AGENTS.md.example:58,98` 写 `freely feedback --repo <user/repo>`，与 `runtime/freely` 明确拒绝 `--repo` 冲突；以前者为准会让新用户第一步失败。
  - `templates/config.toml.example` 的键集合（51）与 `contracts/config/schema.yaml`（58）冲突：6 个 schema 已定义且有 consumer 的键在模板中缺失。
  - `templates/ai-auth/*/settings.json.example` 的 `providerConfig` / 官方模型名与 `ai-cli` 实际生成的配置结构冲突。
  - `zshrc-aliases.example` 的裸 alias 与 `ai-cli:1445-1454` 生成的带槽位绑定 alias 冲突：照抄会造成多 slot 静默串号。
  - `.env.example` 的伪 TOML/YAML `AI_TOOL:{...}` 与 `freely_config.py:2` 的 "TOML-only, no config.env" 冲突。
- 二元决策：**继续**。方向是把 6 个落后 example 升级到运行时真源，并新增一个 parity 测试作为结构防线；不做平台写、不改运行时行为。

### 外部锚点（引用原文，至少两类）

- **设计文档**：`contracts/config/schema.yaml:3`「single source of truth for .freely/config.toml」；`docs/system/workspace/scripts/quality/config_schema.py:4`「Single source of truth for config structure. Stdlib only (tomllib + json)」。
- **门禁源码/理由**：`docs/system/workspace/scripts/runtime/freely:25160-25161`「--repo is no longer needed: repo is auto-detected from git remotes. Remove --repo and retry.」；`docs/system/workspace/scripts/runtime/ai-cli:1447-1453`「alias $alias_name=\"claude --settings $config_file\"」/「alias $alias_name='OPENCODE_CONFIG=\"$config_file\" opencode'」/「alias $alias_name='CODEX_HOME=\"$slot_dir\" codex'」。
- **既有验收测试**：`docs/system/workspace/scripts/tests/test-guidance-text-single-source.py`「this AT pins the invariant across ALL live code and user-facing docs, with an explicit whitelist」——证明「user-facing docs 与 live code 单一真源」已是项目既有验收维度。
- **既有同类实现**：`docs/system/workspace/scripts/tests/test-config-schema-validation.py` 已用 stdlib 解析 schema 与 config 并断言 key/type；`docs/system/workspace/scripts/tests/unit/t-guidance-01.sh` 已是静态文本不变量的 unit test 模板。
- **运行时事实**：`docs/system/workspace/scripts/runtime/freely_config.py:2`「Freely project configuration manager — TOML-only, no config.env.」

- 判定（五选一）：**实现偏差**——运行时真源已经进化（schema 58 键、CLI 拒绝 `--repo`、slot alias 带绑定），但作为新用户入口的 example 模板未同步，属于实现产物相对设计的偏差。
- 与既有断言的冲突：**有**。既有 `test-guidance-text-single-source.py` 宣称覆盖「ALL live code and user-facing docs」，但 `AGENTS.md.example` 的 `--repo` 未被该测试捕获。冲突原因是该测试的扫描维度只覆盖 ghost skill 名 / `--skill`，未覆盖 `--repo` 与模板结构性键集合；本 issue 用独立的 parity 测试补这个维度，而不是放宽既有测试。
- 影响面：`templates/config.toml.example`、`docs/system/workspace/AGENTS.md.example`、`templates/ai-auth/` 下 4 份示例（claude/codex/opencode 三份槽位配置 + `zshrc-aliases.example`）、`.env.example`，合计 6 个落后文件 + 1 个边界项（`.env.example`）；新增 parity 测试及其在 `bin/test-all` 的接线；不改变任何运行时 consumer 行为。

## 0.1 全局适配反思（四问）

- **Q1 类别**：实现偏差修复 + 流程能力（防漂移 parity 测试）。不是生命周期变更，也不是副本传播。
- **Q2 职责边界**：`contracts/config/schema.yaml` 拥有 config 键集合最终判定；`runtime/freely` 拥有 CLI 语法最终判定；`runtime/ai-cli` 拥有 slot/alias 生成最终判定；`AGENTS.md` 拥有代理入口内容最终判定。example 是这些真源的**投影**，不是第二套语义源。
- **Q3 结构性冲突**：无——6 个文件同属「新用户入口同步」一个边界，合并为一个 candidate 不产生「每个文档一个工位」的反设计；`agent-table.toml.example` 达标，作为对照不纳入改动。
- **Q4 门禁失配**：现有门禁测路径/身份/存在性（`test-guidance-text-single-source.py` 测 ghost skill 名），本轮变更的维度是**键集合与命令语法的 parity**。维度不一致 → 先补判据模型（新 parity 测试），不绕过也不就地放宽既有门禁。

## Input

- raw issue：`raw-20261130T100418Z`（GitHub #4779 / Gitee IKZ2E9），P1，fix。
- 来源：用户审计请求——「看所有 example 文件是否达标；达标标准是与去掉 example 后缀后运行的真源同步进化；有落后则立一个 raw issue 专门升级所有 example，让新用户/新设备靠 example 快速准确搭建环境」。
- 工位：`fix/raw-20261130T100418Z-example-templates-runtime-parity`。

## Problem

6 个 example 文件落后于运行时真源，其中 4 个会导致新用户照抄后**功能性失败**（直接报错或静默串号），2 个造成行为与运行态不一致：

1. `templates/config.toml.example` 缺 6 个 schema 定义且运行时在用的键。
2. `docs/system/workspace/AGENTS.md.example` 含已被 CLI 拒绝的 `--repo`，且缺 85 行关键章节。
3. `templates/ai-auth/claude-apikey-EXAMPLE/settings.json.example` 字段结构与运行时槽位不一致。
4. `templates/ai-auth/opencode-apikey-EXAMPLE/settings.json.example` 用旧 `providerConfig` schema。
5. `templates/ai-auth/codex-account-EXAMPLE/config.toml.example` 用非法 `approval_policy="auto"` 且模型名错。
6. `templates/ai-auth/zshrc-aliases.example` 裸 alias 导致多 slot 串号。
7. `.env.example` 格式无效且机制已废弃（边界项，按删除/改写处理）。

根因：example 与运行时真源之间没有自动 parity 检查，运行时演进时 example 被遗漏；历史上只有点状 issue（#4310 修幽灵 skill 名、#4205 修 allowlist）逐个补洞，缺少结构性防线。

## Brainstorm

### Option A：只升级 6 个文件内容

- 优点：变更面小，一次提交完成。
- 缺点：无防线，下次运行时演进会再次落后；**不满足用户「同步进化」诉求**。

### Option B：升级文件 + 新增 parity 测试

- 优点：既修复当前落后，又用机器可验证的断言钉住「example ↔ 真源」一致性；复用项目既有的 `test-guidance-text-single-source.py` / `test-config-schema-validation.py` 静态测试范式。
- 缺点：需要测试先行（RED），变更面含测试文件。

### Option C：引入自动生成机制（从真源生成 example）

- 优点：彻底消除漂移。
- 缺点：config schema 是结构化数据，但 AGENTS.md / ai-auth 示例是自然语言与工具特定 schema，无法统一生成；过度工程化，超出本 issue 边界。

### Option D：拆成多个 issue 逐个文件升级

- 优点：每个 issue 边界极小。
- 缺点：用户明确要求「一个 raw issue 专门升级所有 example 文件」；且 6 个落后文件 + 1 个边界项共享同一根因与同一防线，拆分会制造治理噪音。

## Decision: Option B

选 B：一次性升级全部落后 example，并新增 parity 测试作为结构防线。拒绝 A（无防线）、C（过度工程）、D（违背用户明确指令与共享根因）。

## Candidate

- candidate_id: C-20261130T100418Z-A
- status: promoted
- milestone: M-20261130T100418Z-A

## 完成自检

- [x] `brainstorms.md` 包含 discovery（B0 前置）、research（外部锚点）、decision（Option B）
- [x] `brainstorms.md` 含 `## 0. 设计意图审计` 与 `## 0.1 全局适配反思`，外部锚点 ≥2 条且引用原文
- [x] §0 含关键词广搜记录（4 组关键词族 + 三类分层 + 矛盾清单）+「继续」二元决策
- [x] 判定为「实现偏差」，与既有断言冲突已说明谁该改
- [x] 下一跳：`freely-doc-B2_IBM-execution`
