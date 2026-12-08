---
issue_id: I-20261201T061313Z-A
issue_path: docs/B2-docs/platform/platform-handler-probe/raw-20261201T061313Z/issues/I-20261201T061313Z-A.md
phase_state: completed
---

- issue_id: I-20261201T061313Z-A
- issue_path: docs/B2-docs/platform/platform-handler-probe/raw-20261201T061313Z/issues/I-20261201T061313Z-A.md

# Implementation Decision Note

- decision: `find_open_replicas_by_local_id` 在返回前用 `detected_git_remote_platforms()` 交叉检查；git remotes 中存在但未配置的平台记入 degraded 并置 ok=false。
- why_this: 原实现只扫 configured_platforms，配置漂移时漏掉孪生平台，platform_state=closed 是自我认证，双平台交付证据失效。
- alternatives_considered: 自动补齐 FREELY_REPO_PLATFORMS（改用户配置，越界）；只在 guarded_pr_update 检查（已有，但 close/reconcile 不走它）；信任本地 platform_state（正是根因）。均不采用。
- boundary_non_goals: 不自动补齐配置；不改 capability roles；不改 guarded_pr_update 既有行为。
- residual_risk: 未配置平台若确实无 replica，也会记 degraded（保守 fail-closed，由配置方修正）。
