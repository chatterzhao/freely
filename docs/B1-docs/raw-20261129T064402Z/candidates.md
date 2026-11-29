---
candidate_id: C-20261129T064402Z-A
status: promoted
source_raw: raw-20261129T064402Z
created_at: 2026-11-29
milestone: M-20261129T064402Z-A
---

## C-20261129T064402Z-A: dropped docs-only closeout lane

- candidate_format_version: v2
- title: 统一 dropped lane 判据，打通 pr-create / pr-review / pr-merge / wt-close
- status: promoted
- design_verdict: 设计不完整
- anchor_refs:
  - docs/system/workspace/scripts/worktree/phase_gate.py:6-9（dropped + docs only -> allow 的正确判据）
  - docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:94-103（missing_local_title 把 closeout 当镜像）
  - docs/system/workspace/scripts/lifecycle/raw_reconciliation.py:192-204（local content_diverged 同源缺陷）
  - docs/system/workspace/scripts/quality/governance-merge-gate:1065-1084（merge 侧 5 项白名单）
  - docs/system/workspace/scripts/worktree/wt-close:610-661（相位只认 completed/absorbed + 测试工位硬阻塞）
  - 实测 receipt：`local content_diverged` + `local missing_local_title`，无 platform scope 诊断
- decision_reason: dropped 的治理语义正确（B1 SKILL.md:47-49），但支撑它的流程通路只实现了 Step 0b 一步（#4762）。副本对账 / review 签名 / pretests / pr-review I-* / wt-close 五处仍按 absorbed 设计，导致"允许建 PR"变成"建了合不了"。必须在判据模型层统一，而不是逐处加特判。
- acceptance_criteria:
  - `dropped` + 仅治理文档白名单路径 → 四命令全通，且不产生测试证据伪造。
  - `dropped` + 任一白名单外文件 → Step 0b 与 merge gate 均 fail-closed，输出越界文件清单。
  - `absorbed` / `proposed` 行为零变化（回归）。
  - 平台间 facts 不降级：`missing_replica` / `non_canonical_title` / 平台间 `content_diverged` 在 lane 下仍阻断。
  - 白名单常量单源，两处消费点对同一变更结论一致（扩展现有 `tests/unit/t-phase-gate-01.sh` 的集合等价断言，并新增 lane 四象限用例）。
  - 只读门禁 write-free：不建工位、不写平台、不自愈。
- promotion_gate: B1 §0 判定为"设计不完整"且 Q4 明确要求改判据模型；cluster-drop 工位实测 rc=1 且无封装替代路径。
- next_action: B2 物化 I-20261129T064402Z-A + pre-tests（四象限 + 端到端）→ RED → dev → GREEN。
- revisit_trigger: 若未来 dropped closeout 需要携带治理文档以外的产物（如证据日志、replay 脚本），重新审视白名单与 lane 边界。
- open_questions: []
- acceptance_reviews:
  - reviewer: main-agent
  - mode: B0-five-layer-audit
  - summary: 复核 phase_gate / raw-reconciliation-gate / raw_reconciliation / wt-close / governance-merge-gate 源码行号，实测 cluster-drop 工位 receipt，确认阻塞仅来自 local 维度且平台事实健康。
  - verdict: pass
- promoted_issue_id: I-20261129T064402Z-A
- promoted_issue_path: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/issues/I-20261129T064402Z-A.md
- milestone: M-20261129T064402Z-A
- session_refs: []
