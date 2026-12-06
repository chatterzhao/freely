---
schema_version: '1'
local_id: raw-20261201T072440Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T072440Z-A
platform_ids:
  gitee:
    issue_id: IKZCPA
    url: https://gitee.com/zhaoquan/freely/issues/IKZCPA
    synced_at: ''
  github:
    issue_id: '4794'
    url: https://github.com/chatterzhao/freely/issues/4794
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/generated-cache-ignore/raw-20261201T072440Z/issues/I-20261201T072440Z-A.md
last_synced_comment_at:
  github: '2026-12-06T14:44:36Z'
  gitee: '2026-12-06T14:44:36Z'
hash: ''
created_at: '2026-12-01T07:24:42Z'
updated_at: '2026-12-06T15:20:14Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261201T072440Z-A
source_candidate: ''
completed_at: '2026-12-06T14:44:35Z'
closeout_note: ''
severity: P1
---

# fix: 生成的 docs/B1-docs/ISSUES.md 未忽略，pr-merge-guarded 收尾误判未提交文件

workflow_kind: fix

## fix: 生成的 docs/B1-docs/ISSUES.md 未忽略，pr-merge-guarded 收尾误判未提交文件

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T072440Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T07:24:42Z |
| updated | 2026-12-01T07:24:42Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T072440Z`。实现前请用 `wt-create --raw-key 20261201T072440Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

raw-20261201T042749Z 分支执行 `freely pr-merge-guarded develop fix/...` 时，在完成 PR gate / issue-sync / 双远端推送之后，收尾的「工位有未提交的文件」检查持续报：

```
未跟踪的文件 (untracked):
  docs/B1-docs/ISSUES.md
```

导致合并被阻断（rc=1），而进程结束后该文件又不存在（运行期间瞬时生成）。

## 根因分析（部分）

1. `docs/B1-docs/ISSUES.md` 是 `bin/issue-index` 维护的缓存索引，文件头明示
   「Script-maintained cache. Do not edit manually.」——属于生成物，不是用户工作内容。
2. 该缓存路径没有进入 .gitignore（目前只忽略了 `docs/B1-docs/.scan-state`），
   因此任何触发索引刷新（issue-index / 相关扫描）的步骤都会在工位产生 untracked 文件。
3. `pr-merge-guarded` 收尾的 clean 检查把任何 untracked 文件都当作「可能丢失的工作」阻断；
   二者叠加 → 合并无法完成，且因为文件在运行中途生成/稍后被清理，人工 `git status` 看不到，
   表现为不可复现的随机阻断（本轮连续两次卡在同一位置）。
4. 尚未定位具体是哪一步在合并流程中触发索引写入（仓库内 grep 只找到 `bin/issue-index` 写入方
   与 runtime 的读取方，未见显式调用者），需要进一步追调用链。

## 建议修复

- 将 `docs/B1-docs/ISSUES.md` 加入 .gitignore（生成缓存不应参与 untracked 判定）。
- pr-merge-guarded / clean 检查可考虑区分「生成缓存白名单」，避免同类阻断。
- 追踪并记录实际触发 issue-index 的调用点（便于评估是否应在非交互命令中跳过索引刷新）。
- 补测试：生成 ISSUES.md 后 clean 检查不阻断；真实未提交代码仍阻断。

## 临时处置

本地在 `.git/info/exclude` 忽略该缓存以继续本轮合并（不改变仓库跟踪内容）。

### comment-20261206T144436Z
- source: system
- event: promote_finalized
- children: ["I-20261201T072440Z-A"]

拆解为以下任务:
1. [I-20261201T072440Z-A](will-be-updated)
