---
schema_version: '1'
local_id: raw-20261210T050149Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T050149Z-A
platform_ids:
  gitee:
    issue_id: IL1TV8
    url: https://gitee.com/zhaoquan/freely/issues/IL1TV8
    synced_at: ''
  github:
    issue_id: '5251'
    url: https://github.com/chatterzhao/freely/issues/5251
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T05:01:49Z'
updated_at: '2026-12-11T15:21:22+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T050149Z-A
source_candidate: docs/B1-docs/raw-20261210T050149Z/candidates.md#C-20261210T050149Z-A
completed_at: '2026-12-11T15:35:00Z'
closeout_note: ''
severity: P1
---

# fix: issue 关闭后 doing 标签残留（关闭路径未统一释放）

## 现象

大量已 closed 的 issue 仍带 `doing` 标签，且 `raw-20261207T070858Z` 声称已修「doing 标签未在平台关闭时统一释放」。

## 证据

Gitee（`state=closed&labels=doing`）13 条，含：
- IL1L8T（RAW-20261209T060938Z）closed 2026-12-09T22:42:31，仍在 doing
- IL1I5N、IL1ECA、IL0PLN、IKZA33、IKZ3GJ、IKYQ55、IKYP3Q、IKYOXT、IKSWBW、IKSWBO、IKSWB5 …

GitHub（`--label doing --state closed`）同样命中多条，如 #5092（RAW-20261130T114703Z，closed 2026-12-08）、#5033、#4853、#4767、#4766、#4761 …

关键时间线：
- `e99a9aee7`（2026-12-07）合并 `fix/raw-20261207T070858Z-doing-release-on-close`
- `9dc2e8fdc`（2026-12-09T19:55）合并 doing 归属判定改动
- IL1L8T 于 2026-12-09T22:42 关闭后仍带 doing → 修复后仍复现

现场复现：
```
freely doing-status 20261209T060938Z
# gitee: doing true, github: doing false, holders: [gitee], local: null
```

另一条直接报错样本（wt-close 输出）：
```
DELETE /repos/zhaoquan/freely/issues/IL1N4A/labels/doing failed: HTTP 404: {"message":"Labels not found"}
```

## 根因（已定位四处）

1. **关闭核心不释放 doing**
   `docs/system/workspace/scripts/sync/platform-adapter.py:close_issue()`（约 1857 行）只调 `h.close_issue()`；`close_dropped()`、`_close_from_truth()`、`docs/system/workspace/scripts/lifecycle/raw_lifecycle_effects.py` 的 `close-platforms` / `close-linked` 同样不释放。只有 `bin/issue-sync.d/cmd-close.sh`、`wt-close`、`wt-adopt-pr` 旁路调用 `release-doing`。
2. **无本地 claim 时拒绝释放**
   `claim_ownership_decision()` 在 `read_local_ownership()` 为 None 时返回 `(False, no_local_claim)`；`release_doing()` 于是 `blocked`。wt-close 把释放失败当 warning（fail-soft），标签永久留下。跨设备、换工位、claim 文件被清理后必然命中。
3. **Gitee 404 非幂等**
   Gitee `remove_label` 对不存在的标签返回 404 `Labels not found`，被当失败；应视为 already-released 成功。
4. **只释放 primary / 双平台不对称**
   `release_doing` 遍历 `_claim_platforms()`，但实际残留常是单平台（gitee 留、github 已清）。

## 影响

- closed issue 目录持续脏，scan / 检索 / 看板误判
- doing 语义被稀释，无法用它判断在办
- 每次都要人工清理标签

## 修复方向（待 B1 收敛）

1. 把 doing 释放收进 `close_issue()` / `close_dropped()` / `_close_from_truth()` / `raw_lifecycle_effects` 的**关闭成功路径内部**，而不是散落在调用点；关闭即释放，幂等。
2. 释放时不再用本地 claim 作为硬前置：关闭动作本身即授权释放（或把 no_local_claim 视为 self，只对 other_session 拦截）。
3. Gitee `remove_label` 把 404 / Labels not found 归一化为成功。
4. 增加回归测试：本地无 claim 记录时关闭 issue，仍能清掉两个平台的 doing；已无标签时重复释放返回成功。
5. 一次性清理现存 closed+doing 残留（脚本 + 证据）。

## 验收

- 新关闭的 issue（任何关闭入口、任何设备、无本地 claim）关闭后两平台都不再带 doing
- 对已无 doing 的 issue 重复释放返回成功而非 404 失败
- 现存 closed+doing 集合清零并可重复执行

> **Freely 治理**：这是 raw issue `raw-20261210T050149Z`。实现前请用 `wt-create --raw-key 20261210T050149Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
