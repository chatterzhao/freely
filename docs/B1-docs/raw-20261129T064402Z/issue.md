---
schema_version: '1'
local_id: raw-20261129T064402Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261129T064402Z-A
platform_ids:
  github:
    issue_id: '4768'
    url: https://github.com/chatterzhao/freely/issues/4768
    synced_at: ''
  gitee:
    issue_id: IKYQPQ
    url: https://gitee.com/zhaoquan/freely/issues/IKYQPQ
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/issues/I-20261129T064402Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-29T06:44:02Z'
updated_at: '2026-11-29T07:48:14Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261129T064402Z-A
source_candidate: docs/B1-docs/raw-20261129T064402Z/candidates.md
completed_at: '2026-11-29T07:17:14Z'
closeout_note: ''
severity: P1
---

# feat: dropped docs-only closeout lane

workflow_kind: feature

## feat: dropped docs-only closeout lane

| Field | Value |
|-------|-------|
| local_id | `raw-20261129T064402Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-29T06:44:02Z |
| updated | 2026-11-29T06:44:02Z |

---

> **Freely 治理**：这是 raw issue `raw-20261129T064402Z`。实现前请用 `wt-create --raw-key 20261129T064402Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 问题

Freely 的 `dropped` 是治理终态（前提被推翻 / 诉求被覆盖），其唯一合法产物是**判定证据文档**（`docs/B1-docs/raw-<key>/brainstorms.md` + `issue.md` 的 `phase_state`/`closeout_note`）。但现有门禁整条链按**实现交付**设计：B2 产物、测试执行证据、五阶段 review 签名、dev↔test 一致性。dropped 变更天然不含、也不该含任何一项，于是在合并路径上被系统性地硬失败。

`phase_gate.py:1-9` 已确立正确判据（`dropped + docs only -> allow`），`pr-create-guarded:62-65` 的 Step 0b 已改调它。这是唯一已落地的半步，其余全部仍按 absorbed 假设。

首个受害者是 `fix/raw-20260717T121710Z-cluster-drop-verdict`（11 条 dropped raw 的判定文档，PR #4765 / Gitee #167）：Step 0b 已放行，卡在 pr-merge Step 4/4 副本对账。实测 receipt：

```
ok=False decision=block
 - local content_diverged | local canonical content differs from platforms
 - local missing_local_title | .../raw-20260717T121710Z/issue.md: no H1 ...
```

平台侧事实是健康的（无 platform scope 诊断，双平台副本一致）。也就是说：**被拦的不是漂移，而是 closeout 文档的固有形态**——正文是判定证据而非平台镜像，且历史文档无 H1。

## 逐门禁现状（源码行号已核对）

| 门禁 | 位置 | 现状 | 应有 |
|---|---|---|---|
| Step 0b 阶段门 | `pr-create-guarded:62-65` / `phase_gate.py:55-78` | 已放行 | 保留 |
| 副本对账 local 标题 | `raw-reconciliation-gate.py:94-103` | `missing_local_title` 导致 exit 1 | lane 时跳过 |
| 副本对账 local 内容 | `raw_reconciliation.py:192-204` | local 与平台不一致则 `content_diverged` | lane 时跳过 local 维度 |
| 对账封装 | `worktree-common.sh:306-348` | 固定 `--require-local` | 传入 lane 判定 |
| 五阶段 review 签名 | `pr-create-guarded:233-288` | DB 可用时 `MISSING:b1` 则 exit 1 | lane 只需 B1 review verdict |
| pretests 证据 | `pr-create-guarded:314-357` | 缺 `test-gate.env` 则 exit 1 | lane 跳过（保留 tracked 文件守卫 `:296-308`） |
| pr-review I-* 发现 | `pr-review-guarded` I-* 段 | 要求 I-* / verification_artifact_dir | lane 跳过，只审 L0 + 判定证据 + 白名单路径 |
| wt-close 阶段门 | `wt-close:610-635` | 只认 completed/absorbed | 加 dropped |
| wt-close 测试工位 | `wt-close:650-661` | 无 test 工位则 exit 1 | lane 跳过 |
| merge 侧 dropped 校验 | `governance-merge-gate:1067-1074` | 5 项白名单，与 phase_gate 一致 | 单源化 |

## 自举悖论（本 issue 存在的原因）

lane 的修复必须改 `docs/system/workspace/scripts/`，而 `phase_gate.py:64-72` 规定 dropped 不得携带白名单外文件；`governance-merge-gate:1067` 又用**整个 merge** 的改动集判定，故 merge 里只要有一个脚本文件，全部 dropped raw 都会报错。

因此 lane 必须先以一个**独立工位**落地，判定文档的 docs-only 通道才能打开。顺序不可颠倒。

## 方案

1. **单源化 lane 判据**：新增 lifecycle 层共享模块（如 `dropped_lane.py`），提供 `classify(phase_state, changed_paths) -> "absorbed" | "dropped-docs-only" | "deny"` 与 `detect(project, raw_key, base) -> verdict`，`GOVERNANCE_DOC_PREFIXES` 作为唯一常量。`phase_gate.py` 与 `governance-merge-gate` 均改为引用它，消除两处人工同步。
2. **补上悬空的漂移测试**：`phase_gate.py:24-26` 的注释声称 "t-phase-gate-01.sh fails if the two drift"，但该测试**不存在**（实测 tests/ 目录无此文件）。新增真实测试，覆盖四象限与白名单等价性。
3. **副本对账支持 lane**：`raw-reconciliation-gate.py` 新增显式开关（如 `--dropped-docs-only`，或自动 detect），lane 时跳过 local 维度（`missing_local_title`、local `content_diverged`）；**平台间 facts 保持 fail-closed**（`missing_replica` / `non_canonical_title` / 平台间 `content_diverged` 照旧阻断）。
4. **四命令识别 lane**：`pr-create`（review signature、pretests，保留 tracked 守卫）、`pr-review`（I-* 跳过，B1 verdict 保留）、`pr-merge`（经 common.sh 自动生效）、`wt-close`（phase_state 加 dropped、跳过测试工位）。

## 判据边界（缺一即回归）

- 只读门禁保持 write-free：不建工位、不写平台、不自愈。
- lane 不等于免检：B1 review verdict 仍是硬要求。
- 平台间 facts 不降级。
- absorbed 分支零行为变化。

## 验收标准

- RED：`phase_state=dropped` + 仅 `docs/B1-docs/` 变更，跑 `wt-close` 当前 exit 1；`pr-merge` 对账当前 `content_diverged`。两者在修复前必须失败。
- GREEN：同条件下 `pr-create` / `pr-review` / `pr-merge` / `wt-close` 四步全通，且不产生任何测试证据伪造。
- GREEN：`dropped` + 一个 `docs/system/workspace/scripts/` 文件则 Step 0b 与 merge gate 仍 deny（越界清单列出该文件）。
- GREEN：`absorbed` 分支行为零变化（回归）。
- GREEN：白名单两处判据对同一份变更给出相同结论（新增测试守护）。
- 端到端：`fix/raw-20260717T121710Z-cluster-drop-verdict` rebase 后作为首个 dropped docs-only closeout 真实走通并合入 develop。

