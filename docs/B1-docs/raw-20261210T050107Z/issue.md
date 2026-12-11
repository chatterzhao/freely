---
schema_version: '1'
local_id: raw-20261210T050107Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T050107Z-A
platform_ids:
  gitee:
    issue_id: IL1TV0
    url: https://gitee.com/zhaoquan/freely/issues/IL1TV0
    synced_at: ''
  github:
    issue_id: '5249'
    url: https://github.com/chatterzhao/freely/issues/5249
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T05:01:07Z'
updated_at: '2026-12-11T14:40:19+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T07:55:00Z'
closeout_note: ''
severity: P2
---

# fix: linked I-* 平台标题应为 [I-*]: 标题，现重复内层 ID

## 现象

所有 linked I-* 的平台标题都重复了内层 ID，且分隔符不对：

现状：
```
[I-20261209T080840Z-A] I-20261209T080840Z-A: freely init 发现 overlay 工具
```

期望（用户明确要求）：
```
[I-20261209T080840Z-A]: freely init 发现 overlay 工具
```

即格式为 `[I-*]: <纯标题>`：方括号前缀后直接跟冒号，不再重复 `I-*:` 内层 ID。

## 证据

- GitHub #5237 / Gitee IL1PQA 等一批新 issue 标题均为 `[I-*] I-*: ...`
- Gitee 最近 10 条 `kind/linked` 标题全部命中该模式（IL1QA9、IL1Q5H、IL1PW7、IL1PVZ、IL1PUP、IL1PQA、IL1PQ8、IL1PPR …）
- 本地 H1 是 `# I-20261209T080840Z-A: freely init 发现 overlay 工具`（`meta_scaffold.scaffold_linked()`）
- `docs/system/workspace/scripts/tests/test-raw-title-normalize.py:153` 现在的期望是 `[I-20260101T000000Z-C] 讨论入口`（无冒号），与本条要求不一致，需要一起改

## 根因

三段拼起来：

1. `docs/system/workspace/scripts/lifecycle/meta_scaffold.py` 的 `scaffold_linked()` 生成 H1 `# {issue_id}: {title}`，且 frontmatter 不写 `issue_title`
2. `bin/issue-sync.d/lib-content.sh:_issue_title()` 在 frontmatter 无 `issue_title` 时回退到正文第一个 H1，取到的就是带 ID 的整串
3. `docs/system/workspace/scripts/sync/raw_title_contract.py:platform_title()` 对非 raw 返回 `f"[{lid}] {title}"`，于是变成 `[I-*] I-*: title`

## 影响

- 平台标题冗长、双 ID，人读和检索都变差
- 平台标题与本地 H1 语义重复，按标题解析 issue 身份时可能出现重复匹配
- 测试期望与实际契约不一致

## 修复方向（待 B1 收敛）

目标投影：`platform_title(local_id, "linked", title)` → `f"[{local_id}]: {title}"`，其中 `title` 必须不含内层 `{local_id}: ` 前缀。

可选实现：
- linked scaffold 的 frontmatter 增加 `issue_title: <纯标题>`，让 `_issue_title` 优先读声明值；同时把 `platform_title` 的 linked 分支改成 `[lid]: title`
- 或 `_issue_title` 对 linked H1 做 `{local_id}: ` 前缀剥离
- H1 可保留 `# {issue_id}: {title}`（本地阅读需要 ID），但投影前必须剥离

需要同步：
- 更新 `test-raw-title-normalize.py` 等把期望写成无冒号的测试
- 决定历史 I-* 是否批量重投影平台标题（注意 rate limit 与不可逆）

## 验收

- 新建 linked I-* 的平台标题严格为 `[I-*]: <纯标题>`
- 不存在 `[I-*] I-*:` 形式
- scaffold / 标题投影测试覆盖该格式并全部通过

> **Freely 治理**：这是 raw issue `raw-20261210T050107Z`。实现前请用 `wt-create --raw-key 20261210T050107Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
