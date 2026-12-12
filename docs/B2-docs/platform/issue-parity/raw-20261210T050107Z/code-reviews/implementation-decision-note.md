---
issue_id: I-20261210T050107Z-A
issue_path: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/issues/I-20261210T050107Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T050107Z-A
- issue_path: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/issues/I-20261210T050107Z-A.md

## Implementation Decision Note

- decision: 采用 B1 Option A——scaffold_linked 的 frontmatter 声明纯标题 issue_title（H1 保留 ID 供本地阅读），platform_title 非 raw 分支改为 `[lid]: title` 并剥离历史 title 中的 `{lid}: ` 前缀；同步更新两处旧格式测试 fixture。
- why_this: 用户诉求（issue.md）是权威格式契约；从生成源声明纯标题 + 投影层加冒号，根因与表象同时修复；兼容剥离保证历史 scaffold 文档也稳定输出新格式。
- alternatives_considered: Option B（只在投影层剥离，字符串猜测易失效、根因未除）否决；Option C（批量重投影历史平台 issue，不可逆 + rate limit、超出验收范围）否决，另立 issue。
- boundary_non_goals: 不批量修改历史 linked 平台标题；不改 raw 标题契约（canonical_raw_title）；不改 platform-adapter.pull_raw_issue。
- residual_risk: 历史平台上的旧格式标题本轮不修正，仍显示 `[I-*] I-*:`；需在平台侧另立批量重投影 issue（注意不可逆与 limit）。本地投影函数对新格式幂等。
