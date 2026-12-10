---
schema_version: '1'
local_id: raw-20261210T112020Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T112020Z-A
platform_ids:
  gitee:
    issue_id: IL1YI3
    url: https://gitee.com/zhaoquan/freely/issues/IL1YI3
    synced_at: ''
  github:
    issue_id: '5301'
    url: https://github.com/chatterzhao/freely/issues/5301
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/agent-roles-schema/raw-20261210T112020Z/issues/I-20261210T112020Z-A.md
last_synced_comment_at:
  github: '2026-12-10T11:29:07Z'
  gitee: '2026-12-10T11:29:07Z'
hash: ''
created_at: '2026-12-10T11:20:20Z'
updated_at: '2026-12-10T12:03:03Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T112020Z-A
source_candidate: ''
completed_at: '2026-12-10T11:29:07Z'
closeout_note: ''
severity: P2
---

# feat: support hwdevspace ACP adapter for manager/worker/reviewer roles

## 现象\n本机存在 ACP 账号 slot hwdevspace-account-default（/root/.ai-auth/hwdevspace-account-default/settings.json），本地模型网关默认 provider 也是 hwdevspace（开发者空间，http://127.0.0.1:8725/v1）。但 freely 的 tool-registry.toml 只注册了 claude/codex/opencode/cline，没有 hwdevspace。\n\n## 复现\n把 .freely/agent-table.toml 三个角色的 slot 改成 hwdevspace-account-default，执行 freely harness-status --project <root> --json：三个角色 known=false、tool=hwdevspace、satisfied=false、missing 包含 resume/session_new/tools/skills，warnings 为 unknown adapter hwdevspace。\n\n## 影响\n无法在本机用 freely 自举：manager/worker/reviewer 三个角色都无法用本地现成的 hwdevspace ACP 启动，daemon dispatch 会失败。\n\n## 期望\nfreely 识别 hwdevspace 作为一个 ACP adapter/tool：绑定本机可用的 ACP 二进制（opencode acp 或 cline --acp），具备 manager(resume/tools/skills)、worker(session_new/tools/skills)、reviewer(resume/tools/skills) 所需能力，harness-status 三角色 satisfied=true。\n\n## 建议方向\n在 docs/system/workspace/tools/tool-registry.toml 增加 hwdevspace 条目或作为 opencode 别名，并让 slot config 指向本地 hwdevspace provider；补充 harness/registry 单测覆盖新 adapter。

> **Freely 治理**：这是 raw issue `raw-20261210T112020Z`。实现前请用 `wt-create --raw-key 20261210T112020Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261210T112907Z
- source: system
- event: promote_finalized
- children: ["I-20261210T112020Z-A"]

拆解为以下任务:
1. [I-20261210T112020Z-A](will-be-updated)
