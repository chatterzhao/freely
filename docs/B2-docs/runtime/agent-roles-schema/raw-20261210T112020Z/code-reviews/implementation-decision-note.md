# Implementation Decision Note — I-20261210T112020Z-A

- issue_id: I-20261210T112020Z-A
- issue_path: docs/B2-docs/runtime/agent-roles-schema/raw-20261210T112020Z/issues/I-20261210T112020Z-A.md

## decision

在 `docs/system/workspace/tools/tool-registry.toml` 新增 `[hwdevspace]` tool 条目，ACP 二进制复用本机已安装的 `opencode`（`opencode acp`），launch kinds 声明 `fresh,resume,fork,fresh_with_handoff,prompt`；不改 harness_config.py 判定逻辑。

## why_this

registry 是 adapter/tool 的唯一真源；harness 的 `_tool`/`_capabilities`/`_health` 完全由 registry 数据驱动。新增条目即可让三个角色自然满足，零运行时代码改动、零项目特定硬编码例外，且复用已验证的 opencode ACP 能力。

## alternatives_considered

- hwdevspace 作为 opencode alias：tool 被报成 opencode，丢失独立 adapter 身份，slot 前缀语义不符 → 否决。
- 在 harness_config.py 硬编码 hwdevspace：违背 registry-as-single-truth，引入项目特定例外 → 否决。

## boundary_non_goals

- 不改 harness_config.py 角色能力判定逻辑。
- 不改既有四个 tool 的注册。
- 不迁移用户 slot settings.json 的字段格式。
- 不安装新二进制。

## residual_risk

- slot `hwdevspace-account-default/settings.json` 当前为 Claude 格式（`permissionMode`），opencode 期望 `permission`。本 issue 只用 harness-status 做能力判定（不启动 ACP 会话），字段差异不影响验收；实际 ACP 会话启动前需用户按 opencode 格式调整 settings.json，已在 B1/B2 文档记录。

- verdict: pass
