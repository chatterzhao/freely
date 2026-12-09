---
issue_id: I-20261207T103357Z-A
issue_path: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/issues/I-20261207T103357Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261207T103357Z-A
- issue_path: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/issues/I-20261207T103357Z-A.md
## Implementation Decision Note
- decision: GitHubHandler._repo 在 FREELY_PLATFORM_REPO 后、detect_repo 前增加 GH_REPO 回退。
- why_this: 与 bin/issue-sync:170 的 GH_REPO 约定对齐；显式环境优先于网络探测。
- alternatives_considered: 改 merge-guard 调用链（范围更大，否决）；只重试（不治本，否决）。
- boundary_non_goals: 不改 Gitee handler；不改 merge-guard。
- residual_risk: GH_REPO 设置错误时会指向错误仓库，需调用方保证。
