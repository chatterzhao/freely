---
schema_version: '1'
local_id: raw-20261212T081731Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261212T081731Z-A
platform_ids:
  gitee:
    issue_id: IL2BHB
    url: https://gitee.com/zhaoquan/freely/issues/IL2BHB
    synced_at: ''
  github:
    issue_id: '5512'
    url: https://github.com/chatterzhao/freely/issues/5512
    synced_at: '2026-12-12T08:18:25Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-12T08:17:31Z'
updated_at: '2026-12-12T08:33:35Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T08:26:00Z'
closeout_note: ''
severity: P2
---

# fix: 重命名 freely-test-execution → freely-test-GREEN-execution

## 背景
两个 TDD 阶段 skill 命名不对称：RED 阶段是 `freely-test-RED-execution`（frontmatter loop: red），GREEN 阶段却叫 `freely-test-execution`（frontmatter loop: green，正文自称 test-GREEN）。名字层面看不出 RED/GREEN 配对，增加心智负担。

## 现状
- 目录 `docs/system/workspace/skills/freely-test-execution/`（loop: green）
- `skill-map.yaml` 中 `"green": "freely-test-execution"`
- `AGENTS.md`、`agents/*`、workflow skill 全链路、`scripts/runtime/freely`、`three-loop-capability-lifecycle.md` 等多处按旧名引用

## 期望
把 GREEN 阶段 skill 重命名为 `freely-test-GREEN-execution`，与 RED 对称；同步更新 skill 目录名、frontmatter `name`、`skill-map.yaml` 及所有文档/脚本引用，降低心智负担。

## 验收
- 目录名、frontmatter name、skill-map key 与 green 映射全部为 `freely-test-GREEN-execution`
- `bin/check-skill-frontmatter` 通过
- 除历史测试证据 .log 外，仓库内不再有旧名 `freely-test-execution` 残留

> **Freely 治理**：这是 raw issue `raw-20261212T081731Z`。实现前请用 `wt-create --raw-key 20261212T081731Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
