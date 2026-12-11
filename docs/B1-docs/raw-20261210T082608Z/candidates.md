# Candidates

## C-20261210T082608Z-A: init help 路径 accessor 化 + stderr 透传 + 全局 usage triplet

- candidate_format_version: v2
- title: init --help 与缺参提示修复（help 文本 路径 / 错误可见性 / 跨平台 triplet）
- status: promoted
- decision_reason: #4154 后路径 accessor 成为唯一真源，init help 漏改导致 help 文本 读取失败；调用方吞错误掩盖根因；全局 usage triplet 缺失导致下载 404。三者均属实现偏离已确认契约的 bug。
- next_action: B2 物化 I-* → RED 测试 → dev 修复 → GREEN → PR 生命周期
- revisit_trigger: 若 init 参数解析 accessor 契约被正式推翻，需重审。
- acceptance_criteria:
  - init help 使用 freely_tool_help 文本_path / freely_tool_help 文本_query_path，不再硬编码 $SCRIPT_DIR/tool-help 文本.toml
  - 调用方不再 `2>/dev/null` 吞掉 init help 的 stderr，错误信息进入日志
  - 缺参/MSYS/CYGWIN 映射到有效 triplet（x86_64-pc-windows-gnu），不再 unknown
  - RED→GREEN 测试证明三处修复
- promotion_gate: B1 判定继续；历史先例 #4154 已确认 accessor 为唯一真源；无覆盖者。
- open_questions: []
- design_verdict: bug（实现偏离路径 accessor 契约 + 跨平台覆盖缺失）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/init 参数解析:15
  - docs/B1-docs/raw-20261103T132614Z/issue.md:44
  - docs/system/workspace/scripts/runtime/freely:21562
  - docs/system/workspace/scripts/runtime/init help:9,66
- promoted_issue_id: I-20261210T082608Z-A
- promoted_issue_path: docs/B2-docs/cli/feedback-platform-config/raw-20261210T082608Z/issues/I-20261210T082608Z-A.md
- milestone: M-20261210T082608Z-A
- session_refs: []
