# PRD — linked I-* 平台标题统一为 `[I-*]: <纯标题>`

- issue_id: I-20261210T050107Z-A
- owner_raw: raw-20261210T050107Z

## Goal

用户明确要求 linked I-* 的平台标题格式为 `[I-*]: <纯标题>`（方括号前缀后直接冒号，不重复内层 ID）。当前三段拼接产生 `[I-*] I-*: title`。修复生成源与投影层，使新建 linked I-* 严格符合该格式，并兼容历史文档。

## 用户价值

- 平台标题简洁，不再双 ID 冗余。
- 按标题解析 issue 身份时不再重复匹配。
- 测试期望与实际契约一致。

## 实现方案

| 改动点 | 文件 | 内容 |
|---|---|---|
| 生成源 | `docs/system/workspace/scripts/lifecycle/meta_scaffold.py` | `scaffold_linked()` 的 frontmatter 增加 `issue_title: <纯标题>`；H1 保留 `# {issue_id}: <纯标题>` |
| 投影层 | `docs/system/workspace/scripts/sync/raw_title_contract.py` | `platform_title()` 非 raw 分支返回 `f"[{lid}]: {title}"`，并剥离 title 中已有的 `{lid}: ` 前缀 |
| 测试 | `docs/system/workspace/scripts/tests/test-raw-title-normalize.py`、`docs/system/workspace/scripts/tests/unit/t-raw-title-normalize-01.sh` | 旧格式 fixture 更新为新格式 |

## Dev-Loop Handoff

- 先写 RED 测试（见 pre-tests AT-001）：断言 `platform_title("I-...-A", "linked", "纯标题")` 返回 `[I-...-A]: 纯标题`，且对 `"I-...-A: 纯标题"` 输入也返回同样结果；断言 `scaffold_linked()` 产物 frontmatter 含 `issue_title: 纯标题`。修复前失败。
- dev 实现三处改动并提交；在 test-pre-merge 工位跑 GREEN。
- 全绿后走 pr-create-guarded → pr-review-guarded → pr-merge-guarded → wt-close。
