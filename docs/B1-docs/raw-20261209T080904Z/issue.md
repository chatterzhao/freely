---
schema_version: '1'
local_id: raw-20261209T080904Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T080904Z-A
platform_ids:
  github:
    issue_id: '5194'
    url: https://github.com/chatterzhao/freely/issues/5194
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T08:09:04Z'
updated_at: '2026-12-09T11:26:26Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T080904Z-A
source_candidate: ''
completed_at: '2026-12-09T10:35:00Z'
closeout_note: ''
severity: P2
---

# fix: fork 能力在两处硬编码 dict，自定义工具的 registry 声明被绕过

<!-- workflow_kind: fix -->

## 背景 / 问题

registry 用 `session.supports_fork` 与 `adapters.launch_kinds` 声明 fork 能力，但两个校验器各自维护了一份硬编码的 tool→fork 映射，registry 声明被绕过。

## 证据

`docs/system/workspace/scripts/runtime/harness_status.py:24`：

```python
FORK_MODE = {"claude": "native", "opencode": "native", "codex": "degraded", "cline": "degraded"}
```

`docs/system/workspace/scripts/runtime/harness_config.py:66`：

```python
fork = {"claude": "native", "opencode": "native", "codex": "degraded", "cline": "degraded"}.get(
    tool, "degraded" if "fork" in kinds else "unsupported")
```

`harness_config._capabilities` 虽然读了 `adapters.launch_kinds.acp` 得到 `kinds`，但 `fork` 值仍先查硬编码 dict，只有 dict 未命中才回退到 `kinds` 判断。

## 影响

- 自定义工具即使在 overlay 里声明 `session.supports_fork = true` 且 `launch_kinds.acp` 含 `fork`，`harness_config` 仍会判为 `unsupported`（kinds 里有 fork 时为 `degraded`），`harness_status` 则完全查不到
- 实测 qoder：ACP `initialize` 返回 `agentCapabilities.sessionCapabilities.fork` 为真，`session/new` 正常，但校验器无法反映
- registry 声明与校验结果不一致，用户无法自证自定义工具的 fork 能力
- 两处 dict 内容重复，是长期漂移风险（改一处忘一处）

## 期望

fork 能力改为由 registry 声明驱动：`session.supports_fork` + `adapters.launch_kinds.<adapter>` 是否含 `fork` 决定 native / degraded / unsupported；如需保留个别工具的实测降级标注（如 codex / cline 已知走 degraded 路径），应显式落到 registry 字段（例如 `session.fork_mode`），而不是散落在代码 dict 里。

## 验收

- overlay 声明支持 fork 的自定义工具，`harness_config.validate` 的 `capabilities.fork` 与 registry 声明一致
- 现有 4 工具的 fork 判定结果不变（claude/opencode = native，codex/cline = degraded）
- 代码中不再存在硬编码的 tool→fork dict
- `harness_status` 与 `harness_config` 对同一工具给出相同的 fork 结论

> **Freely 治理**：这是 raw issue `raw-20261209T080904Z`。实现前请用 `wt-create --raw-key 20261209T080904Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
