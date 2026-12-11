---
schema_version: '1'
local_id: raw-20261210T102534Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T102534Z-A
platform_ids:
  gitee:
    issue_id: IL1Y6S
    url: https://gitee.com/zhaoquan/freely/issues/IL1Y6S
    synced_at: ''
  github:
    issue_id: '5295'
    url: https://github.com/chatterzhao/freely/issues/5295
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T10:25:35Z'
updated_at: '2026-12-12T02:33:40+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T102534Z-A
source_candidate: docs/B1-docs/raw-20261210T102534Z/candidates.md#C-20261210T102534Z-A
completed_at: '2026-12-11T18:35:00Z'
closeout_note: '已物化为 I-20261210T102534Z-A 并完成截断告警'
severity: P1
---

# fix: issue_create_contract 静默截断 80 行之后的正文且无告警

<!-- workflow_kind: fix -->

## 根因

`docs/system/workspace/scripts/sync/issue_create_contract.py`：

- `:45` `BODY_MAX_LINES = 80`
- `:301` `lines += body_lines[:max_lines]`

`platform_body()` 直接切片，**不比较长度、不告警、不返回非零**。`feedback create`（`freely:25596-25602`）与 `feedback edit`（经 `feedback_edit_discovery.py:101-122` 的 `build_edit_platform_body()`）都走这条路径，`issue-sync create/update` 亦然。

## 实测

构造 97 行正文，渲染后只剩 80 行，rc=0：

```
$ python3 docs/system/workspace/scripts/sync/issue_create_contract.py body \
    --file long_body.md --local-id raw-TEST --title t | wc -l
80
```

第 79 行之后的内容（`line 79` … `line 95`）全部消失，命令返回 0，无任何提示。

## 影响

raw issue 正文的尾部 —— 通常正是「修复方向」「复现步骤」「关联」这些最需要完整保留的部分 —— 会被静默丢弃。操作者看到 rc=0 与平台返回的 `created` / `updated`，会认为正文完整落库。

本轮 dogfood 提交的 34 条 raw 正文均在 80 行以内（实测 30–57 行），未受影响；但任何写长的 raw issue 都会被截断，且**没有任何信号**表明发生了截断。

## 修复方向

1. 超出 `max_lines` 时返回非零并指出被截断的行数，或至少在 stdout / stderr 打印明确告警。
2. 或者取消硬上限，改为平台侧长度校验（GitHub / Gitee 的 body 上限远高于 80 行）。
3. 补一条回归测试：N 行正文经 `platform_body()` 后行数不减少，或减少时必须报错。

## 关联

`raw-20261210T100818Z`（feedback edit 无本地文档路径谎报「local issue.md body updated」）是同一命令族在「操作者被告知了不实信息」这一类上的另一例。

> **Freely 治理**：这是 raw issue `raw-20261210T102534Z`。实现前请用 `wt-create --raw-key 20261210T102534Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
