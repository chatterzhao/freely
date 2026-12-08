---
candidate_id: C-20261205T074157Z-A
status: promoted
source_raw: raw-20261205T074157Z
created_at: 2026-12-05
milestone: M-20261205T074157Z-A
---

# Candidates — raw-20261205T074157Z

## C-20261205T074157Z-A: 平台正文去机读元数据、改为不可见 HTML 机读标记

- candidate_format_version: v2
- title: 平台 issue 正文 Markdown 可读性（机读元数据改不可见）
- status: promoted
- design_verdict: 设计不完整
- anchor_refs:
  - `docs/system/workspace/scripts/sync/issue_create_contract.py:16-20`「Why the body keeps a frontmatter fence: ... reads `schema_version` to pick the strict branch, so dropping the block would silently downgrade ...」
  - `docs/system/workspace/scripts/sync/issue_create_contract.py:195-217`（完整 metadata 以 `---` YAML fence 裸 dump + `## {title}` + `| Field | Value |` 表）
  - `docs/system/workspace/scripts/sync/platform-adapter.py:2017-2046`（`pull_raw_issue` 依赖 `body.startswith("---")` + `schema_version == "1"` strict 分支）
  - `docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:53-59`（本地观测也用 `platform_body`，两侧同源）
  - `docs/B1-docs/raw-20261205T074157Z/issue.md`（raw 期望：不 dump frontmatter、内部字段不进正文、workflow_kind 用 HTML 注释、治理提示置末尾一行）
- decision_reason: 唯一同时满足“可见正文可读（无 YAML/无重复标题/无内部字段）”与“平台副本仍是 strict 可物化耐久副本”的方案：把机读元数据移入 `<!-- freely-raw-meta: {json} -->` 不可见注释，`pull_raw_issue` 优先解析该注释并保留旧 `---` 兼容。
- next_action: 进入 B2，物化 `I-20261205T074157Z-A`；实现 `platform_body` 新形态、`pull_raw_issue` 双格式解析、`strip_repeated_header` 收敛；补“可见性 / 往返 / 对账兼容”三类回归测试。
- revisit_trigger: 若平台渲染 HTML 注释可见，或出现第三种正文消费者需要可见元数据，回 B1 重审。
- acceptance_criteria:
  - `platform_body` 输出顶部为不可见 `<!-- freely-raw-meta: {...} -->`，可见正文不含 `---` YAML fence、不含 `## {title}` 重复标题、不含 `| Field | Value |` 表、不含内部字段（platform_ids/synced_at/hash/session_refs/channel/author/promoted_children）。
  - `workflow_kind` 以 `<!-- workflow_kind: fix|feature -->` 不可见形式承载；治理提示压缩为末尾一行。
  - `pull_raw_issue` 从新注释解析出 `schema_version == "1"` 并走 strict `RAW_METADATA_FIELDS` 物化，字段齐全、`validate()` 通过；旧 `---` frontmatter 平台副本仍可物化。
  - `raw-reconciliation-gate` 对新旧两代平台正文均可对账为 allow（同源投影一致），真实漂移仍 block。
  - 回归测试覆盖：可见性断言、new→pull 往返、old→pull 兼容、对账 allow/block 两路。
- promotion_gate: 上述测试 GREEN，且 `test-raw-replica-body-cap.py` / `test-raw-issue-pull-parity.py` / `test-issue-sync-modules.py` 不退化。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-audit
  - mode: plan-subagent
  - summary: 对照 platform_body 写入与 pull_raw_issue 解析确认“删 frontmatter 会降级 strict 分支”硬约束；据此选 HTML 注释方案，并要求反向物化双格式兼容与对账同源，避免迁移误报 content_diverged。
  - verdict: pass
- promoted_issue_id: I-20261205T074157Z-A
- promoted_issue_path: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/issues/I-20261205T074157Z-A.md
- milestone: M-20261205T074157Z-A
- session_refs: []
