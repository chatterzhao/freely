---
schema_version: '1'
local_id: raw-20261210T135902Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T135902Z-A
platform_ids:
  gitee:
    issue_id: IL1ZCR
    url: https://gitee.com/zhaoquan/freely/issues/IL1ZCR
    synced_at: ''
  github:
    issue_id: '5359'
    url: https://github.com/chatterzhao/freely/issues/5359
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T13:59:02Z'
updated_at: '2026-12-11T18:21:26+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T10:30:00Z'
closeout_note: ''
severity: P2
---

# fix: meta scaffold 的 CLI banner 被写入 stdout，重定向生成的文件含非法首行

## 现象
按 B2 skill 文档执行 `bash bin/freely meta scaffold linked ... > docs/B2-docs/.../issues/I-xxx.md`，生成文件第一行是 `  ▸ freely [dev]`，位于 `---` YAML frontmatter 之前，导致门禁无法解析（解析出 issue_id=missing 或 phase_state 异常）。

## 复现
任意项目执行 `freely meta scaffold linked --key K --issue I-K-A --title T --milestone M --pre-tests-path P --verification-dir V > /tmp/out.md`，查看 /tmp/out.md 首行。

## 根因
CLI 命令包装层把 `  ▸ freely [dev]` banner 打印到 stdout；scaffold 本身也用 print 输出正文，两者共用 stdout，文档化的重定向无法得到纯净产物。

## 影响
B2 物化 I-* issue 时按官方命令操作会生成非法 frontmatter，门禁拒绝，用户被迫手工删首行（dogfood 中实际发生）。

## 期望
banner 走 stderr 或提供 `--quiet/--stdout` 模式；scaffold 支持 `--output <path>` 直接写文件，避免依赖重定向。

> **Freely 治理**：这是 raw issue `raw-20261210T135902Z`。实现前请用 `wt-create --raw-key 20261210T135902Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
