---
schema_version: '1'
local_id: raw-20261104T080243Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080243Z-A
platform_ids:
  gitee:
    issue_id: IKSWCG
    url: https://gitee.com/zhaoquan/freely/issues/IKSWCG
    synced_at: ''
  github:
    issue_id: '4177'
    url: https://github.com/chatterzhao/freely/issues/4177
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/tooling/command-usage/raw-20261104T080243Z/issues/I-20261104T080243Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-04T08:02:43Z'
updated_at: '2026-12-08T22:31:54+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261104T080243Z-A
source_candidate: ''
completed_at: '2026-12-08T14:40:00Z'
closeout_note: ''
---

# docs: 统一命令用法的 7 个投影面

## 根因
同一批命令的用法在 7 个地方各写一份，且已经互相矛盾；人和 agent 按哪份执行都可能被门禁打回。

## 证据
- 7 个面：`AGENTS.md`、`docs/system/workspace/commands.md`、`three-loop-capability-lifecycle.md` 的命令封装一览、`freely-workflow-guarded-execution` skill、各脚本 `usage()`、runtime 生成的 AGENTS 文本、phase-definitions。
- 已知矛盾：`feedback --repo`（runtime 已明确报错不支持，但文档仍写）；`wt-create --kind` 与 `--source platform --kind` 两种写法；`wt-close` 一步与两步两种说法；命令表缺少 IBM gate 步骤。

## 影响
- agent 按旧文档执行会直接失败，首跳成本高。
- 文档之间无法判断哪份是当前真源。
- 每次命令变更都要改 7 处，必然漂移。

## 修复方案
1. 确定唯一真源：每个命令的 manifest（参数、副作用、退出码、示例）。
2. 其余 6 个面由 manifest 生成或只保留链接，不重复正文。
3. 加一致性检查：文档中的命令示例必须能被 manifest 解析。
4. 一次性清理已知 4 处矛盾。

## 验收标准
- GREEN：每个命令只有一份 manifest，7 个面中 6 个为生成或引用。
- GREEN：`feedback --repo`、`wt-create` flags、`wt-close` 步骤、IBM gate 四处矛盾清零。
- GREEN：文档示例与 manifest 的一致性检查接入 CI。
- GREEN：`commands.md` 覆盖率从 10 个提升到全部 86 个入口。
