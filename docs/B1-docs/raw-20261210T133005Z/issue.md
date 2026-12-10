---
schema_version: '1'
local_id: raw-20261210T133005Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T133005Z-A
platform_ids:
  gitee:
    issue_id: IL1Z8E
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z8E
    synced_at: ''
  github:
    issue_id: '5342'
    url: https://github.com/chatterzhao/freely/issues/5342
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/config/schema-dynamic-acp-bin/raw-20261210T133005Z/issues/I-20261210T133005Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T13:30:05Z'
updated_at: '2026-12-10T13:30:43Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: docs/B1-docs/raw-20261210T133005Z/candidates.md#C-20261210T133005Z-A
completed_at: '2026-12-10T13:40:00Z'
closeout_note: ''
severity: P1
---

# fix: config schema rejects dynamic FREELY_ACP_<TOOL>_BIN keys

## 现象
用 overlay 自定义 ACP 工具（本机 hwcloud）跑 `freely doctor --project <proj>` 时：

```
config_schema: INVALID
<proj>/.freely/config.toml:8: unknown key 'FREELY_ACP_HWCLOUD_BIN' (no schema entry)
```

而 `freely init --auto` 会把 overlay/自定义工具的二进制路径按 `FREELY_ACP_<TOOL>_BIN` 写进 config.toml；运行时也按同一模式动态读取（`runtime/freely`: `_config_key="FREELY_ACP_$(echo "$base_tool" | tr ...)_BIN"`，见 14755 / 21514 行）。于是「init 写入、runtime 读取」的合法键，被 `freely doctor` 的 schema 校验判成非法。

## 根因
`contracts/config/schema.yaml` 的 `keys` 只静态列举了 4 个内置工具：`FREELY_ACP_CLAUDE_BIN`/`CLINE_BIN`/`CODEX_BIN`/`OPENCODE_BIN`。而 `docs/system/workspace/scripts/quality/config_schema.py:110-116` 对任何不在 `keys_spec`/`sections` 里的顶层键一律报 `unknown key`。动态派生键（任意自定义/overlay 工具名）没有进入白名单，导致自检失败。

## 期望
1. `config_schema.py` 校验顶层键时，除静态白名单外，额外接受符合 `^FREELY_ACP_[A-Z0-9_]+_BIN$` 的键（值类型 str），使任意 ACP 工具（含 overlay 自定义工具）的二进制缓存键合法。
2. `freely doctor` 不再因自定义 ACP 工具的缓存键误报 `config_schema: INVALID`。
3. 内置 4 个键仍是显式声明、类型严格校验，不能因放宽模式而丢失类型检查。

## 边界 / 非目标
- 不放宽任意未知键：仅 `FREELY_ACP_*_BIN` 模式被额外接受，其它未知键继续 fail-closed。
- 不移除静态声明的 4 个内置键，也不改运行时键派生逻辑。
- 本 issue 只针对 schema 校验层，不处理 ACP 会话/token 额度问题。

## 验收
1. 在 config.toml 放 `FREELY_ACP_HWCLOUD_BIN = "<可执行路径>"`，`config_schema.py --project` 返回 ok（无 unknown key finding）。
2. 放一个不匹配模式的未知键（如 `FREELY_ACP_HWCLOUD_FOO`），仍报 unknown key，fail-closed 不变。
3. 4 个内置键类型错误时仍被正确检出。
4. `freely doctor` 在该项目上不再出现 `config_schema: INVALID`。

## 证据
- `contracts/config/schema.yaml` keys 列表（仅 4 个 ACP bin 键）
- `docs/system/workspace/scripts/quality/config_schema.py:108-116`（unknown key 判定）
- `docs/system/workspace/scripts/runtime/freely:14755,21514`（动态键派生）
- `freely doctor --project` 实测输出：config_schema: INVALID / unknown key 'FREELY_ACP_HWCLOUD_BIN'

> **Freely 治理**：这是 raw issue `raw-20261210T133005Z`。实现前请用 `wt-create --raw-key 20261210T133005Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
