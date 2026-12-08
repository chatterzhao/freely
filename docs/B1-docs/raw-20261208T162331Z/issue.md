---
schema_version: 1
local_id: raw-20261208T162331Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T162331Z-A
platform_ids:
  github:
    issue_id: '5152'
    url: https://github.com/chatterzhao/freely/issues/5152
    synced_at: ''
  gitee:
    issue_id: IL1FWI
    url: https://gitee.com/zhaoquan/freely/issues/IL1FWI
    synced_at: '2026-12-08T16:29:21Z'
primary_platform: github
canonical_issue_path: null
last_synced_comment_at: {}
hash: null
created_at: '2026-12-08T16:23:31Z'
updated_at: '2026-12-08T16:29:21Z'
intake_id: null
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T162331Z-A
source_candidate: null
completed_at: '2026-12-08T16:30:00Z'
closeout_note: null
---


# feat: 平台凭据就绪校验与 freely auth 引导

## 现象
收养 Gitee IL05A4 的可最小验证部分：多平台凭据分散，无统一就绪校验；缺 freely auth 引导入口。

## 期望
新增 platform-adapter 的分平台凭据就绪校验函数 credential_readiness()，输出每个配置平台是否有可用凭据及来源；新增 freely auth <平台> 引导命令（输出建 token URL/权限/存放路径，不实现 OAuth 浏览器授权，留后续）。

## 边界
不实现 OAuth 浏览器授权；不改既有凭据查找顺序。

> **Freely 治理**：这是 raw issue `raw-20261208T162331Z`。实现前请用 `wt-create --raw-key 20261208T162331Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
