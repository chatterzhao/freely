---
candidate_id: C-20261204T115635Z-A
status: absorbed
source_raw: raw-20261204T115635Z
created_at: 2026-12-04
milestone: M-20261204T115635Z-A
---
## C-20261204T115635Z-A: deploy-skills MSYS 路径修复
- candidate_format_version: v2
- title: argv 传路径 + 去 xargs + 不吞错 + 失败非零退出
- milestone: M-20261204T115635Z-A
- status: absorbed
- promoted_issue_id: I-20261204T115635Z-A
- promoted_issue_path: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/issues/I-20261204T115635Z-A.md
- design_verdict: 实现不完整
- anchor_refs: scripts/skills/deploy-skills:137/140, raw issue 修复方案, raw-20261205T094556Z
- decision_reason: argv 传路径消除 MSYS 风格双重问题；bash 展开避免大环境 xargs exec 失败。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: deploy-skills 或 MSYS 路径契约变化。
- non_goals: 不改 skill 内容/frontmatter；不放宽测试断言。
- acceptance_criteria:
  - AC-1: frontmatter 路径经 sys.argv[1] 传入，不拼接字符串字面量。
  - AC-2: 不用 xargs；大环境 dry-run 成功。
  - AC-3: 不吞真实异常，区分 unreadable/bad YAML。
  - AC-4: failed>0 非零退出；33 skill 全部署成功。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 修复方案与 raw 一致，边界清晰。
- promoted_issue_id: I-20261204T115635Z-A
- promoted_issue_path: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/issues/I-20261204T115635Z-A.md
- milestone: M-20261204T115635Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
