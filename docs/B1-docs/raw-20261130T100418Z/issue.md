---
schema_version: '1'
local_id: raw-20261130T100418Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261130T100418Z-A
platform_ids:
  github:
    issue_id: '4779'
    url: https://github.com/chatterzhao/freely/issues/4779
    synced_at: ''
  gitee:
    issue_id: IKZ2E9
    url: https://gitee.com/zhaoquan/freely/issues/IKZ2E9
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/issues/I-20261130T100418Z-A.md
last_synced_comment_at:
  github: '2026-11-30T10:44:05Z'
  gitee: '2026-11-30T10:44:05Z'
hash: ''
created_at: '2026-11-30T10:04:18Z'
updated_at: '2026-11-30T10:44:11Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261130T100418Z-A
source_candidate: ''
completed_at: '2026-11-30T10:44:03Z'
closeout_note: ''
severity: P1
---

# docs: 升级所有 example 模板与运行时真源同步进化

workflow_kind: fix

## docs: 升级所有 example 模板与运行时真源同步进化

| Field | Value |
|-------|-------|
| local_id | `raw-20261130T100418Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-30T10:04:18Z |
| updated | 2026-11-30T10:04:27Z |

---

> **Freely 治理**：这是 raw issue `raw-20261130T100418Z`。实现前请用 `wt-create --raw-key 20261130T100418Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 背景与目标

`example` 文件是新用户/新设备搭建 Freely 环境的唯一入口：运行时真正加载的是它们**去掉 example 后缀后**的对应文件（`config.toml.example` → `.freely/config.toml`，`AGENTS.md.example` → `AGENTS.md`，`ai-auth/*/settings.json.example` → `~/.ai-auth/<slot>/settings.json`，`zshrc-aliases.example` → `~/.zshrc` alias 行）。

**达标标准**：example 必须与运行时真源及权威 schema/consumer 同步进化——键集合一致、命令语法一致（不得含已被 CLI 拒绝的参数）、生成逻辑一致（alias/schema/model 标识符）。新用户仅靠复制 example + 填自己的 key/path，就应能通过 `freely init` → `freely doctor` → 一次 slot 搭建跑通，无需读源码或猜字段。

现状：多数 example 停在 5–7 月，运行时已进化到 11 月，存在**功能性落后**（照抄会直接失败或静默串号）。本 issue 专门升级所有落后的 example。

## 落后清单（逐文件证据）

1. **`templates/config.toml.example` — 缺 6 个已定义且在用的键**
   - `AI_MODEL`、`AI_REASONING_EFFORT`、`AGENT_AI_TOOL_ADAPTER`、`AGENT_AI_TOOL_ADAPTER_POLICY`、`AGENT_AI_TOOL_CAPABILITIES`、`AGENT_AI_TOOL_POLICY`。
   - 证据：`contracts/config/schema.yaml` 定义 58 键；example 仅 51；运行时 `.freely/config.toml` 有 57。上述 6 键在 schema 中有 consumer（freely / harness_status.py / monitor-ai-acp.sh / interruption-manager-handler / signal-intent-handler）。
   - 后果：新用户从 example 初始化后模型与 agent-runtime adapter 全走空默认，行为与本机运行态不一致。

2. **`docs/system/workspace/AGENTS.md.example` — 内容落后 + 含失效命令**
   - 182 行 vs 运行时 `AGENTS.md` 267 行，缺整段「Freely 命令速查 / 禁止原始 git/gh」「仓库分层」「会话启动检查 / worktree 规范」「IBM Framework 路由」「大重构前 fleet sequencing audit」等。
   - 第 58、98 行仍写 `freely feedback --repo <user/repo> --title ... --body ...`；该参数已被 CLI 明确拒绝：`docs/system/workspace/scripts/runtime/freely:25160-25161` 与 `:25366-25367` 报 `--repo is no longer needed: repo is auto-detected from git remotes`。照 example 操作的新用户第一步即失败。
   - 注：`raw-20261112T031638Z`（#4310，已 completed）只修了幽灵 skill 名 / `--skill`，未覆盖 `--repo` 与内容落后，属不同问题。

