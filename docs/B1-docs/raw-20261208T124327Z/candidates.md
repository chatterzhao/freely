---
candidate_id: C-20261208T124327Z-A
status: promoted
source_raw: raw-20261208T124327Z
milestone: M-20261208T124327Z-A
created_at: 2026-12-08
---
## C-20261208T124327Z-A: wt-adopt-pr 中途接手能力
- candidate_format_version: v2
- title: 封装接手已有 PR 的工位叙事
- status: promoted
- milestone: M-20261208T124327Z-A
- promoted_issue_id: I-20261208T124327Z-A
- promoted_issue_path: docs/B2-docs/ibm/wt-adopt-pr/raw-20261208T124327Z/issues/I-20261208T124327Z-A.md
- decision_reason: 现有生命周期单向，接手 PR 无合规入口；开源项目外部用户只能提 PR。
- next_action: 标准 PR 合并。
- revisit_trigger: wt-create 支持 --pr 时重新评估。
- candidate_format_version: v2
- title: 封装"接手已有 PR"的工位叙事，解除逆向场景的结构性死角
- status: promoted
- design_verdict: 门禁缺口（非实现 bug）
- anchor_refs: wt-create, pr-create-guarded, pr-merge-guarded, pre-push.sh:160/186, GATE 1 branch-key
- decision_reason: 现有生命周期单向，接手 PR 无合规入口，导致临时改名/绕过；开源项目外部用户只能提 PR，主人/主人 agent 必须能接手合并。
- next_action: 平台 develop 双端同步后 promote 到 milestone → B2 → 走标准 PR 合并。
- revisit_trigger: wt-create 支持 --pr 或 pr-merge 接受外部分支时重新评估。
- non_goals: 不放宽任何 gate；不改 pr-create/merge 后半段。
- acceptance_criteria:
  - AC-1: 给定 open PR，一条命令建出可被 pr-merge 接受的合规工位（含 test 工位）。
  - AC-2: closed raw 可走 adopt，但 GATE 1 仍校验一致。
  - AC-3: 他人 doing 认领默认拒绝，take-over 显式留痕。
  - AC-4: 同 raw-key 已有 merged PR 时提示关闭重复 PR。
  - AC-5: 端到端接手一个真实 PR，合并进 develop，原 PR 被关闭。
- promotion_gate: 待 self-review（功能代码已在 adopt-pr-dev 分支，9 契约测试全绿）。
- open_questions:
  - PR ref 语法（URL / gitee:236 / 裸编号）的最终形态。
  - adopt 是否自动 merge develop 还是交给显式命令。
  - 跨设备 claim 是否同时写平台 comment（与 C-20261204T134806Z-A 关联）。
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 用户设想完整采纳；无 gate 绕过；9 契约测试通过；端到端待平台环境同步后验证。
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
