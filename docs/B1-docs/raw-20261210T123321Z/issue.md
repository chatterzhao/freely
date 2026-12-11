---
schema_version: '1'
local_id: raw-20261210T123321Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T123321Z-A
platform_ids:
  github:
    issue_id: '5332'
    url: https://github.com/chatterzhao/freely/issues/5332
    synced_at: ''
  gitee:
    issue_id: IL1YYE
    url: https://gitee.com/zhaoquan/freely/issues/IL1YYE
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/issues/I-20261210T123321Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T12:33:21Z'
updated_at: '2026-12-11T07:51:04Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T123321Z-A
source_candidate: docs/B1-docs/raw-20261210T123321Z/candidates.md#C-20261210T123321Z-A
completed_at: '2026-12-11T07:30:00Z'
closeout_note: ''
severity: P2
---

# fix: feedback ignores platform roles, creates on all platforms

## 现象
已配置能力角色：FREELY_REPO_PLATFORMS=gitee,github、FREELY_PRIMARY_PLATFORM=gitee、FREELY_INTAKE_PLATFORMS=github（platform_roles.resolve_roles 验证 primary=gitee intake=(github,) legacy=False diagnostics=()）。但执行 `freely feedback --kind fix` 创建 raw issue 时，platform-adapter 同时在两个平台创建：gitee #IL1YXZ 与 github #5330（raw-20261210T123126Z）。

## 影响
按能力角色设计（platform_roles.py 文档 + platform-adapter._issue_write_targets：“With capability roles configured, only the primary receives new issues”），新 issue 只应落到 primary(gitee)；intake(github) 只做入口读取 + 对“已存在副本”的尽力写。当前行为把新的事实副本写进了 intake 平台，主/入口职责被打乱，后续 issue-sync / 评论同步可能出现双平台分叉或重复。

## 根因（初步）
runtime `freely` 的 main() 在 case 分发前未 source_config（未把 config.toml export 到 env）；cmd_feedback 只从 freely_config.py print 读 FREELY_REPO_PLATFORMS，未把 FREELY_PRIMARY_PLATFORM / FREELY_INTAKE_PLATFORMS 传入 platform-adapter 子进程。于是 platform-adapter 的 resolve_roles() 读不到 primary，回退 legacy（所有 configured 平台都创建）。对比 issue-sync create 路径会 source_config，应只创建到 primary。

## 复现步骤
1. config.toml 配 FREELY_REPO_PLATFORMS=gitee,github、FREELY_PRIMARY_PLATFORM=gitee、FREELY_INTAKE_PLATFORMS=github。
2. 运行 `freely feedback --title "fix: ..." --kind fix --body "..."`。
3. 观察 adapter 输出同时在 gitee 与 github 各创建一个 issue。

## 修复方向（待 B1 收敛）
让 cmd_feedback 在调用 platform-adapter 前 source_config（export 角色变量到子进程 env），使 resolve_roles 生效；或在 feedback 路径显式把 primary/intake 传入 adapter。补一条集成测试：配置 roles 时 feedback 仅创建 primary。若“feeling 同时镜像到 intake”属有意为之，也请在此 issue 澄清并同步更新 platform_roles 文档。

> **Freely 治理**：这是 raw issue `raw-20261210T123321Z`。实现前请用 `wt-create --raw-key 20261210T123321Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
