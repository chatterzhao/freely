---
schema_version: '1'
local_id: raw-20261210T082623Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082623Z-A
platform_ids:
  gitee:
    issue_id: IL1WJ7
    url: https://gitee.com/zhaoquan/freely/issues/IL1WJ7
    synced_at: ''
  github:
    issue_id: '5263'
    url: https://github.com/chatterzhao/freely/issues/5263
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:26:24Z'
updated_at: '2026-12-12T01:07:52+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T01:15:00Z'
closeout_note: ''
severity: P1
---

# fix: freely auth 绕过 freely_user_env 的凭据候选列表，Windows 下读不到 %APPDATA% 凭据

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**valid-bug，描述准确。** 已有相邻先例但都不覆盖 Windows 分叉：

- `docs/B1-docs/raw-20261208T163522Z/issue.md`（auth-discovery，已随 `35cd9f670` 落地）
- `docs/B1-docs/raw-20261208T162331Z/issue.md` + `docs/B2-docs/platform/credential-readiness/raw-20261208T162331Z/prd.md`（GH #5152）—— 该 PRD 明确写「**不改既有凭据查找顺序**」，即当时刻意没有统一。本次发现的是它留下的分叉。

## 现状证据（HEAD 99444fe81）

- `scripts/runtime/freely_user_env.py:28-46` 有 `is_windows()` 分支 → `%APPDATA%\Freely\credentials.env`，POSIX 侧还支持 `XDG_CONFIG_HOME`。
- `scripts/sync/platform_credentials.py:20-27` 自己硬编码 4 个候选（`$FREELY_ENV_FILE`、`~/.config/freely/credentials.env`、`~/.freely/credentials.env`、`<install-root>/.env`），**无 APPDATA、无 XDG_CONFIG_HOME**。
- 派发链：`bin/freely:48-50` → `auth` → `platform_credentials.py`；`bin/freely:94-96` → `credentials-setup` → `credentials-setup.sh`；`scripts/sync/platform-adapter.py` 走 `freely_user_env`。

## 实测矛盾

```
$ freely credentials-setup --check
凭证文件：C:\Users\<u>\AppData\Roaming/Freely/credentials.env（存在）
  GITHUB_ACCESS_TOKEN: 已设置（文件）
  GITEE_ACCESS_TOKEN: 已设置（文件）

$ freely auth
{ "platforms": [ { "platform": "gitee", "ready": false, "source": "none" } ], "ready": false }

$ freely feedback ...        # 走 platform-adapter.py
{ "gitee": { "issue_id": "IL1WDB", "status": "created" } }   # 实际建成功了
```

## 修复方向

`platform_credentials._env_file_values()` 改为调用 `freely_user_env.default_credentials_env_candidates()`，不要复制一份候选列表。`platform_credentials.py` 是独立文件，不受 runtime 行数门禁约束。

## 建议 severity

初版 P1 偏高但可接受：它不会阻断功能（真正建 issue 的 `platform-adapter.py` 是对的），只是让唯一的凭据就绪检查面误报。

> **Freely 治理**：这是 raw issue `raw-20261210T082623Z`。实现前请用 `wt-create --raw-key 20261210T082623Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
