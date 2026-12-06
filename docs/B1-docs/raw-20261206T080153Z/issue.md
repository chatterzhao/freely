---
schema_version: '1'
local_id: raw-20261206T080153Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261206T080153Z-A
platform_ids:
  github:
    issue_id: '4863'
    url: https://github.com/chatterzhao/freely/issues/4863
    synced_at: ''
  gitee:
    issue_id: IL0S5A
    url: https://gitee.com/zhaoquan/freely/issues/IL0S5A
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/progress-artifact-binding/raw-20261206T080153Z/issues/I-20261206T080153Z-A.md
last_synced_comment_at:
  github: '2026-12-06T09:15:48Z'
  gitee: '2026-12-06T09:15:48Z'
hash: ''
created_at: '2026-12-06T08:01:53Z'
updated_at: '2026-12-06T09:15:54Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261206T080153Z-A
source_candidate: ''
completed_at: '2026-12-06T09:15:48Z'
closeout_note: ''
severity: P1
---

# fix: dev-loop skill 的 progress 路径与 governance gate 不一致

workflow_kind: fix

## fix: dev-loop skill 的 progress 路径与 governance gate 不一致

| Field | Value |
|-------|-------|
| local_id | `raw-20261206T080153Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-06T08:01:53Z |
| updated | 2026-12-06T08:01:53Z |

---

> **Freely 治理**：这是 raw issue `raw-20261206T080153Z`。实现前请用 `wt-create --raw-key 20261206T080153Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
skill:freely-dev-loop-execution §情景 B 要求把执行态写入 docs/B2-docs/{epic-name}/p-{issue}.md；但 governance-merge-gate:1150 的 progress_paths 只匹配 docs/B2-docs/ibm/_legacy-progress/.+\.md$。本轮 raw-20261206T064906Z 按 skill 写了 docs/B2-docs/platform-sync/p-I-20261206T064906Z-A.md，pr-create-guarded Step 2c2 报 “touches capability/implementation changes while still in phase in_dev, but the same develop-bound diff carries no same-line progress artifact”。把同一 progress 放到 _legacy-progress 并补 - issue_id / - issue_path 后门禁立即通过。

## 根因
progress 路径存在两套说法：skill 是 agent 的权威指引，gate 是合并判定真源，二者未由单一契约或回归测试绑定。历史：d3f1616d3（2026-07-05 09:59）把 gate/hook 路径迁到 B1-docs/B2-docs 并引入 _legacy-progress 匹配；afbc9607d（2026-07-05 16:43）随后在 skill 写入泛化的 {epic}/p-{issue}.md；db576d63c（2026-08-04）提交名直接是 “relocate progress to gate-recognized path”；另有 065e6654c / 19857e8ac 批量迁移 legacy progress。说明这是 skill 描述滞后于门禁真源，不是一次性放错文件。

## 影响
任何按 dev-loop skill 写 progress 的 lane，在 I-* 仍为 in_dev 且带实现变更时，pr-create-guarded 都会先误拦，迫使执行者靠报错反推真实路径。重复出现会诱导 agent 绕过或凑字段，损害吃狗粮体验。

## 修复方案
最小修复：更新 dev-loop skill / B2 参考，把 progress 明确写到 gate 可识别的 docs/B2-docs/ibm/_legacy-progress/<story-or-raw>/p-I-{key}-{suffix}.md，并要求 - issue_id / - issue_path；更强方案由 B1 定夺：把 progress 路径提升为单一契约，由 gate 与 skill 共同消费，不得放宽 GATE。必须加回归测试：断言 skill 文档示例路径能被 governance-merge-gate 的 progress_paths 正则识别。

## 验收
1) 按 skill 指引创建的 progress 能直接通过 pr-create-guarded，无需人工改路径；2) governance-merge-gate 的 progress 绑定强度不降低（仍要求 issue_id/issue_path 且同链）；3) 有测试钉住 skill 示例与 gate 正则一致；4) 不修改本轮 raw-20261206T064906Z 的实现范围。

### comment-platform-1
- source: platform
- event: mirrored

#### resolution-20261206T092335Z
- status: adopted
- reason: 平台评论给出的独立落点判断已作为 B1 决策依据，canonical progress 与 gate 谓词按该方向实现。
- resolved_by: workbuddy

## 独立补充分析（不单以 skill 或门禁为准）
progress 的职责来自 LAWS §2A/§2B：它是 dev-loop 执行态与恢复锚点，绑定在 I-* issue -> progress/recovery -> completed 链上；跟踪实现、测试、阻塞、恢复与回写，不跟踪 B1/B2 文档收敛。因此它应属于某个 I-* issue 的延续产物，必须显式绑定 owner，并且可发现、可恢复。

## 我的落点判断
新 lane 的 progress 应随 owner issue 放在同一 B2 能力域/故事包内，例如 docs/B2-docs/{epic}/{story}/raw-{key}/progress/p-I-{key}-{suffix}.md。docs/B2-docs/ibm/_legacy-progress/** 从命名与历史看是 2026-07 路径迁移的历史隔离区，不应成为新 lane 的规范落点；把新 progress 永久写进去是门禁兼容驱动的逆向适配。

## 历史评估
19857e8ac 把旧 issue/progress 迁进 _legacy-* 是合理历史整理；d3f1616d3（2026-07-05 09:59）把 gate progress_paths 固定为 _legacy-progress 正则在迁移期是兼容措施；afbc9607d（同日 16:43）skill 写泛化路径造成真实漂移；db576d63c（2026-08-04 relocate progress to gate-recognized path）和 065e6654c 是人工绕过漂移，不是证明 legacy 目录设计正确；2026-11-30 的非 legacy progress 显示近期实践已回到 epic 共置，gate 未同步。

## 正确维护方式
由 dev-loop 在 done_b2_ibm -> in_dev 时创建 progress；文件显式 issue_id/issue_path 绑定 owner；每次阶段迁移与 issue/milestone 同一治理事务更新；merge 后写终态；恢复按 recovery -> progress -> issue -> milestone 读取。门禁应按显式 owner 绑定识别 progress（legacy 只读兼容），而不是按目录硬编码；skill 与 gate 必须由同一契约和测试绑定，不降低 GATE。


### comment-20261206T091548Z
- source: system
- event: promote_finalized
- children: ["I-20261206T080153Z-A"]

拆解为以下任务:
1. [I-20261206T080153Z-A](will-be-updated)
