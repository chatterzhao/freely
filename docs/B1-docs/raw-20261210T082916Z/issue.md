---
schema_version: '1'
local_id: raw-20261210T082916Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082916Z-A
platform_ids:
  gitee:
    issue_id: IL1WKI
    url: https://gitee.com/zhaoquan/freely/issues/IL1WKI
    synced_at: ''
  github:
    issue_id: '5274'
    url: https://github.com/chatterzhao/freely/issues/5274
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:29:17Z'
updated_at: '2026-12-12T02:50:54+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T082916Z-A
source_candidate: docs/B1-docs/raw-20261210T082916Z/candidates.md#C-20261210T082916Z-A
completed_at: '2026-12-11T18:52:00Z'
closeout_note: '已物化为 I-20261210T082916Z-A 并完成注释保留修复'
severity: P2
---

# fix: upsert_config_toml 仍全量重写 config.toml，init 每次抹掉 211 行注释（raw-20261209T0656

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**valid-bug —— 是 `raw-20261209T065642Z`（GH #5184）的未完成部分。**

该 issue 的「疏漏 3」正是「init 不复制 config.toml.example，导致注释全丢、维护双份」，验收标准写明「GREEN：init 生成的 config 保留 example 注释（或明确文档约定单一事实源）」。已 promoted 为 `docs/B2-docs/config/platform-roles/raw-20261209T065642Z/issues/I-20261209T065642Z-A.md`（GH #5229，`phase_state: completed`，commit `232bbf27c`）。

**但只修了空-data 分支**：`freely_config.py:131-144` `write_config_toml` 里 `:134` 无条件先写一次 `dict_to_toml(data)`，`:135-144` 再写一次；而 `upsert_config_toml`（`:147-154`）**永远至少有 1 个 key**，所以 `232bbf27c` 新增的模板播种分支从 upsert 路径**不可达**。

## 现状证据（HEAD 99444fe81）

- `freely:4675-4685` `upsert_config_key`（行号正确）。**更正**：它被 `[[ -f "$cfg" ]]` 守卫，config 不存在时静默 no-op —— 这是另一个潜在问题。
- init 在 `freely:21350-21358` 复制 `templates/config.toml.example` → `.freely/config.toml`，随后 `:21384-21388`、`:21394`、`:21402`、`:21409`、`:21536`、`:21566` 共 6 处 upsert，之后不再重拷。
- 模板实测：**367 行 / 20121 字节 / 211 行注释**（初版写 368 行，差 1）。init 后变成 64 行、0 行注释。
- `_toml_quote`（`freely_config.py:89-98`）只转义 `\` 与 `"`；实测 `dict_to_toml({'K':'a\nb'})` 产出的 TOML 让 `tomllib` 抛 `Illegal character '\n' (at line 1, column 7)`。

## 违反的是模板自述契约

`templates/config.toml.example:5-8` 文件头明写：

> 首次 init: 从 config.toml.example 复制 / 后续 init: 只补充缺失字段，不动已有值

代码违反了自己 shipped 的契约。（`contracts/config/schema.yaml:3` 自称是 `.freely/config.toml` 的 single source of truth，但那是 key/type 真源，不是注释真源。）

## 更正一处

初版说「init 从不提示 `.freely/config.toml.example` 的存在」—— 不完全准确：init **确实**会在 `freely:21613-21618` 生成 `.freely/config.toml.example`，且 `freely:4503-4504`（`load_config` 报错路径）会让用户 `cp .freely/config.toml.example`。真正没提的是结尾的「下一步」框（`freely:21739-21760`），它只说 `vim .freely/config.toml` + 「至少需确认: FREELY_REPO_PLATFORMS」，既没指向 example，也没说明注释已被抹掉。

## 修复方向

`freely_config.py` 改为保留注释的原地编辑（按行替换/插入 key），或至少在首次 init 后不再重写模板。同时修 `write_config_toml` 的双写与 `_toml_quote` 的换行/控制字符转义。`freely_config.py` 不受 runtime 行数门禁约束。

> **Freely 治理**：这是 raw issue `raw-20261210T082916Z`。实现前请用 `wt-create --raw-key 20261210T082916Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
