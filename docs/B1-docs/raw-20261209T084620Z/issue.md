---
schema_version: '1'
local_id: raw-20261209T084620Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T084620Z-A
platform_ids:
  gitee:
    issue_id: IL1NPO
    url: https://gitee.com/zhaoquan/freely/issues/IL1NPO
    synced_at: ''
  github:
    issue_id: '5198'
    url: https://github.com/chatterzhao/freely/issues/5198
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/issues/I-20261209T084620Z-A.md
last_synced_comment_at:
  github: '2026-12-09T12:59:57Z'
  gitee: '2026-12-09T12:59:57Z'
hash: ''
created_at: '2026-12-09T08:46:20Z'
updated_at: '2026-12-09T13:00:16Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T084620Z-A
source_candidate: ''
completed_at: '2026-12-09T13:05:00Z'
closeout_note: absorbed into I-20261209T084620Z-A
severity: P0
---

# fix: doc_schema 漏解析 YAML 块序列，pretests-gate 充分性门禁全量失效

<!-- workflow_kind: fix -->

## 背景 / 问题

`docs/system/workspace/scripts/quality/doc_schema.py` 的 `load_schema()` 解析 `contracts/doc-schema/*.yaml` 时，**丢弃 YAML 块序列（block sequence）**，只保留行内数组（`[a, b]`）。

`contracts/doc-schema/pre-tests.yaml` 中有 4 个键使用块序列：

```yaml
required_sections:
  - Unit
  - Integration
  - End-to-End
  - Real-Environment
adequacy_required_fields:
  - surface_kind
  - target_lane
  - promotion_gate
adequacy_hint_fields:
  - task_refs
  - case_design
not_applicable_reasons:
  - change_not_touching_this_layer
  ...
```

解析结果：这 4 个键全部变成空字符串 `""`（而非列表）。

## 证据

1. 解析器逻辑（`doc_schema.py`）：
   - `m = re.match(r"^([a-z_]+):\s*(.*)$", line)` 命中 `adequacy_required_fields:`（值为空）→ `out[key] = ""`
   - 后续 `- surface_kind` 行走 `out.setdefault(key, [])`（key 已存在、值为 str，不覆盖）+ `if isinstance(out[key], list)`（False）→ **整条被丢弃**
2. 实测：
   ```
   python -c "import sys; sys.path.insert(0,'docs/system/workspace/scripts/quality'); import doc_schema; print(repr(doc_schema.load_schema('pre-tests').get('adequacy_required_fields')))"
   → ''
   ```
3. 连带后果（`pretests-gate`）：
   ```python
   ADEQUACY_REQUIRED_FIELDS = tuple(_SCHEMA["adequacy_required_fields"])   # → ()
   ADEQUACY_HINT_FIELDS = tuple(_SCHEMA["adequacy_hint_fields"])           # → ()
   def acceptance_item_uses_adequacy_v2(fields):
       return any(fields.get(key) for key in (*ADEQUACY_REQUIRED_FIELDS, *ADEQUACY_HINT_FIELDS))  # 恒 False
   ```
   → `adequacy_v2_items` 恒为空 → `--require-adequacy` 路径必报 `evidence_plan_missing`。

4. 实测门禁（对**已含 `surface_kind` 字段**的既有 pre-tests）：
   ```
   bash bin/pretests-gate --project .      --issue docs/B2-docs/a2a/reviewer-agent/raw-20260807T121205Z/issues/I-20260807T121205Z-A.md      --require-adequacy --target-lane premerge-integration --promotion-gate develop_merge
   → exit 1
     [evidence_plan_missing] ... require at least one Acceptance Item with adequacy v2 fields
       (surface_kind, target_lane, promotion_gate, task_refs, case_design)
   ```
   仓库中 289 份 pre-tests.md 含 `- surface_kind:`，全部无法被识别。

## 影响

- **`governance-merge-gate` 在 `test-pre-merge-*` → `develop` 的受保护晋级中会调用** `bin/pretests-gate --staged-only --require-adequacy --target-lane premerge-integration --promotion-gate develop_merge`（见 `governance-merge-gate` 约 2147-2179 行）。该调用恒失败 → **所有绑定 owner issue 的 test-pre-merge → develop 合并被硬阻断**。
- 同时意味着充分性门禁（adequacy v2）**从未真正生效**：写不写 `surface_kind` / `target_lane` / `promotion_gate` 都一样，pre-tests 证据质量门禁形同虚设。
- `required_sections` / `not_applicable_reasons` 同样被吞，只是 `pretests-gate` 里恰好硬编码了同名常量，掩盖了症状。

## 期望

`doc_schema.load_schema()` 正确解析 YAML 块序列：键后无行内值时初始化为空列表，使后续 `- item` 行可追加。行内数组解析行为不变。

## 验收

- `load_schema('pre-tests')` 返回 `adequacy_required_fields == ['surface_kind','target_lane','promotion_gate']`、`adequacy_hint_fields == ['task_refs','case_design']`、`required_sections == ['Unit','Integration','End-to-End','Real-Environment']`、`not_applicable_reasons` 为 5 项列表
- 行内数组键（`surface_kinds` / `target_lanes` / `promotion_gates` / `evidence_levels` / `red_green_statuses` / `acceptance_statuses`）解析结果不变
- `bin/pretests-gate --require-adequacy --target-lane premerge-integration --promotion-gate develop_merge` 对**确实含 adequacy v2 字段且证据齐备**的 pre-tests 返回 0；对**不含**该字段的 pre-tests 仍正确报 `evidence_plan_missing`（门禁恢复生效，而不是恒失败）
- `docs/system/workspace/scripts/tests/test-doc-schema.py` 现有 4 个用例不回归，并新增块序列解析断言

> **Freely 治理**：这是 raw issue `raw-20261209T084620Z`。实现前请用 `wt-create --raw-key 20261209T084620Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261209T125957Z
- source: system
- event: promote_finalized
- children: ["I-20261209T084620Z-A"]

拆解为以下任务:
1. [I-20261209T084620Z-A](will-be-updated)
