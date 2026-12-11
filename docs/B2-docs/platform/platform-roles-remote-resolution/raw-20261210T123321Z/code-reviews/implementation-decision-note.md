---
issue_id: I-20261210T123321Z-A
issue_path: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/issues/I-20261210T123321Z-A.md
phase_state: completed
---

- issue_id: I-20261210T123321Z-A
- issue_path: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/issues/I-20261210T123321Z-A.md

# Implementation Decision Note: I-20261210T123321Z-A

## Decision

采纳 B1 方案 A：在 `cmd_feedback` create 分支调用 platform-adapter 前 `source_config "$SELF_ROOT"`，并让 primary 优先取 FREELY_PRIMARY_PLATFORM。

## 理由

- 角色配置的唯一真源是 config.toml；既有 `issue-sync create` 已用 source_config，feedback 补齐同一约定即可，不引入第二套参数通道。
- 改动面收敛：约 6 行 bash + 1 个测试文件；不改 adapter / platform_roles / 门禁。
- legacy 零风险：未配置 primary 时 env 空，adapter 的 `resolve_roles()` 返回 legacy，行为逐字节不变。

## 被否决方案

- 给 adapter 新增 --primary/--intake 参数：第二套配置通道，与 issue-sync 分叉。
- adapter 直接读 config.toml：把 shell 配置职责塞进 Python，破坏 env 契约与跨平台边界。

## 验证

AT-001..AT-004 隔离 fixture RED→GREEN；check-cross-platform 通过；guarded PR/merge 收据证明晋级。
