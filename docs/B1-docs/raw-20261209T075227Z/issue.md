---
schema_version: '1'
local_id: raw-20261209T075227Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T075227Z-A
platform_ids:
  gitee:
    issue_id: IL1MWB
    url: https://gitee.com/zhaoquan/freely/issues/IL1MWB
    synced_at: ''
  github:
    issue_id: '5186'
    url: https://github.com/chatterzhao/freely/issues/5186
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T07:52:27Z'
updated_at: '2026-12-09T21:05:59+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-09T21:25:00Z'
closeout_note: ''
severity: P2
---

# fix: docs-migrate.py 缺 bin/ CLI 入口，能力无法从命令行调用

<!-- workflow_kind: fix -->

## 现象
develop 已有完整的通用 docs 实例迁移/扫描实现，但**没有任何 CLI 入口**，能力无法被调用：
- 实现：`docs/system/workspace/scripts/quality/docs-migrate.py`（argparse，subcommand `migrate`；含 dry-run/limit/rollback/scan）
- 单测：`docs/system/workspace/scripts/tests/unit/test-docs-migrate.py`（AT-001..004）
- `bin/` 下**没有**对应封装：`bin/docs-validate` 只转发到 `docs_validate.py`（校验），与 migrate/scan 无关
- `docs/system/workspace/scripts/runtime/freely` **没有** `docs` subcommand 派发

结果：I-20261104T080305Z-A 已 completed、双平台已关闭，但该能力对使用者不可达。

## 根因
raw-20261104T080305Z 由两条 lane 分别实现：Gitee PR #287 合入了 Python 版 `docs-migrate.py`（功能更全，含 rollback），另一条 lane 的 `bin/docs`（bash 114 行）+ `freely docs` 派发（runtime +3 行）未合入。合入的那条只落了实现脚本，没落 CLI 封装。

## 期望
1. 新增 `bin/docs` **薄封装**，转发到既有 `docs/system/workspace/scripts/quality/docs-migrate.py`（不重写实现，不新增 bash 逻辑）。
2. 暴露 `freely docs migrate` / `freely docs scan` 入口。
3. **不要**往 20k 行 runtime monolith 追加新功能——若需派发，优先用 `bin/` 封装层实现（AGENTS.md 明确要求）。
4. 回归：`tests/unit/test-docs-migrate.py` 仍全绿。

## 边界
- 只补 CLI 入口，不改 `docs-migrate.py` 语义，不改任何门禁。
- 不覆盖/不回退 Gitee PR #287 已合入的实现。
- 不引入第二套 bash 迁移实现。

## 验收
- GREEN：`freely docs migrate --field <name> --from <v> --to <v>` 可执行（默认 dry-run），`--apply` 幂等。
- GREEN：`freely docs scan --field <name> --allowed <v1,v2>` 只读可用。
- 回归：`python3 -m pytest docs/system/workspace/scripts/tests/unit/test-docs-migrate.py -q` 全绿。

## 来源
dogfood 收口 `fix/raw-20261104T080305Z-schema-corpus-scale` 时发现：分支独有价值仅为 CLI 入口，实现已由 Gitee PR #287 落盘。

> **Freely 治理**：这是 raw issue `raw-20261209T075227Z`。实现前请用 `wt-create --raw-key 20261209T075227Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
