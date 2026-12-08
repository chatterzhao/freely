---
schema_version: '1'
local_id: raw-20261201T061214Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T061214Z-A
platform_state: open
promoted_children:
- I-20261201T061214Z-A
completed_at: '2026-12-08T13:30:00Z'
canonical_issue_path: ''
platform_ids:
  github:
    issue_id: '4788'
    url: https://github.com/chatterzhao/freely/issues/4788
    synced_at: ''
  gitee:
    issue_id: IKZA33
    url: https://gitee.com/zhaoquan/freely/issues/IKZA33
    synced_at: '2026-12-08T13:29:08Z'
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-01T06:12:19Z'
updated_at: '2026-12-08T13:29:08Z'
intake_id: ''
author: platform
channel: github
session_refs: []
source_candidate: ''
closeout_note: ''
severity: P1
---

# fix: issue-sync frontmatter 在 Windows 读空，平台写降级

## fix: issue-sync frontmatter 在 Windows 读空，平台写降级

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T061214Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T06:12:19Z |
| updated | 2026-12-01T06:12:19Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T061214Z`。实现前请用 `wt-create --raw-key 20261201T061214Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

Windows + Git Bash 下，在 worktree 中运行 `freely issue-sync status/update/close/promote` 时：`issue-sync status raw-...` 输出的 platform_ids 为空；`issue-sync update raw-...` 对 GitHub 静默跳过（github=skipped），仅 Gitee 通过标题回退完成写入。同一命令把 ROOT_DIR 覆盖为原生 `D:/...` 路径后 GitHub 与 Gitee 均成功。

## 根因

`bin/issue-sync.d/lib-frontmatter.sh::_fm_get` 直接 `python3 frontmatter_contract_cli.py get --file <path>`，path 来自 `ROOT_DIR="$(pwd -P)"` 的 MSYS 表示（`/d/...`）。原生 Windows Python 不识别 MSYS 挂载点，open() 抛错被 `2>/dev/null` 吞掉，返回空串。所有依赖 platform_ids 的动作（create/update/close/promote/promote-finalize）因此把“读不到”当成“没有”，写平台时静默降级或跳过。

## 影响

Windows 用户/开发者无法用 issue-sync 正确维护双平台副本：GitHub 副本 body/标题不更新、close 漏平台、promote-finalize 记录不完整；反馈 raw 的 body 在 GitHub 上停留在旧版本。与 raw-20261201T042749Z 的 wt-close `_fm_get` 属同一缺陷族（其 revisit_trigger 已预告其他入口会复发）。

## 修复方案

1. `_fm_get/_fm_set/_fm_has_key` 统一改为“字节经 stdin 进入 Python 显式 UTF-8 解码”（wt-close 已验证的做法），或先经 cygpath 规范化为原生路径再交给 Python。
2. 禁止 `2>/dev/null` 静默吞掉 Python 读取错误：读取失败必须非零退出并输出可操作错误，由调用方决定降级。
3. 增加 Windows 回归：在 MSYS ROOT_DIR 下 `issue-sync status` 必须读到 platform_ids；`issue-sync update` 必须对两个平台都上报 success 或显式失败。

## 验收

- Windows worktree（ROOT_DIR=/d/...）下 `issue-sync status raw-<key>` 显示 github+gitee 两个 platform_ids。
- `issue-sync update raw-<key>` 两平台 success；故意制造读取失败时返回非零而不是静默跳过。
- POSIX 行为不变（前台路径本就原生）。
