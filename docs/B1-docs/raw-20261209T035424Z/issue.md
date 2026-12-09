---
schema_version: '1'
local_id: raw-20261209T035424Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T035424Z-A
platform_ids:
  gitee:
    issue_id: IL1JGR
    url: https://gitee.com/zhaoquan/freely/issues/IL1JGR
    synced_at: ''
  github:
    issue_id: '5178'
    url: https://github.com/chatterzhao/freely/issues/5178
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/issues/I-20261209T035424Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T03:54:24Z'
updated_at: '2026-12-09T17:51:32+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261209T035424Z-A
source_candidate: ''
completed_at: '2026-12-09T10:05:00Z'
closeout_note: ''
severity: P2
---

# docs: availability-manager references 断链

## 背景
skill ↔ 代码/门禁对齐审计中，发现 `freely-ai-cli-availability-manager` 的「合并自 freely-tool-cc-codex-mcp-runtime」章节存在 4 处 references 断链：文件在删并时已加 `merged-` 前缀，但 SKILL.md 正文的引用链接还指向旧名。

## 现状（已核实的断链）
`docs/system/workspace/skills/freely-ai-cli-availability-manager/SKILL.md`：
- 正文第 179–182 行（workflow 步骤）与第 201–204 行（References 清单）引用了 4 个不存在的文件：
  - `references/provider-setup.md` → 实际是 `references/merged-provider-setup.md`
  - `references/mcp-install.md` → 实际是 `references/merged-mcp-install.md`
  - `references/runtime-policy.md` → 实际是 `references/merged-runtime-policy.md`
  - `references/verification-checklist.md` → 实际是 `references/merged-verification-checklist.md`

## 期望
- 把这 4 处引用指向改为 `merged-*.md` 真实路径（或删除已不适用的一段，由处理者按该章节实际留存价值判断）。
- 复核是否存在引用完整性门禁缺口：当前无任何 lint 校验 SKILL.md 的 `references/` 链接是否真实存在（本次是手工发现）。

## 验收
- 上述 4 处引用均可解析到真实文件（`test -e` 通过）。
- `grep references/provider-setup\|references/mcp-install\|references/runtime-policy\|references/verification-checklist` 不再命中旧名。

## 处理路径
纯文档断链，符合 docs-only 门禁；由 Freely 自身按规范流程处理，不涉及逻辑变更。

> **Freely 治理**：这是 raw issue `raw-20261209T035424Z`。实现前请用 `wt-create --raw-key 20261209T035424Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
