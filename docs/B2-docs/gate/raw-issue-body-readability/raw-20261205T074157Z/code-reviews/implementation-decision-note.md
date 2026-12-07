---
issue_id: I-20261205T074157Z-A
issue_path: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/issues/I-20261205T074157Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261205T074157Z-A
- issue_path: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/issues/I-20261205T074157Z-A.md

## Implementation Decision Note

- decision: 把平台正文的机读元数据从可见 YAML frontmatter 迁移到不可见 HTML 注释 `<!-- freely-raw-meta: {json} -->`，可见正文只保留人类内容 + 末尾一行治理提示；新增 `parse_machine_metadata` 供 `pull_raw_issue` 双格式（新注释/旧 YAML）解析，并在对账层对旧格式做归一化。
- why_this: 直接删除 frontmatter 会让 `pull_raw_issue` 降级到 legacy metadata 分支、丢失 strict 字段；HTML 注释在 GitHub/Gitee 渲染中不可见，是同时满足“可读正文”与“耐久可物化副本”的唯一无副作用通道，raw 原文亦明确接受用 HTML 注释承载 `workflow_kind`。
- alternatives_considered: A) 删除 frontmatter（破坏 strict 物化）；C) 只保留 schema_version/local_id（strict `validate()` 需要全量字段，必失败）。两者均否决。
- boundary_non_goals: 不改 `RAW_METADATA_FIELDS` 与 `validate()` 强度；不改 `BODY_MAX_LINES` 截断与注释分离；不迁移历史平台副本；不改 PR/merge 平台写通道与 labels 规则。
- residual_risk: 历史平台副本仍是旧 `---` 格式，若对账归一化遗漏会误报 `content_diverged`；由 AT-003/AT-004 的 legacy 与 reconcile 用例覆盖，必要时用 `issue-sync update` 重写副本。
