# Candidates

## C-20261210T112020Z-A: 注册 hwdevspace ACP adapter 使三角色 satisfied

- candidate_format_version: v2
- title: 在 tool-registry.toml 注册 hwdevspace tool，绑定本机 opencode ACP + hwdevspace provider
- status: promoted
- design_verdict: 实现未完成（环境已有 hwdevspace 账号与 provider，但 registry 缺条目）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/harness_config.py:13
  - docs/system/workspace/scripts/runtime/harness_config.py:30
  - docs/system/workspace/tools/tool-registry.toml:264
- decision_reason: registry 是 adapter/tool 唯一真源；新增条目可让 harness 的 _tool/_capabilities/_health 自然满足，不改运行时判定逻辑、不引入硬编码例外
- next_action: B2 物化 I-20261210T112020Z-A，编写 pre-tests（harness-status 三角色 satisfied=true 的端到端断言），dev 阶段注册 tool 并补单测
- revisit_trigger: 若 harness gate 在 promote 阶段报缺少字段，回 B1 补齐后重提
- acceptance_criteria:
  - tool-registry.toml 含 hwdevspace→opencode ACP 映射（binary=opencode, args=["acp"]）
  - harness-status --json 中 manager/worker/reviewer 三角色 known=true、satisfied=true、missing=[]
  - 三角色 capabilities 满足 resume/session_new/tools/skills
  - 新增单测覆盖新 adapter 的 registry 解析与 harness 能力判定
- promotion_gate: B1 判定继续（继续，无覆盖者）；candidate 字段齐全；acceptance review verdict=pass
- open_questions: []
- acceptance_reviews:
  - reviewer: manager-self-review
  - mode: fresh-process
  - summary: 源码直读 harness_config.py 与 tool-registry.toml，并用 harness-status --json 实测三角色失败，确认 root cause 是 registry 缺条目而非门禁设计错误
  - verdict: pass
- promoted_issue_id: I-20261210T112020Z-A
- promoted_issue_path: docs/B2-docs/runtime/agent-roles-schema/raw-20261210T112020Z/issues/I-20261210T112020Z-A.md
- milestone: M-20261210T112020Z-A
- session_refs: []
