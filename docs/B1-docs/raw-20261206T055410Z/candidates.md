---
candidate_format_version: v2
source_raw: raw-20261206T055410Z
created_at: 2026-12-06
milestone: M-20261206T055410Z-A
---

# Candidates — raw-20261206T055410Z

## C-20261206T055410Z-A: RED probe 用 prefix filter 只跑单个测试

- candidate_format_version: v2
- title: RED probe 用 prefix filter 只跑单个测试
- milestone: M-20261206T055410Z-A
- status: promoted
- promoted_issue_id: I-20261206T055410Z-A
- promoted_issue_path: docs/B2-docs/gate/test-performance/raw-20261206T055410Z/issues/I-20261206T055410Z-A.md
- design_verdict: bug
- anchor_refs: `test-runtime-tdd-evidence.py:126-153`（runner_checks RED probe）；`unit/run.sh:16-40`（prefix filter）；`bin/test-all:78,158`（CORE/CI_CORE 消费者）；`raw-20261202T125040Z`（已覆盖第一轮缓存、未覆盖此轮）
- decision_reason: 为验证"runner 能变红"复制整个 unit 目录并无 filter 全跑 44 个测试（600s timeout），慢环境稳定超时，阻塞全量绿证据与 PR 收口。
- next_action: RED probe 调用加 `zz-probe` filter；新增回归钉住 filter 用法与 fail-closed 断言；注册 CI_CORE。
- revisit_trigger: run.sh filter 语义或 RED probe 断言结构变化
- acceptance_criteria:
  - RED probe 不再执行完整 unit 套件（静态断言 filter 参数存在）
  - fail-closed 断言 rc!=0 + 失败标记不变
  - run.sh prefix filter 只匹配 zz-probe 单个测试
  - 回归 RED 6 ok/1 failed → GREEN 7 ok/0 failed
  - 全量 `bin/test-all --ci` 在环境恢复后绿
- promotion_gate: RED→GREEN 同一套回归测试证据绑定 HEAD
- open_questions:
  - run.sh 的 `--list` 与 prefix 不能同时传（filter 只保留最后参数）——非阻塞，是否修由后续评估
- acceptance_reviews:
  - reviewer: self-audit
