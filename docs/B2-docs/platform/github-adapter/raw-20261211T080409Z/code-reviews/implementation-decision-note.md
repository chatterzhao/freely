---
issue_id: I-20261211T080409Z-A
issue_path: docs/B2-docs/platform/github-adapter/raw-20261211T080409Z/issues/I-20261211T080409Z-A.md
phase_state: completed
---

- issue_id: I-20261211T080409Z-A
- issue_path: docs/B2-docs/platform/github-adapter/raw-20261211T080409Z/issues/I-20261211T080409Z-A.md

## Implementation Decision Note

- decision: list_issue_comments 改走 `gh api repos/{repo}/issues/{n}/comments --paginate`，只返回 numeric id。
- why_this: 删除契约要求 numeric id（模块级 delete_comment 的 isdigit()），读取必须给可删除的 id；REST 是 numeric id 真源。
- alternatives_considered: (A) delete_comment 翻译 node id——多一次往返且改契约，否决；(B) 本方案，采纳。
- boundary_non_goals: 不改 delete_comment、不改 Gitee handler、不改平台角色。
