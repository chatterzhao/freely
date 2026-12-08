---
candidate_id: C-20261206T080153Z-A
status: promoted
source_raw: raw-20261206T080153Z
created_at: 2026-12-06
milestone: M-20261206T080153Z-A
---

# Candidates

## C-20261206T080153Z-A: progress 路径单一契约（skill 与 gate 共消费）

- candidate_format_version: v2
- title: 让 dev-loop skill 的 progress 落点被 governance-merge-gate 直接识别
- status: promoted
- design_verdict: 实现偏差
- anchor_refs:
  - `docs/LAWS.md` §2B「progress 只跟踪 dev-loop 中的实现、测试、阻塞、恢复与回写」
  - `docs/system/workspace/scripts/quality/governance-merge-gate:1150` progress_paths 仅匹配 legacy 目录
  - `docs/system/workspace/skills/freely-dev-loop-execution/SKILL.md:59` 泛化 epic 级路径
  - `docs/system/workspace/scripts/tests/test-governance-merge-gate:605-609` in_dev 无 progress 必须拦截
  - `docs/system/workspace/scripts/quality/governance-merge-gate:1924-1928` 无 progress 错误文案
- decision_reason: 路径判据与职责语义脱节，且 skill 引入第三种说法；用可执行谓词统一 canonical 与 legacy 识别，owner 绑定强度不变。
- next_action: 进入 B2，物化 I-20261206T080153Z-A；实现 gate 谓词、skill 指引与回归测试。
- revisit_trigger: 若出现第四条 progress 路径说法或 gate 需放宽 owner 绑定，回 B1 重审。
- acceptance_criteria:
  - 按更新后的 skill 指引创建 canonical progress 的 in_dev 实现变更，pr-create-guarded 不再报「no same-line progress artifact」
  - governance-merge-gate 仍要求 progress 的 issue_id/issue_path 可解析且 owner 能回溯到 candidate
  - legacy `_legacy-progress/**` progress 继续被识别，历史 lane 不被破坏
  - 回归测试断言 skill 示例路径能被 gate 的 `is_progress_path()` 识别，且旧的泛化 epic 级路径不被识别
  - 不修改上一轮 raw-20261206T064906Z 的实现范围
- promotion_gate: B1 决策为 Option C，验收覆盖 gate/skill/test 三面且不降低 GATE。
- open_questions: []
- acceptance_reviews:
  - reviewer: independent-reviewer
  - mode: subagent
  - summary: 首轮发现测试锚点行号错误；修正为 test-governance-merge-gate:605-609 与 governance-merge-gate:1924-1928 后复评逐字命中，Option C 保留 owner 绑定且不降门禁。
  - verdict: pass
- promoted_issue_id: I-20261206T080153Z-A
- promoted_issue_path: docs/B2-docs/gate/progress-artifact-binding/raw-20261206T080153Z/issues/I-20261206T080153Z-A.md
- milestone: M-20261206T080153Z-A
- session_refs:
  - tool: workbuddy
  - session_id: current-session
  - jsonl_path: unavailable://workbuddy-current-session
  - role: owner
