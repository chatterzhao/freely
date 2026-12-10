---
schema_version: '1'
local_id: raw-20261210T113200Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T113200Z-A
platform_ids:
  gitee:
    issue_id: IL1YJG
    url: https://gitee.com/zhaoquan/freely/issues/IL1YJG
    synced_at: ''
  github:
    issue_id: '5307'
    url: https://github.com/chatterzhao/freely/issues/5307
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/quality/governance-check/raw-20261210T113200Z/issues/I-20261210T113200Z-A.md
last_synced_comment_at:
  github: '2026-12-10T12:36:46Z'
  gitee: '2026-12-10T12:36:46Z'
hash: ''
created_at: '2026-12-10T11:32:00Z'
updated_at: '2026-12-10T14:46:30Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T113200Z-A
source_candidate: ''
completed_at: '2026-12-10T12:20:00Z'
closeout_note: ''
severity: P2
---

# fix: governance-check 缺 rg 预检，rg 不存在时把已有字段误报为缺失

## 现象

`docs/system/workspace/scripts/quality/governance-check` 大量使用 `rg` 做字段/索引存在性检查（如 891-893 行 `rg -n "promoted_issue_path:" ...`），但没有预检 `rg` 是否可用。当前沙箱 PATH 中没有 `rg`（which rg 为空），运行时每条 rg 检查都因 command not found 返回非 0，被 `|| fail` 当成"字段缺失"，一次治理检查产生 6884 个误报。

## 复现

1. 在没有安装 ripgrep 的环境执行 `freely governance-check`。
2. 观察对确实包含 `promoted_issue_path:` / `milestone:` / `session_refs:` 的 candidates.md 报 "missing ..."。
3. `which rg` 为空即可确认根因。

## 影响

治理门禁失去可信度：真实缺陷被淹没在误报里，开发者无法区分；无 rg 环境下无法用 governance-check 自检。

## 期望

启动时先做 `command -v rg` 预检：缺失时给出明确错误（提示安装 ripgrep 或提供 grep 兜底），而不是把每条检查误判为字段缺失。建议对纯存在性检查提供 `grep -q` 兜底以保证跨平台一致（见 CROSS_PLATFORM_CONTRACT）。

> 这是 dogfood 自举中真实踩到的问题：在 fix 工位执行 governance-check 验证 B1/B2 文档时，对已写入全部必需字段的 candidates.md 误报缺字段。

> **Freely 治理**：这是 raw issue `raw-20261210T113200Z`。实现前请用 `wt-create --raw-key 20261210T113200Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261210T123646Z
- source: system
- event: promote_finalized
- children: ["I-20261210T113200Z-A"]

拆解为以下任务:
1. [I-20261210T113200Z-A](will-be-updated)
