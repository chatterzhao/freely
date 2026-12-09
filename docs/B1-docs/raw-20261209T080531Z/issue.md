---
schema_version: '1'
local_id: raw-20261209T080531Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T080531Z-A
platform_ids:
  github:
    issue_id: '5188'
    url: https://github.com/chatterzhao/freely/issues/5188
    synced_at: ''
  gitee:
    issue_id: IL1N3B
    url: https://gitee.com/zhaoquan/freely/issues/IL1N3B
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T08:05:33Z'
updated_at: '2026-12-09T14:00:47Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: C-20261209T080531Z-A
completed_at: '2026-12-09T08:30:00Z'
closeout_note: ''
severity: P1
---

# fix: harness 校验器不读 acp-tool-config overlay，自定义 ACP 报 unknown tool

<!-- workflow_kind: fix -->

## 背景 / 问题

`raw-20261205T071215Z` / `I-20261205T071215Z-A`（PR1）已把运行时读取链路改为 4 层 overlay 合并，但 PRD 第 35 行显式记录：校验器对齐归 PR2，本 PR 不改 `harness_status.py` / `harness_config.py`，"不谎称已修"。

该缺口至今未闭合：用户按 PR1 契约在 `~/.freely/acp-tool-config.toml` 或 `<project>/.freely/acp-tool-config.toml` 里加自定义 ACP 工具后，运行时能启动，但校验器报 unknown。

## 证据

- `docs/system/workspace/scripts/runtime/harness_config.py:14` — `REGISTRY_PATH = REPO_ROOT / "docs" / "system" / "workspace" / "tools" / "tool-registry.toml"`，`_registry()` 直接 `tomllib.load` 该文件，不经 `tool-registry-query.py`
- `docs/system/workspace/scripts/runtime/harness_status.py:20` — 同样硬编码 `REGISTRY_PATH` 直读
- 实测（项目 `D:/code/my-freely/freely`，overlay 已含 `[qoder]`）：

```
bin/harness-select validate --project . --role worker --slot qoder-account-default --json
→ "errors": ["unknown tool: qoder", "tool has no ACP adapter: qoder",
             "missing required capability: session_new", ...]
   "health": {"ok": true, "binary": ".../qodercli.exe", "acp": false}
```

注意 `health.binary` 能从 `.freely/config.toml` 的 `FREELY_ACP_QODER_BIN` 取到，但 `acp: false` —— 说明只有 binary 查找读了 config，registry 可见性没走 overlay。

## 影响

- `harness_config.apply()`（`bin/harness-select apply`，换 slot 的正规入口）对自定义工具直接 `applied: false`，用户无法用正规命令切换自定义 ACP slot
- `harness-status` 对自定义工具恒报 unknown，用户无法自证配置正确
- 违反 raw issue 验收："运行时 + harness-status 都认（读组装结果），无需改 tracked 文件"

## 期望

`harness_status.py` / `harness_config.py` 改为经 `tool-registry-query.py` 的 `_resolve_registry` 读组装后的 effective registry，与运行时同源；4 层优先级（system < `~/.freely/tool-registry.toml` < `~/.freely/acp-tool-config.toml` < `<project>/.freely/acp-tool-config.toml`）与整块 `[tool]` 覆盖语义保持一致。

## 验收

- 自定义工具在 overlay 中存在时，`bin/harness-select validate` 返回 `ok: true`，`capabilities` 来自 overlay 声明
- `bin/harness-select apply --role <r> --slot <custom-slot>` 能成功写入 agent-table.toml 并留审计
- 无 overlay 时结果与现状完全一致（不回归）
- 坏 overlay（非法 TOML）静默跳过、不崩

> **Freely 治理**：这是 raw issue `raw-20261209T080531Z`。实现前请用 `wt-create --raw-key 20261209T080531Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
