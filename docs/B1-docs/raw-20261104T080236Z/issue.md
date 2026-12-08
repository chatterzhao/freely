---
schema_version: '1'
local_id: raw-20261104T080236Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080236Z-A
platform_ids:
  gitee:
    issue_id: IKSWCF
    url: https://gitee.com/zhaoquan/freely/issues/IKSWCF
    synced_at: ''
  github:
    issue_id: '4176'
    url: https://github.com/chatterzhao/freely/issues/4176
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/tooling/doc-schema/raw-20261104T080236Z/issues/I-20261104T080236Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-04T08:02:36Z'
updated_at: '2026-12-08T22:21:50+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261104T080236Z-A
source_candidate: ''
completed_at: '2026-12-08T14:30:00Z'
closeout_note: ''
---

# refactor: 把生成规范从 gate 常量抽成机器可读 schema

## 根因
文档生成规范没有独立工件：真正的 schema 隐在 gate 源码常量里，skill 用表格复制一份并标注「从 gate 源码提取」，LAWS 只写要求。字段变更需要同步 5 处以上，且没有一处是权威。

## 证据
- `docs/system/workspace/scripts/quality/pretests-gate:71-111` 的 `REQUIRED_SECTION_NAMES / VALID_SURFACE_KINDS / VALID_TARGET_LANES / VALID_PROMOTION_GATES / ADEQUACY_REQUIRED_FIELDS` 才是实际 schema。
- `skills/freely-doc-B2_IBM-execution/SKILL.md:393` 用整节表格复制这些值，并标注「枚举值合法范围（从 gate 源码提取）」。
- `LAWS.md:63`（4c）只写要求，不写枚举。
- 现有实例规模：pre-tests.md 464 份、issue.md 799 份、candidates.md 998 份。
- 唯一已落地的 schema 模块是 `lifecycle/raw_metadata_contract.py`，只覆盖 raw frontmatter。

## 影响
- 任何字段/枚举变更要同步 gate + skill + LAWS + 模板 + 测试，漏一处即漂移。
- 文档与 gate 的校验规则必然分叉，且无法自动检测。
- 464 份历史 pre-tests 无法批量校验。

## 修复方案
1. 抽 `contracts/doc-schema/`：pre-tests、I-issue、raw、candidate、milestone 各一份 YAML，定义字段、类型、枚举、必填、示例。
2. gate 改为加载 schema 并校验，报错引用 `schema 路径 + 字段路径`。
3. skill 的枚举表改为从 schema 生成的块，不再手写。
4. LAWS 只保留要求与引用，不复制枚举。
5. 提供 `freely docs validate` 批量校验现有实例，先输出基线不阻塞。

## 验收标准
- GREEN：`contracts/doc-schema/pre-tests.yaml` 存在，pretests-gate 从它加载枚举。
- GREEN：B2 skill 中不再有手写枚举表，改为生成块。
- GREEN：`grep -r "从 gate 源码提取" docs/` 为 0。
- GREEN：`freely docs validate` 能对 464 份 pre-tests 输出通过/失败清单。