3. **`templates/ai-auth/*/settings.json.example` / `config.toml.example` — 与 ai-cli 生成逻辑不一致**
   - `claude-apikey-EXAMPLE/settings.json.example`：model 用 `claude-opus-4-8` 等官方名；真实槽位用第三方兼容模型（本机 `deepseek-flash[1m]` + `ANTHROPIC_BASE_URL`）+ `CLAUDE_CODE_AUTO_COMPACT_WINDOW`；example 还含运行时不存在的 `apiKeyHelper`/`statusLine`/`autoUpdatesChannel`/`skipDangerousModePermissionPrompt`/`theme`/`editor`。
   - `opencode-apikey-EXAMPLE/settings.json.example`：用 `providerConfig.apiKeyEnvVar`/`env.OPENCODE_DEFAULT_MODEL`；真实 opencode 配置是 `$schema` + `permission: allow` + `provider.models[].variants[].reasoningEffort` + `limit.context/output`。
   - `codex-account-EXAMPLE/config.toml.example`：`model = "claude-sonnet-4-20250514"`（codex 里写 Anthropic 模型名，明显错误）、`approval_policy = "auto"`（合法值为 never/on-failure/on-request/always），缺 `model_context_window`/`writable_roots`/`[sandbox_workspace_write] network_access` 等运行时关键字段。

4. **`templates/ai-auth/zshrc-aliases.example` — alias 无槽位绑定（会导致串号）**
   - 现为 `alias claude-apikey-personal="claude"` 等裸工具名；运行时 `docs/system/workspace/scripts/runtime/ai-cli:1445-1454` 生成的是 `claude --settings <config_file>` / `OPENCODE_CONFIG="<config_file>" opencode` / `CODEX_HOME="<slot_dir>" codex`。照 example 配 alias，槽位隔离失效，多个 slot 串到同一默认凭据。

5. **`.env.example` — 格式无效且机制已废弃**
   - 内容为伪 TOML/YAML 的 `AI_TOOL:{ codex:{...} }`，既非标准 `.env` 也非合法 TOML；运行时明确是 `TOML-only, no config.env`（`freely_config.py:2`）。应删除或改为指向 `config.toml` 的说明。

6. **`templates/agent-table.toml.example` — 基本达标（对照组）**
   - 结构、字段、pool 值与运行时 `.freely/agent-table.toml` 一致，仅 slot 名是占位符。保留为同步良好的对照。

## 验收标准（可机器验证）

- AT1：`config.toml.example` 的键集合 == `contracts/config/schema.yaml` 全部键（含 `skip_ibm_gate.allowed_paths`），diff 为空；新增 parity 测试脚本。
- AT2：所有 example/模板文本中 `freely feedback --repo` / `--skill` / 幽灵 skill 名出现次数 == 0（复用 `test-guidance-text-single-source.py` 的扫描思路）。
- AT3：`AGENTS.md.example` 覆盖运行时 `AGENTS.md` 全部 H2 章节标题（集合包含）。
- AT4：`ai-auth` 三份示例的字段结构与 ai-cli 运行时生成的对应配置一致：claude/opencode settings.json schema、codex config.toml 键、zshrc alias 行均带槽位绑定。
- AT5：全新临时目录执行 `freely init` → 复制各 example → 填占位符 → `freely doctor` 全部 PASS，且 slot alias 指向各自 settings/config。
- AT6：增加一条防止再次漂移的机制（example ↔ 真源 parity 自动检查/测试），否则本次升级会再次落后。

## 明确不纳入

- 不写入真实 API key / 真实 slot 名 / 真实绝对路径（保持占位符）。
- 不改变运行时真源本身的行为，只升级 example 并补 parity 防线。
- 不重复 `raw-20261112T031638Z` 已修的幽灵 skill 名（但需在 parity 检查中防止回归）。

## 相关

- `raw-20261112T031638Z` / #4310（已完成）：幽灵 skill 名与 `--skill` 单一真源，与本 issue 的 `--repo` + 内容/键落后是不同缺口。

### comment-20261130T104404Z
- source: system
- event: promote_finalized
- children: ["I-20261130T100418Z-A"]

拆解为以下任务:
1. [I-20261130T100418Z-A](will-be-updated)
