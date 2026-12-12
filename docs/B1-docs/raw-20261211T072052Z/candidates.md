# Candidates

## C-20261211T072052Z-A: package-runtime-file-parity 忽略整行注释

- candidate_format_version: v2
- title: 修复注释导致的 packaging 误拦截
- status: promoted
- decision_reason: commands.md 经评审为 doc-only 不随包发布，但 pr-create-guarded 的注释引用被 checker 当成运行时依赖，合并后 packaging 中止。
- next_action: 过滤 `#` 整行注释；行为测试 RED→GREEN；合并收口。
- revisit_trigger: N/A
- acceptance_criteria:
  - 注释中出现的 doc-only 文件不再被判为 undeclared runtime file。
  - 真实非注释引用仍被检出（不削弱门禁）。
- promotion_gate: 行为测试 RED→GREEN
- open_questions: []
- promoted_issue_id: I-20261211T072052Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/install-command-parity/raw-20261211T072052Z/issues/I-20261211T072052Z-A.md
- milestone: M-20261211T072052Z-A
- session_refs: []
