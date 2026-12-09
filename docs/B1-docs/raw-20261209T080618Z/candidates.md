# Candidates

## C-20261209T080618Z-A: acp.args 多元素分隔符统一

- candidate_format_version: v2
- title: 统一 tool-registry-query 列表输出与运行时空白拆分协议
- status: promoted
- decision_reason: 查询层逗号 join 与消费层空白拆分不一致，导致契约允许的多元素 acp.args 被拼成非法单参数；单点修查询层即可对齐，单元素工具不回归
- next_action: 修 tool-registry-query.py list 输出为空白 join，补 test-acp-tool-config.py 多元素用例
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - `tool-registry-query.py <registry> qoder acp.args` 对双元素数组输出空白分隔的两个参数
  - `freely` 的 `read -ra` 与 `acp-bridge.py` 的 `.split()` 各自得到 2 个独立 argv
  - 单元素工具（opencode `["acp"]`、cline `["--acp"]`）输出不变
  - `bin/test-all` 的 acp-tool-config 用例覆盖多元素场景
- promotion_gate: B1 brainstorms §0 判定为「继续」，无覆盖者，scope 单点
- open_questions: []
- design_verdict: 设计不完整（契约允许多元素，但查询层序列化未跟上）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/tool-registry-query.py:152
  - docs/system/workspace/scripts/runtime/freely:14668
  - docs/system/workspace/scripts/runtime/acp-bridge.py:882
  - docs/system/workspace/scripts/tests/test-acp-tool-config.py
- acceptance_reviews:
  - reviewer: self-b1-audit
  - mode: structured
  - summary: B0 广搜确认三段分隔符不一致，无其它 open issue 覆盖，方案 A 单点修复最小回归面
  - verdict: pass
- promoted_issue_id: I-20261209T080618Z-A
- promoted_issue_path: docs/B2-docs/config/tool-registry/raw-20261209T080618Z/issues/I-20261209T080618Z-A.md
- milestone: M-20261209T080618Z-A
- session_refs: []
