# Candidates

## C-20261210T082759Z-A: 修复 --base-tool 缺 Path + 失败归因

- candidate_format_version: v2
- title: 修复 tool-registry-query --base-tool 缺 import Path 与错误遮蔽
- status: promoted
- design_verdict: bug（实现偏差——前驱 raw-20261209T080757Z 引入 --base-tool 时遗漏 import；下游再把工具崩溃伪装成用户命名违规）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/slot_base_tool.py:1-8（「Single source of truth」）
  - docs/system/workspace/scripts/runtime/tool-registry-query.py:21-22（缺 import）与 :131（用到 Path）
  - docs/CONSTITUTION.md:235（「CLI 返回码必须语义化」）
- decision_reason: `--base-tool` 分支遗留 NameError，且 `_slot_base_tool` 用 2>/dev/null 吞 stderr，把工具错误降级成用户配置错误；需补 import 并把失败语义从「空串」升级为「非零退出 + 明确 stderr」
- next_action: B2 设计 link 到 `config/tool-registry` 现有 epic，物化 I-20261210T082759Z-A + pre-tests + tasks + code-review；RED 先复现 NameError 与误报
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - `tool-registry-query.py --base-tool cline-account-default` 返回解析出的 base `cline`，exit 0，无 NameError
  - registry 文件缺失/损坏时 query 非零退出且 stderr 明确报「registry query failed」，不再被判定为「naming violation」
  - 合规 slot（已注册 base）仍通过 `_validate_base_tool_from_slot`（exit 0）
  - 真不合规 slot（未注册 base）仍被拒，报「Unsupported base_tool」，不是「naming convention violation」
- promotion_gate: B1 判定继续；三处调用点（freely:13651/23201/23364）回归
- open_questions: []
- acceptance_reviews:
  - reviewer: reviewer_01
  - mode: plan-subagent
  - summary: 交叉核对引入者 raw-20261209T080757Z 设计意图与现状，判定为 valid-bug 且须拆失败语义
  - verdict: pass
- promoted_issue_id: I-20261210T082759Z-A
- promoted_issue_path: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/issues/I-20261210T082759Z-A.md
- milestone: M-20261210T082759Z-A
- session_refs: []