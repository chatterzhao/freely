---
schema_version: '1'
local_id: raw-20261104T080305Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080305Z-A
platform_ids:
  gitee:
    issue_id: IKSWCL
    url: https://gitee.com/zhaoquan/freely/issues/IKSWCL
    synced_at: ''
  github:
    issue_id: '4180'
    url: https://github.com/chatterzhao/freely/issues/4180
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/issues/I-20261104T080305Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-04T08:03:05Z'
updated_at: '2026-12-09T01:01:24+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
  - I-20261104T080305Z-A
source_candidate: ''
completed_at: '2026-12-08T17:10:00Z'
closeout_note: ''
---

# refactor: 降低产物语料规模对 schema 变更的放大成本

## 根因
文档实例规模已经很大（pre-tests 464、issue 799、candidates 998、code-review 约 1,000、milestone 61），任何字段/枚举变更都变成大规模数据迁移，且没有批量校验与迁移工具。

## 证据
- `docs/B1-docs` 下 issue.md 799 份、candidates.md 998 份、brainstorms.md 645 份。
- `docs/B2-docs` 下 pre-tests.md 464 份、tasks.md 397 份。
- 历史迁移靠一次性脚本（如批量 phase_state 收尾），无通用迁移框架。
- 字段变更目前要同时改 gate、skill、LAWS、模板、测试。

## 影响
- 一个字段变更的成本随实例数线性上升，团队倾向不改。
- 历史实例无法批量验证，坏数据只能靠个例发现。
- schema 演进被语料规模锁死。

## 修复方案
1. 提供 `freely docs migrate --field <name> --from <v> --to <v>`：dry-run 优先，输出将改动的文件清单。
2. 迁移脚本幂等、可回滚，带 `--limit` 分批。
3. 每次 schema 变更必须附迁移脚本与基线报告（多少实例受影响）。
4. 建立坏数据扫描：批量校验现有实例，输出不合规清单而非逐个人工找。

## 验收标准
- GREEN：存在通用迁移命令，支持 dry-run、分批、回滚。
- GREEN：对任一字段变更，能在一次运行内给出受影响实例数与文件清单。
- GREEN：坏数据扫描覆盖 B1/B2 全部 md 实例，输出不合规清单。
- GREEN：迁移后 464 份 pre-tests 全部通过 schema 校验。

### comment-platform-1

#### resolution-20261208T171000Z
- status: adopted
- reason: 评论即本 raw 的拆解任务，已由 I-20261104T080305Z-A 承接实现
- resolved_by: codebuddy
- source: platform
- event: mirrored

拆解为以下任务:
1. [I-20261104T080305Z-A](will-be-updated)

