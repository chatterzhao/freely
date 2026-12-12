---
schema_version: '1'
local_id: raw-20261211T164925Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T164925Z-A
platform_ids:
  gitee:
    issue_id: IL295O
    url: https://gitee.com/zhaoquan/freely/issues/IL295O
    synced_at: ''
  github:
    issue_id: '5508'
    url: https://github.com/chatterzhao/freely/issues/5508
    synced_at: '2026-12-12T06:06:58Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T16:49:50Z'
updated_at: '2026-12-12T06:12:51Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T06:12:00Z'
closeout_note: ''
severity: P1
---

# fix: 角色真源有 5 套实现，其中一套从 origin URL 推导 primary，与配置冲突

<!-- workflow_kind: fix -->

## 现象

主仓 / intake / ci 的解析在仓库里有 5 套互不相同的实现：

1. `docs/system/workspace/scripts/sync/platform_roles.py:69-95` —— 读 env（`FREELY_PRIMARY_PLATFORM` / `FREELY_INTAKE_PLATFORMS` / `FREELY_CI_PLATFORM` / `FREELY_CI_REQUIRED`），是 adapter 与 raw-reconciliation-gate 唯一使用的实现。
2. `docs/system/workspace/scripts/runtime/platform-roles.sh` —— 读 `.freely/config.toml`，并把平台名解析成真实 git remote 名（`freely_platform_primary` / `freely_platform_ci` / `freely_platform_code_remotes`）。
3. `docs/system/workspace/scripts/runtime/lib/common.sh:40-110 detect_repo_platform_roles()` —— 从 `origin` 的 URL 推导 `primary=github|gitee`（硬编码 `github.com` / `gitee.com`），**完全不读配置**。
4. `docs/system/workspace/scripts/worktree/pr-merge-guarded:26` —— 就地 grep 配置。
5. `docs/system/workspace/scripts/runtime/freely:21454-21463` —— 另一套 grep + `upsert_config_key`，且只 upsert primary / intake，不写 CI 键。

另外 `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:638` 用 issue id 形状推断平台（纯数字 = github，否则 = gitee）。

## 根因

角色是后加的 opt-in 能力，没有指定唯一解析入口；shell 侧为了拿「真实 remote 名」又实现了一遍，Python 侧只认 env，`common.sh` 里的旧推导函数没有被角色模型收编或删除。

## 影响

- 同一仓库不同命令可能得出不同 primary；`origin` 指向 intake 时，`detect_repo_platform_roles()` 会把 intake 当主仓。
- `freely init` 类流程只补 primary / intake，不补 CI 键，配置会长期缺项。
- 平台 id 形状推断会把任何非数字 id 误判成 gitee；配置新增第三个平台时这些实现全部失效。

## 修复方案

- 单一真源：配置 → `platform_roles`；shell 通过一个薄封装消费同一解析结果（必要时由 Python 输出 JSON），不得再各自 grep / 推导。
- 删除 origin-URL 推导与 id 形状推断。
- `upsert` 覆盖全部四个角色键。
- 加守卫测试：全仓不得出现第二处角色解析实现（源码级扫描）。

## 关联

- `raw-20261207T072749Z` / `I-20261207T072749Z-A`

> **Freely 治理**：这是 raw issue `raw-20261211T164925Z`。实现前请用 `wt-create --raw-key 20261211T164925Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
