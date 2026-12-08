---
candidate_id: C-20261205T103841Z-A
status: promoted
source_raw: raw-20261205T103841Z
created_at: 2026-12-07
milestone: M-20261205T103841Z-A
---

## C-20261205T103841Z-A: unit 缓存指纹纳入解释器与 PATH

- candidate_format_version: v2
- title: 指纹加入 python3 真实解释器、PATH 哈希与环境体积摘要，CACHE_VERSION 升 v2，补换解释器 miss 回归
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: run_cached.sh:9（environment fingerprint 承诺）；run_cached.sh:31-35（仅四变量）；run_cached.sh:60（KEY 重放）
- decision_reason: 环境指纹覆盖不全导致坏环境失败被重放；补解释器/PATH/环境体积即让环境变化必 miss，最小且不放宽断言。
- next_action: B2 物化 I-20261205T103841Z-A：改 _fingerprint 与 CACHE_VERSION；新增 test-unit-cache-env-fingerprint.py；RED→dev→GREEN。
- revisit_trigger: 若新增影响子进程行为的其它环境变量（如 LD_LIBRARY_PATH），再纳入。
- acceptance_criteria:
  - 切换 python3 解释器后同 KEY miss，重新执行得真实结果。
  - 稳定环境同语料仍命中缓存，消费者断言不减。
  - 回归测试 RED 红、修复后绿。
- promotion_gate: 指纹改动 + 回归测试通过，且保留 NO_CACHE 旁路。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核指纹承诺与实现差距，确认实现未完成、Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261205T103841Z-A
- promoted_issue_path: docs/B2-docs/runtime/unit-cache-env-fingerprint/raw-20261205T103841Z/issues/I-20261205T103841Z-A.md
- milestone: M-20261205T103841Z-A
- session_refs: []
