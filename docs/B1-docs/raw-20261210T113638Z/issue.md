---
schema_version: '1'
local_id: raw-20261210T113638Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL1YL4
    url: https://gitee.com/zhaoquan/freely/issues/IL1YL4
    synced_at: ''
  github:
    issue_id: '5311'
    url: https://github.com/chatterzhao/freely/issues/5311
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T11:36:38Z'
updated_at: '2026-12-12T15:44:57+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T07:45:00Z'
closeout_note: 'absorbed into umbrella raw-20261212T045433Z §A (IL2ALB/#5504); config.toml source wiring already landed in I-20261211T080723Z-A'
severity: P1
---

# fix: 平台角色 config.toml 与 os.environ 双真源，replica 门禁忽略 config

## 现象
平台角色（primary/intake/ci）存在两套互不一致的真源：shell 侧从 `.freely/config.toml` 读取，Python 的 raw reconciliation gate 只读 `os.environ`。用户在 config.toml 配置角色后，replica 门禁仍按 legacy 模式运行。

## 证据
- `docs/system/workspace/scripts/runtime/platform-roles.sh:8-20`：先 `unset FREELY_PRIMARY_PLATFORM FREELY_INTAKE_PLATFORMS ...`，再经 `toml2env` 从 `<project>/.freely/config.toml` 读取角色。
- `docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:133-135`：`resolve_roles(configured, os.environ)` —— Python gate 完全不读 config.toml。
- `docs/system/workspace/scripts/sync/platform_roles.py:69`：同样只从传入的 environ 取值。
- 实测（2026-12-10）：config.toml 写入 `FREELY_PRIMARY_PLATFORM = "github"`（且不导出环境变量）后，对 `raw-20261210T105100Z` 运行 raw-reconciliation-gate 仍得到 `decision=block, role_based=None`；改为 `export FREELY_PRIMARY_PLATFORM=github` 才变成 `decision=allow_degraded, role_based=True`。

## 影响
gitee 作为 intake 平台临时不可读（`search_unreadable`）时，即使 raw issue frontmatter 已声明 `primary_platform: github`，pr-create / pr-merge 的 replica 门禁仍把 intake 的 degraded 当作阻断事实。操作者必须知道并手工导出环境变量才能放行，否则合并被卡住。config 与运行时行为分离，也难以在 CI 中稳定复现。

## 期望
- 角色解析统一走一个入口：config.toml 是用户配置面，应由统一的加载器把角色注入 env/参数；shell gate 与 Python gate 消费同一个 `resolve_roles` 结果。
- raw issue frontmatter 的 `primary_platform` / `channel` 也应参与角色推导，避免「声明了 primary 却不起作用」。
- 不配置角色时保持现有 legacy 行为（向后兼容）。

## 验收
- 仅在项目 config.toml 设置 `FREELY_PRIMARY_PLATFORM = "github"`（无 env 导出）时，raw-reconciliation-gate 输出 `role_based=true`，且 intake degraded 不再阻断合并（记为 debt 即可）。
- 未配置时仍为 legacy（每个平台都是 authoritative）且行为不变。
- 新增测试覆盖 config.toml → gate 的路径，以及 config 与 env 的优先级。

> **Freely 治理**：这是 raw issue `raw-20261210T113638Z`。实现前请用 `wt-create --raw-key 20261210T113638Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-platform-1
- source: platform
- event: mirrored

已并入 umbrella `raw-20261212T045433Z`（Gitee IL2ALB / GitHub #5504）的 **§A 角色与平台解析单一真源**。

B1 已完成（`C-20261212T045433Z-A`）：残留范围为「解析入口去重 + 平台清单去硬编码 + 配置键完整 + fail-closed + raw frontmatter 角色字段一致性」。config.toml 真源接线已由 `I-20261211T080723Z-A`（completed）落地，本条**不重复实现**。

请勿单独开分支实现；B2 产出 `I-20261212T045433Z-A` 后由 `freely issue-sync promote-finalize` 收口。

#### resolution-20261212T074500Z
- status: adopted
- reason: 平台 comment 指明已并入 umbrella raw-20261212T045433Z §A；采纳该治理结论，本 raw dropped，不重复实现
- resolved_by: dogfood-agent
