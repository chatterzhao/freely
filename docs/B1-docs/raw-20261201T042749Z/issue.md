---
schema_version: '1'
local_id: raw-20261201T042749Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T042749Z-A
platform_ids:
  gitee:
    issue_id: IKZ9BN
    url: https://gitee.com/zhaoquan/freely/issues/IKZ9BN
    synced_at: ''
  github:
    issue_id: '4787'
    url: https://github.com/chatterzhao/freely/issues/4787
    synced_at: '2026-12-01T06:16:33Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/issues/I-20261201T042749Z-A.md
last_synced_comment_at:
  gitee: '2026-12-01T05:32:08Z'
  github: '2026-12-01T06:18:44Z'
hash: ''
created_at: '2026-12-01T04:27:50Z'
updated_at: '2026-12-01T07:21:44Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261201T042749Z-A
source_candidate: ''
completed_at: '2026-12-01T05:31:25Z'
closeout_note: ''
severity: P1
---

# fix: wt-close 在 Windows 下把 MSYS 路径交给原生 Python，phase_state 读出为空

workflow_kind: fix

## fix: wt-close 在 Windows 下把 MSYS 路径交给原生 Python，phase_state 读出为空

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T042749Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/issues/I-20261201T042749Z-A.md` |
| created | 2026-12-01T04:27:50Z |
| updated | 2026-12-01T06:27:18Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T042749Z`。实现前请用 `wt-create --raw-key 20261201T042749Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
UTF-8 分支已 pr-merge-guarded 合并到 develop，执行 freely wt-close --raw-key 20261130T095609Z 时提示 raw phase_state='<empty>'，但工位 issue.md 的 frontmatter 明确为 phase_state: absorbed。

## 根因
docs/system/workspace/scripts/worktree/wt-close 的 _fm_get 把 PROJECT_WORKTREE_PATH 解析出的 MSYS 路径（/d/code/...）直接传给原生 Windows python3 的 open()，抛 FileNotFoundError 且被 2>/dev/null 吞掉，于是空值被当作未完成。

同一族问题：pr-merge-guarded 收尾刷新 install-state 时报 [ERROR] output outside C:\Users\chatterzhao\.freely/versions: /c/Users/chatterzhao/.freely/versions/20261201T0420Z-nightly，MSYS 路径与原生盘符路径比较失败。

## 修复方案
所有 python3 入口统一接收可打开的路径（或先 cygpath -m 规范化），frontmatter 读取显式 UTF-8；路径比较前统一 canonical 表示。作为 Windows 路径契约（raw-20261130T073134Z 同族）修复并补函数级测试。

### comment-20261201T053201Z
- source: system
- event: promote_finalized
- children: ["I-20261201T042749Z-A"]

拆解为以下任务:
1. [I-20261201T042749Z-A](will-be-updated)
