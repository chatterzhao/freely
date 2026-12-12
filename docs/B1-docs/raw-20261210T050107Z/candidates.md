# Candidates

## C-20261210T050107Z-A: linked I-* 平台标题统一为 `[I-*]: <纯标题>`

- candidate_format_version: v2
- title: 修复 linked I-* 平台标题双 ID 与分隔符错误，统一为 `[I-*]: <纯标题>`
- status: promoted
- design_verdict: bug（用户格式契约明确，生成/投影层实现偏差）
- anchor_refs:
  - docs/B1-docs/raw-20261210T050107Z/issue.md（用户明确要求的格式与现场证据）
  - docs/system/workspace/scripts/sync/raw_title_contract.py:119-130（投影真源，`return f"[{lid}] {title}"`）
  - docs/system/workspace/scripts/lifecycle/meta_scaffold.py:113-169（linked scaffold，H1 `# {issue_id}: {title}`，frontmatter 无 issue_title）
  - bin/issue-sync.d/lib-content.sh:75-108（_issue_title 提取与 _platform_title 投影）
  - docs/system/workspace/scripts/tests/test-raw-title-normalize.py:153（旧格式 fixture）
- decision_reason: 用户诉求是权威格式契约；从 scaffold 源头声明纯标题、投影层加冒号并对历史文档剥离内层 ID，根因与表象同时修复；历史批量重投影超出范围、风险不可控
- next_action: B2 物化 I-20261210T050107Z-A；pre-tests 覆盖「新 linked 平台标题严格 `[I-*]: <纯标题>`」「无 `[I-*] I-*:` 形式」「历史 scaffold 兼容」；dev 实现三处修改；test-pre-merge 全绿后提 PR
- revisit_trigger: 若用户要求历史 linked issue 批量重投影，另开 issue 承接，不混入本 raw
- acceptance_criteria:
  - 新建 linked I-* 的平台标题严格为 `[I-*]: <纯标题>`（方括号前缀后直接冒号，无内层 `{id}: ` 重复）
  - 不存在 `[I-*] I-*:` 形式
  - scaffold 生成的 linked frontmatter 含 `issue_title: <纯标题>`，H1 仍保留 `# {issue_id}: <纯标题>` 供本地阅读
  - `platform_title()` 对历史无 issue_title 的 linked 文档仍能剥离 `{lid}: ` 前缀，输出 `[lid]: <纯标题>`
  - `test-raw-title-normalize.py` 与 `t-raw-title-normalize-01.sh` 的 fixture 更新为新格式并全部通过
  - `freely check-cross-platform` 与相关回归测试全部通过
  - 新增 RED 测试在修复前失败、修复后通过
- promotion_gate: B1 判定继续且无覆盖者；candidate 字段齐全；acceptance review verdict=pass
- open_questions: []
- acceptance_reviews:
  - reviewer: manager-self-review
  - mode: fresh-process
  - summary: 逐行比对 issue.md 用户诉求与 raw_title_contract.py:119-130 + meta_scaffold.py:113-169 + lib-content.sh:75-108，确认三段拼接产生双 ID；平台广搜仅本 raw 命中该 claim，其余命中为 CRLF/banner/doing 维度（正交或他人 doing）
  - verdict: pass
- promoted_issue_id: I-20261210T050107Z-A
- promoted_issue_path: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/issues/I-20261210T050107Z-A.md
- milestone: M-20261210T050107Z-A
- session_refs: []
