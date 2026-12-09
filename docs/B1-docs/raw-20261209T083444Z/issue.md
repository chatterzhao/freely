---
schema_version: '1'
local_id: raw-20261209T083444Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T083444Z-A
platform_ids:
  gitee:
    issue_id: IL1NKW
    url: https://gitee.com/zhaoquan/freely/issues/IL1NKW
    synced_at: ''
  github:
    issue_id: '5196'
    url: https://github.com/chatterzhao/freely/issues/5196
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/issues/I-20261209T083444Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T08:34:45Z'
updated_at: '2026-12-09T18:34:38+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261209T083444Z-A
source_candidate: ''
completed_at: '2026-12-09T10:40:00Z'
closeout_note: ''
severity: P1
---

# fix: replica 门禁 labels 真源不一致导致永久 content_diverged

<!-- workflow_kind: fix -->

## 现象
`freely wt-close --raw-key 20261209T023737Z` 在 raw replica reconciliation 门禁上永久 `content_diverged`：

```
{"scope": "github", "code": "content_diverged",
 "detail": "canonical title/body/state/labels/comments differ",
 "suggested_command": "freely issue-sync update 20261209T023737Z"}
```

执行门禁建议的 `freely issue-sync update 20261209T023737Z` 报告 `github=success` 后，**门禁仍然 block**。title / body / state / comments 全部一致（`fingerprint_no_labels` 本地与平台完全相同），**唯一差异是 labels**。

## 根因：labels 有两套互不兼容的真源

**读侧（门禁）** —— `docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:46-51`：

```python
declared = metadata.get("labels")
# Labels are platform-side presentation state. A raw document only asserts
# them when it explicitly declares a `labels` frontmatter field; deriving
# kind/* for legacy unlabelled raws would invent a fact and diverge from
# platform copies that predate the label pipeline (#4151 has no labels).
labels = [str(item) for item in declared] if isinstance(declared, list) else []
```

→ 门禁**只读显式 `labels:` frontmatter 字段**；字段缺失即 `[]`，且注释明确说明「故意不推导」。

**写侧（issue-sync）** —— `bin/issue-sync.d/lib-content.sh:_labels()` 转发到 `docs/system/workspace/scripts/sync/issue_create_contract.py labels --file`，其 `labels_for()`（L84-91）**从 kind/phase/severity 推导**：

```python
labels = f"kind/{kind or 'unknown'}"
if phase_value: labels += f",phase/{phase_value}"
labels += f",severity/{normalize_severity(severity)}"
```

实测三方取值互不相同：

| 来源 | labels |
|---|---|
| 门禁本地投影 | `[]`（doc 无 `labels:` 字段） |
| 平台实际（GitHub #5175） | `kind/raw`, `severity/p2` |
| `issue_create_contract` 推导 | `kind/raw,phase/absorbed,severity/P2` |

**死锁**：写侧推导出的 labels 与读侧期望的 `[]` 不可能相等，因此 `issue-sync update` 无论成功多少次，门禁都判 `content_diverged`。门禁建议的修复命令**在结构上无法修复该门禁**。

## 附带问题
1. **大小写不一致**：平台是 `severity/p2`（小写），`labels_for()` 产出 `severity/P2`（`normalize_severity` 保留 `VALID_SEVERITIES` 中的大写值）。即使写侧生效，也会产生 `p2` 与 `P2` 并存的重复标签。
2. **Gitee 副本未登记**：`raw-20261209T023737Z` 的 Gitee 副本 `IL1I5N` 在平台上存在且内容陈旧（旧标题），但本地 doc 的 `platform_ids` 只有 `github: 5175`，未登记 Gitee。`issue-sync update` 因此对 Gitee 报 `skipped`，副本永远无法收敛。
3. **`issue-sync update` 报 success 但 labels 未变**：`github=success` 之后平台 labels 仍为原值，说明写侧 labels 未真正落地（`_gh_update` → `_gh_write update` 传了 labels 参数，但平台未新增 `phase/absorbed` / `severity/P2`）。需要单独核实写侧是否真的应用 labels。

## 期望
1. **统一 labels 真源**：明确「raw doc 的 labels 以显式 `labels:` frontmatter 为准」还是「以 `labels_for()` 推导为准」，读侧与写侧必须读同一真源。禁止两套并存。
2. 若以推导为准：门禁需改为调用同一个 `labels_for()`，不得自行读 `labels:` 字段后缺省 `[]`。
3. 若以显式字段为准：写侧不得推导并写入平台 labels；且需要一个受控命令把平台 labels 对齐到显式声明（而不是反过来）。
4. 修 `severity` 大小写归一化，保证平台与本地一致。
5. 门禁给出的 `suggested_command` 必须是**真能修复该门禁**的命令；若某维度无法由该命令修复，应在诊断里写明，而不是给一个结构性无效的建议。
6. Gitee 副本登记缺失应有独立诊断（`unregistered_replica`），不能只表现为 `skipped`。

## 边界
- 不放宽 replica reconciliation 门禁强度；只统一真源。
- 不引入第二套 labels 判定（这正是本 raw 要消除的）。
- 不手工改平台 labels 让门禁通过（那是「补数据过门禁」）。

## 验收
- GREEN：一条**未显式声明 `labels:`** 的 raw doc，在 `issue-sync update` 之后 replica reconciliation 能通过（或能给出可执行的、非结构性无效的修复建议）。
- GREEN：门禁与写侧对同一 doc 计算出的 labels 完全一致。
- GREEN：`severity` 大小写在平台与本地一致。
- 回归：`raw-20261209T023737Z` 能正常 `wt-close`（当前因本缺陷永久卡住）。

## 来源
收口 `fix/raw-20261209T023737Z-already-implemented-preflight` 时发现：该 lane 实现已合入（GitHub #5175 / Gitee IL1I5N 已关闭）、dev↔test 已同步、pre-tests 7 passed、`issue-sync update` 报 success，但 replica 门禁永久 `content_diverged`，工位无法 `wt-close`。

> **Freely 治理**：这是 raw issue `raw-20261209T083444Z`。实现前请用 `wt-create --raw-key 20261209T083444Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
