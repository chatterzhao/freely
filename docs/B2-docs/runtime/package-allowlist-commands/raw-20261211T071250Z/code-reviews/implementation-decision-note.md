---
issue_id: I-20261211T071250Z-A
issue_path: docs/B2-docs/runtime/package-allowlist-commands/raw-20261211T071250Z/issues/I-20261211T071250Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261211T071250Z-A
- issue_path: docs/B2-docs/runtime/package-allowlist-commands/raw-20261211T071250Z/issues/I-20261211T071250Z-A.md

## Implementation Decision Note
- decision: 在 package-allowlist.txt 框架文档段显式登记 docs/system/workspace/commands.md。
- why_this: 清单维护规则要求运行时产品文件必须登记；commands.md 是运行时引用的公开契约。
- alternatives_considered: 修改 runtime-file-parity 排除公开契约文档——掩盖缺项、削弱门禁，否决。
- boundary_non_goals: 不删除/降级既有 allowlist 条目；不改 parity 判定逻辑。
- residual_risk: 未来新增运行时文档仍可能漏登记；由清单维护规则与 parity 门禁共同兜底。

## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: 边界最小；AT-001 RED→GREEN 覆盖唯一改动面。
