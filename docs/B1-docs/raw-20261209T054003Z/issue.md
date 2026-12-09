---
schema_version: '1'
local_id: raw-20261209T054003Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  github:
    issue_id: '5182'
    url: https://github.com/chatterzhao/freely/issues/5182
    synced_at: ''
  gitee:
    issue_id: IL1KY0
    url: https://gitee.com/zhaoquan/freely/issues/IL1KY0
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T05:40:07Z'
updated_at: '2026-12-09T09:03:45Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-09T08:00:00Z'
closeout_note: dropped：前提被推翻。实测 Gitee v5 GET /pulls 接受 state=all（HTTP 200，3 页 292
  条唯一 PR，含 merged 99/closed 1），且 Gitee 校验该枚举（state=bogus_value 返回 400 "state does
  not have a valid value"），说明 all 是合法成员而非未定义行为。raw 主张的「不传 state 才是全部」为假：不传 state 返回
  0 条（缺省=open）。raw 引用的 platform-adapter.py:1204 注释显式限定 /search/issues 端点，与 /pulls
  是不同端点、不同枚举，类比不成立。按 raw 实现会使 find_prs_by_raw_key（契约 state=all，L2649）在 Gitee 侧退化为只查
  open，静默漏检全部 merged PR——正是母 raw-20261209T023737Z 要防的失败模式。证据见 docs/B1-docs/raw-20261209T054003Z/brainstorms.md
  §0 锚点 A-F。
severity: P2
---

# fix: Gitee v5 /pulls 不支持 state=all，不传才是全部

<!-- workflow_kind: fix -->

## 现象
dogfood `raw-20261209T023737Z` 的实现时发现：`docs/system/workspace/scripts/sync/platform-adapter.py:2608` 的 `_list_prs_for_handler` 对 Gitee v5 `GET /pulls` 传了 `state=all`，这是错误语法（项目内 `platform-adapter.py:1204` 已有同类教训：`/search/issues` 拒绝 `state=all`）。正确用法：**不传 state 参数才是全部**。

## 根因
Gitee v5 `/pulls` 的 state 只接受 open/closed/merged 等具体值，`all` 非法。当前实现虽在本机侥幸返回了 merged PR，但属于未定义行为，平台可能返回空/报错，导致 pr-create 的 existing-pr 检查静默漏检——正是该 raw 要防的「以为没有 PR」。

## 期望
1. Gitee `/pulls` 查询在需要全部状态时**不传 state 参数**。
2. 补测试：`_list_prs_for_handler(gitee, "all")` 的调用参数不含 `state`。
3. 复核 GitHub `gh pr list --state all` 是否正确（GitHub 侧 `all` 合法）。
4. 回归：existing_pr_gate 仍能发现同 raw 的 merged PR。

## 边界
- 只修 Gitee `/pulls` 的参数构造，不改 pr-create 门禁语义。
- 不放宽任何 gate；不覆盖原实现分支，本 raw 为独立 follow-up。

## 来源
dogfood raw-20261209T023737Z（Gitee IL1I5N / GitHub #5175）时发现。

> **Freely 治理**：这是 raw issue `raw-20261209T054003Z`。实现前请用 `wt-create --raw-key 20261209T054003Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-platform-1
- source: platform
- event: mirrored

我看了 https://gitee.com/api/v5/swagger#/getV5ReposOwnerRepoPulls，state 参数支持 all, open,closed,merged。注意  https://gitee.com/api/v5/swagger 文档要使用 computer use 功能查看。其他方式看不到真实内容

#### resolution-20261209T080200Z
- status: adopted
- reason: 采纳为 dropped 判定的官方文档锚点。该评论指出 Gitee v5 官方 Swagger 的 getV5ReposOwnerRepoPulls 明确列出 state 支持 all / open / closed / merged，直接推翻本 raw「all 非法」的前提。与本轮实测一致（state=all 返回 HTTP 200 且分页正确；state=bogus_value 返回 400 "state does not have a valid value"，证明枚举被校验且 all 在枚举内）。故本 raw 判定 dropped，不修改实现。
- resolved_by: qoder-agent

