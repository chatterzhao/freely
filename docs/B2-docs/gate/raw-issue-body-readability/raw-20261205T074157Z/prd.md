# PRD: raw issue 平台正文 Markdown 可读性

- issue_id: I-20261205T074157Z-A
- milestone: M-20261205T074157Z-A

## Goal

让 `feedback` / `issue-sync` 发布到 GitHub / Gitee 的 issue 正文“首屏即人读内容”：不再裸露机读 YAML frontmatter、不再重复标题/元数据表、不泄露内部字段；同时保住平台副本作为 raw 耐久副本的可反向物化能力。

## 用户可见行为

1. 新建 raw issue 的平台正文顶部不再出现 `schema_version:` / `platform_ids:` 等 YAML；读者第一屏看到的是 `## 背景 / 期望 / 验收` 等实质内容。
2. 平台正文不再有与标题重复的 `## {title}` 和 `| Field | Value |` 表；治理提示压成末尾一行。
3. 正文源码保留一条对读者不可见的 `<!-- freely-raw-meta: {...} -->`，用于 `pull_raw_issue` 恢复 strict 元数据；源码中不出现 `platform_ids` 等内部字段的可见渲染。
4. `pull_raw_issue` 对新一代正文可 strict 物化，对历史 `---` 正文仍可物化。
5. `raw-reconciliation-gate` 对新旧两代平台正文均可判定一致（allow）；存在真实差异时仍 block。

## 实现方案

1. `docs/system/workspace/scripts/sync/issue_create_contract.py`
   - 重写 `platform_body`：顶部 `<!-- freely-raw-meta: <json> -->`（完整 metadata，含 `severity` 若存在）；`<!-- workflow_kind: ... -->`；可见正文；末尾一行治理提示。
   - 新增 `parse_machine_metadata(body)`：先匹配新 HTML 注释，回退 `---` YAML；返回 `(metadata, workflow_kind, human_body)`。
   - 调整 `strip_repeated_header`：兼容旧可见 header 与新注释 header。
2. `docs/system/workspace/scripts/sync/platform-adapter.py`
   - `pull_raw_issue`：用 `parse_machine_metadata` 取代内联 `body.startswith("---")` 解析；保持 strict/legacy 分支与 `RAW_METADATA_FIELDS` 校验不变。
3. `docs/system/workspace/scripts/lifecycle/raw_reconciliation.py`
   - 新增平台正文归一化：旧格式 body → 新格式可比值，供 `reconcile` 比较；保证历史副本不误报。
4. 测试 `docs/system/workspace/scripts/tests/test-issue-body-readability.py`
   - `--case visible`：断言新正文无 YAML fence / 无重复标题 / 无 Field 表 / 含 `<!-- freely-raw-meta:`；且无 `platform_ids:` 等可见内部字段。
   - `--case roundtrip`：local doc → platform_body → pull_raw_issue（stub transport）→ strict 元数据一致。
   - `--case legacy`：旧 `---` 正文 → pull_raw_issue 仍 strict 物化。
   - `--case reconcile`：新旧两代平台正文对账 allow；篡改正文 block。

## Dev-Loop Handoff

- 先跑 RED：新测试在现有 `platform_body` / `pull_raw_issue` 上失败（仍有 YAML fence；`parse_machine_metadata` 不存在）。
- 再实现 `platform_body`、`parse_machine_metadata`、`pull_raw_issue`、对账归一。
- GREEN：新测试 + `test-raw-replica-body-cap.py` / `test-raw-issue-pull-parity.py` / `test-issue-sync-modules.py` 全绿。
- 证据写入 `verification/test-evidence/` 并回写 `pre-tests.md`。

## 非目标

- 不改元数据字段集合（`RAW_METADATA_FIELDS`）与 `validate()` 强度。
- 不改 `BODY_MAX_LINES` 截断语义与 `drop_comment_channel` 的注释分离职责。
- 不迁移/删除历史平台副本与 `_legacy-progress`。
- 不改 PR/merge 平台写路径与 labels 规则。
