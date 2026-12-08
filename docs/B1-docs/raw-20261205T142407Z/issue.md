---
schema_version: '1'
local_id: raw-20261205T142407Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261205T142407Z-A
platform_ids:
  github:
    issue_id: '4853'
    url: https://github.com/chatterzhao/freely/issues/4853
    synced_at: ''
  gitee:
    issue_id: IL0PLN
    url: https://gitee.com/zhaoquan/freely/issues/IL0PLN
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/issues/I-20261205T142407Z-A.md
last_synced_comment_at:
  github: '2026-12-06T01:43:42Z'
  gitee: '2026-12-06T01:43:42Z'
hash: ''
created_at: '2026-12-05T14:24:10Z'
updated_at: '2026-12-06T01:45:55Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261205T142407Z-A
source_candidate: ''
completed_at: '2026-12-06T01:43:24Z'
closeout_note: ''
severity: P1
---

# fix: guarded merge 后投影未刷新导致 wt-create/wt-close 漂移

workflow_kind: fix

## fix: guarded merge 后投影未刷新导致 wt-create/wt-close 漂移

| Field | Value |
|-------|-------|
| local_id | `raw-20261205T142407Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/issues/I-20261205T142407Z-A.md` |
| created | 2026-12-05T14:24:10Z |
| updated | 2026-12-06T01:45:55Z |

---

> **Freely 治理**：这是 raw issue `raw-20261205T142407Z`。实现前请用 `wt-create --raw-key 20261205T142407Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
084654Z 合并进 develop（HEAD 1e1510960）后，`freely projections verify` 失败：

```
[projections] DRIFT in 2 projection(s):
  - bin/wt-close: truth changed (docs/system/workspace/scripts/worktree/wt-close); re-run record
  - bin/wt-create: truth changed (docs/system/workspace/scripts/worktree/wt-create); re-run record
```

`bin/test-all --ci` 中 `test-bin-projection.py` 为 17 ok / 3 failed，全部由上述漂移导致，阻塞 094556Z 等后续 PR 的最终证据。

## 根因假设
084654Z 的合并包含 `docs/system/workspace/scripts/worktree/wt-close` 与 `wt-create` 真源改动，但没有同步 `projection.lock` / `bin/wt-close` / `bin/wt-create` 投影。当前 guarded merge 没有在最终树上强制校验投影一致性，导致跨工位合并后留下 fail-closed 债务。

## 影响
- develop 基线全量测试不绿，所有后续工位无法取得可信最终证据。
- 投影一致性门禁只能发现漂移，不能阻止这类合并进入 protected branch。
- 格式/投影问题若靠每个 AI 手工记录，会继续漂移。

## 验收标准
1. 在当前 develop 上刷新 `wt-close` / `wt-create` 投影，使 `freely projections verify` rc=0。
2. `pr-merge-guarded`（dry-run 与正式 merge 路径）在最终/暂存树上执行投影一致性校验；漂移必须阻断合并。
3. 增加回归测试：修改有投影的真源但不更新 `projection.lock` 时，合并门禁 fail-closed；正常 `freely projections record` 后通过。
4. 不删弱既有 `test-bin-projection.py` 或 CI_CORE 断言。
5. 证据绑定最终 HEAD，并经独立评审后按 guarded PR 流程合并。

### comment-20261206T014337Z
- source: system
- event: promote_finalized
- children: ["I-20261205T142407Z-A"]

拆解为以下任务:
1. [I-20261205T142407Z-A](will-be-updated)
