---
issue_id: I-20261210T102705Z-A
issue_path: docs/B2-docs/command-wrapper/feedback-relabel/raw-20261210T102705Z/issues/I-20261210T102705Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T102705Z-A
- issue_path: docs/B2-docs/command-wrapper/feedback-relabel/raw-20261210T102705Z/issues/I-20261210T102705Z-A.md

## Implementation Decision Note

- decision: 新增 `freely feedback relabel` 子命令，把 severity/kind 重分类一步同步到双平台 label 与 body meta 快照；核心逻辑外抽到 `scripts/sync/relabel_raw.py`。
- why_this: 痛点本质是「创建后无法重分类」，单一 CLI 命令复用既有 `severity_from_replicas` fail-closed 语义，一步到位，符合宪法 §10.1 CLI First；外抽脚本满足 `check-runtime-size` 净减约束。
- alternatives_considered: ① 扩展 `feedback edit` 的 `--severity/--kind` —— 会与 edit 既有「至少 --title/--body」断言冲突，破坏现有测试；② 暴露 `freely issue-sync pull` —— 只解决物化入口，不直接解决重分类，需两步手工；③ 仅文档化手工流程 —— 违反 CLI First。
- boundary_non_goals: 不包裹 `platform-adapter.py pull`；不改 `feedback edit` 既有断言；不新增 lifecycle 自动推进；不修 `search-all` 独立 bug。
- residual_risk: `check-runtime-size` 当前 RED（27309>27166），若 monolith 净减不到位会挡提交；实现须严格外抽并随后验证。远端双平台真实写收据受平台可达性约束，可能记 sync-debt。