# Candidates

## C-20261210T130200Z-A: deploy-skills 读取 ACP overlay 的 skill dir

- candidate_format_version: v2
- title: 让 deploy-skills 优先使用 [tool.skill].dir 配置，保留硬编码回退
- status: promoted
- design_verdict: bug（配置已声明 skill 目录，实现未读取）
- anchor_refs:
  - docs/system/workspace/scripts/skills/deploy-skills:107-127（硬编码 tool_dir）
  - docs/system/workspace/scripts/skills/deploy-skills:248（WARNING unsupported tools）
  - .freely/acp-tool-config.toml:72-73（[hwdevspace.skill] dir）
  - docs/system/workspace/commands.md:17,280（公开契约）
  - docs/B1-docs/raw-20261210T130200Z/issue.md（复现与期望）
- decision_reason: 配置是权威真源，让消费者读取可通用支持所有声明了 skill dir 的 ACP 工具，保留硬编码回退确保零回归
- next_action: B2 物化 I-20261210T130200Z-A；pre-tests 覆盖「配置目录被识别 / 展开 HOME / 未知工具仍 unsupported / 硬编码回退」；dev 实现配置优先解析；test-pre-merge 全绿后提 PR
- revisit_trigger: 若发现其他命令也忽略 acp-tool-config 覆盖（如 raw-20261210T113304Z），另开 issue 承接
- acceptance_criteria:
  - 当 .freely/acp-tool-config.toml 含 [tool.skill].dir 时，deploy-skills 部署到该目录
  - dir 中的 ${HOME} 被正确展开
  - 无配置工具仍走既有硬编码映射，行为不变
  - 完全未知工具仍判 unsupported（返回空）
  - 新增 RED 测试修复前失败、修复后通过
  - 既有 deploy-skills 相关测试与 freely check-cross-platform 通过
- promotion_gate: B1 判定继续且无覆盖者；candidate 字段齐全；acceptance review verdict=pass
- open_questions: []
- acceptance_reviews:
  - reviewer: manager-self-review
  - mode: fresh-process
  - summary: 对照 deploy-skills:107-127 与 acp-tool-config.toml:72-73，确认配置已声明但实现未读取；平台广搜仅本 raw 命中该 claim，gitee IL1YJO 为 harness 维度（正交）
  - verdict: pass
- promoted_issue_id: I-20261210T130200Z-A
- promoted_issue_path: docs/B2-docs/config/acp-tool-config/raw-20261210T130200Z/issues/I-20261210T130200Z-A.md
- milestone: M-20261210T130200Z-A
- session_refs: []
