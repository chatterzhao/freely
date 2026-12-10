---
schema_version: '1'
local_id: raw-20261210T050124Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T050124Z-A
platform_ids:
  github:
    issue_id: '5250'
    url: https://github.com/chatterzhao/freely/issues/5250
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T05:01:24Z'
updated_at: '2026-12-10T12:31:34Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T050124Z-A
source_candidate: ''
completed_at: '2026-12-10T20:25:00Z'
closeout_note: ''
severity: P2
---

# fix: I-* 模板验收章节写相对路径 verification/pre-tests.md 不可达

## 现象

B2 生成的 I-* issue 模板里，「验收」章节固定写：

    ## 验收

    见 `verification/pre-tests.md`。

这个路径相对 I-* 文档所在目录 `docs/B2-docs/{epic}/{story}/raw-{key}/issues/` 并不可达；真实文件在 `.../raw-{key}/verification/pre-tests.md`。

## 证据

- 全仓 154 个 I-* 文档含该相对路径写法，例如 `docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/issues/I-20261104T080251Z-A.md:74`
- 同一文档 frontmatter 已给出正确的绝对路径：`pre_tests_path: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/verification/pre-tests.md`
- 模板源在 `docs/system/workspace/scripts/lifecycle/meta_scaffold.py` 的 `scaffold_linked()`，硬编码 `见 \`verification/pre-tests.md\`。`

## 根因

`scaffold_linked()` 已接收 `pre_tests_path` 参数并写进 frontmatter，但正文「验收」章节没有使用它，仍写死相对路径。生成后也无人校验正文链接可达性。

## 影响

- 阅读 I-* 的人按链接找不到测试方案，只能猜路径
- 文档链接校验若有，也无法覆盖；跨工位/跨平台阅读成本上升
- 与 frontmatter 真源不一致

## 修复方向（待 B1 收敛）

- `scaffold_linked()` 的验收章节改用传入的 `pre_tests_path` 真实路径（相对仓库根）
- 或写相对 I-* 文档的可达路径（`../verification/pre-tests.md`），并用测试固定
- 需要决定是否批量修历史 154 个 I-* 文档

## 验收

- 新建 I-* 的验收章节路径从文档目录可达
- 有测试断言 scaffold 输出包含完整 `pre_tests_path`（或正确相对路径）

> **Freely 治理**：这是 raw issue `raw-20261210T050124Z`。实现前请用 `wt-create --raw-key 20261210T050124Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
