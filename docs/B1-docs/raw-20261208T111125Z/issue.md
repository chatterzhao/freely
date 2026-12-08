---
schema_version: '1'
local_id: raw-20261208T111125Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T111125Z-A
platform_ids:
  github:
    issue_id: '5037'
    url: https://github.com/chatterzhao/freely/issues/5037
    synced_at: ''
  gitee:
    issue_id: IL1EGV
    url: https://gitee.com/zhaoquan/freely/issues/IL1EGV
    synced_at: '2026-12-08T11:17:53Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/issues/I-20261208T111125Z-A.md
last_synced_comment_at:
  github: '2026-12-08T11:19:06Z'
  gitee: '2026-12-08T11:19:06Z'
hash: ''
created_at: '2026-12-08T11:11:25Z'
updated_at: '2026-12-08T11:33:25Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T111125Z-A
source_candidate: ''
completed_at: '2026-12-08T11:19:05Z'
closeout_note: ''
severity: P2
---

# feat: 平台凭据引导收养 IL0H31（token 引导+脚本+adapter 探测）

## 背景
收养 Gitee issue IL0H31：freely 的 issue/PR/label 走 REST API 必须有 token，SSH 只覆盖 git。当前无 token 时 feedback 双平台失败且回滚本地 raw，用户不知道去哪建 token、给什么权限、放哪个文件、字段叫什么。

## 期望
1) templates/credentials.env.example 引导文件（平台建 token URL、权限、各 OS 路径与字段、chmod 600）。
2) freely credentials-setup 交互脚本（bash + PowerShell）：隐藏输入、写正确路径/字段、换行安全、多平台依次配置。
3) platform-adapter.py / github_credential.py 自动探测 gh/env/credentials.env，缺失时给 BLOCKING 可操作提示。

## 现状
部分本地工作已存在于 develop stash@{0}（bin/freely dispatch + credentials-setup.sh + credentials.env.example），需在工位中接续完成并补齐 adapter 探测引导。

> **Freely 治理**：这是 raw issue `raw-20261208T111125Z`。实现前请用 `wt-create --raw-key 20261208T111125Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T111905Z
- source: system
- event: promote_finalized
- children: ["I-20261208T111125Z-A"]

拆解为以下任务:
1. [I-20261208T111125Z-A](will-be-updated)
