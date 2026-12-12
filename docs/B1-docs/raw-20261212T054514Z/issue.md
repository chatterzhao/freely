---
schema_version: '1'
local_id: raw-20261212T054514Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261212T054514Z-A
platform_ids:
  gitee:
    issue_id: IL2AS2
    url: https://gitee.com/zhaoquan/freely/issues/IL2AS2
    synced_at: ''
  github:
    issue_id: '5505'
    url: https://github.com/chatterzhao/freely/issues/5505
    synced_at: '2026-12-12T05:46:33Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-12T05:45:14Z'
updated_at: '2026-12-12T05:52:16Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T05:50:00Z'
closeout_note: ''
severity: P2
---

# fix: gitee 平台 close 副本失败时空错误，缺「查全状态」的可操作引导

## 现象
在 `config.toml` 配置 gitee 为主平台（gitee primary / github intake）的仓库里，多次合并任务时 `issue-sync batch` / `raw-lifecycle` 关闭 gitee 副本失败，但错误是**空的**：

```
[raw-lifecycle] close gitee: error (IL28LJ: )
[MERGE-GUARD] issue-sync batch failed (rc=1) — merge aborted.
```

开发者无法判断：这个 gitee issue 是**根本不存在**，还是**存在但状态不是 open**（已 closed）。本会话连续在 `141830Z`（IL28KD）、`141643Z`（IL28LJ）遇到，每次都要手工猜 + 查，浪费大量 token 和合并轮次。

## 实测证据
1. 直接调 API 其实有明确错误，但被归一化吞掉：
   ```
   python3 docs/system/workspace/scripts/runtime/gitee-issue.py --repo zhaoquan/freely close IL28LJ
   # → PATCH /repos/zhaoquan/issues/IL28LJ failed: HTTP 404: {"message":"404 Not Found"}
   ```
   而 issue-sync 展示的是 `IL28LJ: `（空）。
2. gitee v5 的 `list` **不传 state 参数会返回所有状态的 issue**（open + closed），这是判断"不存在 vs 已关闭"的正确手段：
   ```
   python3 docs/system/workspace/scripts/runtime/gitee-issue.py --repo zhaoquan/freely list --state '' --per-page 100 --page 1
   ```
   `cmd_list`（gitee-issue.py:269-279）把 `--state ''` 原样放进 query，等价于不传 state。
3. Gitee `get <id>` 对"不存在"与"已关闭"返回不同结果，但当前 close 错误路径没有利用它给出可操作指引。

## 根因
`platform-adapter` / `raw-lifecycle` 的 close 错误归一化只取了某个空字段（如 `error['message']` 在 404 响应里没有），既丢失了原始 HTTP 404/状态信息，也没有在**角色为主平台 gitee** 时打印"如何自查"的命令引导。fail-closed 是对的（合并被拦），但缺少可操作的诊断。

## 期望
当 `config.toml` 中平台包含 gitee（尤其 gitee 为 primary）且 close 副本失败时，错误输出必须包含：
1. **保留原始 API 错误**：HTTP 状态码 + message（如 `HTTP 404 Not Found`），不要归一成空串。
2. **区分并说明三种情况**：a) issue 不存在；b) issue 存在但 state 已 closed；c) 平台不可读/限流（debt）。
3. **打印准确的可执行引导命令**（gitee 用不传 state 的 list 查全状态），例如：
   ```
   [close guidance] gitee 副本 IL28LJ 关闭失败。请用以下命令自查是不存在还是状态已非 open：
     python3 docs/system/workspace/scripts/runtime/gitee-issue.py --repo <owner>/<repo> list --state '' --per-page 100 --page 1 | grep IL28LJ
     python3 docs/system/workspace/scripts/runtime/gitee-issue.py --repo <owner>/<repo> get IL28LJ
   - 若查无此 issue：平台副本已被删除/迁移，需同步本地 platform_ids 到真实副本后重试 issue-sync。
   - 若 state=closed：平台已是关闭态，本地 platform_state 可同步为 closed 后重试。
   ```
4. 引导需角色/平台感知：仅在涉及的平台是 gitee 时给 gitee 命令；github 用对应 gh/list 命令。不读/不打印任何 token。

## 边界
- 不改变 fail-closed 语义（close 未认证成功仍必须拦合并）。
- 不自动把"平台不存在"当作 closed 放行（仍是人的判断），只提供准确诊断与命令。
- 只改错误文案与诊断，不放宽门禁。

> **Freely 治理**：这是 raw issue `raw-20261212T054514Z`。实现前请用 `wt-create --raw-key 20261212T054514Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
