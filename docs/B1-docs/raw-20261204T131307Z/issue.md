---
schema_version: '1'
local_id: raw-20261204T131307Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261204T131307Z-A
platform_ids:
  gitee:
    issue_id: IL0H6C
    url: https://gitee.com/zhaoquan/freely/issues/IL0H6C
    synced_at: ''
  github:
    issue_id: '5071'
    url: https://github.com/chatterzhao/freely/issues/5071
    synced_at: '2026-12-08T13:12:41Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/github-adapter/raw-20261204T131307Z/issues/I-20261204T131307Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-04T13:13:07Z'
updated_at: '2026-12-08T13:17:30Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261204T131307Z-A
source_candidate: ''
completed_at: '2026-12-08T13:15:00Z'
closeout_note: ''
severity: P1
---

# feat: GitHub adapter 自动兼容 gh 与 HTTPS+token（无 gh 时回退）

## feat: GitHub adapter 自动兼容 gh 与 HTTPS+token（无 gh 时回退）

| Field | Value |
|-------|-------|
| local_id | `raw-20261204T131307Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-04T13:13:07Z |
| updated | 2026-12-04T13:13:07Z |

---

> **Freely 治理**：这是 raw issue `raw-20261204T131307Z`。实现前请用 `wt-create --raw-key 20261204T131307Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
`docs/system/workspace/scripts/sync/github_credential.py` 的凭据候选（`env:GH_TOKEN`、`env:GITHUB_TOKEN`、`credentials.env:GITHUB_ACCESS_TOKEN`、`keyring`）**最终都通过 `gh` 二进制执行**。系统未装 gh 时，即使 `credentials.env` 已配 `GITHUB_ACCESS_TOKEN`，GitHub 侧建/读 issue、PR 仍全部失败（`github unavailable: gh not installed`），导致：
- `freely feedback` 双平台 PARTIAL（Gitee 成功、GitHub 失败）；
- `pr-merge-guarded` 的 raw-reconciliation 因 GitHub 副本缺失 `decision=block`，无法合并到 develop。

## 期望（自动兼容）
GitHub adapter 不再硬依赖 gh，按优先级自动选通道：
1) 有 `gh` → 用 gh（现有行为）；
2) 无 `gh` 但有 `GITHUB_ACCESS_TOKEN`（env 或 credentials.env）→ **直接用 GitHub REST API over HTTPS**（Authorization: Bearer）完成 issue/PR 建/读；
3) 都没有 → 明确 BLOCKING 指引（去建 PAT，跑 `freely credentials-setup`）。

## 验收
- 在"无 gh、仅 credentials.env 有 GITHUB_ACCESS_TOKEN"的环境下，`freely feedback` 能在 GitHub 成功建 issue；
- `pr-merge-guarded` 的 raw-reconciliation 通过（GitHub 副本可读）；
- 全程无需安装 gh。
