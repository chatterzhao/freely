---
schema_version: '1'
local_id: raw-20261210T133154Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T133154Z-A
platform_ids:
  github:
    issue_id: '5343'
    url: https://github.com/chatterzhao/freely/issues/5343
    synced_at: ''
  gitee:
    issue_id: IL1Z8K
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z8K
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/issues/I-20261210T133154Z-A.md
last_synced_comment_at:
  github: '2026-12-10T13:51:12Z'
  gitee: '2026-12-10T13:51:12Z'
hash: ''
created_at: '2026-12-10T13:31:54Z'
updated_at: '2026-12-10T14:06:21Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T133154Z-A
source_candidate: docs/B1-docs/raw-20261210T133154Z/candidates.md#C-20261210T133154Z-A
completed_at: '2026-12-10T14:00:00Z'
closeout_note: ''
severity: P2
---

# fix: 平台角色模式在 shell 侧静默失效且 code remote 用平台名裸 push

## 现象
按 freely 设计把 `.freely/config.toml` 配成 `FREELY_PRIMARY_PLATFORM="gitee"`、`FREELY_INTAKE_PLATFORMS="github"` 后，shell 侧角色判定完全失效，`pr-merge-guarded` 等命令仍按 legacy 全 remote 推送。

## 根因 1（必现）：platform-roles.sh 计算项目根少一级
`docs/system/workspace/scripts/runtime/platform-roles.sh:12`：
`root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd -P)"`
从 `docs/system/workspace/scripts/runtime/` 上溯 4 级得到 `<project>/docs`，于是 `$root/bin/toml2env` 指向不存在的 `docs/bin/toml2env`，`eval` 得到空值，manager/worker/reviewer 相关命令全部拿到空角色。正确应为 5 级 `../../../../..`。
复现：`source .../platform-roles.sh; freely_platform_primary .` 返回空；而 `bin/toml2env --file .freely/config.toml` 明确输出 `FREELY_PRIMARY_PLATFORM=gitee`。

## 根因 2：角色模式的 code remote 是平台名而非 git remote 名
即使修正根因 1，`freely_platform_code_remotes` 返回 `gitee`，而 `docs/system/workspace/scripts/worktree/pr-merge-guarded:514` 直接 `git push "$remote" develop`。本仓 git remote 只有 `origin`(gitee URL) 与 `github`，没有名为 `gitee` 的 remote，推送必然失败。`platform-adapter.py:268 remote_name()` 已有平台名→git remote 名的正确映射，应复用该映射（或统一 remote 命名），不能把平台名当 remote 名裸 push。

## 期望
1. 修正 platform-roles.sh 的根路径，让角色配置在 shell 侧真正生效。
2. 角色模式下 code remote 解析复用 platform-adapter 的 remote_name 映射；intake 平台（github）永不接收代码 push。
3. 增加端到端测试：配置 primary=gitee/intake=github 后，断言 `freely_platform_primary=gitee`、code remotes 解析到真实 gitee remote、且 push 不落 github。

> **Freely 治理**：这是 raw issue `raw-20261210T133154Z`。实现前请用 `wt-create --raw-key 20261210T133154Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## B1 预研结论（absorbed → I-20261210T133154Z-A）

- candidate: `C-20261210T133154Z-A`（见 `docs/B1-docs/raw-20261210T133154Z/candidates.md`）
- 两缺陷根因见正文；采用 Option B：修根路径 5 级 + 在 `platform-roles.sh` 内集中做「平台名→真实 git remote 名」解析（镜像 `platform-adapter.py:remote_name()`），intake 永不作为 code remote，legacy 语义不变。
- 下一跳：B2 物化 `I-20261210T133154Z-A`，RED→dev→GREEN。

### comment-20261210T135112Z
- source: system
- event: promote_finalized
- children: ["I-20261210T133154Z-A"]

拆解为以下任务:
1. [I-20261210T133154Z-A](will-be-updated)
