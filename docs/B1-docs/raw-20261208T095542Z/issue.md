---
schema_version: '1'
local_id: raw-20261208T095542Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T095542Z-A
platform_ids:
  gitee:
    issue_id: IL1DX7
    url: https://gitee.com/zhaoquan/freely/issues/IL1DX7
    synced_at: ''
  github:
    issue_id: '5028'
    url: https://github.com/chatterzhao/freely/issues/5028
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/issues/I-20261208T095542Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T09:55:42Z'
updated_at: '2026-12-08T19:42:21+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261208T095542Z-A
source_candidate: ''
completed_at: '2026-12-08T11:50:00Z'
closeout_note: ''
severity: P1
---

# fix: closeout gate 把 PR 读取失败当事实致合法关单被拒 + test-evidence 敏感路径子串误伤

## 现象

raw-20261208T074051Z lane 合并时反复出现 issue-sync batch 失败 → pr-merge abort → 重试循环。同时 test-gate 证据反复被判 stale，提示 `sensitive paths changed: .../issues/I-*.md`。

## 根因（两处，均已查全设计关键词）

### 1. closeout gate 的 unknown 语义错误（我引入）
raw-20261208T074051Z 期望明确：`PR/git 读取失败按 unknown（debt），不得当事实`。但我在 `raw_closeout_gate.py::_open_pr_to_develop` 里：
```python
if r.returncode != 0:
    return False  # 我把读取失败当「无 PR」这个事实
```
GitHub GraphQL 间歇 TLS 超时 → 合法 pre-merge 关单（产物已 committed + 有 open PR）被误判「无 PR」而拒绝。这与 freely 的 unknown/debt 契约相悖（findings 是 missing/unknown 分层，读取失败绝不能伪造 absence）。

### 2. test-evidence 敏感路径子串误伤（既有 bug，非我引入）
`test-evidence.py:38-41` HARD_EXCLUDED 含 `runtime/`、`bin/`、`tests/`、`docs/system/`，:200 用 `if any(x in path for x in HARD_EXCLUDED)` **子串匹配**。实测：
- `docs/B2-docs/runtime/projection-lock-gate/.../I-*.md` 命中 `runtime/`（epic 名含 runtime）→ 证据 stale。
- 而 pattern `docs/B2-docs/**/verification/` 在 :203 的解析 `pattern[:-2] if endswith("/**")` 不生效（实际 endswith "/verification/"），退化成含 `**` 字面量 → 匹配过窄。
所以 issue-sync 改任何 I-* 文档（写 platform_state/phase_state）都可能触发证据 stale，与 gate 无直接关系的也被拦。

## 证据
- `/tmp/merge-proj7.log:70`：sensitive paths changed 命中 `docs/B2-docs/runtime/projection-lock-gate/.../I-*.md`。
- 受控验证：HARD_EXCLUDED 子串匹配 `runtime/` 对上述路径返回 true。
- 我在研究阶段写的 7 个 gate 单测 + 3 个 merge-loop 回归测（含 unknown→debt 三态）全绿。

## 期望
1. `_open_pr_to_develop` 改三态 True/False/None（None=unknown），读取失败按 debt 放行（本地终态已 committed，平台关单只是同步已决事实），并记录 warning。
2. test-evidence 敏感路径匹配改为路径语义（glob 或分段前缀），避免子串误伤 epic 名；HARD_EXCLUDED 对 docs/B2-docs 下的 issue 文档豁免。
3. 补契约测试：unknown→放行、confirmed-no-PR→拒绝、子串误伤路径不命中。
4. 全量回归。

## 研究边界（不实现）
本 issue 只记录发现。修复需另开工位，先查全所有 design 关键词（unknown/debt / HARD_EXCLUDED / sensitive paths / issue-sync batch / pr-merge evidence / LAWS §79 stale 判定）再动手。

> **Freely 治理**：这是 raw issue `raw-20261208T095542Z`。实现前请用 `wt-create --raw-key 20261208T095542Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
