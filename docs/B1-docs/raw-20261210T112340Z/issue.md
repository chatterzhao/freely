---
schema_version: '1'
local_id: raw-20261210T112340Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T112340Z-A
platform_ids:
  gitee:
    issue_id: IL1YIC
    url: https://gitee.com/zhaoquan/freely/issues/IL1YIC
    synced_at: ''
  github:
    issue_id: '5302'
    url: https://github.com/chatterzhao/freely/issues/5302
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T11:23:41Z'
updated_at: '2026-12-10T19:35:28+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
  - I-20261210T112340Z-A
source_candidate: docs/B1-docs/raw-20261210T112340Z/candidates.md#C-20261210T112340Z-A
completed_at: '2026-12-10T11:40:00Z'
closeout_note: ''
severity: P1
---

# fix: platform-adapter search-all 崩溃（缺 shutil + 结果未防护）

## 现象

按 skill:freely-doc-B1_IBM-execution 的 B0 前置要求执行平台 open issue 广搜：
`python3 docs/system/workspace/scripts/sync/platform-adapter.py search-all task-scan`
命令直接崩溃退出，B0 平台交叉检索无法完成。

## 证据

1. 复现堆栈：
```
File "platform-adapter.py", line 2158, in search_all_platform_open_issue
    issue_id = str(issue.get("number", "") or "")
AttributeError: 'str' object has no attribute 'get'
```
2. 直接调用 GitHub handler `search_issues` 抛 `NameError: name 'shutil' is not defined`（platform-adapter.py 缺 import），说明 `_safe()` 把异常包装成字符串 entries 返回，随后被当作 dict 遍历。
3. Gitee handler 返回正常 dict 列表，证明 `search_all_platform_open_issue` 对混合返回类型没有防御。

## 影响

B1_IBM 的 B0 前置明确要求「平台 open issue 广搜 + 多 issue 治理」。当前实现会在任意平台读取异常时整体崩溃，而不是按契约把该平台记为 `unknown` 并继续——违反「A platform read failure is unknown — never a fabricated empty result」的设计注释。Agent 因此无法发现重复 issue（例如本次发现 Gitee IL1YGY 与 GitHub #5299 是同一诉求的重复副本）。

## 期望修复

1. 补齐 platform-adapter.py 缺失的 import（shutil），使 GitHub search_issues 可用；
2. `search_all_platform_open_issue` 遍历 found 时跳过非 dict 条目，并把该平台状态记为 `unknown`，不因单个平台异常整体崩溃；
3. 配套 RED 测试：注入字符串型搜索结果，断言函数返回 `platforms[platform]=='unknown'` 且不抛异常。

> **Freely 治理**：这是 raw issue `raw-20261210T112340Z`。实现前请用 `wt-create --raw-key 20261210T112340Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
