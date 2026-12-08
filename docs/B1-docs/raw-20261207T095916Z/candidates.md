---
candidate_id: C-20261207T095916Z-A
status: promoted
source_raw: raw-20261207T095916Z
created_at: 2026-12-08
milestone: M-20261207T095916Z-A
---
## C-20261207T095916Z-A: 并发 merge 排队 + dry-run 前置引导

- candidate_format_version: v2
- title: 落地 merge-lock 轮询排队，超时明确中止并引导并行 dry-run 预判
- milestone: M-20261207T095916Z-A
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: pr-merge-guarded:81/129（dead config 与 waited 提示）, pr-merge-guarded:75-77（共享锁保护 develop）, test-freely-start-times-out-on-active-slot-switch-lock（轮询+超时范式）, pr-merge-guarded:711-716/827（dry-run 只读）
- decision_reason: 既有配置已声明排队意图，落地轮询可消除 dead config 误导并改善多会话并发；风险可控、不动锁范围与门禁。
- next_action: B2 物化 I-* issue + prd/pre-tests/tasks → RED → dev → GREEN → PR。
- revisit_trigger: merge-lock 并发策略或锁范围变更时。
- non_goals: 不改锁目录（继续 --git-common-dir）；不改 dry-run 只读语义；不引入 waiver/scope-skip；不实现「跨设备任务认领」（属 raw-20261207T103836Z）。
- acceptance_criteria:
  - AC-1: 活跃锁存在时，第二会话按 interval 轮询等待，waited 正确累计，最终在锁释放后成功获取。
  - AC-2: 等待超过 MERGE_LOCK_TIMEOUT 时，明确打印超时中止信息（含已等待时长/锁 pid/锁路径），并引导可并行跑 `pr-merge-guarded --dry-run <target> <source>` 做只读预判，返回非零。
  - AC-3: `--dry-run` 不获取 merge 锁、不产生 merge 副作用（锁目录不被创建/占用）。
  - AC-4: stale/orphan 锁自动清理行为保持不变；正式 merge 拿锁后仍重验 PR verdict/review/local↔remote/evidence/projection。
  - AC-5: 新增契约测试覆盖 AC-1/AC-2/AC-3 并接入 `bin/test-all`。
- promotion_gate: B1 自审通过；边界与 raw issue「明确边界」一致；不扩 scope。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实（dead config + fail-fast），Option A 兑现设计意图且不越界。
- promoted_issue_id: I-20261207T095916Z-A
- promoted_issue_path: docs/B2-docs/worktree-lifecycle/merge-lock-queue/raw-20261207T095916Z/issues/I-20261207T095916Z-A.md
- milestone: M-20261207T095916Z-A
- session_refs:
  - tool: deepseek-harness
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
